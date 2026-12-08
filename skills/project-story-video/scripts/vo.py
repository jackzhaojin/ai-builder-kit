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
  python3 vo.py --parts [PART ...] [--dry-run]     one request per part of the film (see below), cut into one clip
                                                   per line; --recut cuts the takes that are there again and calls
                                                   nothing; --again PART ... says the parts named once more
  --dry-run                                        only list the clips that are missing; no call, no key needed

audio/lines.json is a list of {"id": ..., "vo": the words}. Each line is said with the line before it and the line
after it in that file as context, so keep the file in the film's order.

From film.json, "voice": "voice_id", "model", "output_format", "settings" (sent as voice_settings), and for
--sample: "candidates" and "sample_lines" (line ids; without it, the first three lines). A candidate is a voice id,
or {"voice_id": ..., "model": ..., "settings": {...}} to try a model or settings: what it leaves out is the film's.

With no real "voice_id" in film.json, the voice is ELEVENLABS_VOICE_ID from the environment or a .env file (see
eleven.py): the place for a cloned voice's id when the film's files are public. references/voice.md has the method.

--parts is for a cloned voice whose lines come back like different takes when each is its own request. "voice.parts"
of film.json names the lines each request says together: {"part name": [line id, ...], ...}, a part's lines in the
order of audio/lines.json. A part is sent as one text with a blank line between its lines and no neighbours, and
what comes back is kept as it is: audio/parts/<part>/t<n>.mp3 + .json, n counting from 1. It is then cut between its
lines, at the quietest 30 ms from the end of a line's last letter (never more than 0.3 s before the next line's
first sound) to 0.1 s after that first sound, with a fade of about 10 ms on each side. Each line becomes a take,
audio/takes/<line id>/t<n>.mp3 + .json, in the same shape as a clip, and a line with no clip in audio/vo gets
that take as its clip. A clip that is there is left alone. Where the quietest moment between two lines is less than
25 dB under the part's speech there is no pause to cut at: neither line is cut, and both are named. After that,
vo.py without --parts says every line that still has no clip in a request of its own. A part that has a take is
not asked for again without --again. audio/parts/<part>/t<n>.cut.json keeps where each cut was made and which take
each line became.

"voice.lead_in" (optional, for example "All right."): a sentence said first in every part's request and cut off at
the pause after it. A clone at an expressive setting tends to open a request with an "ah" glued to its first word;
the lead-in takes it, and the film's first line starts clean. Its characters are charged like the rest.

"voice.tempo" (optional, for example 1.15; a candidate can have its own): every clip and part take is sped up by
that much after it comes back, with ffmpeg's atempo (the pitch stays), and its character times are divided by it.
For a model that takes no "speed" setting, eleven_v4 among them. What the provider sent is kept as it came,
audio/raw/<the same path>.mp3, so another tempo costs no new request. Without it, nothing changes.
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


def keep(d, out_mp3, out_json, tempo=None):
    """Write what the provider sent: as it came, or sped up by `tempo` with its character times divided by it, and the
    sound as it came kept under audio/raw/ at the same path."""
    audio, al = base64.b64decode(d["audio_base64"]), d["alignment"]
    tempo = float(tempo or 1)
    if tempo == 1:
        out_mp3.write_bytes(audio)
        out_json.write_text(json.dumps(al))
        return
    import subprocess
    raw = HERE / "audio/raw" / out_mp3.relative_to(HERE / "audio")
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_bytes(audio)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", f"atempo={tempo}",
                    "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", str(out_mp3)], check=True)
    out_json.write_text(json.dumps({k: [round(v / tempo, 4) for v in al[k]] if k.endswith("_seconds") else al[k] for k in al}))


def gen(voice, i, out_mp3, out_json, model=None, settings=None, tempo=None):
    from eleven import post
    body = {"text": texts[i], "model_id": model or VOICE["model"],
            "previous_text": texts[i - 1] if i else None,
            "next_text": texts[i + 1] if i + 1 < len(texts) else None,
            "voice_settings": VOICE["settings"] if settings is None else settings}
    d = post(f"/v1/text-to-speech/{voice}/with-timestamps?output_format={VOICE['output_format']}", body, timeout=120, here=HERE)
    keep(d, out_mp3, out_json, VOICE.get("tempo") if tempo is None else tempo)
    print("ok", out_mp3.name, flush=True)


