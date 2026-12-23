# Testing a film: the gate and the deeper pass

"Looks fine" is not a test. A film is tested on the finished MP4, by measurement and by looking, with
one clean pass after the last fix. This page says what each check tells you and what it cannot.

## Contents

- [The gate: test.py](#the-gate-testpy)
- [The muted test](#the-muted-test)
- [What the gate reads from film.json](#what-the-gate-reads-from-filmjson)
- [The project's own checks](#the-projects-own-checks)
- [Rules for keeping the gate honest](#rules-for-keeping-the-gate-honest)
- [The deeper pass](#the-deeper-pass)
- [Looking, when you cannot watch](#looking-when-you-cannot-watch)
- [Playing the file](#playing-the-file)
- [Reporting findings](#reporting-findings)
- [What stays for a person](#what-stays-for-a-person)

## The gate: test.py

```
python3 <skill>/scripts/timeline.py <cut> --stems > .film/timeline-<cut>.log
python3 <skill>/scripts/test.py renders/<file>.mp4 [--copy <archived copy>]
```

`timeline.py --stems` writes the voice and the music as they sit in the mix, and each of them as the mix
would have it with the other left out, as four files (`.film/stems-<cut>/`) and its log, which the gate
reads. It also writes the cut's mix, word times, `.srt` and captions again: the same
bytes when the script, the clips and `film.json` have not changed, so running it on a finished cut
changes nothing (compare the mix's hash before and after if the cut is published). Name the cut:
`plan.py`, `timeline.py` and `roots.py` take `main` when none is named, and say nothing about it.

The timeline's output also has one line that is not a check: `sound the script does not have`, from
`unscripted.py`. It names a held word or a hesitation between two words, and a sound after a line's
last word, by line and second of the film. A cloned voice gives it things to say (`voice.md`); the
one stock voice it was run on, 31 clips, gave it none. Listen there, or give that piece to two
speech models. The gate does not read it.

The gate finds the cut from the file's length, writes `.film/test-<cut>/report.md`, prints it, and exits 1
if a check failed. It reads the captions from `renders/<file>.srt`, and from `captions<suffix>.srt` in
the film folder when the handover has not copied that file yet. The full-size frame of a scene is taken
at the second the cut's `sheet` gives for it, or 62% into the scene: when a frame lands in the middle of
a move, give that scene a second in `sheet`. (`.film` is the scripts' work folder; `work` in `film.json` renames it.) `--copy`
names another copy of the file, in an archive or a shared folder, to compare byte for byte.

| Section | What it checks | What it tells you |
|---|---|---|
| Frames | Every frame decodes; none is black or blank before the closing fade | The render is whole |
| Captions | The `.srt` is the script word for word; same groups and times as the burned-in captions; each on screen 1.5 s or more, none overlapping, each really in the picture | Captions are the voice, readably |
| Transcript | A speech model's transcript of the render against the script | The words can be made out over the music. Not that they are said well |
| Numbers | Every number in the scenes' own type has a declared source | Nothing on screen is unsourced |
| Wording | None of the film's forbidden wordings; no unicode dashes | Old or ruled-out phrases did not creep back |
| Readability | No type under the minimum size; the words each scene puts on screen, against `max_words` | Small labels will read, and no scene is a page of text. Not that its picture says anything: the muted test is for that |
| Audio | Loudness, true peak, the render's sound against the mix on disk second by second, the voice over the music line by line, whether the music can be heard, whether the voice and the music each hold their level while the other plays, gaps, the music's joins, no silence, the sound ends with the picture | The mix is level, neither sound ducks the other, nothing clicks or cuts, and the render was made from this mix and not an older one |
| Sync | Hard cuts on the beat grid, seams on beats, a scene that opens on a still against the frame before it, a beat tracker on the render, each voice line inside its scene | Picture, voice and music are on one clock, and a carried picture shows no cut |
| Progress bar | Its fill at the middle of each part against the clock; absent where it should be | The bar tells the truth |
| File | Length, codec, size, frame rate, pixel format, moov atom first, decodes cleanly, the archived copy byte for byte | It will play and upload |
| Project | Whatever the project's `checks.py` adds | The film's claims still hold |

**Whether one sound pulls the other down is measured on the finished file**, not on what the timeline
script meant to do. Every stretch of the film is so much of the voice as it is by itself plus so much of
the music as it is by itself, and least squares finds the two amounts: 0 dB means as loud as by itself.
So ducking, a sidechain, or a limiter or normaliser over the two shows as a dip wherever in the chain it
was put, also in a mix made in another tool. The gate looks at a quarter of a second at a time (a whole
second of the music where the voice is far over it, so that a line over a breakdown is not a false alarm)
and fails when either loses more than `mix.max_dip` (1 dB), naming the second. What it cannot see is what
the voice's own limiter does to the voice, because it holds the film against the voice after that limiter:
`timeline.py` prints how far it was pushed, and a person listens. What each failure asks for:

| The gate says | Do |
|---|---|
| THE MUSIC PULLS THE VOICE DOWN, or THE VOICE PULLS THE MUSIC DOWN | Take out what works on the two together. If the film names `music.level`, it has the older mix: name `music.under` |
| The music is too quiet to notice | Lower `music.under` (9 is the default). Past 14 dB the gate fails (`mix.max_margin`) |
| Integrated loudness under the window, and `timeline.py` said the mix stopped short of `mix.lufs` | The voice speaks for a small part of the film (54% in the test that landed at -15.6 LUFS), or its peaks are high. Shorten the stretches with no voice. When they are meant, set `mix.window` to `[-16, -13.5]` and say so in the README: the film plays about a dB quieter than its neighbours. Raising `mix.lufs` does nothing here |
| The music covers the words of a line | Raise `music.under` a dB or two for the whole film, or give that line a quieter part of the bed |

A finished film that was approved with the older mix keeps it: say so with `mix.max_dip` and
`mix.max_margin` in its `film.json`, not by mixing it again.

Two of these exist because a film once passed without them. A render made before the last run of
`timeline.py` holds the old mix with the old captions, consistent with each other, and every other
check passes: only the comparison with the mix on disk sees it. And the scene detector sees a soft seam only where the next scene opens on a full frame, so the gate
lists the seams it saw as cuts and the ones it could not see: look at both in `hyperframes snapshot
--review`, where each seam is five frames side by side.

A whole-film transcript sometimes mishears a word that every model hears correctly when the line is
played by itself (a line's first word after a pause, most often). Before adding the spelling to
`heard_as`, cut the line out of the render and give it to two or three models: if they all hear the
script, it is the long take; if they do not, it is the mix or the clip. The same spelling can come and
go between two renders of one mix, so accept it once it is understood rather than rendering again.

It also writes the things to look at: `watch-NN.jpg` (one frame every half second, thirty to a sheet)
and `full-<scene>.png` (one frame of every scene at full size). **The gate is not passed until every
sheet and every full-size frame of the delivered file has been looked at.** Text that runs past its
box and small grey lines do not show in a thumbnail.

## The muted test

The gate can count words. It cannot say whether the picture tells the story without them. This does:

```
python3 <skill>/scripts/muted.py renders/<file>.mp4 [--frames 6]
```

It writes one sheet a scene to `.film/muted-<cut>/sheets/`, frames in order with the captions and the bar
cropped off and no scene names, and prints the question to ask. It also writes `key.md` beside that folder:
what each scene's `motion` says, and its voice line.

1. Give the `sheets` folder and the printed question to someone who has not seen the script: a person, or a
   fresh agent. The one who built the scenes cannot take this test. Give no title, no project name and no
   key.
2. Set each answer beside the key. **A scene passes when the watcher says what `means` says**, in their own
   words. "I cannot tell" and a guess from a label are both a fail for the picture.
3. For a scene that failed, change what moves. Do not add a label to explain it.
4. Write the watcher's sentences into the README, with what was changed. Their two sentences on the whole
   film are the best check there is that the story came through.

Run it as soon as a first render exists, before the polish: a picture that says nothing is cheap to change
then. Stills show less than motion does, so a scene that fails may need more frames (`--frames 9`) before it
needs another picture.

What to expect: six of the twelve starting scenes were given to a fresh agent as stills, with no script. It
said the product gathers many services into one page, in 2 seconds where it takes 45 minutes by hand; that
some parts ran and others were replayed; that 18 of 20 were found; and that the wider use is not built yet.
It also said what it could not tell: that the 45 was an average, and what the sheet that was turned away
was. Those two are what the voice is for.

## What the gate reads from film.json

`heard_as` (accepted mishearings), `numbers` (number to source), `never_say` (forbidden wordings),
`max_words` and each cut's `wordy` (the words a scene may show), `captions.burn`,
`min_type`, `mix.min_margin`, `mix.max_margin`, `mix.max_dip`, `mix.window` and `mix.true_peak`, `captions.band`, each cut's `quiet`
(pauses that are meant) and `line_scene` (a line that lives in another scene), and `checks` (the
project's hook). `references/film-json.md` has each.

## The project's own checks

A film's claims are the project's, not this skill's. When `film.json` has `"checks": "checks.py"`,
the gate imports that file from the film folder and calls `run(ctx)`. The hook adds checks with
`ctx.check(ok, text)` and notes with `ctx.say(text)`; `ctx` also carries the film folder, the config,
the cut, the file, the words, the lines and the scenes (`references/film-json.md` lists them).

```python
# checks.py, in the film folder
import json

def run(ctx):
    report = json.loads((ctx.here / "../tests/replay-report.json").read_text())
    ctx.check(report["found_first"] == 18, f"18 found on the first search (the report says {report['found_first']})")
    ctx.check("replayed" in ctx.script, "the voice says the outage was replayed")
```

The pattern that works: a `claims.py` beside it where every claim is a row, **what the film says, the
file it comes from, what the file says now, whether they agree**, read from the file each time. The
README's table of sources is that script's output, and a claim fails the day its source changes.
Typical rows: a count from a run's log, a fact from a config file, a quoted line from a doc, an "open
question" that must still be open for a "maybe" to be honest.

## Rules for keeping the gate honest

- The lists are not there to be passed. Do not narrow `never_say` to let a new line through: reword
  the line.
- Add to `heard_as` only for a difference that really came up, never ahead of time, and never for a
  new clip: fix the clip. Say in the README which allowances were added and when. Transcripts drift
  with context: a new opening can make a model write an old clip another way.
- A number from a different run than the one on screen needs its date on screen.
- Any fix means a new render, a new run, and a new look at the sheets.

## The deeper pass

Run when the owner asks for more testing, and before handing over any cut nobody has heard. It tests
the delivered file as it is: change nothing while testing, collect everything, then decide once
whether anything needs a render.

**Start by saying how much is already known.** Most of a new version is the last version.

```
python3 <skill>/scripts/deep_frames.py renders/new.mp4 --ref renders/last.mp4 --shift 8 --from 19.5 --to 112
python3 <skill>/scripts/deep_audio.py  renders/new.mp4 --ref renders/last.mp4 --shared "0:4.5:0,19.5:112:8" --new why2,what2
python3 <skill>/scripts/deep_sync.py   renders/new.mp4 --new why2,what2
```

The example is a film that gained 8 seconds near its start. `--shift` is how many seconds later the
shared picture is in the new film, and `--from` and `--to` are where it starts and ends on the new
film's clock. `--shared` lists the stretches of shared sound as `from:to:shift`, on the new film's
clock: here the first 4.5 s unmoved, and 19.5 to 112 s that are 8 s later than they were. `--new`
names the voice lines the last film does not have. For a first film leave `--ref` out: the scripts
then measure the film against itself only. Reports go to `.film/deep/`.

| Script | Measures | Tells | Cannot tell |
|---|---|---|---|
| `deep_audio.py` section 1 | The new mix against the last, sample for sample, over the shared stretches | How many seconds are sound the owner has already heard | Whether either sounds good |
| `deep_audio.py` clips | Each new clip against the older ones: pace, level, peaks, pitch, brightness, sibilance, longest pause, sound outside the cut window | Nothing is out of family, clipped or cut off | Tone, emphasis |
| `deep_audio.py` joins | Each music join on the music alone: change of spectrum, burst over 6 kHz, where the next hits land, against the bed's own unjoined phrase starts; a spectrogram of each | No click, no step, no beat out of place | Whether the turn of the music feels right |
| `deep_sync.py` | Each clip found in the finished sound by correlation; streams, keyframes; brightness flashes | Voice and captions are on one clock, to the millisecond | |
| `deep_frames.py` | Every frame: single-frame flashes, large changes off the beat, stillness per scene; the same against the last film; the bar on every frame; each caption word's highlight against the voice | Glitches, and which oddities are old | Whether motion feels right |

Also run several local speech models (`hyperframes transcribe <wav> -e whisper --model base.en`, then
`small.en`, `medium.en`, `large-v3`) on each new clip by itself and on the whole mix. If all of them
write a line word for word over the music, its words are intelligible. A speech model's own word
times are too coarse (hundreds of milliseconds) to test sync: use `deep_sync.py` for that.

Local tools only. "As much testing as you can" does not lift limits on spend or on sending a private
film to an outside service. The one exception is a review by Gemini, which watches and listens to the
render and can catch a clipped or mispronounced word that a transcript writes correctly. It is optional,
it sends the film to Google, and it runs only on the owner's word: `references/gemini-review.md`.

## Looking, when you cannot watch

- **Strips of motion**: every frame, or every second or third, of each new animation, tiled into one
  picture (`ffmpeg -ss A -t D -i film.mp4 -vf "select='not(mod(n\,3))',scale=480:270,tile=7x6" -frames:v 1 strip.jpg`).
  A misplaced element, a blank frame or a jump shows.
- **Five frames across every cut**: two before, three after.
- **An overlay's own band, frame by frame**, around its fades: crop the band and stack the frames.
- **Spectrograms** (`showspectrumpic`) of each new clip beside an old one, and of two seconds around
  each music join: a click is a line across the picture that no drum explains.
- **Delivered frames against lossless snapshots** of the same instants (SSIM) for the encode's
  sharpness; 480p and 360p stills for small type.

## Playing the file

Play the real file in a real browser from a local page: a static server that honours byte ranges (a
browser needs them to seek), a page with a `<video>`, and read `videoWidth`, `duration`, a few seeks,
and `getVideoPlaybackQuality()` at the end. Stop the server after. Dropped frames while the machine is
busy with analysis say little about the file; say so.

## Reporting findings

Give each finding with **where**, and **whether it is new** in this cut, the same kind of thing as the
last film has, or in the published films exactly as here. Most oddities turn out to be old. Do not
render again for those; things that are new and small can ride with the next change.

Count carefully before writing a number into the report: "23 of 25 lines identical" is a claim, and
the measurement may say 20 identical, 3 different by rounding, 2 off by one sample.

## What stays for a person

How the new lines are said, whether a turn of the music feels right, whether a dense stretch feels
rushed. Make it short for them: cut a reel of only the stretches with new sound, with its audio taken
from the mix before encoding, and name the seconds to listen at.
