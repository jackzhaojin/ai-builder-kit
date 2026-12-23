#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Place the voice lines on the music's clock, mix, and write every timing the video needs.

  python3 timeline.py [cut] [--stems] [--film DIR]

  cut      a key of "cuts" in film.json; without one, the main cut
  --stems  also write, for test.py (.film/stems<suffix>/): the voice and the music as they sit in the mix (voice.wav,
           bed.wav), and each as the mix would have it with the other left out (voice-alone.wav, music-alone.wav)

Reads  film.json, audio/lines.json, audio/vo/<line id>.mp3 + .json (character timestamps), the music file
Writes assets/mix.wav               the whole soundtrack: voice over music at one steady level, at the loudness in "mix"
       audio/words.json             every spoken word with its start and end on the video's clock
       captions.srt                 the same caption groups as the burned-in captions
       compositions/captions.html   the burned-in captions, one group at a time
Every cut but the main one writes the same four with its suffix: mix-<cut>.wav, words-<cut>.json, and so on.

From film.json, for the cut:
  "at"     line id -> the second of the video at which the line's first word starts. The cut's lines are the lines
           of audio/lines.json whose id is in it, in the file's order.
  "segs"   the music as sections of the bed, [from, to] in seconds of the file after music.lead is trimmed. A film
           longer than the bed is the bed's own sections played in a new order: a section that starts where the last
           one ended simply plays on, any other start is a splice, joined with an equal-power crossfade
           (music.crossfade seconds). Start and end every section on a phrase boundary and the splices are not heard.
  "total"  the length of the cut in seconds; "ceil" the limiter's ceiling when the cut needs its own (else mix.ceil).
