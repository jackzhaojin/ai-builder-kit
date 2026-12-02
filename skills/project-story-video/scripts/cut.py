#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Cut the film's shots from the source recordings into assets/footage/<name>.mp4.

  python3 cut.py [--force] [name ...] [--film DIR]

Without a name it cuts every shot; a shot that is already there is left alone unless --force is given.

From film.json, "footage":
  "src"    the folder of the source recordings, relative to the film folder
  "files"  short name -> file name in that folder
  "shots"  shot name -> [file (a short name), source start (s), seconds on screen, speed, crop or null];
           the crop is [x, y, w, h] in the source's own picture
  "up"     shot name -> width to enlarge to, for the shots the film shows larger than their crop
  "stills" (optional) name -> [file in <src>/stills, [x, y, w, h]]: a crop of a still, written as <name>.png

Recordings filmed on one clock show the same moment at the same source second, so shots of several screens can be
cut at one second and played side by side. Speed-ups and crops are baked in, at the film's frame rate with a keyframe
every 10 frames, so a composition plays each file from its start at 1x. A shot in "up" is enlarged here (lanczos,
then a light unsharp mask): sharper than letting the browser stretch it.
"""
import pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FILM = film.load(HERE)
FOOTAGE = FILM.get("footage") or sys.exit('film.json has no "footage": see the top of this script for its keys.')
SRC = (HERE / FOOTAGE["src"]).resolve()
OUT = HERE / "assets/footage"
FILES, SHOTS, UP, STILLS = FOOTAGE.get("files", {}), FOOTAGE.get("shots", {}), FOOTAGE.get("up", {}), FOOTAGE.get("stills", {})
ARGS = film.args()
FORCE = "--force" in ARGS


def cut(name):
    f, start, secs, speed, crop = SHOTS[name]
    out = OUT / f"{name}.mp4"
    if out.exists() and not FORCE:
        return
    vf = [f"setpts=(PTS-STARTPTS)/{speed}"]
    if crop:
        x, y, w, h = crop
        vf.append(f"crop={w}:{h}:{x}:{y}")
    if name in UP:
        vf += [f"scale={UP[name]}:-2:flags=lanczos", "unsharp=7:7:0.6:7:7:0"]
    vf += [f"fps={FILM['fps']}", "format=yuv420p", "scale=trunc(iw/2)*2:trunc(ih/2)*2"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(secs * speed + 0.5), "-i", str(SRC / FILES.get(f, f)),
                    "-vf", ",".join(vf), "-t", str(secs), "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                    "-g", "10", "-movflags", "+faststart", str(out)], check=True)
    print("cut", name, flush=True)


def still(name):
    f, (x, y, w, h) = STILLS[name]
    out = OUT / f"{name}.png"
    if out.exists() and not FORCE:
        return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC / "stills" / f), "-vf", f"crop={w}:{h}:{x}:{y}", str(out)], check=True)
    print("still", name, flush=True)


only = [a for a in ARGS if not a.startswith("--")]
unknown = [n for n in only if n not in SHOTS and n not in STILLS]
if unknown:
    sys.exit(f"No shot in film.json called {', '.join(unknown)}.")
if not SRC.is_dir():
    sys.exit(f'The source folder is not there: {SRC} ("footage.src" in film.json).')
wanted = [n for n in SHOTS if not only or n in only]
gone = sorted({FILES.get(SHOTS[n][0], SHOTS[n][0]) for n in wanted if not (SRC / FILES.get(SHOTS[n][0], SHOTS[n][0])).is_file()})
if gone:
    sys.exit(f"Not in {SRC}: {', '.join(gone)} (the recordings named by \"footage.files\" and the shots in film.json).")
OUT.mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(6) as ex:
    list(ex.map(cut, [n for n in SHOTS if not only or n in only]))
    list(ex.map(still, [n for n in STILLS if not only or n in only]))
