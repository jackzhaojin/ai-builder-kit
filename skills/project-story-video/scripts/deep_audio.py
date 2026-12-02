#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""The sound of a finished film, measured as far as measuring goes, against an older film that part of it repeats.

  python3 <skill>/scripts/deep_audio.py renders/<file>.mp4 --ref renders/<older file>.mp4 \\
      --shared "0:4.5:0,19.5:112:8" --new why2,what2 [--film DIR]

Run it from the film folder (or pass --film DIR), after the timeline script with --stems for both cuts.
  --ref     the reference: an older film (one that people have already heard) whose sound this one repeats in part
  --shared  the stretches both films share, each as from:to:shift in seconds: from and to on this film's clock, and
            how many seconds earlier the same sound is in the reference
  --new     the ids of the voice lines the reference does not have; they are measured against all the other clips
Without --ref the comparison is left out, and without --new every clip is listed.

The two cuts are found from the files' lengths, and with them the mixes (assets/mix<suffix>.wav), the words
(audio/words<suffix>.json) and the stems. The music's sections are the cut's segs in film.json, and the music file
and its lead are music.file and music.lead.

Writes .film/deep/audio-<cut>.md and spectrogram pictures in .film/deep/img/. It cannot hear: it
says whether the new sound sits inside what the older sound measures, and where the music is joined. Delivery, tone
and whether a join feels right stay for a person."""
import sys
sys.dont_write_bytecode = True
import argparse, json, pathlib, re, subprocess
import numpy as np
import film as filmlib

ap = argparse.ArgumentParser(description="Measure the sound of a finished film.")
ap.add_argument("mp4")
ap.add_argument("--film", metavar="DIR", help="the film folder (default: the current directory)")
ap.add_argument("--ref", metavar="MP4", help="an older film whose sound this one repeats in part")
ap.add_argument("--shared", default="", help='the stretches both films share: "from:to:shift,..." in seconds')
ap.add_argument("--new", default="", help="ids of the voice lines the reference does not have, with commas between")
args = ap.parse_args()

HERE = filmlib.film_dir()
film = filmlib.load(HERE)
length_of = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)
NEW_MP4 = pathlib.Path(args.mp4).resolve()
cut = filmlib.cut_for_file(film, length_of(NEW_MP4))
C = film["cuts"][cut]
sfx = filmlib.suffix(film, cut)
TOTAL = float(C["total"])
SC = filmlib.scenes(film, cut)
BEAT, PHRASE, XFADE = float(film["music"]["beat"]), float(film["music"]["phrase"]), float(film["music"]["crossfade"])
grid = "half seconds" if BEAT == 0.5 else f"multiples of {BEAT:g} s"
D = filmlib.work_dir(HERE) / "deep"; IMG = D / "img"; IMG.mkdir(parents=True, exist_ok=True)
SR = 48000
out = []
say = out.append
num = lambda k: ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"][k] if 0 <= k <= 12 else str(k)


def dec(p, ch=2, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    return a.reshape(-1, ch) if ch > 1 else a


def named(a, b):
    """A stretch of the film, named by the scenes it covers (a scene it only touches by a quarter second is left out)."""
    ids = [sid for sid, s, d in SC if min(b, s + d) - max(a, s) > 0.25]
    if not ids: return f"{a:g} to {b:g} s"
    return f"the scene `{ids[0]}`" if len(ids) == 1 else f"the scenes `{ids[0]}` to `{ids[-1]}`"


db = lambda v: 20 * np.log10(np.sqrt(np.mean(np.square(v, dtype=np.float64))) + 1e-12)
W = json.loads((HERE / f"audio/words{sfx}.json").read_text())
LINES = {l["id"]: l for l in W["lines"]}
NEW = [k for k in args.new.split(",") if k]
missing = [k for k in NEW if k not in LINES]
if missing: sys.exit(f"--new names lines this cut does not have: {', '.join(missing)}")

say(f"# The sound of {NEW_MP4.name}, measured\n")
say("Nobody has listened to this file. What follows is what instruments can say about it.\n")

# ------------------------------------------------------------------ 1. how much of it is the sound of the reference film
a_new = dec(NEW_MP4)
m_new = dec(HERE / f"assets/mix{sfx}.wav")
shared = [tuple(float(v) for v in part.split(":")) for part in args.shared.split(",") if part]
if args.ref:
    OLD_MP4 = pathlib.Path(args.ref).resolve()
    ref_cut = filmlib.cut_for_file(film, length_of(OLD_MP4))
    ref_sfx = filmlib.suffix(film, ref_cut)
    m_ref = dec(HERE / f"assets/mix{ref_sfx}.wav")
    W_ref = {l["id"]: l for l in json.loads((HERE / f"audio/words{ref_sfx}.json").read_text())["lines"]}
    say(f"## 1. How much of it is the sound of the reference film ({OLD_MP4.name}, the {ref_cut} s cut)")
    tot = 0
    for a, b, shift in shared:
        tot += b - a
        # the music between the lines (no voice within 0.6 s): is it the same samples?
        speech = np.zeros(len(m_new), bool)
        for l in W["lines"]: speech[int((l["start"] - 0.6) * SR):int((l["end"] + 0.6) * SR)] = True
        idx = np.nonzero(~speech[int(a * SR):int(b * SR)])[0] + int(a * SR)
        idx = idx[idx - int(shift * SR) < len(m_ref)]
        if len(idx) > SR // 2:
            u, v = m_new[idx].astype(np.float64), m_ref[idx - int(shift * SR)].astype(np.float64)
            g = float((u * v).sum() / (v * v).sum())
            mus_txt = f"the music where nobody speaks ({len(idx) / SR:.1f} s): gain {20 * np.log10(abs(g)):+.3f} dB, the difference is {db(u - g * v) - db(u):.0f} dB under the sound"
        else:
            mus_txt = "no stretch without voice long enough to compare the music alone"
        # each line: the same clip, and how many samples apart it sits
        rows = []
        for l in W["lines"]:
            if not (a <= l["start"] and l["end"] <= b) or l["id"] not in W_ref: continue
            i0, i1 = int(l["start"] * SR), int(l["end"] * SR)
            u = m_new[i0:i1].mean(axis=1).astype(np.float64)
            best = None
            for lag in range(-6, 7):
                j0 = i0 - int(round(shift * SR)) + lag
                v = m_ref[j0:j0 + len(u)].mean(axis=1).astype(np.float64)
                g = float((u * v).sum() / (v * v).sum())
                r = db(u - g * v) - db(u)
                if best is None or r < best[0]: best = (r, lag, 20 * np.log10(abs(g)))
            rows.append((l["id"],) + best)
        if rows:
            lines_txt = (f"its {len(rows)} voice lines are the same clips at the same level: once each is slid by its own offset ({min(r[2] for r in rows):+d} to {max(r[2] for r in rows):+d} samples, "
                         f"a sample is 0.02 ms), the difference is {max(r[1] for r in rows):.0f} dB under the sound at the worst (`{max(rows, key=lambda r: r[1])[0]}`) and {np.median([r[1] for r in rows]):.0f} dB at the median; "
                         f"level {min(r[3] for r in rows):+.2f} to {max(r[3] for r in rows):+.2f} dB")
        else:
            lines_txt = ""
        say(f"- **{named(a, b)}**, {a:g} to {b:g} s here, {a - shift:g} to {b - shift:g} s there ({b - a:g} s): {mus_txt}" + (f"; {lines_txt}" if lines_txt else ""))
    rest, at_ = [], 0.0                     # what is left between the shared stretches
    for a, b, _ in sorted(shared):
        if a - at_ > 1e-6: rest.append((at_, a))
        at_ = max(at_, b)
    if TOTAL - at_ > 1e-6: rest.append((at_, TOTAL))
    say(f"- So {tot:.1f} of the {TOTAL:g} s are the sound of the reference film, and {TOTAL - tot:.1f} s are new" + (": " + " and ".join(f"{a:g} to {b:g} s ({named(a, b)})" for a, b in rest) if rest else "") + ".")
else:
    rest = []

# ------------------------------------------------------------------ 2. the file's sound as a whole
say("\n## 2. The file as a whole")
L, R = a_new[:, 0].astype(np.float64), a_new[:, 1].astype(np.float64)
mono = (L + R) / 2
say(f"- left and right: correlation {np.corrcoef(L, R)[0, 1]:.3f}; summed to mono it is {db(mono) - db(np.stack([L, R])):+.2f} dB against stereo (nothing cancels on a phone speaker)")
say(f"- DC offset {abs(L.mean()):.5f} and {abs(R.mean()):.5f} of full scale; samples at full scale: {int((np.abs(a_new) >= 0.999).sum())}; highest sample {20 * np.log10(np.abs(a_new).max()):.2f} dBFS")
# AAC against the mix it was made from
x = m_new.mean(axis=1).astype(np.float64); y = a_new.mean(axis=1).astype(np.float64)
w0 = int(min(20.0, max(1.0, TOTAL / 2 - 5)) * SR)
seg = slice(w0, min(w0 + 10 * SR, len(x) - 4000, len(y) - 4000))
best = max(range(-4000, 4000, 1), key=lambda l: float(np.dot(x[seg], y[seg.start + l:seg.stop + l])))
k = min(len(x), len(y) - best) - 4000
u, v = x[4000:k], y[4000 + best:k + best]
g = float((u * v).sum() / (v * v).sum())
say(f"- the encoded sound against the mix it was made from: {best / SR * 1000:+.1f} ms apart, and the encoder's own error is {db(u - g * v) - db(u):.1f} dB under the sound")
# loudness through the film, 3 s at a time
eb = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(NEW_MP4), "-af", "ebur128=metadata=1,ametadata=mode=print:key=lavfi.r128.S", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [(float(t), float(v)) for t, v in re.findall(r"pts_time:([\d.]+)\n\[Parsed_ametadata[^\n]*\] lavfi\.r128\.S=(-?[\d.]+)", eb)]
home = lambda lid: C.get("line_scene", {}).get(lid, lid)           # the scene a line is in
if st:
    ts, vs = np.array([t for t, _ in st]), np.array([v for _, v in st])
    ok = (ts > 3.5) & (ts < TOTAL - 5)
    lo, hi = ts[ok][np.argmin(vs[ok])], ts[ok][np.argmax(vs[ok])]
    say(f"- loudness 3 s at a time, from 3.5 s to the ring-out: {vs[ok].min():.1f} LUFS at the quietest ({lo:.0f} s) to {vs[ok].max():.1f} at the loudest ({hi:.0f} s), median {np.median(vs[ok]):.1f}")
    # the scenes with a new line, run by run, then the runs of scenes between them; a reading covers the 3 s before it
    new_scenes = {home(k_) for k_ in NEW}
    spans = []
    for sid, s, d in SC:
        kind = sid in new_scenes
        if spans and spans[-1][0] == kind: spans[-1][2] = s + d
        else: spans.append([kind, s, s + d])
    for kind in ((True, False) if NEW else ()):
        for is_new, a, b in spans:
            if is_new != kind: continue
            k_ = (ts >= a + 3) & (ts <= b) & (ts > 3.5 - 1e-9) & (ts < TOTAL - 5)
            if not k_.any(): continue
            say(f"  - {'new' if kind else 'as before'}, {named(a, b)}, {a:g} to {b:g} s: {vs[k_].min():.1f} to {vs[k_].max():.1f} LUFS, median {np.median(vs[k_]):.1f}")

# ------------------------------------------------------------------ 3. the voice, clip by clip
old = [k for k in LINES if k not in NEW]
say("\n## 3. The voice, clip by clip" + (f" (the {num(len(NEW))} new clips against the {len(old)} older ones in this film)" if NEW and old else ""))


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


def pitch(x, sr):
    """Median pitch of the voiced frames, by autocorrelation (60 to 320 Hz), and how much it moves."""
    n, hop = int(0.04 * sr), int(0.01 * sr)
    f0 = []
    for i in range(0, len(x) - n, hop):
        fr = x[i:i + n] * np.hanning(n)
        if np.sqrt((fr ** 2).mean()) < 0.01: continue
        ac = np.correlate(fr, fr, "full")[n - 1:]
        lo, hi = int(sr / 320), int(sr / 60)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / (ac[0] + 1e-12) > 0.45: f0.append(sr / k)
    f0 = np.array(f0)
    return (float(np.median(f0)), float(np.percentile(f0, 10)), float(np.percentile(f0, 90)), len(f0)) if len(f0) > 5 else (0, 0, 0, 0)


stats = {}
for lid, l in LINES.items():
    al = json.loads((HERE / f"audio/vo/{lid}.json").read_text())
    ws = words_of(al)
    x = dec(HERE / f"audio/vo/{lid}.mp3", ch=1, sr=16000).astype(np.float64)
    sr = 16000
    s0, e0 = ws[0][1], l["end"] - l["start"] + ws[0][1]
    sp = x[int(s0 * sr):int(e0 * sr)]
    spec = np.abs(np.fft.rfft(sp * np.hanning(len(sp)))) ** 2
    fr = np.fft.rfftfreq(len(sp), 1 / sr)
    cen = float((spec * fr).sum() / spec.sum())
    hf = float(10 * np.log10(spec[fr > 4000].sum() / spec.sum() + 1e-12))
    f0 = pitch(sp, sr)
    gaps = [b[1] - a[2] for a, b in zip(ws, ws[1:])]
    env = np.sqrt(np.convolve(sp ** 2, np.ones(int(0.02 * sr)) / int(0.02 * sr), "same"))
    floor = 20 * np.log10(np.percentile(env, 2) + 1e-9)
    # is anything cut off? the clip just outside the window the film uses
    pre = x[max(0, int((s0 - 0.13) * sr)):max(1, int((s0 - 0.05) * sr))]
    post = x[int((e0 + 0.12) * sr):int((e0 + 0.30) * sr)]
    jump = np.abs(np.diff(sp)).max() / (np.abs(sp).max() + 1e-9)
    stats[lid] = dict(dur=e0 - s0, words=len(ws), wps=len(ws) / (e0 - s0), rms=db(sp), peak=20 * np.log10(np.abs(sp).max()), crest=20 * np.log10(np.abs(sp).max()) - db(sp),
                      f0=f0[0], f0lo=f0[1], f0hi=f0[2], cen=cen, hf=hf, pause=max(gaps) if gaps else 0, floor=floor,
                      pre=db(pre) - db(sp) if len(pre) > 10 else -99, post=db(post) - db(sp) if len(post) > 10 else -99, jump=jump, clip=int((np.abs(x) >= 0.999).sum()))
say("| clip | words | length | words a second | level dB RMS | peak over RMS | pitch Hz (median, 10% to 90%) | brightness (centroid Hz) | over 4 kHz dB | longest pause | sound just before / after the cut window |\n|---|---|---|---|---|---|---|---|---|---|---|")
row = lambda k: (f"| `{k}` | {stats[k]['words']} | {stats[k]['dur']:.2f} s | {stats[k]['wps']:.2f} | {stats[k]['rms']:.1f} | {stats[k]['crest']:.1f} | {stats[k]['f0']:.0f} ({stats[k]['f0lo']:.0f} to {stats[k]['f0hi']:.0f}) | "
                 f"{stats[k]['cen']:.0f} | {stats[k]['hf']:.1f} | {stats[k]['pause']:.2f} s | {stats[k]['pre']:.0f} / {stats[k]['post']:.0f} dB |")
for k in (NEW or list(stats)): say(row(k))
if NEW and old:
    rng = lambda f, fmt: f"{fmt.format(min(stats[k][f] for k in old))} to {fmt.format(max(stats[k][f] for k in old))}"
    say(f"| the {len(old)} older clips | | {rng('dur', '{:.2f}')} s | {rng('wps', '{:.2f}')} | {rng('rms', '{:.1f}')} | {rng('crest', '{:.1f}')} | {rng('f0', '{:.0f}')} | {rng('cen', '{:.0f}')} | {rng('hf', '{:.1f}')} | {rng('pause', '{:.2f}')} s | {rng('pre', '{:.0f}')} / {rng('post', '{:.0f}')} dB |")
    outside = []
    for k in NEW:
        for f, nm in (("wps", "pace"), ("rms", "level"), ("crest", "peak over RMS"), ("f0", "pitch"), ("cen", "brightness"), ("hf", "share over 4 kHz"), ("pause", "longest pause")):
            lo, hi = min(stats[j][f] for j in old), max(stats[j][f] for j in old)
            if not lo <= stats[k][f] <= hi: outside.append(f"`{k}` {nm} {stats[k][f]:.2f} (older clips {lo:.2f} to {hi:.2f})")
    say(f"- New clips outside the range of the older ones: {'; '.join(outside) if outside else 'none, on any of these measures'}")
    biggest = max(stats[k]["jump"] for k in NEW)
    say(f"- Clipped samples in any clip of the film: {sum(stats[k]['clip'] for k in stats)}. The largest step between two samples of a new clip is {biggest:.2f} of its peak (older clips: up to {max(stats[k]['jump'] for k in old):.2f})"
        + (": no click." if biggest <= max(stats[k]["jump"] for k in old) else ": larger than in any older clip, so listen for a click there."))
else:
    say(f"- Clipped samples in any clip of the film: {sum(stats[k]['clip'] for k in stats)}. The largest step between two samples of a clip is {max(stats[k]['jump'] for k in stats):.2f} of its peak.")
cut_ = [k for k in stats if stats[k]["post"] > -30 or stats[k]["pre"] > -30]
say(f"- Clips where there is still sound within 30 dB of the speech just outside the window the film cuts (a cut-off word or breath): {cut_ or 'none'}")

# ------------------------------------------------------------------ 4. the voice in the mix
say("\n## 4. The voice in the mix")
st = filmlib.work_dir(HERE) / f"stems{sfx}"
vo, bed = dec(st / "voice.wav").mean(axis=1).astype(np.float64), dec(st / "bed.wav").mean(axis=1).astype(np.float64)
rows = []
for lid, l in LINES.items():
    a, b = int(l["start"] * SR), int(l["end"] * SR)
    rows.append((lid, db(vo[a:b]), db(bed[a:b]), db(vo[a:b]) - db(bed[a:b]), db(bed[max(0, a - int(0.9 * SR)):max(1, a - int(0.5 * SR))]), db(bed[b + int(0.5 * SR):b + int(0.9 * SR)])))
for lid, v, m, mar, before, after in rows:
    if lid in NEW or not NEW: say(f"- `{lid}`: voice {v:.1f} dB, music under it {m:.1f} dB, so {mar:.1f} dB over; the music half a second before the line is {before:.1f} dB and half a second after it {after:.1f} dB")
olds = [r for r in rows if r[0] not in NEW]
if NEW and olds: say(f"- the older lines: voice {min(r[1] for r in olds):.1f} to {max(r[1] for r in olds):.1f} dB, margin {min(r[3] for r in olds):.1f} to {max(r[3] for r in olds):.1f} dB")
edge = []
for lid, l in LINES.items():
    a, b = int((l["start"] - 0.05) * SR), int((l["end"] + 0.12) * SR)
    edge.append((lid, db(vo[max(0, a - int(0.03 * SR)):max(1, a)]), db(vo[b:b + int(0.03 * SR)])))
say(f"- between lines the voice track is silent: loudest 30 ms just before any line {max(e[1] for e in edge):.0f} dB, just after any line {max(e[2] for e in edge):.0f} dB")

# ------------------------------------------------------------------ 5. the music's joins
# where the cut's segs join the music: a section that does not start where the one before ended
segs = [tuple(s) for s in C["segs"]]
spl, t_film, at_ = [], 0.0, None
for a_s, b_s in segs:
    if at_ is not None and abs(a_s - at_) > 1e-9: spl.append((t_film, float(at_), float(a_s)))
    t_film += b_s - a_s; at_ = b_s
say(f"\n## 5. The music's {num(len(spl))} join{'' if len(spl) == 1 else 's'}, each against the music's own beats")
raw = dec(HERE / film["music"]["file"])[int(float(film["music"]["lead"]) * SR):].mean(axis=1).astype(np.float64)


def flux(x, t, half=0.02):
    """How much the spectrum changes across the instant t, 20 ms each side (0 = the same sound goes on)."""
    n = int(half * SR); i = int(t * SR)
    a, b = np.abs(np.fft.rfft(x[i - n:i] * np.hanning(n))), np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n)))
    return float(np.sqrt(((b - a) ** 2).sum()) / (np.sqrt((a ** 2).sum()) + 1e-12))


def hf_burst(x, t):
    """Energy over 6 kHz in the 6 ms around t against the 200 ms before it: a click shows as a burst."""
    i = int(t * SR); n = int(0.006 * SR)
    def hp(v):
        s = np.fft.rfft(v * np.hanning(len(v))); f = np.fft.rfftfreq(len(v), 1 / SR)
        return (np.abs(s[f > 6000]) ** 2).sum() / len(v)
    ref = np.median([hp(x[j:j + n]) for j in range(i - int(0.2 * SR), i - n, n)])
    return float(10 * np.log10(hp(x[i - n // 2:i + n // 2]) / (ref + 1e-18) + 1e-12))


# the film's music with no voice and no ducking: rebuilt the way the timeline script builds it, to look at the joins alone
xf = int(XFADE * SR); ramp = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
mus, at_ = raw[int(segs[0][0] * SR):int(segs[0][1] * SR)], segs[0][1]
for a_s, b_s in segs[1:]:
    if abs(a_s - at_) < 1e-9: mus = np.concatenate([mus, raw[int(a_s * SR):int(b_s * SR)]])
    else:
        o_, n_ = int(at_ * SR), int(a_s * SR)
        mus = np.concatenate([mus, raw[o_:o_ + xf] * (1 - ramp) + raw[n_:n_ + xf] * ramp, raw[n_ + xf:int(b_s * SR)]])
    at_ = b_s
beats = [t for t in np.arange(PHRASE, TOTAL - PHRASE, PHRASE) if not any(abs(t - s[0]) < 0.01 for s in spl)]     # the bed's own phrase starts, no join
bf = [flux(mus, t) for t in beats]; bb = [hf_burst(mus, t) for t in beats]
if beats:
    say(f"- For scale, at the {len(beats)} phrase starts of the film's music where nothing is joined: spectrum change {min(bf):.2f} to {max(bf):.2f} (median {np.median(bf):.2f}), burst over 6 kHz {min(bb):+.1f} to {max(bb):+.1f} dB (median {np.median(bb):+.1f}).")
words_at = lambda t: next((f"under \"{w['w']}\" of `{l['id']}`" for l in W["lines"] for w in l["words"] if w["s"] - 0.03 <= t <= w["e"] + 0.03), None) or next((f"inside `{l['id']}`, between two words" for l in W["lines"] if l["start"] <= t <= l["end"]), "under no voice")
for t, o, n_ in spl:
    i = int(t * SR)
    # the beat after the join: where the first hits land against the beat grid
    env = np.abs(mus[i - int(0.1 * SR):i + int((4 * BEAT + 0.2) * SR)]); k = int(0.005 * SR); env = np.convolve(env, np.ones(k) / k, "same")
    hits = []
    for b in range(0, 5):
        c = int(0.1 * SR) + int(b * BEAT * SR); w_ = env[c - int(0.06 * SR):c + int(0.06 * SR)]
        d_ = np.diff(w_); hits.append((int(np.argmax(d_)) - int(0.06 * SR)) / SR * 1000)
    say(f"- **{t:g} s** (bed {o:g} to {n_:g} s), {words_at(t)}: spectrum change {flux(mus, t):.2f}, burst over 6 kHz {hf_burst(mus, t):+.1f} dB, "
        f"the first five hits after it land {', '.join(f'{h:+.0f}' for h in hits)} ms from the {grid}; in the mix the music is at {db(bed[i - SR // 2:i + SR // 2]):.1f} dB there, the voice at {db(vo[i - SR // 4:i + SR // 4]):.1f} dB")

# ------------------------------------------------------------------ 6. pictures of the sound
say("\n## 6. Pictures of the sound (to be looked at)")


def pic(src, a, b, name, size="1500x420"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-t", f"{b - a}", "-i", str(src), "-lavfi",
                    f"aformat=channel_layouts=mono,showspectrumpic=s={size}:legend=1:scale=log:fscale=log:start=40:stop=16000:gain=4", str(IMG / name)], check=True)
    return f"`img/{name}`"


films = [pic(NEW_MP4, max(0, int(a) - 4), min(int(TOTAL), int(np.ceil(b)) + 4), f"spec-film-{max(0, int(a) - 4)}-{min(int(TOTAL), int(np.ceil(b)) + 4)}.png") for a, b in rest]
tmp = D / "mus-noduck.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", str(tmp)], input=(mus / np.abs(mus).max() * 0.8).tobytes(), check=True)
for t, o, n_ in spl: pic(tmp, t - 1.0, t + 1.0, f"spec-join-{t:g}.png", "600x360")
plain = beats[min(1, len(beats) - 1)] if beats else None      # a phrase start early in the film where nothing is joined
if plain is not None: pic(tmp, plain - 1.0, plain + 1.0, f"spec-nojoin-{plain:g}.png", "600x360")
few = [old[i] for i in sorted({0, len(old) // 2, len(old) - 1})] if old else []      # three of the older clips, to set beside the new ones
for k in NEW + few:
    pic(HERE / f"audio/vo/{k}.mp3", 0, stats[k]["dur"] + 0.4, f"spec-clip-{k}.png", "900x300")
say("- " + "; ".join(x for x in [
    (", ".join(films) + ": the finished file around what is new, four seconds each side") if films else "",
    "`img/spec-join-<t>.png`: two seconds of the music alone around each join" + (f", and `spec-nojoin-{plain:g}.png` a phrase start with no join" if plain is not None else "") if spl else "",
    "`img/spec-clip-<id>.png`: " + (f"the {num(len(NEW))} new clips and {num(len(few))} older ones ({', '.join('`' + k + '`' for k in few)})" if NEW else f"{num(len(few))} of the clips ({', '.join('`' + k + '`' for k in few)})")] if x) + ".")

(D / f"audio-{cut}.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
