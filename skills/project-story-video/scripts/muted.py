#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Stills for the muted test: does the picture say what happened, with no sound and no captions?

  python3 muted.py renders/<file>.mp4 [--frames 6] [--film DIR]

Writes one sheet a scene to .film/muted-<cut>/sheets/, 01.jpg, 02.jpg, ...: frames spread over the scene, left to right
and top to bottom, with the captions and the progress bar cropped off. The sheets carry no scene name, because a name
is a hint. Give that folder, and nothing else, to someone who has not seen the script (a person, or a fresh agent) with
the question this prints. Then hold each answer against .film/muted-<cut>/key.md: what the cut's "motion" in film.json
says moves in that scene and what it means, and the line the voice says there.

A scene whose picture was not understood gets another picture, not another word.
"""
import json, pathlib, shutil, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

QUESTION = """Each picture is one scene of a short film with the sound off: frames in order, left to right, then down.
For each one say, in a sentence each: what moved, and what that told you. Say "I cannot tell" when you cannot.
Do not guess from the words in the picture alone. Then say in two sentences what the whole film is about."""

HERE = film.film_dir()
FILM = film.load(HERE)
count, args = film.option(film.args(), "--frames", "6")
if not args or not pathlib.Path(args[0]).is_file():
    sys.exit(__doc__)
mp4, count = pathlib.Path(args[0]).resolve(), max(2, int(count))
length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True, check=True).stdout)
cut = film.cut_for_file(FILM, length)
C = FILM["cuts"][cut]
out = film.work_dir(HERE, FILM) / f"muted-{cut}"
if out.exists():
    shutil.rmtree(out)
(out / "sheets").mkdir(parents=True)
# the picture above whatever is drawn under it: the captions, or the bar when the captions are not on the picture
tall = FILM["captions"].get("band", [922, 96])[0] - 10 if FILM["captions"]["burn"] else FILM["height"] - 64 if C.get("bar") else FILM["height"]
lines = {l["id"]: l["vo"] for l in json.loads((HERE / "audio/lines.json").read_text())}
key = [f"# What each sheet of the {cut} s cut should say", "", "Not for the watcher.", ""]
for i, (sid, start, dur) in enumerate(film.scenes(FILM, cut), 1):
    shots = []
    for k in range(count):
        p = out / f"{i:02d}-{k}.png"
        t = start + dur * (0.05 + 0.88 * k / (count - 1))       # not the seam's own fade at either end
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"crop={FILM['width']}:{tall // 2 * 2}:0:0,scale=640:-2", str(p)], check=True)
        shots.append(p)
    grid = [x for p in shots for x in ("-i", str(p))]
    rows = -(-count // 3)
    lay = "|".join(f"{'+'.join(['0'] + ['w0'] * (k % 3))}_{'+'.join(['0'] + ['h0'] * (k // 3))}" for k in range(count))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *grid, "-filter_complex", "".join(f"[{k}]pad=iw+8:ih+8:4:4:red[p{k}];" for k in range(count))
                    + "".join(f"[p{k}]" for k in range(count)) + f"xstack=inputs={count}:layout={lay}:fill=red", "-frames:v", "1", "-q:v", "3", str(out / f"sheets/{i:02d}.jpg")], check=True)
    for p in shots:
        p.unlink()
    m = C.get("motion", {}).get(sid) or {}
    said = [lines[l] for l in C["at"] if l in lines and C.get("line_scene", {}).get(l, l) == sid]
    key += [f"- **{i:02d}** `{sid}`: moves: {m.get('moves', 'NOT PLANNED')}; means: {m.get('means', 'NOT PLANNED')}. Voice: {' '.join(said) or 'none'}"]
(out / "key.md").write_text("\n".join(key) + "\n")
print(f"{len(C['scenes'])} sheets in {(out / 'sheets').relative_to(HERE)}/, {count} frames each; what each should say is in {(out / 'key.md').relative_to(HERE)}\n\nAsk someone who has not seen the script:\n\n{QUESTION}")