And for the film: music.lead (trimmed from the start of the music file so its beats land on the video's clock),
music.under (how many dB the music sits under the voice, measured over the spoken parts of the film; one gain from the
first second to the last; a cut's own "under" wins), music.duck (0, and it stays 0 unless the owner asks for ducking: how far the music goes down
under the voice, 0.75 = down to 25%), music.level (the older way to set the music, as a share of its loudest sample: a
film that names it and not music.under is mixed exactly as it was before 3.3.11),
voice.level_lines (true: every line is brought to the level of the middle one, for a voice whose clips come back at
different levels; without it the clips are mixed as they are), voice.ends ({line id: second of its clip}: where the
line really ends, for a clip that comes back with a sound after its last word; the rest of the clip is left out),
mix.lufs (integrated loudness of the finished mix), and "captions": a line is split at its punctuation into clauses;
a clause that would be on screen under min_show seconds joins the next one; a caption longer than max_chars is split
in two near its middle; hold is how long a caption stays after its last word when nothing follows at once.
"""
import json, pathlib, re, subprocess, sys
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

HERE = film.film_dir()
FILM = film.load(HERE)
CUT = film.cut_of(FILM, film.args())
SUFFIX = film.suffix(FILM, CUT)
SR = 48000
if not (HERE / "audio/lines.json").exists():
    sys.exit('No audio/lines.json: the script, as a list of {"id": ..., "vo": the words}.')
LINES = json.loads((HERE / "audio/lines.json").read_text())
# everything below is the cut's and the film's own numbers, used as film.json gives them
TOTAL, AT, SEGS = FILM["cuts"][CUT]["total"], FILM["cuts"][CUT]["at"], FILM["cuts"][CUT]["segs"]
LEAD, XF = FILM["music"]["lead"], FILM["music"]["crossfade"]
MAX_CHARS, MIN_SHOW, HOLD = FILM["captions"]["max_chars"], FILM["captions"]["min_show"], FILM["captions"]["hold"]
UNDER, DUCK = float(FILM["cuts"][CUT].get("under", FILM["music"]["under"])), FILM["music"]["duck"]
OLDER, MUSIC = film.older_mix(FILM, CUT), FILM["music"]["level"]      # a film that names music.level: the mix it always had
LUFS, CEIL = FILM["mix"]["lufs"], FILM["cuts"][CUT].get("ceil", FILM["mix"]["ceil"])
W, H, FONT = FILM["width"], FILM["height"], FILM["look"]["font"]

unknown = [k for k in AT if k not in [l["id"] for l in LINES]]
if unknown:
    sys.exit(f"cut {CUT}: no line in audio/lines.json for {', '.join(unknown)}")
unmade = [k for k in AT if not ((HERE / f"audio/vo/{k}.mp3").exists() and (HERE / f"audio/vo/{k}.json").exists())]
if unmade:
    sys.exit(f"cut {CUT}: no voice clip yet for {', '.join(unmade)} (vo.py makes them)")
(HERE / "assets").mkdir(exist_ok=True)

def decode(path, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    return a if ch == 1 else a.reshape(-1, ch)


def words_of(al):
    words, cur = [], None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: words.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "s": s, "e": e}
        cur["w"] += c; cur["e"] = e
    if cur: words.append(cur)
    return words


rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def spoken(x):
    """The level of a clip where someone is speaking: 50 ms frames within 30 dB of its loudest, so a pause in a line
    does not count against it."""
    k = int(0.05 * SR)
    fr = x[: len(x) // k * k].reshape(-1, k)
    if not len(fr):
        return rms(x)
    p = (fr ** 2).mean(axis=1)
    return float(10 * np.log10(p[p > p.max() * 10 ** (-30 / 10)].mean() + 1e-12))


n = int(TOTAL * SR)
vo = np.zeros(n, dtype=np.float32)
lines_out, levels, placed = [], [], []
ENDS = FILM["voice"].get("ends", {})
for i, line in enumerate(LINES):
    if line["id"] not in AT:
        continue
    al = json.loads((HERE / f"audio/vo/{line['id']}.json").read_text())
    ws = words_of(al)
    audio = decode(HERE / f"audio/vo/{line['id']}.mp3")
    # ElevenLabs counts the silence after the last word as part of it: find where the voice really stops
    k = int(0.03 * SR); env = np.convolve(np.abs(audio), np.ones(k, dtype=np.float32) / k, mode="same")
    loud = np.nonzero(env[: int(ws[-1]["e"] * SR)] > env.max() * 10 ** (-38 / 20))[0]
    quiet = env[int(ws[-1]["s"] * SR):] < env.max() * 10 ** (-45 / 20)
    stop = next((j for j in range(0, len(quiet) - int(0.15 * SR), 240) if quiet[j:j + int(0.15 * SR)].all()), None)
    aud = ws[-1]["s"] + stop / SR if stop is not None else (loud[-1] + 1) / SR
    aud = min(aud, ENDS.get(line["id"], aud))    # "voice.ends": a sound the voice made after the line is cut off
    ws[-1]["e"] = round(min(ws[-1]["e"], aud), 3)
    s0 = max(0.0, ws[0]["s"] - 0.05)
    e0 = min(len(audio) / SR, ws[-1]["e"] + 0.12)
    seg = audio[int(s0 * SR):int(e0 * SR)].copy()
    levels.append((line["id"], spoken(seg)))
    f = int(0.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f * 4:] *= np.linspace(1, 0, f * 4)
    t = AT[line["id"]] - (ws[0]["s"] - s0)
    placed.append((int(t * SR), seg))
    lines_out.append({"id": line["id"], "start": round(t + ws[0]["s"] - s0, 3), "end": round(t + ws[-1]["e"] - s0, 3),
                      "words": [{"w": w["w"], "s": round(t + w["s"] - s0, 3), "e": round(t + w["e"] - s0, 3)} for w in ws]})
# "voice.level_lines": every line at the level of the middle one. A stock voice comes back even from one request
# to the next; a cloned voice at a low stability does not, and one line can sit 5 dB under its neighbours.
gains = [0.0] * len(placed)
if FILM["voice"].get("level_lines"):
    mid = float(np.median([v for _, v in levels]))
    gains = [float(np.clip(mid - v, -9, 9)) for _, v in levels]
for (a, seg), g in zip(placed, gains):
    vo[a:a + len(seg)] += (seg * 10 ** (g / 20))[: n - a]
lines_out.sort(key=lambda l: l["start"])
print("voice level per line (dB RMS of the spoken part): " + ", ".join(f"{k} {v:.1f}" for k, v in levels))
if any(gains):
    print("leveled to the middle line: " + ", ".join(f"{k} {g:+.1f}" for (k, _), g in zip(levels, gains)) + " dB")
# sound the script does not have: a held word or a hesitation between two words, a burst after the last one, as
# unscripted.py finds them in each clip. It is told here and never judged, and an error in it does not stop the mix
try:
    import unscripted
    told = []
    for lid, _ in levels:
        al = json.loads((HERE / f"audio/vo/{lid}.json").read_text())
        told += [f"{lid} " + unscripted.tell(lid, f, AT[lid] - unscripted.first_sound(al))
                 for f in unscripted.scan(HERE / f"audio/vo/{lid}.mp3", al, ENDS.get(lid))[1]]
    print("sound the script does not have (unscripted.py): " + ("; ".join(told) if told else f"none found in {len(levels)} lines"))
except Exception as e:
    print(f"sound the script does not have: not measured ({e!r})")

# overlap check: each line must end before the next begins
for a_, b_ in zip(lines_out, lines_out[1:]):
    assert a_["end"] + 0.15 < b_["start"], f"{a_['id']} ends {a_['end']} after {b_['id']} starts {b_['start']}"

vo /= max(1e-6, np.abs(vo).max()) / 0.9

raw_m = decode(HERE / FILM["music"]["file"], 2)[int(LEAD * SR):]
f = int(0.003 * SR); raw_m[:f] *= np.linspace(0, 1, f)[:, None]
x_ = int(XF * SR)
ramp = (np.sin(np.linspace(0, np.pi / 2, x_)) ** 2)[:, None]
mus, at, seams = raw_m[int(SEGS[0][0] * SR):int(SEGS[0][1] * SR)], SEGS[0][1], []
for a_s, b_s in SEGS[1:]:
    if abs(a_s - at) < 1e-9:      # the bed simply plays on
        mus = np.concatenate([mus, raw_m[int(a_s * SR):int(b_s * SR)]])
    else:                         # a splice: what the bed would have played next fades into the new section
        o_, n_ = int(at * SR), int(a_s * SR)
        seams.append((len(mus) / SR, at, a_s))
        mus = np.concatenate([mus, raw_m[o_:o_ + x_] * (1 - ramp) + raw_m[n_:n_ + x_] * ramp, raw_m[n_ + x_:int(b_s * SR)]])
    at = b_s
mus = mus[:n]
r_ = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for t_, o_, n_ in seams:
    i_ = int(t_ * SR)
    print(f"music splice at {t_:g} s of the film: bed {o_:g} s -> {n_:g} s; level {r_(mus[i_ - SR:i_]):.1f} dB in the second before, "
          f"{r_(mus[i_:i_ + SR]):.1f} dB in the second after, {r_(mus[i_ - x_:i_ + x_]):.1f} dB across the {int(XF * 1000)} ms crossfade; "
          f"largest step between two samples in the crossfade {np.abs(np.diff(mus[i_:i_ + x_].mean(axis=1))).max():.3f} (in the second before: {np.abs(np.diff(mus[i_ - SR:i_].mean(axis=1))).max():.3f})")
print("the bed, 2 s at a time (dB): " + " ".join(f"{int(k * 2)}:{r_(mus[int(k * 2 * SR):int((k * 2 + 2) * SR)]):.0f}" for k in range(int(TOTAL // 2))))
mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
mus /= max(1e-6, np.abs(mus).max())
# the music holds one level: music.duck is 0 unless the owner asked for ducking. When it is set, it goes down on each
# spoken line as a whole (from just before its first word to just after its last); the edges ramp over 0.25 s
held = np.zeros(n, dtype=np.float32)
for l in lines_out:
    held[max(0, int((l["start"] - 0.12) * SR)):int((l["end"] + 0.12) * SR)] = 1
k = int(0.25 * SR)
duck = 1 - DUCK * np.convolve(held, np.ones(k, dtype=np.float32) / k, mode="same")
speech = np.zeros(n, bool)
for l in lines_out:
    speech[int(l["start"] * SR):int(l["end"] * SR)] = True
fade = int(0.6 * SR)
from_db = lambda v: 10 ** (v / 20)


def loudness(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    s = r.stderr.decode().split("Summary:")[-1]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))


def limiter(ceiling):
    """Only catches the peaks over the ceiling; it works at four times the sample rate, so the peaks between samples are held too."""
    return f"aresample=192000,alimiter=limit={ceiling}:attack=3:release=60:level=disabled,aresample={SR}"


def limited(x, ceiling):
    """x (n, 2) through a limiter of its own. The filter takes no ceiling under 0.0625, so x is scaled to a ceiling of 0.5 and back."""
    k = 0.5 / ceiling
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", limiter(0.5),
                        "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"], input=(x * k).astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2)[:n] / k
    return np.pad(y, ((0, n - len(y)), (0, 0)))


def write(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", str(path)],
                   input=x.astype(np.float32).tobytes(), check=True)


def told(v, b):
    """The voice's level, the music's and the distance between them, over the spoken parts of the film."""
    v, b = rms(v[speech]), rms(b[speech])
    print(f"in speech: voice {v:.1f} dB, music {b:.1f} dB, margin {v - b:.1f} dB")


steady = ("the music holds one level under the voice and between lines" if not DUCK else
          f"DUCKING IS ON: the music goes down {-20 * np.log10(max(1e-6, 1 - DUCK)):.1f} dB under every line and back up after it (music.duck {DUCK:g})")
out = HERE / f"assets/mix{SUFFIX}.wav"
if OLDER:
    # the mix of a film that names music.level, kept as it was so that its cuts come out byte for byte: the voice and the
    # music are added up first and one limiter works on the sum, so a peak of the voice takes the music down with it
    bed = mus * (MUSIC * duck)[:, None]
    mix = vo[:, None] + bed
    told(vo, bed.mean(axis=1))
    print(steady)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak0 = max(1e-6, np.abs(mix).max())
    mix *= 0.95 / peak0
    i0, _ = loudness(mix)
    gain = 10 ** ((LUFS - i0) / 20)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", f"volume={gain:.5f}," + limiter(CEIL), "-ar", str(SR),
                    "-c:a", "pcm_s16le", str(out)], input=mix.astype(np.float32).tobytes(), check=True)
    i1, p1 = loudness(decode(out, 2))
    over = float((np.abs(mix * gain) > CEIL).mean() * 100)
    print(f"mix: {i0:.1f} LUFS before, gain {20 * np.log10(gain):+.1f} dB, {i1:.1f} LUFS and true peak {p1:.1f} dBFS after; "
          f"{over:.3f}% of samples met the limiter")
    print("THE OLDER MIX: film.json names music.level, so one limiter works on the voice and the music together and each can pull "
          "the other down. For a new cut name music.under, or \"under\" in the cut, and leave the older cuts as they are")
    voice, bed = np.stack([vo, vo], axis=1) * gain * 0.95 / peak0, bed * gain * 0.95 / peak0
    if "--stems" in sys.argv:      # each sound through the same limiter with the other left out
        alone, music_alone = (limited(x * gain * 0.95 / peak0, CEIL) for x in (np.stack([vo, vo], axis=1), mus * MUSIC))
else:
    # Neither sound may pull the other down, so nothing ever works on the two together. The voice has a limiter that hears
    # only the voice, the music one that hears only the music, and their ceilings add up to the mix's: the sum cannot pass
    # it, and needs no limiter of its own. One gain each, for the whole film.
    HARDEST, CREST = from_db(8), from_db(9)     # past 8 dB over its ceiling a limiter squashes a voice more than it lifts it
    voice, tune = np.stack([vo, vo], axis=1), mus * duck[:, None]
    for x in (voice, tune):
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    loudest = float(np.sqrt((tune[: n // SR * SR].reshape(-1, SR * 2) ** 2).mean(axis=1).max()))      # the music's loudest second
    peak = min(float(np.abs(tune).max()), loudest * CREST)      # its peaks are held 9 dB over that second, if they are higher
    under_it = rms(mus.mean(axis=1)[speech])
    push = from_db(LUFS - loudness(voice)[0])
    v, taken, before = vo * push, 0.0, 0.0
    for _ in range(12):
        # set the music against the voice as it comes out of its limiter, and make up what its own limiter takes
        level = from_db(rms(v[speech]) - UNDER - under_it + taken)
        top = min(peak * level, CEIL * 0.6)
        bed = limited(tune * level, top)
        taken = rms((tune * level).mean(axis=1)) - rms(bed.mean(axis=1))
        alone = limited(voice * push, CEIL - top)
        v = alone[:, 0]
        i1, _ = loudness(alone + bed)
        most = HARDEST * (CEIL - top) / float(np.abs(vo).max())
        settled, before = abs(level / max(before, 1e-9) - 1) < 0.005, level
        if settled and (abs(i1 - LUFS) <= 0.05 or (push >= most * 0.999 and i1 < LUFS)):
            break
        push = min(push * from_db((LUFS - i1) * 1.3), most)
    told(v, bed.mean(axis=1))
    print(steady)
    write(out, alone + bed)
    i1, p1 = loudness(decode(out, 2))
    over = np.abs(vo * push) / (CEIL - top)
    print(f"mix: {i1:.1f} LUFS and true peak {p1:.1f} dBFS; the voice's own limiter holds it under {20 * np.log10(CEIL - top):.1f} dBFS "
          f"({float((over > 1).mean() * 100):.2f}% of samples were over, by {20 * np.log10(max(1, over.max())):.1f} dB at the most), "
          f"the music's holds it under {20 * np.log10(top):.1f}; nothing works on the two together")
    if i1 < LUFS - 0.3:
        print(f"the mix is {LUFS - i1:.1f} dB under mix.lufs: pushing the voice harder into its limiter would squash it, so it stays there "
              "(what the gate lets through is mix.window)")
    voice, music_alone = alone, bed if not DUCK else limited(mus * level, CEIL)

# for test.py: the two sounds as they sit in the mix (in the older mix: before its limiter), and each as this mix would
# have it by itself, with the other left out and no ducking: what the finished sound is held against
if "--stems" in sys.argv:
    st = film.work_dir(HERE) / f"stems{SUFFIX}"; st.mkdir(parents=True, exist_ok=True)
    for name, x in (("voice", voice), ("bed", bed), ("voice-alone", alone), ("music-alone", music_alone)):
        write(st / f"{name}.wav", x)

# caption groups, line by line (a caption never runs across two lines of the script)
chars = lambda ws: len(" ".join(w["w"] for w in ws))


def halves(ws, line_until, until):
    """A caption too long for one line, as two: the word boundary nearest the middle that leaves both halves MIN_SHOW.
    line_until is where the line's last caption ends, until where this one does (the next caption of the line)."""
    ok = [k for k in range(1, len(ws)) if ws[k]["s"] - ws[0]["s"] >= MIN_SHOW and line_until - ws[k]["s"] >= MIN_SHOW] or list(range(1, len(ws)))
    k = min(ok, key=lambda k: abs(chars(ws[:k]) - chars(ws[k:])))
    shown = lambda k: min(ws[k]["s"] - ws[0]["s"], until - ws[k]["s"])
    if shown(k) < MIN_SHOW:
        # a fast voice: no split gives both halves their time, so take the one that gives the shorter half the most
        fits = [j for j in range(1, len(ws)) if max(chars(ws[:j]), chars(ws[j:])) <= MAX_CHARS] or list(range(1, len(ws)))
        k = max(fits, key=shown)
    return [ws[:k], ws[k:]]


groups = []
for n_, l in enumerate(lines_out):
    until = min(l["end"] + HOLD + 0.6, lines_out[n_ + 1]["start"] - 0.07 if n_ + 1 < len(lines_out) else TOTAL)
    clauses, cur = [], []
    for w in l["words"]:
        cur.append(w)
        if w["w"][-1] in ".,?!:":
            clauses.append(cur); cur = []
    if cur: clauses.append(cur)
    mine, cur = [], clauses[0]
    for c in clauses[1:]:
        if c[0]["s"] - cur[0]["s"] < MIN_SHOW + 0.02:   # the caption so far would be gone too soon (it ends 0.02 s before the next): keep going
            cur = cur + c
        else:
            mine.append(cur); cur = c
    mine.append(cur)
    if len(mine) > 1 and until - mine[-1][0]["s"] < MIN_SHOW:
        mine[-2:] = [mine[-2] + mine[-1]]
    for j, g in enumerate(mine):
        # a caption is on screen until the next one of its line starts, or until the line's own end
        mine_until = mine[j + 1][0]["s"] - 0.07 if j + 1 < len(mine) else until
        groups += [{"line": l["id"], "words": h} for h in (halves(g, until, mine_until) if chars(g) > MAX_CHARS else [g])]
for g in groups:
    g["start"] = round(max(0.1, g["words"][0]["s"] - 0.05), 3)
for g_, g in enumerate(groups):
    nxt = groups[g_ + 1]["start"] if g_ + 1 < len(groups) else TOTAL
    g["end"] = round(min(max(g["words"][-1]["e"] + HOLD, g["start"] + MIN_SHOW), nxt - 0.02), 3)
short = [(" ".join(w["w"] for w in g["words"]), round(g["end"] - g["start"], 2)) for g in groups if g["end"] - g["start"] < MIN_SHOW - 0.01]
print(f"captions: {len(groups)} groups, shortest {min(g['end'] - g['start'] for g in groups):.2f} s, longest text {max(chars(g['words']) for g in groups)} characters; "
      f"under {MIN_SHOW} s: {short or 'none'}")

(HERE / f"audio/words{SUFFIX}.json").write_text(json.dumps({"total": TOTAL, "lines": lines_out, "groups": groups}, indent=1))


def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


(HERE / f"captions{SUFFIX}.srt").write_text("\n".join(
    f"{i + 1}\n{ts(g['start'])} --> {ts(g['end'])}\n{' '.join(w['w'] for w in g['words'])}\n" for i, g in enumerate(groups)))

# the burned-in captions composition, generated so its timings always match the mix
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
cid = "captions" + SUFFIX.replace("-", "")
divs, data = [], []
for i, g in enumerate(groups):
    spans = "".join(f'<span id="cw{i}-{j}" class="cw">{esc(w["w"])}</span> ' for j, w in enumerate(g["words"]))
    divs.append(f'    <div id="cg{i}" class="cg"><span class="cg-pill">{spans.strip()}</span></div>')
    data.append([g["start"], g["end"], [[w["s"], w["e"]] for w in g["words"]]])
html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cg {{ position: absolute; left: 0; right: 0; bottom: 64px; text-align: center; opacity: 0; overflow: visible; }}
    .cg-pill {{ display: inline-block; padding: 12px 30px 16px; border-radius: 14px; background: rgba(10, 10, 10, 0.86);
      font-family: {FONT}; font-weight: 700; font-size: 58px; line-height: 1.1; letter-spacing: -0.01em; color: #ffffff; }}
    .cw {{ color: rgba(255, 255, 255, 0.55); }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone>
{chr(10).join(divs)}
  </div>
  <script>
    // generated by scripts/timeline.py from the ElevenLabs word timings; do not edit by hand
    const G = {json.dumps(data)};
    const tl = gsap.timeline({{ paused: true }});
    G.forEach(([s, e, ws], i) => {{
      const g = "#cg" + i;
      tl.fromTo(g, {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power3.out" }}, s);
      ws.forEach(([ws_, we], j) => {{
        tl.fromTo("#cw" + i + "-" + j, {{ color: "rgba(255, 255, 255, 0.55)" }}, {{ color: "#ffffff", duration: 0.06 }}, Math.max(s, ws_ - 0.02));
      }});
      tl.to(g, {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, e - 0.1);
      tl.set(g, {{ opacity: 0, visibility: "hidden" }}, e);
    }});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
(HERE / "compositions").mkdir(exist_ok=True)
(HERE / f"compositions/captions{SUFFIX}.html").write_text(html)

print(f"total {TOTAL}s, {len(groups)} caption groups")
for l in lines_out:
    print(f"  {l['id']:<8} {l['start']:6.2f}-{l['end']:6.2f}  " + " ".join(f"{w['w']}@{w['s']:.2f}" for w in l["words"]))
