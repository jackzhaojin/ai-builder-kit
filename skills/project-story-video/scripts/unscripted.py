#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Sound in a voice clip that the script does not have, found from the clip's own level and its character times.

  python3 unscripted.py [cut] [line id ...] [--takes] [--dir DIR] [--film DIR]

  cut        a key of "cuts" in film.json: only its lines, and each second is also given on the film's clock
  line id    only these lines
  --takes    every take of each line in audio/takes/<line id>/ beside its clip in audio/vo, and which take the clip is
  --dir DIR  another folder of <line id>.mp3 + .json than audio/vo (a whole take kept in a folder of its own)

A cloned voice at a low stability holds a word, hesitates or adds a sound, and a speech model's transcript drops most
of it. A stock voice rarely does. Two things are looked for:

  between two words    a gap of 0.4 s or more, from the last letter of a word to the start of the next one by the
                       provider's character times, in which 0.3 s or more is louder than -33 dB
  after the last word  0.2 s or more under -40 dB that starts after the last word has begun, and then 0.1 s or more
                       louder than -33 dB before the clip ends. The character times count that sound as part of the
                       last word, so nothing else flags it. Put the second this names in "voice.ends" of film.json
                       and timeline.py leaves the rest of the clip out

Levels are of 10 ms of the clip, in dB under full scale. What "voice.ends" already leaves out of a clip in audio/vo
is not listed. Every finding is a place to listen at or to give to a speech model, not a verdict. This script only
tells: it exits 0 whatever it finds, so it never fails a film. timeline.py prints the same findings in one line of
its output.
"""
import json, pathlib, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

GAP, SOUND, LOUD = 0.40, 0.30, -33.0        # between two words: the gap, the sound in it, and what counts as sound
STILL, QUIET, BURST = 0.20, -40.0, 0.10     # after the last word: the silence, what counts as silence, the sound after it
RATE, HOP = 44100, 441                      # the clip is measured 10 ms at a time


def levels(mp3):
    """The level of a clip, 10 ms at a time, in dB under full scale."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw[: len(raw) // 2 * 2], dtype="<i2").astype(np.float32) / 32768
    n = len(x) // HOP
    return 20 * np.log10(np.sqrt((x[: n * HOP].reshape(n, HOP) ** 2).mean(axis=1) + 1e-12))


def scan(mp3, al, end=None):
    """(the clip's length, what was found). al is the clip's character times, as vo.py writes them; end is the second
    at which "voice.ends" ends the line, if it does. A finding is a dict: "kind" ("between" or "after"), "at" (the
    second of the clip where the gap or the silence starts) and "sound" (seconds of sound), with "gap", "before" and
    "after" (the words) for one between two words, and "from" (where the sound starts) for one after the last word."""
    db = levels(mp3)
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    found, letter, start, k = [], None, 0, 0
    while k < len(ch):
        if not ch[k].isspace():
            if ch[k].isalnum():
                letter = k
            k += 1
            continue
        j = k
        while j < len(ch) and ch[j].isspace():
            j += 1
        if j < len(ch):
            if letter is not None and st[j] - en[letter] >= GAP:
                a, b = en[letter], st[j]
                sound = float((db[int(a * 100):int(b * 100)] > LOUD).sum()) / 100
                if sound >= SOUND:
                    found.append({"kind": "between", "at": round(a, 2), "gap": round(b - a, 2), "sound": round(sound, 2),
                                  "before": "".join(ch[start:k]), "after": "".join(ch[j:]).split()[0]})
            start = j              # the next word, and in the end the last one, starts here
        k = j
    if ch:
        k = int(st[start] * 100)
        while k < len(db):
            if db[k] >= QUIET:
                k += 1
                continue
            e = k
            while e < len(db) and db[e] < QUIET:
                e += 1
            if e - k >= round(STILL * 100):       # the first silence after the last word has begun: what follows it?
                sound = float((db[e:] > LOUD).sum()) / 100
                if sound >= BURST:
                    found.append({"kind": "after", "at": round(k / 100, 2), "from": round(e / 100, 2), "sound": round(sound, 2)})
                break
            k = e
    if end is not None:        # "voice.ends": a gap that starts after the line's end, or a sound after it, is not in the film
        found = [f for f in found if f.get("from", f["at"]) < end - 0.005]
    return len(db) / 100, found


def first_sound(al):
    """The second of the clip at which its first word starts: timeline.py puts that on the cut's "at"."""
    return next((s for c, s in zip(al["characters"], al["character_start_times_seconds"]) if not c.isspace()), 0.0)


