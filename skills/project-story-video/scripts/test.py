#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Test a finished render, as the gate before it is called done. Everything is measured on the MP4 itself.

  python3 <skill>/scripts/test.py renders/<file>.mp4 [--copy <another copy of the file>] [--film DIR]

Run it from the film folder (or pass --film DIR). The cut is found from the file's length. Nothing about a
particular film is in this script: it reads film.json, and after its own sections it calls the film's own checks,
if film.json names them ("checks": "checks.py", a path relative to the film folder, with a run(ctx) function).

Run the timeline script with --stems for the cut first, with its output kept in .film/timeline-<cut>.log:
the audio test holds the finished sound against each of its two sounds by itself (the stems), to see whether one pulls
the other down, and reads the measurements of the music's joins from that log.

What it reads from film.json, beside what the build scripts already use (see references/film-json.md):
  numbers      {"1,204": "where it comes from"}: every number the scenes show in their own type needs an entry;
               a cut's own "numbers" adds to them or says more for that cut
  heard_as     [regular expression, ...]: accepted differences between the script and the transcript of the render,
               each matched against a line of the form 'script words' heard as 'transcript words' (lower case,
               no punctuation); a difference no pattern matches fails
  never_say    [{"pattern": regular expression, "why": the check's text, "flags": "i" or ""}]: wordings that must
               not be in the compositions, audio/lines.json or index.html
  min_type     smallest type size in px (default 28) in the cut's scenes, the captions and the progress bar
  max_words    the most words of its own type a scene may show; a cut's "wordy" allows a scene more, with the reason.
               Without the key the count is only reported
  mix          min_margin: dB the voice must be over the music in every line (default 5); max_margin: dB the music may
               sit under the voice over the whole film before it is too quiet to hear (default 14); max_dip: dB either
               sound may lose to the other in any quarter of a second (default 1); window: [low, high] LUFS of the
               finished file (default [-15.0, -13.5]); true_peak: highest true peak in dBTP (default -1.0)
  captions     band: [top, height] in px of the strip the captions sit in (default [922, 96] at 1080p); burn: false
               when they are not on the picture
  checks       the film's own checks, called after the sections below
  per cut      quiet: [[line before, line after, why]], the long gaps between two lines that are meant;
               line_scene: {line id: scene id} for a line that is not in the scene of its own name

Writes .film/test-<cut>/: watch-NN.jpg (one frame every half second, 30 to a sheet, to be looked at, every
one), full-<scene>.png (one full-size frame per scene, for readability, at the second the cut's "sheet" gives or 62% in) and report.md. Prints the report and exits 1
if a check failed. What it cannot judge is said in the report: a person still looks at the sheets.
"""
import sys
sys.dont_write_bytecode = True
import argparse, difflib, importlib.util, json, pathlib, re, struct, subprocess, types
import numpy as np
import film as filmlib

TOOL = "hyperframes"                # the CLI that transcribes the render and finds its beats, both on this machine
MIN_GAP, LIST_GAP, MEANT_GAP, MAX_GAP = 0.3, 2.0, 2.6, 4.7     # seconds between two voice lines: see the audio section
BAR_PX = 6                          # how far the progress bar's fill may be from the clock, in px

ap = argparse.ArgumentParser(description="Test a finished render against film.json.")
ap.add_argument("mp4")
ap.add_argument("--film", metavar="DIR", help="the film folder (default: the current directory)")
ap.add_argument("--copy", dest="copy", metavar="PATH", help="another copy of the file (an archive, a shared folder), compared byte for byte")
args = ap.parse_args()

HERE = filmlib.film_dir()
film = filmlib.load(HERE)
mp4 = pathlib.Path(args.mp4).resolve()
if not mp4.is_file():
    sys.exit(f"No such file: {mp4}")
copy = pathlib.Path(args.copy) if args.copy else None
run = lambda *a, **k: subprocess.run(list(a), capture_output=True, text=True, **k)
probe = json.loads(run("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4)).stdout)
dur = float(probe["format"]["duration"])
cut = filmlib.cut_for_file(film, dur)
C = film["cuts"][cut]
sfx = filmlib.suffix(film, cut)
FPS, WIDTH, HEIGHT = film["fps"], film["width"], film["height"]
BEAT, PHRASE = float(film["music"]["beat"]), float(film["music"]["phrase"])
on_grid = lambda t, eps=1e-9: abs(t / BEAT - round(t / BEAT)) < eps
on_phrase = lambda t, eps=1e-6: abs(t / PHRASE - round(t / PHRASE)) < eps   # a 9.6 s phrase (100 BPM) is not exact in floating point
grid = "half seconds" if BEAT == 0.5 else f"multiples of {BEAT:g} s"
out = filmlib.work_dir(HERE) / f"test-{cut}"
out.mkdir(parents=True, exist_ok=True)
SC = filmlib.scenes(film, cut)
START = {sid: s for sid, s, _ in SC}
LENGTH = {sid: d for sid, _, d in SC}
words = json.loads((HERE / f"audio/words{sfx}.json").read_text())
lines = json.loads((HERE / "audio/lines.json").read_text())
R, FAILS, SECTION = [], [], [0]


def say(s=""):
    R.append(s)


def check(ok, text):
    say(f"- {'PASS' if ok else 'FAIL'}: {text}")
    if not ok: FAILS.append(text)


def section(title):
    SECTION[0] += 1
    say(f"\n## {SECTION[0]}. {title}")


def colour(css, default=(255, 75, 54)):
    """The background colour of a CSS rule as (r, g, b): #rrggbb, #rgb or rgb(r, g, b); the default if it is none of them."""
    m = re.search(r"background(?:-color)?:\s*#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", css)
    if m:
        h = m.group(1) if len(m.group(1)) == 6 else "".join(c * 2 for c in m.group(1))
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.search(r"background(?:-color)?:\s*rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)", css)
    return tuple(int(v) for v in m.groups()) if m else default


def frame_bytes(t, vf):
    return subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout


# ---------------------------------------------------------------- the whole film, frame by frame
say(f"# Test of {mp4.name} ({cut} s cut)")
section("Whole film by frames")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 90, 160).astype(np.float32)
std, mean = fr.std(axis=(1, 2)), fr.mean(axis=(1, 2))
n = len(fr)
check(n == round(dur * FPS), f"{n} frames decoded, {dur:.3f} s at {FPS} fps")
flat = np.nonzero(std < 2.0)[0]
spans = []
for i in flat:
    if spans and i == spans[-1][1] + 1: spans[-1][1] = i
    else: spans.append([i, i])
last_fade = [a for a, b in spans if b >= n - 2]
others = [(a, b) for a, b in spans if b < n - 2]
check(not others, "no black or blank frame before the closing fade" + (": " + ", ".join(f"{a / FPS:.2f}-{(b + 1) / FPS:.2f} s" for a, b in others) if others else
      f" (the only flat frames are the last {n - last_fade[0] if last_fade else 0}, the fade to black)"))
# a frame that is mostly one flat light or dark field inside the stage would be a half-loaded window: the sheets are for that
ts = [0.25 + 0.5 * k for k in range(int(dur * 2))]
paths = []
for k, t in enumerate(ts):
    p = out / f"w{k:03d}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=640:-1", str(p)], check=True)
    paths.append(p)
