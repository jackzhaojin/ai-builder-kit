#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Where each voice clip really sits in a finished file's sound, the file's streams and keyframes, and a count of
brightness flashes.

  python3 <skill>/scripts/deep_sync.py renders/<file>.mp4 [--new id,id,...] [--film DIR]

Run it from the film folder (or pass --film DIR). The cut is found from the file's length, and with it the words
(audio/words<suffix>.json); the clips are audio/vo/<line id>.mp3 with their character timings beside them.
--new names voice lines to list by themselves as well (the ones an older film did not have).
Writes .film/deep/sync-<cut>.md. Part of the deeper pass, with deep_frames.py and deep_audio.py."""
import sys
sys.dont_write_bytecode = True
import argparse, json, pathlib, subprocess
import numpy as np
import film as filmlib

ap = argparse.ArgumentParser(description="Find each voice clip in a finished file's sound, and read the file's streams.")
ap.add_argument("mp4")
ap.add_argument("--film", metavar="DIR", help="the film folder (default: the current directory)")
ap.add_argument("--new", default="", help="ids of voice lines to list by themselves as well, with commas between")
args = ap.parse_args()

H = filmlib.film_dir()
film = filmlib.load(H)
mp4 = pathlib.Path(args.mp4).resolve()
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], capture_output=True, text=True).stdout)
cut = filmlib.cut_for_file(film, float(pr["format"]["duration"]))
sfx = filmlib.suffix(film, cut)
FPS = film["fps"]
SR = 16000
NEW = [k for k in args.new.split(",") if k]
num = lambda k: ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"][k] if 0 <= k <= 12 else str(k)
dec = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, dtype=np.float32).astype(np.float64)
sound = dec(mp4)
words_file = f"words{sfx}.json"
W = json.loads((H / "audio" / words_file).read_text())


def words_of(al):
    ws, cur = [], None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: ws.append(cur); cur = None
            continue
        if cur is None: cur = [c, s, e]
        else: cur[0] += c; cur[2] = e
    if cur: ws.append(cur)
    return ws


rep = ["## Is each voice line where the captions think it is? (the clip found in the finished file's sound)\n"]
offs = []
for l in W["lines"]:
    al = json.loads((H / f"audio/vo/{l['id']}.json").read_text()); ws = words_of(al)
    clip = dec(H / f"audio/vo/{l['id']}.mp3")
    a = int(ws[0][1] * SR); b = min(len(clip), int((ws[0][1] + min(l["end"] - l["start"], 3.0)) * SR))
    seg = clip[a:b]
    exp = int(l["start"] * SR)                      # where the first word should start in the film
    lo = max(0, exp - int(0.4 * SR)); win = sound[lo:lo + len(seg) + int(0.8 * SR)]
    c = np.correlate(win, seg, "valid"); k = int(np.argmax(c))
    off = (lo + k - exp) / SR * 1000
    peak = c[k] / (np.sqrt((seg ** 2).sum() * (win[k:k + len(seg)] ** 2).sum()) + 1e-12)
    offs.append((l["id"], off, peak))
o = np.array([x[1] for x in offs])
worst = max(offs, key=lambda x: abs(x[1]))
rep.append(f"- All {len(offs)} lines: each clip's first three seconds were searched for in the film's sound within 0.4 s of where `{words_file}` puts it. Found {np.median(o):+.1f} ms from there at the median, {abs(worst[1]):.1f} ms at the most (`{worst[0]}`); the weakest match is {min(x[2] for x in offs):.2f} (1 would be the clip alone, with no music over it).")
if NEW:
    rep.append(f"- The {num(len(NEW))} new line{'' if len(NEW) == 1 else 's'}: " + ", ".join(f"`{i}` {off:+.1f} ms" for i, off, _ in offs if i in NEW))
rep.append("- Line by line: " + ", ".join(f"`{i}` {off:+.1f} ms" for i, off, _ in offs))
vs = next(s for s in pr["streams"] if s["codec_type"] == "video"); as_ = next(s for s in pr["streams"] if s["codec_type"] == "audio")
rep.append(f"\n## The file\n\n- video starts at {float(vs['start_time']) * 1000:.1f} ms and sound at {float(as_['start_time']) * 1000:.1f} ms; {vs['nb_frames']} video frames, bit rate {int(vs['bit_rate']) / 1e6:.2f} Mbit/s video and {int(as_['bit_rate']) / 1e3:.0f} kbit/s sound")
kf = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time,size,flags", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.splitlines()
pk = []
for x in kf:
    p = x.split(",")
    if len(p) >= 3: pk.append((float(p[0]), int(p[1]), "K" in p[2]))
keys = sorted(t for t, _, k in pk if k)
gaps = np.diff(keys)
every = "every thirtieth of a second" if FPS == 30 else f"every 1/{FPS:g} s"
rep.append(f"- {len(keys)} keyframes, {gaps.max() if len(gaps) else 0:.2f} s apart at the most (a player can seek to within that); {len(pk)} frame timestamps, {every} once: {'yes' if len(set(round(t * FPS) for t, _, _ in pk)) == len(pk) == int(vs['nb_frames']) else 'NO'}")
sec = {}
for t, sz, _ in pk: sec[int(t)] = sec.get(int(t), 0) + sz
top = max(sec, key=sec.get)
rep.append(f"- the busiest second for the encoder is {top} s at {sec[top] * 8 / 1e6:.1f} Mbit/s; the calmest {min(sec.values()) * 8 / 1e6:.2f} Mbit/s")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
g = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 36, 64).astype(np.float64) / 255
lum = g.mean(axis=(1, 2))
sw = [i for i in range(1, len(lum)) if abs(lum[i] - lum[i - 1]) > 0.10]
worst_n = max(sum(1 for i in sw if t <= i < t + FPS) for t in range(len(lum)))
rep.append(f"\n## Flashing\n\n- frame-to-frame swings of the whole picture's brightness by more than 10% of the range: {len(sw)} in the film ({', '.join(f'{i / FPS:.2f}' for i in sw)} s); the most in any one second: {worst_n} (the usual limit for flashing content is three flashes, six swings, a second)")
print("\n".join(rep))
D = filmlib.work_dir(H) / "deep"
D.mkdir(parents=True, exist_ok=True)
(D / f"sync-{cut}.md").write_text("\n".join(rep) + "\n")