def tell(lid, f, clock=None):
    """One finding in words. clock is the second of the film at which the clip's own second 0 falls, if it is known."""
    on_film = f" ({clock + f['at']:.2f} s of the film)" if clock is not None else ""
    if f["kind"] == "between":
        return (f"{f['sound']:.2f} s of sound in the {f['gap']:.2f} s between \"{f['before']}\" and \"{f['after']}\", "
                f"from {f['at']:.2f} s{on_film}")
    return (f"{f['sound']:.2f} s of sound after the last word: silent from {f['at']:.2f} s{on_film}, sound again from "
            f"{f['from']:.2f} s (\"ends\": {{\"{lid}\": {f['at']:.2f}}})")


if __name__ == "__main__":
    HERE = film.film_dir()
    FILM = film.load(HERE)
    takes = "--takes" in sys.argv
    folder, ARGS = film.option(film.args(), "--dir")
    ARGS = [a for a in ARGS if not a.startswith("--")]
    if not (HERE / "audio/lines.json").exists():
        sys.exit('No audio/lines.json: the script, as a list of {"id": ..., "vo": the words}.')
    LINES = [l["id"] for l in json.loads((HERE / "audio/lines.json").read_text())]
    cut = next((a for a in ARGS if a in FILM["cuts"]), None)
    named = [a for a in ARGS if a in LINES and a != cut]
    unknown = [a for a in ARGS if a != cut and a not in LINES]
    if unknown:
        sys.exit(f"Neither a cut of film.json nor a line of audio/lines.json: {', '.join(unknown)}")
    AT = FILM["cuts"][cut]["at"] if cut else {}
    ids = named or [i for i in LINES if not cut or i in AT]
    src = (HERE / folder) if folder else HERE / "audio/vo"
    ENDS = {} if folder else FILM["voice"].get("ends", {})
    shown = src.relative_to(HERE) if HERE in src.parents else src

    def measure(lid, mp3, end=None):
        al = json.loads(mp3.with_suffix(".json").read_text())
        length, found = scan(mp3, al, end)
        clock = AT[lid] - first_sound(al) if lid in AT else None
        return length, found, clock

    KINDS = (("between", "between two words"), ("after", "after the last word"))
    totals, lines_with, clips, cut_short = {k: 0.0 for k, _ in KINDS}, {k: [] for k, _ in KINDS}, 0, []
    for lid in ids:
        mp3 = src / f"{lid}.mp3"
        rows = []
        if mp3.exists() and mp3.with_suffix(".json").exists():
            rows.append((str(shown), mp3, ENDS.get(lid)))
        if takes:
            mine = sorted((HERE / "audio/takes" / lid).glob("t*.mp3"), key=lambda p: (len(p.stem), p.stem))
            rows += [(p.stem, p, None) for p in mine if p.with_suffix(".json").exists()]
        if not rows:
            if takes or named:
                print(f"{lid}: no clip in {shown}" + (" and no take" if takes else ""))
            continue
        if takes:
            same = [p.stem for _, p, _ in rows[1:] if mp3.exists() and p.read_bytes() == mp3.read_bytes()] if rows[0][1] == mp3 else []
            print(lid)
        for name, path, end in rows:
            length, found, clock = measure(lid, path, end)
            if path == mp3:
                clips += 1
                for f in found:
                    totals[f["kind"]] += f["sound"]
                    if lid not in lines_with[f["kind"]]: lines_with[f["kind"]].append(lid)
                if end is not None: cut_short.append(lid)
            said = "; ".join(tell(lid, f, clock) for f in found) or "nothing found"
            if takes:
                label = name + ((" (the same file as " + ", ".join(same) + ")" if same else " (none of the takes)") if path == mp3 else "")
                print(f"  {label:<34} {length:5.2f} s  {said}")
            elif found:
                print(f"{lid:<14} {length:5.2f} s  {said}")
    if not clips:
        print(f"{shown}: no clip of {'these lines' if named else 'the cut' if cut else 'the film'} to measure")
        sys.exit(0)
    print(f"{shown}, {clips} clips, sound the script does not have: " + "; ".join(
        f"{words} {totals[k]:.2f} s in {len(lines_with[k])}" + (f" ({', '.join(lines_with[k])})" if lines_with[k] else "") for k, words in KINDS)
          + (f'. "voice.ends" ends {len(cut_short)} early ({", ".join(cut_short)}): what it leaves out is not counted' if cut_short else ""))
