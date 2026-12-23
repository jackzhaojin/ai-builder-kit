#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Every frame of a finished film, measured: freezes, single-frame flashes, jumps away from cuts, the progress bar's
fill, and when each caption and each caption word is really on screen.

  python3 <skill>/scripts/deep_frames.py renders/<file>.mp4 [--ref renders/<older file>.mp4 --shift 8 --from 19.5 --to 112] [--film DIR]

Run it from the film folder (or pass --film DIR). The cut is found from the file's length; scenes, captions and the
progress bar come from film.json and the files the build wrote. The optional reference is an older film whose picture
this one repeats: its file (--ref), how many seconds later the shared part is here (--shift), and the seconds here at
which the shared part starts and ends (--from, --to; without them, from the shift to the end).

Writes .film/deep/frames-<cut>.md. Part of the deeper pass (with deep_audio.py and deep_sync.py) for when
nobody has yet watched or listened: it does not replace looking at the sheets, it says where to look."""
import sys
sys.dont_write_bytecode = True
import argparse, json, pathlib, re, subprocess
import numpy as np
import film as filmlib

ap = argparse.ArgumentParser(description="Measure every frame of a finished film.")
ap.add_argument("mp4")
ap.add_argument("--film", metavar="DIR", help="the film folder (default: the current directory)")
ap.add_argument("--ref", metavar="MP4", help="an older film whose picture this one repeats")
ap.add_argument("--shift", type=float, default=0.0, help="seconds by which the shared part is later here than in the reference")
ap.add_argument("--from", dest="frm", type=float, help="second here at which the shared part starts (default: the shift)")
ap.add_argument("--to", type=float, help="second here at which the shared part ends (default: the end)")
args = ap.parse_args()

HERE = filmlib.film_dir()
film = filmlib.load(HERE)
mp4 = pathlib.Path(args.mp4).resolve()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout)
cut = filmlib.cut_for_file(film, dur)
C = film["cuts"][cut]
sfx = filmlib.suffix(film, cut)
SC = filmlib.scenes(film, cut)
words = json.loads((HERE / f"audio/words{sfx}.json").read_text())
FPS, WIDTH, HEIGHT = film["fps"], film["width"], film["height"]
BEAT = float(film["music"]["beat"])
BAND_TOP, BAND_H = film["captions"].get("band", [922, 96])      # the strip the captions sit in
STAGE_H = min(BAND_TOP, HEIGHT * 5 // 6)                        # the picture above the captions and the bar
on_grid = lambda t: abs(t / BEAT - round(t / BEAT)) <= 0.001
a_beat = "a half second" if BEAT == 0.5 else f"a multiple of {BEAT:g} s"
out = []
say = out.append


def gray(path, w, h, extra=""):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"{extra}scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w)


def colour(css, default=(255, 75, 54)):
    """The background colour of a CSS rule as (r, g, b): #rrggbb, #rgb or rgb(r, g, b); the default if it is none of them."""
    m = re.search(r"background(?:-color)?:\s*#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", css)
    if m:
        h = m.group(1) if len(m.group(1)) == 6 else "".join(c * 2 for c in m.group(1))
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.search(r"background(?:-color)?:\s*rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)", css)
    return tuple(int(v) for v in m.groups()) if m else default