def film_voice():
    from eleven import find_voice, VOICE as ENV
    return find_voice(VOICE, HERE)[0] or sys.exit(
        f'film.json has no real "voice.voice_id" yet and {ENV} is not set (a dry run needs none: add --dry-run).')


# ---------------------------------------------------------------- --parts: a part of the film in one request
SEP = "\n\n"                    # between the lines of a part: a blank line
LEAD = (VOICE.get("lead_in") or "").strip() or None   # said before a part's lines and cut off: it takes the sound a request starts on
RATE = 44100                    # a part is measured and cut at this rate, and its lines are written at it
BACK, AHEAD = 0.30, 0.10        # a cut is looked for from this long before the next line's first sound to this long after it
WINDOW, NEAR = 0.03, 6          # it is the middle of the quietest 30 ms there: of the moments within 6 dB of that, the one nearest the first sound
PAUSE, THIN = 25, 31            # dB under the part's speech at the cut: under PAUSE there is no pause and neither line is cut; under THIN it is told
FADE_IN, FADE_OUT = 0.008, 0.012


def decode(path):
    """A sound file as mono 16-bit samples at RATE."""
    import array, subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    x = array.array("h")
    x.frombytes(raw[: len(raw) // 2 * 2])
    if sys.byteorder == "big":
        x.byteswap()
    return x


def speech_db(x):
    """The level of a part where someone is speaking, as timeline.py takes a clip's: 50 ms at a time, what is within
    30 dB of the loudest."""
    import math
    k = RATE // 20
    p = [sum(v * v for v in x[i:i + k]) / k for i in range(0, len(x) - k + 1, k)] or [0.0]
    loud = [v for v in p if v > max(p) * 1e-3] or [0.0]
    return 10 * math.log10(sum(loud) / len(loud) / 32768 ** 2 + 1e-12)


def quietest(x, lo, hi, first):
    """(second, level in dB) of the middle of the quietest WINDOW that starts between lo and hi seconds. Of the moments
    within NEAR dB of the quietest, the one nearest `first`, the next line's first sound, so that a breath after a line
    stays with that line. (None, None) when there is no room to look in."""
    import math
    w, a = int(WINDOW * RATE), max(0, int(lo * RATE))
    b = min(len(x) - w, int(hi * RATE))
    if b < a:
        return None, None
    acc, run = [0], 0
    for v in x[a:b + w]:
        run += v * v
        acc.append(run)
    level = [10 * math.log10((acc[i + w] - acc[i]) / w / 32768 ** 2 + 1e-12) for i in range(b - a + 1)]
    floor = min(level)
    at = lambda i: (a + i + w / 2) / RATE
    k = min((i for i, v in enumerate(level) if v <= floor + NEAR), key=lambda i: abs(at(i) - first))
    return at(k), level[k]


def takes_of(folder):
    """The numbers of the takes in a folder: t1.mp3 with t1.json is take 1."""
    return sorted(int(p.stem[1:]) for p in folder.glob("t*.mp3") if p.stem[1:].isdigit() and p.with_suffix(".json").exists())


def say_part(who, name, ids, n):
    from eleven import post
    body = {"text": SEP.join(([LEAD] if LEAD else []) + [TEXT[i] for i in ids]), "model_id": VOICE["model"], "voice_settings": VOICE["settings"]}
    d = post(f"/v1/text-to-speech/{who}/with-timestamps?output_format={VOICE['output_format']}", body, timeout=300, here=HERE)
    folder = HERE / "audio/parts" / name
    folder.mkdir(parents=True, exist_ok=True)
    keep(d, folder / f"t{n}.mp3", folder / f"t{n}.json", VOICE.get("tempo"))
    print("ok", f"{name}/t{n}.mp3", flush=True)


def cut_part(name, ids, n):
    """Cut take n of a part into one take per line, and give each line that has no clip in audio/vo that take as its
    clip. Returns (lines cut, lines that got their clip, {line not cut: why})."""
    import shutil, subprocess, tempfile
    folder = HERE / "audio/parts" / name
    al = json.loads((folder / f"t{n}.json").read_text())
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    said = "".join(ch).split(SEP)
    names = ([None] if LEAD and len(said) == len(ids) + 1 and said[0] == LEAD else []) + list(ids)   # None: the lead-in
    name_of = lambda v: v or "lead-in"
    if len(said) != len(names):
        print(f"{name}: take t{n} is {len(said)} lines by its character times and the part has {len(ids)}: not cut. "
              f"If the part's lines changed, say it again (--again {name}).")
        return [], [], {i: "its part has other lines now" for i in ids}
    spans, o = [], 0
    for text in said:
        spans.append((o, o + len(text)))
        o += len(text) + len(SEP)
    x = decode(folder / f"t{n}.mp3")
    total, speech = len(x) / RATE, speech_db(x)
    print(f"{name}: take t{n}, {total:.2f} s, {len(ids)} lines, speech at {speech:.1f} dB")
    edges, joins = [0.0], []
    for k in range(len(names) - 1):
        (a, b), first = spans[k], st[spans[k + 1][0]]
        letter = next((j for j in range(b - 1, a - 1, -1) if ch[j].isalnum()), b - 1)   # the line's last letter: no cut before it ends
        t, level = quietest(x, max(first - BACK, en[letter]), first + AHEAD, first)
        under = None if t is None else speech - level
        ok = under is not None and under >= PAUSE
        edges.append(round(t, 3) if ok else None)
        joins.append({"before": name_of(names[k]), "after": names[k + 1], "at": None if t is None else round(t, 3),
                      "under": None if under is None else round(under, 1), "pause": ok})
        where = f"{name_of(names[k])} | {names[k + 1]}"
        if ok:
            print(f"  {where}: cut at {t:.2f} s, {under:.0f} dB under the speech"
                  + (f". THIN (a clear pause is {THIN} or more): listen to the end of {name_of(names[k])} and the start of {names[k + 1]}" if under < THIN else ""))
        else:
            print(f"  {where}: NO PAUSE. " + ("There is no room between them by the character times" if t is None else
                  f"The quietest moment, at {t:.2f} s, is {under:.0f} dB under the speech and a pause is {PAUSE} or more") + ". Neither line is cut.")
    edges.append(total)
    earlier = folder / f"t{n}.cut.json"
    kept = json.loads(earlier.read_text()).get("takes", {}) if earlier.exists() else {}
    done, new, left = {}, [], {}
    with tempfile.TemporaryDirectory() as tmp:
        wav = pathlib.Path(tmp) / "part.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(folder / f"t{n}.mp3"), "-ar", str(RATE), "-ac", "1", str(wav)], check=True)
        for k, i in enumerate(names):
            if i is None:                                      # the lead-in is said and thrown away
                continue
            a, b = spans[k]
            t0, t1 = edges[k], edges[k + 1]
            if said[k] != TEXT[i]:
                left[i] = "its words changed after this take"
            elif t0 is None or t1 is None:
                left[i] = "no pause " + " or ".join(w for w, t in (("before it", t0), ("after it", t1)) if t is None)
            if i in left:
                continue
            mine = HERE / "audio/takes" / i
            mine.mkdir(parents=True, exist_ok=True)
            m = kept.get(i) or max(takes_of(mine) + [0]) + 1       # cut again, a line keeps the take number it had
            mp3, js = mine / f"t{m}.mp3", mine / f"t{m}.json"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(wav),
                            "-af", f"afade=t=in:d={FADE_IN},afade=t=out:st={max(0, t1 - t0 - FADE_OUT):.3f}:d={FADE_OUT}",
                            "-c:a", "libmp3lame", "-b:a", "192k", "-ar", str(RATE), "-ac", "1", str(mp3)], check=True)
            js.write_text(json.dumps({                             # the line's own characters, on the clip's own clock
                "characters": ch[a:b],
                "character_start_times_seconds": [round(max(0.0, v - t0), 3) for v in st[a:b]],
                "character_end_times_seconds": [round(max(0.0, min(v, t1) - t0), 3) for v in en[a:b]]}))
            done[i] = m
            clip = HERE / "audio/vo" / f"{i}.mp3"
            if clip.exists() and clip.with_suffix(".json").exists():
                print(f"  -- {i}: {t1 - t0:.2f} s, kept as audio/takes/{i}/t{m}; its clip in audio/vo is left alone")
            else:
                clip.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(mp3, clip)
                shutil.copyfile(js, clip.with_suffix(".json"))
                new.append(i)
                print(f"  ok {i}.mp3: {t1 - t0:.2f} s, first sound at {max(0.0, st[a] - t0):.2f} s, also audio/takes/{i}/t{m}")
    for i, why in left.items():
        print(f"  -- {i}: not cut ({why})")
    earlier.write_text(json.dumps({"lines": ids, "speech_db": round(speech, 1), "cuts": joins, "takes": done, "not_cut": left}, indent=1))
    return list(done), new, left


