#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""The shape of the music bed: how loud each bar is, where it breaks down, where it drops, where it ends.

  python3 bed.py [--film DIR]

The film is cut to the bed, and the story's turns should sit on the bed's: the question on a breakdown, the answer
on a drop, the end card on the last hit. This prints one row per bar (four beats of "music.beat", from "music.lead"),
with its level and a meter, a line at every phrase boundary ("music.phrase": the only places a join may go), and
the largest rises and falls between bars: a large rise is a drop, a large fall the start of a breakdown. Read it before laying out a cut's
"segs", and again when a cut is rebuilt: an addition that was fitted to the music one piece at a time rarely leaves
the turns where the story has them.

It reads the bed only. It makes no call and writes nothing.
"""
import pathlib, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film
import numpy as np

HERE = film.film_dir()
MUSIC = film.load(HERE)["music"]
SRC = HERE / MUSIC["file"]
if not SRC.exists():
    sys.exit(f"no {MUSIC['file']} in {HERE}: bring a bed or make one with music.py")
SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, dtype=np.float32)
BEAT, PHRASE, LEAD = float(MUSIC["beat"]), float(MUSIC["phrase"]), float(MUSIC["lead"])
BAR = 4 * BEAT
x = x[int(LEAD * SR):]
n = int(len(x) / SR / BAR)
db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9) if len(v) else -90.0
lv = [db(x[int(i * BAR * SR):int((i + 1) * BAR * SR)]) for i in range(n)]
top = max(lv)
# the last hit: where the last bar at full level ends (what follows is the hit ringing out)
last_hit = (max(i for i, v in enumerate(lv) if v >= top - 1.5) + 1) * BAR
step = [b - a for a, b in zip(lv, lv[1:])]
turns = sorted(range(len(step)), key=lambda i: -abs(step[i]))[:6]

print(f"{MUSIC['file']}: {len(x) / SR:.1f} s after a lead of {LEAD:g} s, {60 / BEAT:g} BPM, bars of {BAR:g} s, phrases of {PHRASE:g} s\n")
print("  from   level   (dB under the loudest bar)")
for i, v in enumerate(lv):
    t = i * BAR
    if abs(t / PHRASE - round(t / PHRASE)) < 1e-6:     # a 9.6 s phrase (100 BPM) is not exact in floating point
        print(f"  ---- {t:5.1f} s: a phrase boundary, where a join may go")
    mark = ""
    if v < top - 50:
        mark = "   (silence)"
    elif i and i - 1 in turns and abs(step[i - 1]) >= 3:
        mark = f"   <- {'it comes up' if step[i - 1] > 0 else 'it falls away'} here ({step[i - 1]:+.1f} dB)"
    print(f"  {t:5.1f}  {v:6.1f}  {'#' * max(0, int(round(40 + (v - top) * 1.5)))}{mark}")
print(f"\nthe last bar at full level ends at {last_hit:g} s of the bed: the last hit is there, and the bed rings out for {len(x) / SR - last_hit:.1f} s after it")
print("A cut ends a few seconds after the last hit, so its length is a whole number of phrases plus that tail.")