sheets = []
for k in range(0, len(paths), 30):
    part = paths[k:k + 30]
    lst = out / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in part))
    dest = out / f"watch-{k // 30:02d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"tile=6x{-(-len(part) // 6)}:padding=4:color=red", "-frames:v", "1", "-q:v", "3", str(dest)], check=True)
    sheets.append(f"{dest.name} ({ts[k]:g}-{ts[min(k + 29, len(ts) - 1)]:g} s)")
for p in paths: p.unlink()
(out / "list.txt").unlink()
say(f"- TO LOOK AT: {len(ts)} frames, one every half second from 0.25 s, six to a row: " + ", ".join(sheets))
chosen = film["cuts"][cut].get("sheet", {})   # the same seconds the contact sheet shows, so a frame is not taken mid-move
for sid, s, d in SC:
    t = chosen.get(sid, s + d * 0.62)
    for i, x in enumerate(t if isinstance(t, list) else [t]):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{x:.3f}", "-i", str(mp4), "-frames:v", "1", str(out / (f"full-{sid}.png" if i == 0 else f"full-{sid}-{i + 1}.png"))], check=True)
say(f"- TO LOOK AT: one full-size frame per scene, full-<scene>.png ({len(SC)} scenes)")

# ---------------------------------------------------------------- captions
section("Captions")
srt_path = mp4.with_suffix(".srt")
if not srt_path.exists():   # the handover copies it beside the film; before that, the one the timeline wrote
    srt_path = HERE / f"captions{sfx}.srt"
    say(f"- NOTE: no {mp4.with_suffix('.srt').name} beside the film yet, so the captions checked are {srt_path.name} in the film folder")
srt = srt_path.read_text()
ent = re.findall(r"(\d+)\n(\d\d):(\d\d):(\d\d),(\d\d\d) --> (\d\d):(\d\d):(\d\d),(\d\d\d)\n(.+?)\n", srt)
tsec = lambda h, m, s, ms: int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
caps = [(tsec(*e[1:5]), tsec(*e[5:9]), e[9]) for e in ent]
script = " ".join(l["vo"] for l in lines if l["id"] in {x["id"] for x in words["lines"]})
check(" ".join(c[2] for c in caps) == script, f"the {len(caps)} captions of {srt_path.name}, joined, are the voice script word for word ({len(script.split())} words)")
G = words["groups"]
check(len(G) == len(caps) and all(abs(g["start"] - c[0]) < 0.002 and abs(g["end"] - c[1]) < 0.002 and " ".join(w["w"] for w in g["words"]) == c[2] for g, c in zip(G, caps)),
      f"the .srt has the same groups and times as the burned-in captions (both are written from audio/words{sfx}.json)")
cap_file = HERE / f"compositions/captions{sfx}.html"
cap_html = cap_file.read_text()
html_g = json.loads(re.search(r"const G = (\[.*?\]);\n", cap_html, re.S).group(1))
check(len(html_g) == len(G) and all(abs(a[0] - g["start"]) < 0.002 and abs(a[1] - g["end"]) < 0.002 for a, g in zip(html_g, G)), "the captions composition carries those same times")
HOLD_MS = film["captions"]["hold"] * 1000
MIN_SHOW = film["captions"]["min_show"]
lead = [g["words"][0]["s"] - g["start"] for g in G]
tail = [g["end"] - g["words"][-1]["e"] for g in G]
check(all(0 <= x <= 0.12 for x in lead) and all(x >= -0.08 for x in tail),
      f"every caption appears with its first word (0 to {max(lead) * 1000:.0f} ms before it) and stays through its last word: where the next caption follows at once it gives way "
      f"{-min(tail) * 1000:.0f} ms before the word's last sound at the most, otherwise it stays {HOLD_MS:.0f} ms or more after")
show = [c[1] - c[0] for c in caps]
k = int(np.argmin(show))
check(min(show) >= MIN_SHOW - 0.005, f"every caption is on screen at least {MIN_SHOW:g} s: shortest {min(show):.2f} s (\"{caps[k][2]}\"), longest {max(show):.2f} s, longest text {max(len(c[2]) for c in caps)} characters")
check(all(b[0] >= a[1] for a, b in zip(caps, caps[1:])), "no two captions overlap")
# is each caption really in the picture? light pixels in the captions' band at the middle of each group
BAND_TOP, BAND_H = film["captions"].get("band", [922, 96])
lit = []
BURN = film["captions"]["burn"]
for c in caps if BURN else []:
    band = np.frombuffer(frame_bytes((c[0] + c[1]) / 2, f"crop={WIDTH}:{BAND_H}:0:{BAND_TOP},format=gray"), dtype=np.uint8)
    lit.append(float((band > 150).mean()))       # the caption's type, lit or still waiting to be spoken
if not BURN:
    held = re.search(r'data-composition-src="compositions/captions', (HERE / "index.html").read_text()) if (HERE / "index.html").exists() else None
    check(not held, "the captions are not on the picture, as film.json asks (captions.burn false): the .srt carries them, so it goes wherever the film goes" + (". THE ROOT STILL HOLDS THEM: run the roots script, then render again" if held else ""))
else: check(min(lit) > 0.004, f"each of the {len(caps)} captions is in the picture at its middle frame (light type in the caption band, full size: {min(lit) * 100:.1f}% of the band at the least, {max(lit) * 100:.1f}% at the most)")
mono = out / "render16k.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-ac", "1", "-ar", "16000", str(mono)], check=True)
transcript = out / "transcript.json"
if transcript.exists(): transcript.unlink()
try:
    tr = run(TOOL, "transcribe", str(mono), "--model", "medium.en", "--json", cwd=str(out))
    heard = [w["text"] for w in (lambda t: t["words"] if isinstance(t, dict) else t)(json.loads(transcript.read_text()))]
