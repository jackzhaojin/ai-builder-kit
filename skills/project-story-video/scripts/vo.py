#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Voiceover with ElevenLabs text-to-speech: one clip per line of audio/lines.json, with character timestamps.

  python3 vo.py [cut] [--dry-run] [--film DIR]     every line (or only the lines of the cut named) with the film's
                                                   voice -> audio/vo/<line id>.mp3 + .json; a clip that is there
                                                   is left alone, so delete both files of a line to say it again
  python3 vo.py --sample NAME [--dry-run]          a few lines with another voice, or the same voice another way
                                                   -> audio/samples/NAME-<line id>.mp3
  --dry-run                                        only list the clips that are missing; no call, no key needed

audio/lines.json is a list of {"id": ..., "vo": the words}. Each line is said with the line before it and the line
after it in that file as context, so keep the file in the film's order.

From film.json, "voice": "voice_id", "model", "output_format", "settings" (sent as voice_settings), and for
--sample: "candidates" and "sample_lines" (line ids; without it, the first three lines). A candidate is a voice id,
or {"voice_id": ..., "model": ..., "settings": {...}} to try a model or settings: what it leaves out is the film's.

With no real "voice_id" in film.json, the voice is ELEVENLABS_VOICE_ID from the environment or a .env file (see
eleven.py): the place for a cloned voice's id when the film's files are public. references/voice.md has the method.
"""
import base64, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FILM = film.load(HERE)
VOICE = FILM["voice"]
if not (HERE / "audio/lines.json").exists():
    sys.exit('No audio/lines.json: the script, as a list of {"id": ..., "vo": the words}.')
LINES = json.loads((HERE / "audio/lines.json").read_text())
texts = [l["vo"] for l in LINES]
sample, ARGS = film.option(film.args(), "--sample")
DRY = "--dry-run" in ARGS


def gen(voice, i, out_mp3, out_json, model=None, settings=None):
    from eleven import post
    body = {"text": texts[i], "model_id": model or VOICE["model"],
            "previous_text": texts[i - 1] if i else None,
            "next_text": texts[i + 1] if i + 1 < len(texts) else None,
            "voice_settings": VOICE["settings"] if settings is None else settings}
    d = post(f"/v1/text-to-speech/{voice}/with-timestamps?output_format={VOICE['output_format']}", body, timeout=120, here=HERE)
    out_mp3.write_bytes(base64.b64decode(d["audio_base64"]))
    out_json.write_text(json.dumps(d["alignment"]))
    print("ok", out_mp3.name, flush=True)


def film_voice():
    from eleven import find_voice, VOICE as ENV
    return find_voice(VOICE, HERE)[0] or sys.exit(
        f'film.json has no real "voice.voice_id" yet and {ENV} is not set (a dry run needs none: add --dry-run).')


if sample:
    voices = dict(VOICE.get("candidates", {}))
    if VOICE.get("voice_name"):
        voices.setdefault(VOICE["voice_name"], {})       # the film's own voice, as film.json has it
    if sample not in voices:
        sys.exit(f'No voice called {sample} in "voice.candidates" of film.json (there: {", ".join(voices) or "none"}).')
    ids = VOICE.get("sample_lines") or [l["id"] for l in LINES[:3]]
    d = HERE / "audio/samples"
    way = voices[sample] if isinstance(voices[sample], dict) else {"voice_id": voices[sample]}
    who = way.get("voice_id") or (None if DRY else film_voice())
    jobs = [(who, i, d / f"{sample}-{l['id']}.mp3", d / f"{sample}-{l['id']}.json", way.get("model"), way.get("settings"))
            for i, l in enumerate(LINES) if l["id"] in ids]
else:
    named = [a for a in ARGS if a in FILM["cuts"]]
    ids = set(FILM["cuts"][named[0]]["at"]) if named else {l["id"] for l in LINES}
    d = HERE / "audio/vo"
    who = None if DRY else film_voice()
    jobs = [(who, i, d / f"{l['id']}.mp3", d / f"{l['id']}.json") for i, l in enumerate(LINES) if l["id"] in ids]

todo = [j for j in jobs if not (j[2].exists() and j[3].exists())]
print(f"{len(jobs)} lines, {len(jobs) - len(todo)} with a clip in {d.relative_to(HERE)}, {len(todo)} missing" + (": " + ", ".join(j[2].stem for j in todo) if todo else ""))
if DRY or not todo:
    sys.exit(0)
d.mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(2) as ex:
    list(ex.map(lambda j: gen(*j), todo))
