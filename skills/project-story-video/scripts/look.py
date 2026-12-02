#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Contact sheet of a source recording, to find the second and the crop of a shot.

  python3 look.py NAME FILE START STEP COUNT [WIDTH] [COLS] [crop=w:h:x:y] [--film DIR]

FILE is a short name from "footage.files" in film.json, or any part of a file name in the "footage.src" folder.
Frames are in reading order, left to right, top to bottom, at START + i*STEP seconds, each WIDTH wide (640), COLS to
a row (4); the crop is in the order ffmpeg takes it. Out: .film/look/NAME.jpg
"""
import pathlib, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FOOTAGE = film.load(HERE).get("footage") or sys.exit('film.json has no "footage" (its "src" is the folder of the recordings).')
SRC = (HERE / FOOTAGE["src"]).resolve()
args = film.args()
if len(args) < 5:
    sys.exit(__doc__)
name, f, start, step, n = args[0], args[1], float(args[2]), float(args[3]), int(args[4])
rest = args[5:]
crop = next((a[5:] for a in rest if a.startswith("crop=")), None)
nums = [a for a in rest if not a.startswith("crop=")]
w = int(nums[0]) if nums else 640
cols = int(nums[1]) if len(nums) > 1 else 4
f = FOOTAGE.get("files", {}).get(f, f)
src = next((p for p in sorted(SRC.glob("*.mp4")) if f in p.name), None) or sys.exit(f"No recording with {f} in its name in {SRC}.")
out = film.work_dir(HERE) / "look"; out.mkdir(parents=True, exist_ok=True)
paths = []
for i in range(n):
    p = out / f"tmp-{i:03d}.png"
    vf = (f"crop={crop}," if crop else "") + f"scale={w}:-1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start + i * step:.3f}", "-i", str(src), "-frames:v", "1", "-vf", vf, str(p)], check=True)
    paths.append(p)
lst = out / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in paths))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"tile={cols}x{-(-n // cols)}:padding=4:color=red", "-frames:v", "1", "-q:v", "3", str(out / f"{name}.jpg")], check=True)
for p in paths: p.unlink()
lst.unlink()
print(out / f"{name}.jpg", [round(start + i * step, 2) for i in range(n)])