if "--parts" in ARGS:
    if sample:
        sys.exit("--parts and --sample are two ways to make clips: use one at a time.")
    PARTS = VOICE.get("parts")
    if not isinstance(PARTS, dict) or not PARTS:
        sys.exit('film.json has no "voice.parts": {"part name": [line id, ...], ...}, the lines each request says together.')
    TEXT = {l["id"]: l["vo"] for l in LINES}
    order = [l["id"] for l in LINES]
    wrong = []
    for name, ids in PARTS.items():
        wrong += [f"{name}: no line {i} in audio/lines.json" for i in ids if i not in TEXT]
        if all(i in TEXT for i in ids):
            if not ids or ids != sorted(set(ids), key=order.index):
                wrong.append(f"{name}: its lines are not in the order of audio/lines.json, or one is there twice, or there are none")
            wrong += [f"{name}: the line {i} has a blank line in it, which is what separates a part's lines" for i in ids if SEP in TEXT[i]]
    twice = sorted({i for i in order if sum(i in ids for ids in PARTS.values()) > 1})
    if twice:
        wrong.append("in more than one part: " + ", ".join(twice))
    if wrong:
        sys.exit('"voice.parts" of film.json: ' + "; ".join(wrong))
    RECUT, AGAIN = "--recut" in ARGS, "--again" in ARGS
    names = [a for a in ARGS if not a.startswith("--")]
    unknown = [a for a in names if a not in PARTS]
    if unknown:
        sys.exit(f'No part called {", ".join(unknown)} in "voice.parts" of film.json (there: {", ".join(PARTS)}).')
    if AGAIN and (RECUT or not names):
        sys.exit("--again says the parts named once more, each a new request: name them, and leave --recut out.")
    chosen = names or list(PARTS)
    have = {name: takes_of(HERE / "audio/parts" / name) for name in chosen}
    ask = [] if RECUT else [name for name in chosen if AGAIN or not have[name]]
    size = lambda name: len(SEP.join(([LEAD] if LEAD else []) + [TEXT[i] for i in PARTS[name]]))
    print(f"{len(chosen)} part{'s' if len(chosen) != 1 else ''} ({sum(len(PARTS[n]) for n in chosen)} lines), {sum(bool(have[n]) for n in chosen)} with a take in audio/parts, "
          f"{len(ask)} to say" + (": " + ", ".join(f"{n} ({size(n)} characters)" for n in ask) + f"; {sum(size(n) for n in ask)} characters in all" if ask else ""))
    if DRY:
        sys.exit(0)
    if ask:
        who = film_voice()
        with ThreadPoolExecutor(2) as ex:
            list(ex.map(lambda name: say_part(who, name, PARTS[name], max(have[name] + [0]) + 1), ask))
    cut, new, left = [], [], {}
    for name in chosen:
        mine = takes_of(HERE / "audio/parts" / name)
        if not mine:
            print(f"{name}: no take in audio/parts/{name} to cut")
        elif RECUT or name in ask or not (HERE / "audio/parts" / name / f"t{mine[-1]}.cut.json").exists():
            c, n_, l_ = cut_part(name, PARTS[name], mine[-1])
            cut += c; new += n_; left.update(l_)
    if cut or left:
        print(f"{len(cut)} lines cut, {len(new)} of them now the clip in audio/vo" + (f"; not cut: {', '.join(left)}" if left else ""))
    missing = [i for i in order if not ((HERE / "audio/vo" / f"{i}.mp3").exists() and (HERE / "audio/vo" / f"{i}.json").exists())]
    if missing:
        print(f"{len(missing)} lines have no clip yet ({', '.join(missing)}): vo.py without --parts says each in a request of its own.")
    sys.exit(0)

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
    jobs = [(who, i, d / f"{sample}-{l['id']}.mp3", d / f"{sample}-{l['id']}.json", way.get("model"), way.get("settings"), way.get("tempo"))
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
