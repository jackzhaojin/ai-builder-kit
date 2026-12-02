#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""The contact sheet of a finished film: one frame per scene, in order, five to a row.

  python3 sheet.py <file>.mp4 [-o out.jpg] [--film DIR]

Without -o it writes <file>-contact-sheet.jpg beside the mp4. The cut is the one in film.json as long as the file.
Each scene's frame is taken 62% into the scene, or at the second the cut's optional "sheet" map gives for it
(scene id -> second of the film, or a list of seconds for a scene that needs more than one frame).
"""
import pathlib, re, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FILM = film.load(HERE)
dest, args = film.option(film.args(), "-o")
if len(args) != 1:
    sys.exit(__doc__)
mp4 = pathlib.Path(args[0]).resolve()
if not mp4.is_file():
    sys.exit(f"No such file: {mp4}")
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout)
cut = film.cut_for_file(FILM, dur)
chosen = FILM["cuts"][cut].get("sheet", {})
frames = []   # (scene id, second of the film)
for sid, start, length in film.scenes(FILM, cut):
    t = chosen.get(sid, start + 0.62 * length)
    frames += [(sid, x) for x in (t if isinstance(t, list) else [t])]
ground = FILM["look"]["ground"]
pad = "0x" + ground[1:] if re.fullmatch(r"#[0-9a-fA-F]{6}", ground) else "black"
tmp = film.work_dir(HERE) / "tmp"; tmp.mkdir(parents=True, exist_ok=True)
ps = []
for i, (k, t) in enumerate(frames):
    p = tmp / f"sheet-{i:02d}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=768:-1", str(p)], check=True); ps.append(p)
lst = tmp / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in ps))
dest = pathlib.Path(dest).resolve() if dest else mp4.with_name(mp4.stem + "-contact-sheet.jpg")
dest.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"tile=5x{-(-len(ps) // 5)}:padding=6:color={pad}", "-frames:v", "1", "-q:v", "2", str(dest)], check=True)
for p in ps: p.unlink()
lst.unlink()
print(dest, f"cut {cut}:", " ".join(f"{k} {t:g}" for k, t in frames))
