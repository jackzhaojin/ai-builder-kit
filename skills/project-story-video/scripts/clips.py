#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Sheet of every cut clip: its first, middle and last frame, in the order of assets/footage.

  python3 clips.py [--film DIR]        writes .film/look/clips-N.jpg, twelve clips to a sheet
"""
import pathlib, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
out = film.work_dir(HERE) / "look"; out.mkdir(parents=True, exist_ok=True)
clips = sorted((HERE / "assets/footage").glob("*.mp4"))
if not clips:
    sys.exit("No clips in assets/footage yet (cut.py makes them).")
cells = []
for c in clips:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(c)], capture_output=True, text=True).stdout)
    for k, t in enumerate((0.0, d / 2, max(0, d - 0.07))):
        p = out / f"c-{c.stem}-{k}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(c), "-frames:v", "1", "-vf",
                        "scale=420:236:force_original_aspect_ratio=decrease,pad=420:236:(ow-iw)/2:(oh-ih)/2:color=0x202020", str(p)], check=True)
        cells.append(p)
per = 36
lst = out / "list.txt"
for n in range(0, len(cells), per):
    part = cells[n:n + per]
    lst.write_text("".join(f"file '{p}'\n" for p in part))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"tile=6x{-(-len(part) // 6)}:padding=4:color=red", "-frames:v", "1", "-q:v", "3", str(out / f"clips-{n // per}.jpg")], check=True)
    print(out / f"clips-{n // per}.jpg", [c.stem for c in clips[n // 3:(n + per) // 3]])
for p in cells: p.unlink()
lst.unlink()