SMALL = (320, 320 * HEIGHT // WIDTH)
say(f"# Every frame of {mp4.name}\n")
g = gray(mp4, *SMALL, extra=f"crop={WIDTH}:{STAGE_H}:0:0,")          # the stage above the captions and the bar
n = len(g)
d = np.abs(g[1:].astype(np.int16) - g[:-1].astype(np.int16)).mean(axis=(1, 2))      # d[i]: frame i+1 against frame i
say(f"- {n} frames decoded ({n / FPS:.3f} s)")
seams = [s for _, s, _ in SC[1:]]
at = lambda i: i / FPS
scene_at = lambda t: next((sid for sid, s, length in SC if s <= t < s + length), SC[-1][0])

# 1. single-frame flashes: a frame unlike both neighbours while the neighbours are alike
d2 = np.abs(g[2:].astype(np.int16) - g[:-2].astype(np.int16)).mean(axis=(1, 2))     # frame i+2 against frame i
flash = [i + 1 for i in range(n - 2) if d[i] > 2.0 and d[i + 1] > 2.0 and d2[i] < 0.35 * min(d[i], d[i + 1])]
say(f"- single-frame flashes (a frame unlike both neighbours, which are alike): {len(flash)}" + (": " + ", ".join(f"{at(i):.3f} s" for i in flash) if flash else ""))

# 2. jumps: large frame-to-frame changes, and whether each is on the beat grid (a cut on the beat)
big = [i + 1 for i in range(n - 1) if d[i] > 6.0]
runs = []
for i in big:
    if runs and i - runs[-1][-1] <= 1: runs[-1].append(i)
    else: runs.append([i])
starts = [r[0] for r in runs]
off = [s for s in starts if not on_grid(at(s))]
# a soft seam (the cut's "seams" in film.json): the scene before it fades in its last moments, which is a large change by design
SEAMS = C.get("seams") or {}
OUT_S = float(SEAMS.get("out", 0.2)) if SEAMS else 0.0
soft_at = [s0 for (_, _, plen), (nid, s0, _) in zip(SC, SC[1:]) if SEAMS and nid not in SEAMS.get("cut", []) and plen > 2 * OUT_S]
leaving = [s for s in off if any(x - OUT_S - 1.5 / FPS <= at(s) < x for x in soft_at)]
off = [s for s in off if s not in leaving]
say(f"- large changes between two frames: {len(starts)} moments; not on {a_beat} of the film: {len(off) + len(leaving)}"
    + (f", {len(leaving)} of them a scene leaving in the {OUT_S:g} s before a soft seam ({', '.join(f'{at(i):.2f}' for i in leaving)}), which is that seam's design" if leaving else "")
    + (("; the other " + str(len(off)) + ", each a move inside a scene to look at once: ") + ", ".join(f"{at(i):.3f} s (change {d[i - 1]:.1f})" for i in off) if off else ""))
say("  - on a seam: " + ", ".join(f"{at(s):g}" for s in starts if any(abs(at(s) - x) < 0.02 for x in seams)))
say("  - inside a scene, on a beat: " + ", ".join(f"{at(s):g}" for s in starts if not any(abs(at(s) - x) < 0.02 for x in seams) and s not in off))

# 3. stillness per scene: the longest run of frames with no change at all above the captions
say("\n## Stillness above the captions, per scene (longest run with no change at all)")
rows = []
for sid, s, length in SC:
    a, b = int(round(s * FPS)), min(n - 1, int(round((s + length) * FPS)))
    still = d[a:b - 1] < 0.004
    best = cur = 0
    for x in still:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    rows.append((sid, s, length, best / FPS, float((~still).mean())))
say("| scene | from | length | longest still run | share of frames that change |\n|---|---|---|---|---|")
for sid, s, length, best, share in rows:
    say(f"| {sid} | {s:g} s | {length:g} s | {best:.2f} s | {share * 100:.0f}% |")

# 4. the same picture as the older film? frame-to-frame change, compared moment by moment
if args.ref:
    rp, shift = pathlib.Path(args.ref).resolve(), args.shift
    frm = args.frm if args.frm is not None else max(shift, 0.0)
    g0 = gray(rp, *SMALL, extra=f"crop={WIDTH}:{STAGE_H}:0:0,")
    d0 = np.abs(g0[1:].astype(np.int16) - g0[:-1].astype(np.int16)).mean(axis=(1, 2))
    a = int(round(frm * FPS)); k = int(round(shift * FPS))
    until = args.to if args.to is not None else n / FPS
    m = min(len(d) - a, len(d0) - (a - k), int(round(until * FPS)) - a - 1)
    x, y = d[a:a + m], d0[a - k:a - k + m]
    same = np.abs(g[a:a + m].astype(np.int16) - g0[a - k:a - k + m].astype(np.int16)).mean(axis=(1, 2))
    worst = int(np.argmax(same))
    say(f"\n## Against {rp.name}, {shift:g} s earlier there, from {frm:g} s to {at(a + m):g} s here")
    f0 = [i + 1 for i in range(len(g0) - 2) if d0[i] > 2.0 and d0[i + 1] > 2.0 and np.abs(g0[i + 2].astype(np.int16) - g0[i].astype(np.int16)).mean() < 0.35 * min(d0[i], d0[i + 1])]
    say(f"- single-frame flashes in the older film: {len(f0)}" + (": " + ", ".join(f"{at(i):.3f} s (that is {at(i) + shift:.3f} s here)" for i in f0) if f0 else ""))
    big0 = {round(at(i + 1) + shift, 3) for i in range(len(d0)) if d0[i] > 6.0}
    mine = [at(s_) for s_ in starts if frm <= at(s_) < at(a + m)]
    say(f"- large changes here in that stretch: {len(mine)}; of them also in the older film at the same moment: {sum(any(abs(t - u) < 0.04 for u in big0) for t in mine)}")
    say(f"- {m} frames set side by side above the captions: mean difference {same.mean():.3f} of 255, largest {same.max():.2f} at {at(a + worst):.2f} s; "
        f"frames that differ by more than 2: {int((same > 2).sum())}")
    say(f"- the motion is the same motion: frame-to-frame change correlates {np.corrcoef(x, y)[0, 1]:.4f} between the two films")

# 5. the progress bar, on every frame
BAR = C.get("bar")
bar_file = next((p for p in (HERE / f"compositions/progress-{cut}.html", HERE / f"compositions/progress{sfx}.html") if p.exists()), None) if BAR else None
if BAR and bar_file:
    pg = bar_file.read_text()

    # the bar's own measures, read from its composition (the defaults are the ones the bar is built with)
    def rule(sel):
        m_ = re.search(re.escape(sel) + r"\s*\{([^}]*)\}", pg)
        return m_.group(1) if m_ else ""

    def num(css, prop, default):
        m_ = re.search(r"(?:^|[;\s])" + prop + r":\s*([\d.]+)px", css)
        return float(m_.group(1)) if m_ else default
    left0, bottom, width, gap = (num(rule("#pg"), p, v) for p, v in (("left", 90), ("bottom", 12), ("width", 1740), ("gap", 8)))
    bar_h = num(rule(".pg-b"), "height", 6)
    fill = np.array(colour(rule(".pg-f")), dtype=np.int16)
    row_y = int(HEIGHT - bottom - bar_h // 2 - 1)
    PARTS = BAR["parts"]
    sc = {sid: (s, length) for sid, s, length in SC}
    t0 = sc[BAR["from"]][0] if BAR.get("from") else SC[0][1]
    t1 = sc[BAR["to"]][0] if BAR.get("to") else float(C["total"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"crop={WIDTH}:2:0:{row_y},format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    row = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 2, WIDTH, 3)[:, 0].astype(np.int16)
    # a pixel is fill when no channel is 75 or more under the fill's colour or 55 or more over it: at the fill's soft end
    # that is a pixel more than about 0.6 fill, over a dark scene or a light one
    filled = ((row - fill > -75) & (row - fill < 55)).all(axis=2)
    end = np.array([(np.nonzero(r)[0][-1] + 1) if r.any() else 0 for r in filled])
    wid = [float(w) for w in re.findall(r'class="pg-s" style="width: ([\d.]+)px"', pg)]
    edges = [sc[first][0] for _, first in PARTS] + [t1]
    left = [left0 + sum(wid[:i]) + gap * i for i in range(len(wid))]

    def want(t):
        i = max(k for k in range(len(PARTS)) if edges[k] <= t)
        return left[i] + wid[i] * (t - edges[i]) / (edges[i + 1] - edges[i])
    hide = [(sc[h][0], sc[h][0] + sc[h][1]) for h in BAR.get("hide", [])]
    shown = [i for i in range(n) if t0 + 0.6 <= at(i) <= t1 - 0.35 and not any(a_ <= at(i) < b_ for a_, b_ in hide)]
    settled = [i for i in shown if all(not (e <= at(i) < e + 0.6) for e in edges)]
    err = np.array([end[i] - want(at(i)) for i in settled])
    back = [i for a_, b_ in zip(shown, shown[1:]) for i in [b_] if end[b_] < end[a_] - 0]
    stall = cur = 0
    for a_, b_ in zip(shown, shown[1:]):
        cur = cur + 1 if end[b_] == end[a_] and b_ == a_ + 1 else 0
        stall = max(stall, cur)
    say("\n## The progress bar, on every frame it is shown")
    say(f"- around each part's start, the last pixel of the fill frame by frame (it waits at the end of the part before, then crosses the {gap:g} px gap): " +
        "; ".join(f"{e:g} s: " + " ".join(str(end[i]) for i in range(int(e * FPS) - 2, int(e * FPS) + 7)) for e in edges[1:-1]))
    say(f"- {len(shown)} frames from {t0 + 0.6:g} to {t1 - 0.35:g} s: the end of the fill is {err.mean():+.2f} px from where the clock puts it on average, "
        f"{np.abs(err).max():.1f} px at the most (frame at {at(settled[int(np.argmax(np.abs(err)))]):.2f} s), leaving out the first 0.6 s of each part")
    say(f"- frames where the fill is shorter than the frame before: {len(back)}" + (": " + ", ".join(f"{at(i):.2f}" for i in back[:12]) if back else ""))
    say(f"- longest run of frames with no advance: {stall} frames ({stall / FPS:.2f} s; the fill moves about {(width - gap * (len(PARTS) - 1)) / t1 / FPS:.2f} px a frame, so a few frames without a whole pixel are expected)")
    gone = [i for i in range(n) if (at(i) < t0 - 0.01 or at(i) >= t1 + 0.01 or any(a_ + 0.01 <= at(i) < b_ - 0.01 for a_, b_ in hide)) and end[i] > 0]
    say("- frames with any of the fill's colour in the bar's row before the bar comes up, over a scene it is hidden in"
        + (f" ({', '.join('`' + h + '`' for h in BAR['hide'])})" if BAR.get("hide") else "") + f" or after it has gone: {len(gone)}" + (": " + ", ".join(f"{at(i):.2f}" for i in gone[:12]) if gone else ""))
    fi = [i for i in range(n) if t0 <= at(i) <= t0 + 0.7]
    fo = [i for i in range(n) if t1 - 0.4 <= at(i) <= t1 + 0.05]
    lum = lambda i: float(row[i].max(axis=1).max())
    say("- fade in, brightest value in the bar's row frame by frame: " + " ".join(f"{lum(i):.0f}" for i in fi))
    say("- fade out, the same: " + " ".join(f"{lum(i):.0f}" for i in fo))

# 6. captions, on every frame: the band they sit in
band = gray(mp4, WIDTH // 4, BAND_H // 4, extra=f"crop={WIDTH}:{BAND_H}:0:{BAND_TOP},")
lit = (band > 110).mean(axis=(1, 2))            # type in the band, dim or lit
white = (band > 225).mean(axis=(1, 2))          # words already spoken
G = words["groups"] if film["captions"]["burn"] else []       # captions.burn false: the picture has none to measure
say("\n## Captions, measured on the frames" + ("" if G else " (not on the picture: captions.burn is false)"))
on = lit > 0.004
runs, cur = [], None
for i in range(n):
    if on[i] and cur is None: cur = i
    if not on[i] and cur is not None: runs.append((cur, i - 1)); cur = None
if cur is not None: runs.append((cur, n - 1))
say(f"- the caption band holds type in {len(runs)} unbroken stretches; the script has {len(G)} captions in {len(words['lines'])} lines")
# each caption: first and last frame with type in the band, inside its own window
late = []
for k, c in enumerate(G):
    a, b = int(np.floor(c["start"] * FPS)), int(np.ceil(c["end"] * FPS))
    seg = np.nonzero(on[max(0, a - 3):b + 4])[0]
    if not len(seg):
        late.append((k, "never")); continue
    first = max(0, a - 3) + seg[0]
    if at(first) - c["start"] > 0.15: late.append((k, f"{at(first) - c['start']:+.2f}"))
mid = [float(lit[int((c["start"] + c["end"]) / 2 * FPS)]) for c in G]
say(f"- every caption has type in the band at its middle frame: {sum(m > 0.004 for m in mid)} of {len(G)}; late by more than 0.15 s or missing: {late or 'none'}")
# no caption on the first frames after a seam that belongs to the scene before
bad = []
for s in seams:
    i = int(round(s * FPS))
    if on[i] and not any(c["start"] <= s <= c["end"] for c in G):
        bad.append(f"{s:g}")
across = [f"{s:g} (\"{' '.join(w['w'] for w in c['words'])}\")" for s in seams for c in G if c["start"] < s - 0.02 and c["end"] > s + 0.02]
say(f"- captions whose time runs across a scene seam: {across or 'none'}; seams whose first frame has type in the band with no caption due: {bad or 'none'}")
gaps = [(G[k]["end"], G[k + 1]["start"]) for k in range(len(G) - 1) if G[k + 1]["start"] - G[k]["end"] > 0.3]
empty_wrong = [f"{a_:.2f}-{b_:.2f}" for a_, b_ in gaps if on[int((a_ + 0.15) * FPS):int((b_ - 0.05) * FPS)].any()]
say(f"- between captions more than 0.3 s apart ({len(gaps)} gaps) the band is empty: {'yes' if not empty_wrong else 'NO: ' + ', '.join(empty_wrong)}")
# each word turns white when it is spoken: the white share of the band steps up once per word
lags, used = [], 0
for c in G:
    a, b = int(np.floor(c["start"] * FPS)), min(n - 1, int(np.ceil(c["end"] * FPS)))
    w_ = white[a:b + 1]
    ups = [i for i in range(1, len(w_)) if w_[i] - w_[i - 1] > 0.0012]
    steps = []
    for i in ups:
        if steps and i - steps[-1][-1] <= 1: steps[-1].append(i)
        else: steps.append([i])
    if len(steps) != len(c["words"]): continue
    used += 1
    for st, w in zip(steps, c["words"]):
        lags.append((at(a + st[0]) - w["s"], w["w"], w["s"]))
if lags:
    L = np.array([x[0] for x in lags])
    far = [f"{w} at {s_:.2f} s ({l:+.2f})" for l, w, s_ in lags if abs(l) > 0.1]
    say(f"- a word turns white as it is spoken: in {used} of {len(G)} captions the band's white share steps up exactly once per word ({len(lags)} words); "
        f"the step is a median {np.median(L) * 1000:+.0f} ms from the voice's own word time, {np.percentile(np.abs(L), 95) * 1000:.0f} ms at the 95th percentile, {np.abs(L).max() * 1000:.0f} ms at the most"
        + (f"; more than 100 ms off: {'; '.join(far[:12])}" if far else "; none more than 100 ms off"))
# the frame before each seam: is the next scene's caption already there?
pre = []
for s_ in seams:
    i = int(round(s_ * FPS)) - 1
    nxt = [c for c in G if s_ - 0.1 < c["start"] < s_ + 0.05]
    prev = [c for c in G if c["start"] < s_ - 0.1 and c["end"] > at(i)]
    if nxt and not prev and lit[i] > 0.0005: pre.append(f"{s_:g} s ({lit[i] * 100:.2f}% of the band lit)")
say(f"- a caption of the next scene already visible on the last frame before a seam: {pre or 'none'}")
# type in the band while no caption is due (a scene's own picture reaching into the band): each stretch, and its scene
due = np.zeros(n, bool)
for c in G:
    due[max(0, int(np.floor((c["start"] - 0.05) * FPS))):int(np.ceil((c["end"] + 0.15) * FPS)) + 1] = True
stray, cur = [], None
for i in range(n):
    if on[i] and not due[i] and cur is None: cur = i
    if not (on[i] and not due[i]) and cur is not None: stray.append((cur, i - 1)); cur = None
if cur is not None: stray.append((cur, n - 1))
say(f"- stretches of type in the band that are no caption (a scene's own picture behind where the captions sit): {len(stray)}" + (": " + "; ".join(
    f"{at(a_):g} to {at(b_ + 1):.2f} s, in the scene `{scene_at(at(a_))}`: {lit[min(b_, a_ + round(0.1 * FPS))] * 100:.1f}% of the band is lighter than the ground there, a tenth of a second in" for a_, b_ in stray) if stray else ""))

D = filmlib.work_dir(HERE) / "deep"
D.mkdir(parents=True, exist_ok=True)
(D / f"frames-{cut}.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
