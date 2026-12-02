#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""The music bed, made with Eleven Music (instrumental).

  python3 music.py [seconds] [--force] [--dry-run] [--film DIR]

Writes the file named by "music.file" in film.json (audio/music_raw.mp3); refuses to overwrite it without --force.
The prompt is "music.prompt" and the length "music.seconds" unless one is given here. Say the tempo in the prompt
(120 BPM puts a beat on every half second, a frame boundary at 30 fps) and ask for the shape the film needs: where
it breaks down, where it drops, how it ends. --dry-run prints what would be asked for and makes no call.
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
MUSIC = film.load(HERE)["music"]
ARGS = film.args()
OUT = HERE / MUSIC["file"]
prompt = MUSIC.get("prompt") or sys.exit('film.json has no "music.prompt".')
secs = next((a for a in ARGS if a[:1].isdigit()), None) or MUSIC.get("seconds") or sys.exit('Give the length in seconds, here or as "music.seconds" in film.json.')
ms = int(float(secs) * 1000)
if "--dry-run" in ARGS:
    print(f"would write {OUT.relative_to(HERE)} ({'there already: needs --force' if OUT.exists() else 'not there yet'}), {ms} ms, from the prompt:\n{prompt}")
    sys.exit(0)
if OUT.exists() and "--force" not in ARGS:
    sys.exit(f"{OUT.name} exists; pass --force to regenerate")
from eleven import post
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(post("/v1/music?output_format=mp3_44100_192",
                     {"prompt": prompt, "music_length_ms": ms, "force_instrumental": True}, raw=True, here=HERE))
print("wrote", OUT, ms, "ms")
