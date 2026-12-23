#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check a film's plan before any voice is made or anything is rendered.

  python3 <skill>/scripts/plan.py [cut] [--film DIR]

Reads film.json and audio/lines.json and says, for the cut: whether its scenes tile it from 0 to its length on the
beat grid; whether every line has a scene and starts inside it; how fast each line would have to be spoken to end
half a second before its scene does (the voice speaks about 2.9 words a second; once it exists, a clip's own length
is used, and once the timeline script has run, the line's real end); whether the music's sections cover the cut and
join on phrase boundaries; whether the progress bar's parts name scenes of the cut; what is still missing (scenes,
clips, footage, the music bed); and, for the picture, whether every scene says what moves in it and what that means
(the cut's "motion") and how many words each scene puts on screen, against "max_words" (12).

Prints WRONG for what cannot work as written (a line that would need more than 3.1 words a second, scenes that do not
tile the cut) and exits 1; prints TO DO for what is tight (a line over 2.9), over the words a scene may show, or still to
make, and exits 0. It needs no key and calls nothing.
"""
import sys
sys.dont_write_bytecode = True
import json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FILM = film.load(HERE)
CUT = film.cut_of(FILM, film.args())
C = FILM["cuts"][CUT]
SFX = film.suffix(FILM, CUT)
BEAT, PHRASE = float(FILM["music"]["beat"]), float(FILM["music"]["phrase"])
USUAL, PACE, LEAD_IN, TAIL = 2.9, 3.1, 0.1, 0.5   # words a second, usual and at the most; a line starts this long after its scene and ends this long before it
errors, todo, tight = [], [], 0
on = lambda t, step: abs(t / step - round(t / step)) < 1e-6

lines_path = HERE / "audio/lines.json"
if not lines_path.exists():
    sys.exit('No audio/lines.json: the script, as a list of {"id": ..., "vo": the words}.')
LINES = {l["id"]: l["vo"] for l in json.loads(lines_path.read_text())}
SC = film.scenes(FILM, CUT)
total = float(C["total"])
wj = HERE / f"audio/words{SFX}.json"
MIXED = {l["id"]: l for l in json.loads(wj.read_text())["lines"]} if wj.exists() else {}

# the scenes tile the cut, on the beat grid
at = 0.0
for sid, start, dur in SC:
    if abs(start - at) > 1e-6:
        errors.append(f"scene {sid} starts at {start:g} s but the scene before it ends at {at:g} s")
    if not on(start, BEAT):
        errors.append(f"scene {sid} starts at {start:g} s, off the beat grid of {BEAT:g} s")
    at = start + dur
if abs(at - total) > 1e-6:
    errors.append(f"the scenes end at {at:g} s but the cut is {total:g} s long")
ids = [s[0] for s in SC]
if len(set(ids)) != len(ids):
    errors.append("a scene id is used twice: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})))

# every line has a scene and fits in it
where = {sid: (start, start + dur) for sid, start, dur in SC}
line_scene = C.get("line_scene", {})
rows = []
for lid, t in C["at"].items():
    if lid not in LINES:
        errors.append(f"line {lid} is in the cut's \"at\" but not in audio/lines.json"); continue
    sid = line_scene.get(lid, lid)
    if sid not in where:
        errors.append(f"line {lid} has no scene: no scene is called {sid} (name it in the cut's \"line_scene\" if it is spoken in another scene)"); continue
    a, b = where[sid]
    words = len(LINES[lid].split())
    if lid in MIXED:                       # the timeline script has run: this is where the voice really stops
        length, how = MIXED[lid]["end"] - MIXED[lid]["start"], "mixed"
    elif (HERE / f"audio/vo/{lid}.json").exists():
        # a clip's timings count the silence after its last word as part of the word, so this is a little long
        al = json.loads((HERE / f"audio/vo/{lid}.json").read_text())
        spoken = [(st, en) for c, st, en in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]) if not c.isspace()]
        length, how = spoken[-1][0] + 0.2 - spoken[0][0], "voiced, about"
    else:
        length, how = words / USUAL, "estimate"
    end = t + length
    if t < a - 1e-6:
        errors.append(f"line {lid} starts at {t:g} s, before its scene {sid} does ({a:g} s)")
    elif t < a + LEAD_IN - 1e-6 and lid not in C.get("on_cut", []):
        todo.append(f"line {lid} starts {t - a:.2f} s into its scene {sid}: a tenth of a second or more is safer, or its caption shows before the cut")
    room = b - TAIL - t
    pace = words / room if room > 0 else 99
    if how == "mixed":
        if end > b + 1e-6:
            errors.append(f"line {lid} ends at {end:.2f} s, after its scene {sid} ends at {b:g} s")
    elif end > b - TAIL + 1e-6:
        msg = (f"line {lid} ({words} words, {how} {length:.1f} s) would end at {end:.1f} s, later than {TAIL:g} s before its scene ends at {b:g} s")
        if how == "estimate" and pace > PACE:
            errors.append(f"{msg}: it needs {pace:.2f} words a second, more than the {PACE:g} a voice speaks unhurried. Give the scene more beats or cut words")
        else:
            tight += 1
            todo.append(msg + (f": it needs {pace:.2f} words a second where the voice's usual pace is {USUAL:g}" if how == "estimate" else "")
                        + ". Give the scene more beats or cut words")
    rows.append((sid, a, b - a, lid, words, pace, how))

# the music covers the cut and joins on phrases
segs = [tuple(s) for s in C.get("segs", [])]
if not segs:
    todo.append("the cut has no \"segs\": the music's sections, as [from, to] seconds of the bed")
else:
    covered = sum(b - a for a, b in segs)
    if covered + 1e-6 < total:
        errors.append(f"the music's sections add up to {covered:g} s, less than the cut's {total:g} s")
    pos, prev_end = 0.0, None
    for a, b in segs:
        if prev_end is not None and abs(a - prev_end) > 1e-6:
            if not (on(a, PHRASE) and on(prev_end, PHRASE)):
                errors.append(f"the music is joined at {pos:g} s of the film from {prev_end:g} s to {a:g} s of the bed, not from one phrase boundary ({PHRASE:g} s) to another")
            if not on(pos, BEAT):
                errors.append(f"the music is joined at {pos:g} s of the film, off the beat")
        pos, prev_end = pos + (b - a), b
if not (HERE / FILM["music"]["file"]).exists():
    todo.append(f"no music bed yet at {FILM['music']['file']} (bring one, or music.py makes one from \"music.prompt\")")

# the progress bar names scenes of the cut, in order
bar = C.get("bar")
if bar:
    firsts = [first for _, first in bar.get("parts", [])]
    for name in firsts + [bar[k] for k in ("from", "to") if bar.get(k)] + list(bar.get("hide", [])):
        if name not in where:
            errors.append(f"the bar names the scene {name}, which is not in the cut")
    starts = [where[f][0] for f in firsts if f in where]
    if starts != sorted(starts):
        errors.append("the bar's parts are not in the order of their scenes")
    if bar.get("named") and len(bar["named"]) != len(firsts) - 1:
        todo.append(f"the bar's \"named\" has {len(bar['named'])} times for {len(firsts) - 1} parts after the first")

# the picture: every scene says what moves and what that means, before it has any words; and its words are few
motion = C.get("motion", {})
unplanned = [sid for sid in ids if not all(str((motion.get(sid) or {}).get(k, "")).strip() for k in ("moves", "means"))]
if unplanned:
    todo.append("what moves, and what does it mean? Not said in the cut's \"motion\" for: " + ", ".join(unplanned) + " (scenes.md, \"Plan the motion first\")")
strangers = [sid for sid in list(motion) + [w[0] for w in C.get("wordy", [])] if sid not in where]
if strangers:
    errors.append("\"motion\" or \"wordy\" names scenes the cut does not have: " + ", ".join(strangers))
on_screen = {sid: film.words_on((HERE / f"compositions/{sid}.html").read_text()) for sid in ids if (HERE / f"compositions/{sid}.html").exists()}
over = [f"{sid} {k} (at most {film.word_limit(FILM, CUT, sid)})" for sid, k in on_screen.items() if k > film.word_limit(FILM, CUT, sid)]
if over:
    todo.append("too many words on screen: " + ", ".join(over) + ". The voice says the words: show names, numbers and one-word labels, and let something move")
if on_screen and "max_words" not in FILM:
    todo.append("film.json has no \"max_words\", so the gate only reports the words on screen: name it (12) and it holds the film to it")

# what is still to make
no_scene = [sid for sid in ids if not (HERE / f"compositions/{sid}.html").exists()]
if no_scene: todo.append("no scene yet in compositions/ for: " + ", ".join(no_scene))
no_clip = [lid for lid in C["at"] if lid in LINES and not (HERE / f"audio/vo/{lid}.mp3").exists()]
if no_clip: todo.append("no voice clip yet for: " + ", ".join(no_clip) + " (vo.py makes them; it is the spend)")
shots = set()
for sid in ids:
    p = HERE / f"compositions/{sid}.html"
    if p.exists():
        shots |= set(re.findall(r'src="(assets/footage/[^"]+)"', p.read_text()))
no_shot = sorted(s for s in shots if not (HERE / s).exists())
if no_shot: todo.append("scenes use footage that is not cut yet: " + ", ".join(pathlib.Path(s).name for s in no_shot) + " (cut.py, from \"footage.shots\")")
if not (HERE / f"assets/mix{SFX}.wav").exists(): todo.append(f"no mix yet (timeline.py {CUT}, once every line has a clip)")

words_all = sum(r[4] for r in rows)
print(f"cut {CUT}: {total:g} s, {len(SC)} scenes, {len(rows)} lines, {words_all} words ({words_all / total:.2f} a second over the whole cut)\n")
print("| scene | from | length | line | words | pace needed (words/s) | length is | words on screen |")
print("|---|---|---|---|---|---|---|---|")
by_scene = {}
for r in rows: by_scene.setdefault(r[0], []).append(r)
for sid, start, dur in SC:
    for k, r in enumerate(by_scene.get(sid, [(sid, start, dur, "(no line)", 0, 0, "")])):
        print(f"| {sid if k == 0 else ''} | {start:g} s | {dur:g} s | {r[3]} | {r[4] or ''} | {f'{r[5]:.2f}' if r[4] else ''} | {r[6]} | {on_screen.get(sid, '') if k == 0 else ''} |")
print()
for e in errors: print("WRONG:", e)
for t in todo: print("TO DO:", t)
print(f"\n{len(errors)} thing(s) wrong, {len(todo)} still to do."
      + ("" if errors else " The plan holds together" + (f", with {tight} line(s) tight in their scenes." if tight else ".")))
sys.exit(1 if errors else 0)