except Exception as e:
    heard = None
    check(False, f"a transcript of the render could not be made with `{TOOL} transcribe` ({e!r}), so nobody has checked what the voice says")
if heard is not None:
    norm = lambda ws: [x for x in (re.sub(r"[^a-z0-9']", "", w.lower().replace("-", "")) for w in ws) if x]
    x, y = norm(script.split()), norm(heard)
    sm = difflib.SequenceMatcher(None, x, y)
    diffs = [f"'{' '.join(x[i1:i2])}' heard as '{' '.join(y[j1:j2])}'" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    # film.json heard_as: the accepted ones (a number heard as digits, two words heard as one, a name spelled another way)
    accepted = [re.compile(p) for p in film.get("heard_as", [])]
    odd = [d for d in diffs if not any(p.search(d) for p in accepted)]
    check(not odd, f"a whisper transcript of the render reads as the script (match {sm.ratio():.3f}); the differences are spellings of the same sounds: " + "; ".join(diffs)
          + (f". NOT ACCEPTED, no pattern of film.json heard_as matches: {'; '.join(odd)}" if odd else ""))

# ---------------------------------------------------------------- numbers and wordings
section("Numbers and wordings")
SOURCES = dict(film.get("numbers", {}))
SOURCES.update(C.get("numbers", {}))


def value(v):
    try: return float(v.replace(",", ""))
    except ValueError: return float("inf")


shown, unknown, on_screen = [], [], {}
for sid, _, _ in SC:
    page = (HERE / f"compositions/{sid}.html").read_text()
    on_screen[sid] = filmlib.words_on(page)
    for num in re.findall(r"\d[\d,.]*\d|\d", " ".join(filmlib.type_on(page))):
        num = num.rstrip(".,")
        shown.append(f"{sid}: {num}")
        if num not in SOURCES: unknown.append(f"{sid}: {num}")
check(not unknown, f"every number in the film's own type has a source ({len(shown)} numbers: " + ", ".join(sorted(set(s.split(': ')[1] for s in shown), key=lambda v: (value(v), v))) + ")"
      + (f"; without one in film.json numbers: {unknown}" if unknown else ""))
said_in = sorted(p for p in (HERE / "compositions").rglob("*") if p.is_file()) + [HERE / "audio/lines.json"] + [p for p in [HERE / "index.html"] if p.exists()]
for rule in film.get("never_say", []):
    pat = re.compile(rule["pattern"], re.I if "i" in rule.get("flags", "") else 0)
    hits = []
    for p in said_in:
        for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            m = pat.search(line)
            if m: hits.append(f"{p.relative_to(HERE)}:{i}: \"{m.group(0)}\"")
    check(not hits, rule.get("why", f"nothing in the script or the scenes matches {rule['pattern']}") + (f": FOUND {'; '.join(hits[:12])}" + (f" and {len(hits) - 12} more" if len(hits) > 12 else "") if hits else ""))
DASHES = re.compile("[" + chr(0x2010) + "-" + chr(0x2015) + chr(0x2212) + "]")
dash = [str(p.relative_to(HERE)) if HERE in p.parents else p.name for p in list((HERE / "compositions").glob("*.html")) + [HERE / "audio/lines.json", srt_path] if DASHES.search(p.read_text())]
check(not dash, "no unicode dash in any caption, line or scene" + (f": {dash}" if dash else ""))

# ---------------------------------------------------------------- readability
section("Readability")
BAR = C.get("bar")
bar_file = next((p for p in (HERE / f"compositions/progress-{cut}.html", HERE / f"compositions/progress{sfx}.html") if p.exists()), None) if BAR else None
MIN_TYPE = film.get("min_type", 28)
own = [HERE / f"compositions/{sid}.html" for sid in dict.fromkeys(s[0] for s in SC)] + [cap_file] + ([bar_file] if bar_file else [])
px = lambda p: [float(v) for v in re.findall(r"font-size:\s*([\d.]+)px", p.read_text())]
sizes = sorted({v for p in own for v in px(p)})
small = [f"{p.name} {v:g}" for p in own for v in sorted(set(px(p))) if v < MIN_TYPE]
check(bool(sizes) and sizes[0] >= MIN_TYPE, f"the film's own type is never under {MIN_TYPE:g} px at {HEIGHT}p (sizes used: {', '.join(f'{v:g}' for v in sizes)}; captions {', '.join(f'{v:g}' for v in sorted(set(px(cap_file))))})"
      + (f"; under it: {', '.join(small)}" if small else ""))
# the voice carries the words: a scene shows names, numbers and one-word labels, and something moves
limit = {sid: filmlib.word_limit(film, cut, sid) for sid in on_screen}
wordy = [f"{sid} {k} (at most {limit[sid]})" for sid, k in on_screen.items() if k > limit[sid]]
allowed = [f"{sid} up to {n}: {why}" for sid, n, why in C.get("wordy", [])]
told = (f"the words of its own type a scene puts on screen, {film.get('max_words', filmlib.MAX_WORDS)} at the most: the highest is {max(on_screen.values())} (\"{max(on_screen, key=on_screen.get)}\"), {sum(on_screen.values())} in all"
        + (f"; allowed more in this cut: {'; '.join(allowed)}" if allowed else "") + (f". TOO MANY WORDS: {', '.join(wordy)}. The voice says them: show the thing, and let it move" if wordy else ""))
if "max_words" in film:
    check(not wordy, told)
else:
    say(f"- NOTE: {told}. Only a check when film.json names \"max_words\"")
say("- TO LOOK AT: the full-size frame of every scene, for text that is soft, cut or too small")
say("- TO DO: the muted test (muted.py): someone who has not seen the script says what happened in each scene from stills with no sound and no captions")

# ---------------------------------------------------------------- audio
section("Audio (measured: nobody has listened)")
SR = 48000
dec = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, dtype=np.float32).reshape(-1, 2)
au = dec(mp4)
eb = run("ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-").stderr.split("Summary:")[-1]
I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", eb).group(1)); LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", eb).group(1)); TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", eb).group(1))
LO, HI = film["mix"].get("window", [-15.0, -13.5])
MAX_TP = film["mix"].get("true_peak", -1.0)
MARGIN, FAR = film["mix"].get("min_margin", 5.0), film["mix"].get("max_margin", 14.0)
DIP, OLDER = film["mix"].get("max_dip", 1.0), filmlib.older_mix(film, cut)
check(LO <= I <= HI, f"integrated loudness {I:.1f} LUFS (the window is {LO:.1f} to {HI:.1f}, around the level streaming sites play at), loudness range {LRA:.1f} LU")
check(TP <= MAX_TP, f"true peak {TP:.1f} dBTP, under {MAX_TP:g}; {int((np.abs(au) >= 0.999).sum())} clipped samples")
db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)
# is the render's sound the mix on disk? A render made before the timeline script last ran passes every other check
mixf = HERE / f"assets/mix{sfx}.wav"
ra, lag = au.mean(axis=1), 0
if mixf.exists():
    mx = dec(mixf).mean(axis=1)
    n = min(len(ra), len(mx))
    k, N = max(0, n // 2 - 4 * SR), min(n, 8 * SR)           # the encoder's delay, if it left one: from 8 s in the middle
    cc = np.fft.irfft(np.fft.rfft(ra[k:k + N]) * np.conj(np.fft.rfft(mx[k:k + N])), N)
    lag = int(np.argmax(cc)); lag = lag - N if lag > N // 2 else lag
    if abs(lag) <= SR // 10:
        ra = np.roll(ra, -lag)
    res = [(sec, db(ra[sec * SR:(sec + 1) * SR] - mx[sec * SR:(sec + 1) * SR]) - db(mx[sec * SR:(sec + 1) * SR])) for sec in range(n // SR) if db(mx[sec * SR:(sec + 1) * SR]) > -45]
    worst_s, worst_d = max(res, key=lambda r: r[1])
    med = float(np.median([r[1] for r in res]))
    check(worst_d <= -6 and abs(lag) <= SR // 10, f"the render's sound is the mix on disk ({mixf.relative_to(HERE)}): second by second the difference is the codec's, {med:.1f} dB under the mix at the median and {worst_d:.1f} dB at the most (second {worst_s})"
          + ("" if worst_d <= -6 and abs(lag) <= SR // 10 else ". The render was made from another mix: run the timeline script, then the roots script, then render again"))
else:
    say(f"- NOTE: no {mixf.relative_to(HERE)} to compare the render's sound with")
st = filmlib.work_dir(HERE) / f"stems{sfx}"
STEMS = ("voice", "bed", "voice-alone", "music-alone")
bed = None
absent = [f"{k}.wav" for k in STEMS if not (st / f"{k}.wav").exists()]
if not absent:
    bed = dec(st / "bed.wav").mean(axis=1)
    # Does either sound pull the other down? Measured on the finished sound, not on what the timeline script meant to do: a
    # stretch of the film is so much of the voice as it is by itself plus so much of the music as it is by itself, and the
    # two amounts are what least squares finds. 0 dB = as loud as by itself. Whatever turns one down for the other (ducking,
    # a sidechain, a limiter or a normaliser over both) shows as a dip, wherever in the chain it was put.
    v1, m1 = (dec(st / f"{k}.wav").mean(axis=1).astype(np.float64) for k in ("voice-alone", "music-alone"))
    n_ = min(len(ra), len(v1), len(m1)) - int(0.7 * SR)             # not the closing fade
    y1, near = ra[:n_].astype(np.float64), SR // 20
    mid = slice(max(0, n_ // 2 - 30 * SR), n_ // 2 + 30 * SR)       # a minute of the film is enough to find where a sound sits
    size = 1 << int(np.ceil(np.log2(2 * len(y1[mid]))))


    def beside(x):
        """x moved to where it is in the finished sound (a limiter hands its sound on 3 ms late; 50 ms is looked at)."""
        c = np.fft.irfft(np.fft.rfft(y1[mid], size) * np.conj(np.fft.rfft(x[:n_][mid], size)), size)
        return np.roll(x, int(np.argmax(np.concatenate([c[-near:], c[:near + 1]]))) - near)[:n_]


    v1, m1 = beside(v1), beside(m1)
    up_to = {k: np.concatenate([[0.0], np.cumsum(x)]) for k, x in (("vv", v1 * v1), ("mm", m1 * m1), ("vm", v1 * m1), ("yv", y1 * v1), ("ym", y1 * m1))}
    in_db = lambda g: 20 * np.log10(max(g, 1e-3))
    signed = lambda v: f"{round(v, 1) + 0.0:+.1f}"


    def share(spans):
        """(voice, music) in dB against each by itself, over [(from, to), ...] in samples; None for one that is not heard there."""
        vv, mm, vm, yv, ym = (sum(up_to[k][b_] - up_to[k][a_] for a_, b_ in spans) for k in ("vv", "mm", "vm", "yv", "ym"))
        k_ = max(1, sum(b_ - a_ for a_, b_ in spans))
        there_v, there_m = vv / k_ > 1e-5, mm / k_ > 1e-6           # over -50 and -60 dB
        if there_v and there_m:
            det = vv * mm - vm * vm
            return in_db((yv * mm - ym * vm) / det), in_db((ym * vv - yv * vm) / det)
        return (in_db(yv / vv) if there_v else None), (in_db(ym / mm) if there_m else None)


    speaks = [(l["id"], int(l["start"] * SR), min(int(l["end"] * SR), n_)) for l in words["lines"] if l["start"] * SR < n_ - SR // 2]
    edges_ = [0] + [e for _, a_, b_ in speaks for e in (max(0, a_ - SR // 10), min(n_, b_ + SR // 5))] + [n_]
    silent = [(a_, b_) for a_, b_ in zip(edges_[::2], edges_[1::2]) if b_ - a_ >= SR // 4]
    rows = []                                                       # line, voice dB, music dB, voice over music, the voice's dip
    for i_, a_, b_ in speaks:
        gv, gm = (g_ or 0.0 for g_ in share([(a_, b_)]))
        rows.append((i_, db(v1[a_:b_]) + gv, db(m1[a_:b_]) + gm, db(v1[a_:b_]) + gv - db(m1[a_:b_]) - gm, gv))
    worst = min(rows, key=lambda r: r[3])
    check(worst[3] >= MARGIN, f"the voice is over the music in every line: margin {worst[3]:.1f} dB at the least (\"{worst[0]}\"), {max(r[3] for r in rows):.1f} dB at the most; voice level per line {min(r[1] for r in rows):.1f} to {max(r[1] for r in rows):.1f} dB RMS"
          + ("" if worst[3] >= MARGIN else f"; under {MARGIN:g} dB (film.json mix.min_margin) the music covers the words: raise music.under, or give that line a quieter part of the bed"))
    say("  - per line, in the finished sound (voice dB, music dB, margin dB): " + "; ".join(f"{r[0]} {r[1]:.1f} / {r[2]:.1f} / {r[3]:.1f}" for r in rows))
    spoken_ = np.concatenate([np.arange(a_, b_) for _, a_, b_ in speaks])
    whole_v, under_ = (g_ or 0.0 for g_ in share([(a_, b_) for _, a_, b_ in speaks]))
    between = share(silent)[1] if silent else None
    asked = film["music"]["duck"] > 0
    apart = db(v1[spoken_]) + whole_v - db(m1[spoken_]) - (0.0 if asked else under_)      # ducking an owner asked for is not counted
    check(apart <= FAR, f"the music can be heard: over the spoken parts of the film it sits {apart:.1f} dB under the voice"
          + ("" if apart <= FAR else f", and past {FAR:g} dB (film.json mix.max_margin) it is too quiet to notice. Set music.under in film.json (9 is the default)"
             + (". This film names music.level, the older way: music.under, or \"under\" in the cut, wins over it" if OLDER else "")))
    # a quarter of a second at a time, every eighth: short enough to see a limiter let go, long enough for the measure to be steady
    q = SR // 4
    dips = [(k / SR, i_, share([(k, k + q)])[0]) for i_, a_, b_ in speaks for k in range(a_, b_ - q, q // 2)]
    dips = [d for d in dips if d[2] is not None and db(v1[int(d[0] * SR):int(d[0] * SR) + q]) > db(v1[spoken_]) - 15]
    usual = max(0.0, float(np.median([d[2] for d in dips])))        # over 0 when the whole mix was turned up afterwards
    dips = [(t_, i_, g_ - usual) for t_, i_, g_ in dips]
    low = min(dips, key=lambda d: d[2])
    line_low = min(rows, key=lambda r: r[4])
    check(low[2] >= -DIP, f"the voice holds its level while the music plays: against the voice mixed with no music, a line is {max(0, usual - line_low[4]):.1f} dB down at the most (\"{line_low[0]}\") and a quarter of a second {max(0, -low[2]):.1f} dB"
          + ("" if low[2] >= -DIP else f", at {low[0]:.2f} s in \"{low[1]}\". THE MUSIC PULLS THE VOICE DOWN by more than {DIP:g} dB: something works on the two together (a limiter, a normaliser or a compressor over the mix)"
             + (". This film names music.level, the older mix, which has one limiter over both: name music.under instead" if OLDER else "")))
    # where the voice is far over the music (a line over a breakdown) the codec's own noise is most of what is left of the
    # music, so the measure needs a longer stretch to be steady: a second, from 12 dB over
    energy = lambda k, z, w: up_to[k][z + w] - up_to[k][z]
    span = lambda k: SR if energy("vv", k, q) > 16 * energy("mm", k, q) else q
    holds = [(k / SR, share([(k, min(n_, k + span(k)))])[1]) for k in range(0, n_ - q, q // 2)]
    holds = [h for h in holds if h[1] is not None and db(m1[int(h[0] * SR):int(h[0] * SR) + q]) > db(m1) - 20]
    low, high = min(holds, key=lambda h: h[1]), max(holds, key=lambda h: h[1])
    steady = high[1] - low[1] <= DIP
    check(steady or asked, f"the music holds its level while the voice speaks: against the music mixed with no voice it is at {signed(under_)} dB under the lines"
          + (f" and {signed(between)} dB between them" if between is not None else " (no gap between lines is long enough to set beside them)") + f", and a quarter of a second moves {high[1] - low[1]:.1f} dB over the film"
          + ("" if steady else f" (lowest {signed(low[1])} at {low[0]:.2f} s, highest {signed(high[1])} at {high[0]:.2f} s)" + (f", as film.json asks (music.duck {film['music']['duck']:g}): only when the owner asked for it" if asked else
             f". THE VOICE PULLS THE MUSIC DOWN by more than {DIP:g} dB: look for ducking, a sidechain, or a limiter or normaliser over the mix"
             + (". This film names music.level, the older mix, which has one limiter over both: name music.under instead" if OLDER else ""))))
else:
    check(False, f"the voice and the music, as they sit in the mix and each by itself, are not all in {st.relative_to(HERE)}/ (missing: {', '.join(absent)}): run the timeline script with --stems for this cut first")
gaps = [(a["id"], b["id"], b["start"] - a["end"]) for a, b in zip(words["lines"], words["lines"][1:])]
meant = {(a_, b_): why for a_, b_, why in C.get("quiet", [])}
long_ = [x for x in gaps if x[2] > LIST_GAP]
if gaps:
    gmin = min(gaps, key=lambda x: x[2])
    not_meant = [f"{g_:.2f} s {a_} to {b_}" for a_, b_, g_ in long_ if g_ > MEANT_GAP and ((a_, b_) not in meant or g_ > MAX_GAP)]
    check(gmin[2] >= MIN_GAP and not not_meant,
          f"gaps between voice lines: {gmin[2]:.2f} s at the least ({gmin[0]} to {gmin[1]}); the longest are " + "; ".join(f"{g_:.2f} s {a_} to {b_}" + (f" ({meant[(a_, b_)]}, meant)" if (a_, b_) in meant else "") for a_, b_, g_ in sorted(long_, key=lambda x: -x[2]))
          + (f". Longer than {MEANT_GAP:g} s and not in this cut's quiet in film.json, or longer than {MAX_GAP:g} s: {'; '.join(not_meant)}" if not_meant else ""))
# the music's joins: where the cut's segs say they are, read from the timeline's log, then measured on the bed as it sits in the mix
joins, t_film, at_bed = [], 0.0, None
for a_s, b_s in C["segs"]:
    if at_bed is not None and abs(a_s - at_bed) > 1e-9: joins.append((t_film, float(at_bed), float(a_s)))
    t_film += b_s - a_s; at_bed = b_s
tlog = filmlib.work_dir(HERE) / f"timeline-{cut}.log"
spl = [tuple(float(v) for v in m) for m in re.findall(r"music splice at ([\d.]+) s of the film: bed ([\d.]+) s -> ([\d.]+) s", tlog.read_text())] if tlog.exists() else []
duck_free = lambda t: not any(l["start"] - 0.5 < t < l["end"] + 0.5 for l in words["lines"])
rows_s = []
if bed is not None:
    for t_, o_, n_ in spl:
        i_ = int(t_ * SR)
        step = np.abs(np.diff(bed[i_ - int(0.05 * SR):i_ + int(0.05 * SR)])).max(); ref = np.abs(np.diff(bed[i_ - SR:i_ - int(0.05 * SR)])).max()
        rows_s.append((t_, o_, n_, db(bed[i_ - SR // 2:i_]), db(bed[i_:i_ + SR // 2]), step / max(ref, 1e-9)))
as_planned = len(spl) == len(joins) and all(max(abs(p - q) for p, q in zip(s_, j_)) < 1e-6 for s_, j_ in zip(spl, joins))
check(as_planned and len(rows_s) == len(spl) and all(on_grid(t) and on_phrase(o) and on_phrase(n_) for t, o, n_, *_ in rows_s) and all(r[5] <= 1.5 for r in rows_s),
      f"the music is spliced {len(spl)} time(s), each on a beat of the film and from one {PHRASE:g} s phrase boundary of the bed to another, with no step in the wave larger than the music's own: " +
      "; ".join(f"at {t:g} s (bed {o:g} to {n_:g} s) the bed is {a:.1f} dB in the half second before and {b:.1f} dB after{'' if duck_free(t) else ', under the voice'}, largest sample step {r_:.2f} times the second before's" for t, o, n_, a, b, r_ in rows_s)
      + ("" if bed is not None or not spl else "not measured, the bed as it sits in the mix is missing")
      + ("" if as_planned else f". NOT AS PLANNED: this cut's segs in film.json join the music at {', '.join(f'{t:g} s (bed {o:g} to {n_:g} s)' for t, o, n_ in joins) or 'no place'}, and {tlog.relative_to(HERE)} "
         + (f"has {len(spl)} splice(s)" if tlog.exists() else "is not there")))
sil = re.findall(r"silence_start: ([\d.]+)", run("ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "silencedetect=noise=-50dB:d=0.3", "-f", "null", "-").stderr)
check(all(float(s) > dur - 1.5 for s in sil), "no silence of 0.3 s or more before the last second and a half" + (f" (silence starts at {', '.join(sil)} s, the end of the ring-out)" if sil else " (none at all: the ring-out runs to the end)"))
vs = next(s for s in probe["streams"] if s["codec_type"] == "video"); as_ = next(s for s in probe["streams"] if s["codec_type"] == "audio")
env = np.abs(au).max(axis=1)
last = np.nonzero(env > 10 ** (-50 / 20))[0][-1] / SR
check(abs(float(vs["duration"]) - float(as_["duration"])) < 0.05 and last <= dur, f"the sound ends with the picture: video stream {float(vs['duration']):.3f} s, audio stream {float(as_['duration']):.3f} s, last sound above -50 dBFS at {last:.2f} s")

# ---------------------------------------------------------------- sync
section("Sync")
found = [float(m) for m in re.findall(r"pts_time:([\d.]+)", run("ffmpeg", "-hide_banner", "-i", str(mp4), "-vf", "select='gt(scene,0.25)',showinfo", "-an", "-f", "null", "-").stderr)]
hard = [t for t in found if not any(abs(t - 1 / FPS - u) < 0.001 for u in found)]   # a blur-in one frame after a cut is not a second cut
off = [abs(t - round(t / BEAT) * BEAT) for t in hard]
late_cuts = [f"{t:g}" for t, o in zip(hard, off) if o >= 0.001]
check(not late_cuts, f"{60 / BEAT:g} BPM, a beat every {BEAT:g} s from 0: all {len(hard)} hard cuts the detector finds are on a beat to the frame ({', '.join(f'{t:g}' for t in hard)})" + (f"; NOT on a beat: {', '.join(late_cuts)}" if late_cuts else ""))
seams = [s for _, s, _ in SC[1:]]
soft = [s for s in seams if not any(abs(s - t) < 0.05 for t in found)]
check(all(on_grid(s) for s in seams), f"all {len(seams)} scene seams are set on {grid} ({', '.join(f'{s:g}' for s in seams)})" + (f"; the detector does not see {', '.join(f'{s:g}' for s in soft)} (a cut between two scenes that look alike), looked at in the sheets" if soft else ""))
# a scene that opens on a still of the scene before it: is the still that scene's last frame, so there is no cut to see?
joined, wrong_still = [], []
for (pid, _, _), (sid, s0, _) in zip(SC, SC[1:]):
    page = HERE / f"compositions/{sid}.html"
    for shown in set(re.findall(r"assets/stills/([\w-]+)-end\.png", page.read_text() if page.exists() else "")):
        if shown != pid:
            wrong_still.append(f"{sid} opens on a still of {shown}, but the scene before it is {pid}")
            continue
        top = f"crop={WIDTH}:{BAND_TOP - 40}:0:0,format=gray"       # above the captions and the bar, which change on their own clock
        a, b = (np.frombuffer(frame_bytes(t, top), dtype=np.uint8).astype(float) for t in (s0 - 1 / FPS - 0.001, s0 - 0.001))
        joined.append((sid, pid, s0, float(np.abs(a - b).mean()), float((np.abs(a - b) > 48).mean() * 100)))
if joined or wrong_still:
    STEP, SHARE = 2.0, 0.5       # a real cut steps by tens and changes a third of the picture; a still half a second stale, 2.5 and 1%
    bad_j = [j for j in joined if j[3] > STEP or j[4] > SHARE]
    check(not bad_j and not wrong_still, "a scene that opens on a still of the scene before it shows no cut (frame before against first frame, above the captions): " + "; ".join(f"{sid} at {s0:g} s opens on the last frame of {pid}, mean step {d:.2f} of 255, {sh:.2f}% of the picture changed" for sid, pid, s0, d, sh in joined)
          + (f". A STEP over {STEP:g} or more than {SHARE:g}% changed: {', '.join(j[0] for j in bad_j)}: take the still again (still.py), and name the scene in the cut's \"seams\": \"cut\" so the one before it does not leave first" if bad_j else "")
          + ("; " + "; ".join(wrong_still) if wrong_still else ""))
wav = out / "render.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-ac", "2", "-ar", "48000", str(wav)], check=True)
HALF_FRAME = round(500 / FPS)
try:
    item = json.loads(run(TOOL, "audio", str(wav), "--only", "beats,bpm", "--json").stdout)["items"][0]
    bt = item["beats"]["times"]
    o = sorted((t - round(t / BEAT) * BEAT) * 1000 for t in bt)
    bpm = item.get("bpm", {}).get("value", item.get("bpm")) if isinstance(item.get("bpm"), dict) else item.get("bpm")
    check(abs(o[len(o) // 2]) <= HALF_FRAME, f"a beat tracker on the render's own sound: {len(bt)} beats, about {bpm} BPM, a median {o[len(o) // 2]:+.0f} ms from the {grid} (half a frame is {HALF_FRAME} ms)")
except Exception as e:
    say(f"- NOTE: the beat tracker could not be read ({e})")
where = {sid: (s, s + d) for sid, s, d in SC}
home = lambda lid: C.get("line_scene", {}).get(lid, lid)      # a scene may hold a second line under another id
lost = [l["id"] for l in words["lines"] if home(l["id"]) not in where]
late = [(l["id"], l["start"] - where[home(l["id"])][0], where[home(l["id"])][1] - l["end"]) for l in words["lines"] if home(l["id"]) in where]
check(not lost and all(a >= -0.001 and b >= -0.001 for _, a, b in late), "each voice line starts and ends while its own scene is on screen: starts " +
      ", ".join(f"{i} +{a:.2f}" for i, a, _ in late) + f" s after the scene's first frame; the least room at the end is {min(b for _, _, b in late):.2f} s"
      + (f". No scene for the line(s) {lost}: name each one's scene in this cut's line_scene in film.json" if lost else ""))

# ---------------------------------------------------------------- the progress bar, measured on the render
if BAR:
    section("The progress bar")
    if not bar_file:
        check(False, f"this cut has a progress bar in film.json and no compositions/progress-{cut}.html")
    else:
        pg = bar_file.read_text()
        # the bar's own measures, read from its composition (the defaults are the ones the bar is built with)
        def rule(sel):
            m = re.search(re.escape(sel) + r"\s*\{([^}]*)\}", pg)
            return m.group(1) if m else ""

        def num(css, prop, default):
            m = re.search(r"(?:^|[;\s])" + prop + r":\s*([\d.]+)px", css)
            return float(m.group(1)) if m else default
        left0, bottom, width, gap = (num(rule("#pg"), p, d) for p, d in (("left", 90), ("bottom", 12), ("width", 1740), ("gap", 8)))
        bar_h = num(rule(".pg-b"), "height", 6)
        fill = colour(rule(".pg-f"))
        row_y = int(HEIGHT - bottom - bar_h // 2 - 1)
        wid = [float(w) for w in re.findall(r'class="pg-s" style="width: ([\d.]+)px"', pg)]
        parts = BAR["parts"]
        t_from = START[BAR["from"]] if BAR.get("from") else SC[0][1]       # without "from" it is there from the first scene,
        t_to = START[BAR["to"]] if BAR.get("to") else float(C["total"])    # without "to" until the end
        edges = [START[first] for _, first in parts] + [t_to]
        left = [left0 + sum(wid[:i]) + gap * i for i in range(len(wid))]

        def fill_end(t):
            row = np.frombuffer(frame_bytes(t, f"crop={WIDTH}:2:0:{row_y},format=rgb24"), dtype=np.uint8).reshape(2, WIDTH, 3)[0].astype(int)
            # a pixel is fill when no channel is 75 or more under the fill's colour or 55 or more over it: at the fill's soft
            # end that is a pixel more than about 0.6 fill, over a dark scene or a light one
            off_ = row - np.array(fill)
            hit = np.nonzero(((off_ > -75) & (off_ < 55)).all(axis=1))[0]
            return int(hit[-1]) + 1 if len(hit) else 0
        rows_b = []
        for i, (a, b) in enumerate(zip(edges, edges[1:])):
            a_ = max(a, t_from + 1)
            t = a_ + (b - a_) * 0.5
            rows_b.append((parts[i][0], t, left[i] + wid[i] * (t - a) / (b - a), fill_end(t)))
        places = []                                     # where the bar must not be
        if BAR.get("from") and t_from >= 1: places.append((f"before the scene `{BAR['from']}`", fill_end(t_from - 1)))
        places += [(f"over `{h}`", fill_end(START[h] + LENGTH[h] / 2)) for h in BAR.get("hide", [])]
        if BAR.get("to") and t_to + 2 < dur: places.append((f"from `{BAR['to']}` on", fill_end(t_to + 2)))
        drawn = [where_ for where_, px_ in places if px_]
        fits = len(wid) == len(parts) and abs(sum(wid) + gap * (len(wid) - 1) - width) < 0.5
        check(fits and all(abs(w_ - g_) <= BAR_PX for _, _, w_, g_ in rows_b) and not drawn,
              f"the progress bar tells the truth about where the film is: at the middle of each part its fill ends within {BAR_PX} px of where the clock puts it ("
              + "; ".join(f"{n_} at {t:.1f} s: {g_} px, {w_:.0f} px by the clock" for n_, t, w_, g_ in rows_b) + ")" + ("; it is not drawn " + ", ".join(where_ for where_, _ in places) if places else "")
              + (f". DRAWN {', '.join(drawn)}" if drawn else "") + ("" if fits else f". Its {len(wid)} parts in {bar_file.name} do not add up to the bar's {width:g} px, or are not the {len(parts)} parts of film.json"))

# ---------------------------------------------------------------- the file
section("The file")
check(abs(dur - float(C["total"])) < 0.02, f"duration {dur:.3f} s")
check((vs["codec_name"], vs["width"], vs["height"], vs["r_frame_rate"], vs["pix_fmt"]) == ("h264", WIDTH, HEIGHT, f"{FPS}/1", "yuv420p"), f"video {vs['codec_name']} {vs.get('profile')} {vs['width']}x{vs['height']} {vs['r_frame_rate']} fps {vs['pix_fmt']}")
check((as_["codec_name"], as_["sample_rate"], as_["channels"]) == ("aac", "48000", 2), f"audio {as_['codec_name']} {as_.get('profile')} {as_['sample_rate']} Hz, {as_['channels']} channels")


def atoms(path):
    order = []
    with open(path, "rb") as fh:
        while True:
            h = fh.read(8)
            if len(h) < 8: break
            size, typ = struct.unpack(">I4s", h)
            if size == 1: size = struct.unpack(">Q", fh.read(8))[0]; fh.seek(size - 16, 1)
            elif size == 0: break
            else: fh.seek(size - 8, 1)
            order.append(typ.decode("latin1"))
    return order


at = atoms(mp4)
check("moov" in at and "mdat" in at and at.index("moov") < at.index("mdat"), f"the moov atom is before the media ({' '.join(at)}): it starts playing before it has all loaded")
check(run("ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-").stderr.strip() == "", "ffmpeg decodes the whole file with no error")
say(f"- NOTE: {int(probe['format']['size']) / 1e6:.1f} MB, {int(probe['format']['bit_rate']) / 1e6:.2f} Mbit/s")
if copy:
    same = copy.exists() and copy.read_bytes() == mp4.read_bytes()
    dp = run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(copy)).stdout.strip()
    check(bool(same and dp and abs(float(dp) - dur) < 0.02), f"the other copy is byte for byte this file and ffprobe opens it ({dp} s)")
else:
    say("- NOTE: no other copy of the file was tested in this run (pass --copy)")

# ---------------------------------------------------------------- the film's own checks
hook = film.get("checks")
if hook:
    section(f"The film's own checks ({hook})")
    ctx = types.SimpleNamespace(here=HERE, film=film, cut=cut, mp4=mp4, words=words, lines=lines, scenes=SC, script=script, check=check, say=say, suffix=sfx, out=out)
    try:
        spec = importlib.util.spec_from_file_location("film_checks", HERE / hook)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str((HERE / hook).resolve().parent))
        spec.loader.exec_module(mod)
        mod.run(ctx)
    except Exception as e:
        check(False, f"the film's own checks stopped with an error before they were done: {e!r}")

say(f"\n**{'ALL CHECKS PASS' if not FAILS else str(len(FAILS)) + ' CHECK(S) FAILED'}** ({sum(r.startswith('- PASS') for r in R)} passed). The sheets and the full-size frames still have to be looked at.")
(out / "report.md").write_text("\n".join(R) + "\n")
print("\n".join(R))
sys.exit(1 if FAILS else 0)
