#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""The last frame of a scene as a picture, with nothing over it, for the scene after it to open on.

  python3 still.py SCENE [SCENE ...] [cut] [--film DIR]

A scene that opens on the very frame the scene before it ended on has no cut to see: the picture stays, and the new
scene does something to it (it goes dark behind a question, it shrinks into a corner). This writes that frame, for
each SCENE named, to assets/stills/<SCENE>-end.png: the scenes only, without captions, progress bar or soft seam.

It writes a bare root (roots.py --bare), takes the frame one frame before the scene ends, and writes the cut's real
root back. Take a still again whenever the scene it shows changes, and name the scene that opens on it in the cut's
"seams": "cut" in film.json, so the scene before it does not leave first.
"""
import pathlib, shutil, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FILM = film.load(HERE)
args = film.args()
cut = film.cut_of(FILM, args)
SC = {sid: (start, dur) for sid, start, dur in film.scenes(FILM, cut)}
names = [a for a in args if a not in FILM["cuts"]]
if not names:
    sys.exit(__doc__)
unknown = [n for n in names if n not in SC]
if unknown:
    sys.exit(f"cut {cut} has no scene called {', '.join(unknown)} (it has: {', '.join(SC)})")

ROOTS = [sys.executable, str(pathlib.Path(__file__).resolve().parent / "roots.py"), cut, "--film", str(HERE)]
work = film.work_dir(HERE, FILM) / "still"
out = HERE / "assets/stills"
out.mkdir(parents=True, exist_ok=True)
at = {n: SC[n][0] + SC[n][1] - 1 / FILM["fps"] for n in names}
try:
    subprocess.run(ROOTS + ["--bare"], check=True, stdout=subprocess.DEVNULL)
    if work.exists():
        shutil.rmtree(work)
    subprocess.run(["hyperframes", "snapshot", "--at", ",".join(f"{t:.4f}" for t in at.values()), "--no-end", "--keep", "-o", str(work)], cwd=HERE, check=True, stdout=subprocess.DEVNULL)
finally:
    subprocess.run(ROOTS, check=True, stdout=subprocess.DEVNULL)      # the real root goes back whatever happened
shots = sorted(work.glob("at-*.png"), key=lambda p: float(p.stem[3:-1]))
if len(shots) != len(names):
    sys.exit(f"expected {len(names)} frames in {work}, found {len(shots)}")
for (n, t), p in zip(sorted(at.items(), key=lambda kv: kv[1]), shots):
    shutil.copy2(p, out / f"{n}-end.png")
    print(f"{n}: its frame at {t:.3f} s -> {(out / f'{n}-end.png').relative_to(HERE)}")
