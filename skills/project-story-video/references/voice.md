# The voice: a stock voice, or the owner's own

A film's voice is one clip per line, each with the time of every character, because captions and
cues are all cut to those times. Any voice that can give that works with these scripts.
This page is about choosing one, and about the request that comes sooner or later: "can it be in my
own voice", "it should sound like me".

Provider facts here were read on 2026-12-05 and 2026-12-07 and move fast: read the provider's pages
again before relying on one. What was measured is marked as measured, and what is a guess as a guess.

## Contents

- [Three ways to voice a film](#three-ways-to-voice-a-film)
- [Which voice, in order](#which-voice-in-order)
- [The pattern: a clone on v4, a clean script, then the tempo](#the-pattern-a-clone-on-v4-a-clean-script-then-the-tempo)
- [What the passion test found](#what-the-passion-test-found)
- [The first pattern: pace from the settings](#the-first-pattern-pace-from-the-settings)
- [Where the voice id lives](#where-the-voice-id-lives)
- [The listening test](#the-listening-test)
- [What one test found](#what-one-test-found)
- [What the first whole film found](#what-the-first-whole-film-found)
- [What a second film found: a part in one request](#what-a-second-film-found-a-part-in-one-request)
- [Voicing a film by part](#voicing-a-film-by-part)
- [What a whole film voiced by part found](#what-a-whole-film-voiced-by-part-found)
- [Not tested yet](#not-tested-yet)
- [Models and clones, as read on 2026-12-05](#models-and-clones-as-read-on-2026-12-05)
- [Remaking a finished film in the owner's voice](#remaking-a-finished-film-in-the-owners-voice)
- [What stays for a person](#what-stays-for-a-person)

## Three ways to voice a film

| Way | What it takes | What the film gets | With these scripts |
|---|---|---|---|
| A stock voice | A voice id | A steady narrator who is nobody in particular | `vo.py` as it is |
| The owner's cloned voice reads the script | A clone the owner made of their own voice, on their own account | Their sound. Pace and delivery come from the settings | `vo.py` as it is: only the `voice` block changes. `vo.py --parts` when its lines come back like different takes |
| The owner's own recording, as it is or re-voiced by their clone (a voice changer) | A take of them reading the script, again every time a line changes | Their real rhythm, accent and breaths | Not built. A recording has no word times: it needs an alignment step that writes the same `<id>.json` as `vo.py`, and one clip per line |

Take the second when the owner wants to sound like themselves and still wants the script to stay text
that can be reworded. Take the third only when they will record again for every change.

The clone, the plan it needs and anything bought are the owner's: say what to click, and let them do
it. A cloned voice is a person's voice. Use it only for that person, on their word.

## Which voice, in order

One owner heard the same film voiced each of these ways, whole, and ranked them on 2026-12-07. Start
at the top and go down only when the one above is not there.

| Rank | Voice | Model and settings | The owner |
|---|---|---|---|
| 1 | Their professional clone (trained on two hours of them) | `eleven_v4`, no tags, `tempo` 1.2 | "this is better" than 2 |
| 2 | Their instant clone | `eleven_v4`, no tags, `tempo` 1.15 | "way better" than 3; fine when there is no professional clone |
| 3 | Their instant clone | `eleven_multilingual_v2`, steady settings, speed 1.12 | "too flat ... no passion": not usable |
| never | Either clone with `[excited]` or other emotion tags | `eleven_v3` or `eleven_v4` | "That's not excited. That's screaming." |

A professional clone needs a paid plan, half an hour of the owner's speech at the very least (two
hours were used), a verification only they can do, and a few hours of training. Offer it once the
owner cares how the voice sounds; until it is trained, the instant clone on v4 is the voice to use.

## The pattern: a clone on v4, a clean script, then the tempo

1. **The clone learns the mood of its sample.** Give it the owner talking the way they present,
   with energy: a talk, a launch video, not a calm walkthrough. The flat instant clone above was
   made from a calm demo recording, which a model reviewing it rated 4 of 10 for passion. An
   instant clone takes one to two minutes (more can hurt); a professional clone takes as much as
   the owner has.
2. **Write the script as the film needs it**: plain sentences, one per line, with none of the
   owner's fillers written in (see the first pattern below for why).
3. **The `voice` block:**

   ```json
   "voice": {
     "voice_name": "the owner's professional clone",
     "model": "eleven_v4",
     "settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0, "use_speaker_boost": true},
     "tempo": 1.15,
     "lead_in": "All right."
   }
   ```

   No tags and no style: the liveliness comes from the model. `eleven_v4` (and `eleven_v3`) ignore
   `speed`: measured, 1.12 to 1.3 came back the same length. So `vo.py` speeds every clip and part
   up afterwards by `tempo` with ffmpeg's `atempo`, which keeps the pitch, divides the character
   times by it and keeps the provider's sound in `audio/raw/`, so another tempo costs no request.
4. **Pick the tempo by ear, then match it by measure.** Make one passage at three tempos (1.10,
   1.15 and 1.25 were tried) from one raw request and let the owner choose: 1.15 here. At 1.25 a
   speech model misheard a word. A second clone of the same person read the same script about 5%
   slower, so it got 1.2, which gave the same seconds of speech for the whole script (131 against
   130). Keep the pace the owner chose, not the number.
5. **Voice it by part with a lead-in** ("Voicing a film by part" below). On v4 the lead-in ran into
   the first line more often: three of ten parts had no pause to cut at. A longer lead-in ("Okay,
   here is the next part.") gave the pause back.
6. **Respell for the voice where it says a word wrong**, as below: both clones on v4 said "live"
   (as in "five") like "give" until it was sent as "lyve".
7. **Pauses belong to the timeline, not to the text**, as in the first pattern.

## What the passion test found

On 2026-12-07, after the owner and a friend called the films "too flat", the same opening passage
was made several ways in the instant clone, leveled, measured and sent to the owner. Measured with
Praat (`parselmouth`): the pitch range in semitones (5th to 95th percentile of the voiced frames),
the mean pitch, and syllables a second. Likeness: the cosine of a speaker embedding (`resemblyzer`)
against a recording of the owner that neither clone was trained on.

| Take | Pitch range | Mean pitch | Likeness | The owner |
|---|---|---|---|---|
| The owner, real talks | 9 to 12.6 st | 115 to 122 Hz | 0.93 (the control) | |
| Instant clone, `eleven_multilingual_v2` (the flat films) | 7.5 to 8.4 st | | | "no passion" |
| Instant clone, `eleven_v3` with `[excited]` | 12.3 st | 129 Hz | 0.80 | lively, but about 40% slower |
| Instant clone, `eleven_v4` with `[excited]` | | about 163 Hz | | "screaming" |
| Instant clone, `eleven_v4`, no tags | 12.8 to 13.3 st | 128 Hz | 0.81 to 0.83 | chosen, at 1.15x |
| Professional clone, `eleven_v4`, no tags | 13.1 to 13.6 st | 131 Hz | 0.85 | "better", at 1.2x |
| Professional clone, `eleven_v3` with `[excited]` | 16.6 st | 177 Hz | 0.83 | shouting, by a model's review |

- **Passion, for this owner, was pitch moving at their own register and a quick pace**, never
  louder or higher. A tag that raised the mean pitch by several semitones was heard as shouting,
  however lively the range. Measure against the owner's own recordings, not against earlier takes.
- **A professional clone trains per model.** It was fine-tuned for every `eleven_v4` variant first;
  `eleven_multilingual_v2`, flash and turbo came later; `eleven_v3` got no training at all.
- **A model's review of the sound** (`references/gemini-review.md`) agreed with the owner on the
  shouting, and on the passage alone preferred a take the owner did not.
  About half of its specific claims (a mispronounced word, a beat out of sync) did not hold in a
  blind A/B. Use it to find places to listen, and the owner's ear to decide.

## The first pattern: pace from the settings

Now third in the order above: on a whole film it was heard as flat. Kept because the tests below
were run with it, and the script and the pauses still apply.

This is what an owner first chose by ear in a short listening test (below), before a whole film in it was heard.

1. **The owner makes an instant clone** from one or two minutes of clean speech in the way they talk
   when they present. More is not better: the provider says over about three minutes can hurt.
2. **Write the script as the film needs it**: plain sentences, one per line, as for any voice. Do not
   write the owner's habits in. A script with their own fillers written in ("right?", "all right,
   cool") was heard by them as tics. With the fillers out, they liked the plain script and the chatty
   one equally, so the likeness was in the voice and the pace, not in the words. The plain script
   was also a fifth shorter in characters for the same content, which is a fifth less spend and
   several seconds of film back.
3. **Take the likeness from the settings.** The `voice` block that was chosen:

   ```json
   "voice": {
     "voice_name": "the owner's instant clone",
     "model": "eleven_multilingual_v2",
     "settings": {"stability": 0.35, "similarity_boost": 0.9, "style": 0.2,
                  "use_speaker_boost": true, "speed": 1.12}
   }
   ```

   Lower stability lets the delivery move, higher similarity holds it to the sample, and the speed is
   raised toward the owner's own pace. These were changed together and judged as one bundle: the test
   does not say which of them did the work. Start from the bundle and change one thing at a time.
4. **Measure the owner's pace before choosing a speed**: words divided by speaking time in a
   transcript of them talking (a talk, a narrated recording). The owner in the test talks at about 3
   words a second. Their clone read at 3.0 with the default settings and at 3.3 with these, and they
   chose the faster one by ear.
5. **Pauses belong to the timeline, not to the text.** "More pause, more think" is the air between
   lines: each line's start in the cut's `at`, and `quiet` for a pause that is meant to be long. Tags
   and ellipses written into a line change the clip, cost characters, and on the newer model come
   back inside the character timings (see below), where the captions would show them.

## Where the voice id lives

`film.json` and a project's own video skill are often in git, and a cloned voice's id should not be
in a public repo. So with no real `voice_id` in `film.json`, `vo.py` takes the voice from
`ELEVENLABS_VOICE_ID`, found the same way as the key: the environment, or a `.env` in the film folder
or one of the four folders above it. `film.json` then keeps `voice_name` and the settings, and the
README names the voice by that name.

A real `voice_id` in `film.json` always wins, so an older film beside the same `.env` keeps its own
voice. `python3 eleven.py` says where the key and the voice id were found, and prints neither.

## The listening test

Do this before a film line is voiced whenever the voice is new to the owner. An agent cannot hear, so
the test is built for the owner's ear and kept honest by measurement.

1. **Three or four lines of the real script**, 30 to 40 seconds in all: `voice.sample_lines`. Long
   enough to hear pace, short enough to hear six times.
2. **One candidate per thing to try**, each changing as little as possible from another:

   ```json
   "candidates": {
     "default":   {"settings": {"stability": 0.5, "similarity_boost": 0.75}},
     "own-fast":  {"settings": {"stability": 0.35, "similarity_boost": 0.9, "style": 0.2,
                                "use_speaker_boost": true, "speed": 1.12}},
     "new-model": {"model": "eleven_v4", "settings": {"stability": 0.5, "similarity_boost": 0.75}},
     "v4-faster": {"model": "eleven_v4", "settings": {"stability": 0.5, "similarity_boost": 0.75}, "tempo": 1.15}
   }
   ```

   A candidate is a voice id, or an object with any of `voice_id`, `model`, `settings` and `tempo`: what it
   leaves out is the film's. `python3 vo.py --sample own-fast` writes
   `audio/samples/own-fast-<line id>.mp3` and its timings; `--dry-run` lists them first.
3. **Level every clip to the same loudness** before anyone listens, or the loudest one wins:
   `ffmpeg -i in.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 -ac 1 -b:a 192k out.mp3`. Join a
   candidate's lines into one file if the owner listens on a phone.
4. **Transcribe each clip and read it against its text** (`hyperframes transcribe`). This proves the
   words. It does not prove that no "um" was added (speech models drop them), and it says nothing
   about the sound. Measure the pace (words over seconds) and the pauses
   (`ffmpeg -af silencedetect=noise=-35dB:d=0.3`) so there are numbers beside the owner's words.
5. **Send the files, one line each on what changed, and ask one question**: which one sounds like
   you? Then change one thing from their pick and ask again. Two rounds were enough.
6. **Write down** the pick, the owner's words, the settings, and what was not tested.

To compare ways of writing the script (plain against chatty), sample the same candidate over two
versions of the lines. Keep the versions out of the film's `lines.json` once the choice is made.

## What one test found

One owner, one instant clone, one passage of about 35 seconds, each clip made in a single request,
on 2026-12-05. Six clips over two rounds.

| Clip | Script | Model and settings | Words a second | Pauses of 0.3 s or more | The owner |
|---|---|---|---|---|---|
| 1 | plain | multilingual v2, stability 0.5, similarity 0.75 | 3.0 | 8, longest 0.5 s | not chosen |
| 2 | plain | v4, same two settings | 2.9 | 8, longest 0.6 s | second choice |
| 3 | chatty, with pause tags | v4, 0.35 and 0.9 | 2.8 | 12, longest 1.0 s | not chosen |
| 4 | chatty | multilingual v2, 0.35, 0.9, style 0.2, speed 1.12 | 3.2 | 2 | "sounds like me", but not the fillers |
| 5 | clip 4 with the fillers out | as clip 4 | 3.4 | 3 | liked equally with 6 |
| 6 | plain | as clip 4 | 3.3 | 3 | liked equally with 5, and chosen |

- Clip 6 was chosen because it is the script a film already has: fewer characters, clean captions,
  one version of the words to keep.
- Measured: the timestamps endpoint works with `eleven_v4` and returns character timings, with the
  characters of any tag among them. A `[pauses]` tag sat beside about a second of silence and
  `[exhales]` took 0.8 s. No tag was read aloud.
- Measured: both models charged about 0.4 credits a character on the account used. Count a film's
  spend as its script's characters times the rate the account is charged, times the passes you expect.

## What the first whole film found

One film of 31 lines was remade with the pattern above (style raised to 0.45 by the owner's ear),
one request per line, on 2026-12-05. Measured, not heard:

- **Lines come back like different takes.** At stability 0.35 the same settings gave lines from 1.8
  to 4.9 words a second and clips up to 7 dB apart in level. Stability 0.5 on a sample did not
  narrow either. The single request of the listening test hid this.
- **Count on takes.** Nearly half of the lines needed a second take and a few needed four or
  more: extra words, a pause of a second inside a phrase, a short name of letters swallowed (three
  letters said in 0.2 s and heard by two speech models as two). Budget the script's characters
  about twice, tell the owner so before the pass, and keep every take: `audio/takes/<id>/t<n>.mp3`
  with its timings, and a note of which take the film uses (`unscripted.py --takes` lists a line's
  takes and says which one its clip is).
- **Judge a take by numbers before anyone listens**: its transcript against the text, its pace
  (keep the film's lines within about 2.6 to 4.1 words a second), the longest gap between two
  words, the time over each short name, and the next item. `unscripted.py` measures the sound in
  the gaps and the next item.
- **A clip can carry a sound after its last word.** Six of the film's 31 clips had a silence of 0.2 to 0.4 s
  after the line and then a burst as loud as the speech, to the end of the file. The character
  timings count it as part of the last word, so nothing flags it, and in the mix it sounded to a
  speech model like extra words. Find it by the clip's own level: a silence of 0.2 s or more that
  starts after the last word has begun, with sound after it. Put the second where the silence
  starts in `voice.ends` and `timeline.py` leaves the rest out. `unscripted.py` looks for this and
  names the second. Run later over this film's clips it found those six, each within 0.06 s of the
  second picked by hand, and nothing in the 31 clips of the stock voice the film had before.
- **A pause can hide an "uh".** A transcript of a whole clip reads clean, because speech models
  drop fillers. Cut out each word that takes much longer than its letters need (0.7 s or more to
  the next word), with the word before and the word after, and ask two speech models what is said
  in that piece: one take turned out to say "So, uh, contributing", and another had a stumble on
  "who". Do this for every take before choosing, not after the render; a watch of the sheets is
  what found it here, as a scene that held only its title for three seconds.
- **Level the lines.** `"level_lines": true` in the `voice` block brings every line to the level of
  the middle one in the mix. Without it the lines sat up to 6 dB apart.
- **Transcribe the voice by itself.** A transcript of the finished mix heard words that were not
  said, where the voice paused over music. The voice stem (`timeline.py --stems`) through two
  speech models is the cleaner witness; accept a difference in `heard_as` only when the stem does
  not have it.
- **The film gets quieter on the meter.** A faster voice speaks for less of the film, so the same
  `mix.lufs` landed lower after the limiter (0.9 dB here). `timeline.py` now works towards the target
  after its limiters and says when it stops short of it; in the older mix (`music.level`), raise the
  target until the result is back in the gate's window.
- **Captions go by faster.** At 3.2 words a second a caption of one line is said in under three
  seconds, so two captions of 1.5 s each do not fit a long clause. `captions.min_show` of 1.0 was
  what this pace allowed.
- **Leveling a short clip**: the one-line `loudnorm` in the listening test does not reach its
  target on a clip of a few seconds. Measure the clip, apply the difference as plain gain, and put
  one limiter over the joined file.
- **Cut the scenes to the voice.** The earlier voice spoke for 175 s of 196, this one for 130 s. The
  first cut kept every scene's length and the music's order, with each line starting a little later
  in its scene. The owner watched it against the older film and found it worse: more pauses, and
  picture and sound less tightly timed. The second cut gave each scene the length its line needs in
  this voice (the line, a lead of 0.15 to 0.5 s and about half a second after it, on the beat grid)
  and came out 31 s shorter, with under a second between lines at the median. Do that from the
  start when the new voice says the script more than a tenth faster.
- **Then the music has to be laid out again.** Sections of the bed join on its phrase boundaries, so
  a drop can only fall on a multiple of the phrase length. Choose the scene lengths of each part so
  that the word a drop belongs to starts on one, and give back within the part whatever one scene
  takes. `bed.py` shows the bed's shape; fewer, longer sections mean fewer joins.
- **Where a scene's picture has its own clock** (a recording), keep the picture and move the line,
  or cut the recording's shots to the words; do not leave words and picture to drift apart.
- **A line can be edited instead of voiced again.** Cutting words off the front of a clip costs
  nothing: cut in the silence between two words, drop those characters from the timings and shift
  the rest. Keep the edit beside the takes and say in the README that it is not a take.

## What a second film found: a part in one request

A second film (25 lines, 214 s, a new script, the same owner, the pattern's settings as written
above) was voiced three ways the same day. Measured, not heard:

| Take | How | Sound the script did not ask for | What else |
|---|---|---|---|
| 1 | One request per line, neighbours as text (`vo.py`) | 5.3 s in 7 lines | A speech model heard added words in four lines |
| 2 | One request per part of the film (five requests), cut into lines | 1.7 s in 4 lines | Three of 20 boundaries had no pause to cut at |
| 3 | One request per line, each given the ids of the three requests before it | 5.5 s in 9 lines | Two lines had a stray word; said again, both came back clean |

- **A part in one request is the cleanest, and cannot give every line.** Send the part as one text
  with a blank line between its lines, and cut the audio at the quietest moment by each boundary
  (the character times say where to look), with a few milliseconds of fade. The voice ran a
  question straight into the line after it, and two sentences that belong together into each
  other: one line lost its last word to the cut. Take those lines from another take.
  `vo.py --parts` is this, and it does not cut where there is no pause (next section).
- **Measure the sound between words.** A clone at this stability holds an "and", hesitates or adds
  a word, and a transcript drops most of it. The measure: a gap between two words, by the
  provider's own character times, of 0.4 s or more in which 0.3 s is louder than about -33 dB. The
  line where it was largest (1.6 s) was the line where the transcript did show added words.
  `unscripted.py` is this measure.
- **The provider's request stitching** (`previous_request_ids`, at most three, read from each
  response's `request-id` header) keeps one clip per line and was no cleaner than plain requests.
  Two of its twelve clips in the film had the burst after the last word described above. It is
  not in `vo.py`. By these numbers, what it gave that film was one more take of each line, and
  saying a line again with `vo.py` gives that with no request ids to keep.
- **Pick per line, then level.** The film took each line from the take with the least such sound
  and a clean cut: twelve from the parts, twelve stitched, one plain. The picked clips sat 4 dB
  apart before leveling.
- **Pace by line does not tell takes apart.** It ran from about 3.4 to 6.3 syllables a second in
  every take, the one-request take included: it follows the words (numbers and names are slow).

Whether lines from two takes sound like one reading is for the owner's ear.

## Voicing a film by part

For a cloned voice whose lines come back like different takes. A stock voice does not need it.

1. **Name the parts** in the `voice` block of `film.json`, each part's lines in the script's order:
   `"parts": {"idea": ["hook", "why", "what"], "demo": ["ask", "search", "answer"]}`. The parts of
   the progress bar are a start. The parts that were measured had two to eight lines, 211 to 850
   characters, and came back 11 to 48 s long.
2. **`vo.py --parts --dry-run`** lists the requests and their characters and calls nothing.
   **`vo.py --parts`** makes them: one request per part, its lines as one text with a blank line
   between them. What comes back is kept as it is, `audio/parts/<part>/t<n>.mp3` with its timings.
3. **Each part is cut into its lines** at the quietest 30 ms between two lines, never before the
   end of a line's last letter by the character times. Every cut is printed: its second, and how
   far under the part's speech the sound is there. A line becomes a take,
   `audio/takes/<id>/t<n>.mp3` with its timings on the clip's own clock, and the line's clip in
   `audio/vo` when it has none. A clip that is there is left alone.
4. **Where there is no pause, nothing is cut.** Less than 25 dB under the speech means the voice ran
   one line into the next: neither line is written, and both are named. From 25 to 31 dB the cut
   is made and called thin: listen to that end and that start.
5. **`vo.py` without `--parts` then says every line that has no clip**, one request each, with its
   neighbours as text.
6. **Measure, then pick per line.** `unscripted.py --takes` lists each line's clip and takes with
   the sound the script does not have, between two words and after the last one, and says which
   take the clip is. A take is put in use by copying its two files over the clip's in `audio/vo`.
   For one more take of a part, `vo.py --parts --again <part>`. For one more of a line, move its
   clip's two files into `audio/takes/<id>/` under the next number and run `vo.py`.
7. **Level the lines** (`"level_lines": true`), because clips from different requests sit at
   different levels, and put the second `unscripted.py` names for a sound after a last word in
   `voice.ends`.
8. **Then as for any voice**: a transcript of every clip, and two speech models over each long gap.

`vo.py --parts --recut` cuts the takes that are there once more and calls nothing: to see the cuts
again, or after the script changed (a line whose words changed after its take is not cut).
`audio/parts/<part>/t<n>.cut.json` keeps every cut and which take each line became.

What this rests on: the second film's five saved parts, cut again with no new request. Of the 20
boundaries it cut 16, one of them thin at 26 dB under the speech and the others at 34 to 55 dB. It
refused four, at 8, 11, 14 and 22 dB, where that film had counted three with no pause (its notes
do not say which three). The 17 lines it wrote were byte for byte that film's own cut of them, and
the eight it refused were lines that film took from another take. So the two thresholds, 25 and
31 dB, are fitted to 20 boundaries of one voice: read the printed numbers, not only the verdict.

Over the same three takes `unscripted.py` reads 5.5 s between words in 7 lines, 2.1 s in 5 and
5.5 s in 9. That is a little more than the table above, because that film's own tool timed one
space or one mark of punctuation at a time and this one times the whole gap between two words. It
found a sound after the last word in one clip of the first take, none of the second and two of
the third. A finding is a place to listen at, not a verdict. The time the provider gives a comma
or a full stop may hold the end of the word before it, which this measure would count as sound in
the gap: a guess, not checked.

## What a whole film voiced by part found

The first whole film (31 lines, a clone at stability 0.35) was voiced again with `vo.py --parts`
against the provider, after its owner heard the per-line clips as choppy ("I was about to say
something, it's immediately over"): 17 of its 31 clips had ended while the voice was still sounding.
Measured, then cut and rendered; not yet heard by the owner:

- **Choose the tone on one part, by ear, in small steps.** Five clips of the film's opening part,
  the same text and settings but `style` at 0.45, 0.6, 0.75, 0.875 and 1.0, each leveled to the
  same loudness. The owner asked for "passionate and excited, not overly excited ... a nudge
  higher" and picked 0.75 after hearing all five. Higher style added words the script does not
  have ("you know", "once"), ran two lines together and slowed the pace from 3.1 to 2.6 words a
  second. Only the owner can hear which level sounds like them.
- **Part takes cut cleanly where there was a pause, and only there.** Two passes over nine parts
  gave every line at least one take except where two lines ran together in both passes (no pause
  25 dB under the speech, four places). Those lines were voiced alone, a part of one line each:
  a single line with no neighbours ends like a sentence. A line cut from a THIN boundary (25 to
  31 dB) can start or end on the next line's sound: measure the level of the clip's first and last
  50 ms against its speech and prefer the take whose edges are quiet.
- **Check every word that takes far longer than its letters, before choosing.** Both speech models
  called five of the takes clean on the whole clip, and the piece check (cut out the long word with
  its neighbours, ask two models what is in it) heard "Um, but", "It's a, it's a", "uh, uh", a
  repeated word and "yet in a test" in them. One more line came back with a three-letter name
  swallowed in every take of the first passes. In all, 15 of 31 lines needed a take of their own
  after the two passes of the film: budget the script's characters about three times.
- **The voice by itself decides `heard_as`.** A transcript of the finished mix heard words that the
  voice stem, cut into a few seconds around the place and put through two models, does not have
  ("Scan" as "find" and "open", a word said twice, "under" as "after"). Only those go into
  `heard_as`. A sound the stem does have (a breath after a word that both models heard as "I") is
  cut out of the clip instead: silence it with a short fade, and transcribe the piece again. The
  first silence here ended 0.1 s too late and took the soft "s" of the next word.
- **A slower voice moves a drop by a whole phrase.** The voice at the chosen level needed about 4 s
  more before the first drop. Sections of the bed join on 8 s phrases, so the film grew by 8 s and
  every drop moved 8 s later; the other 4 s had to go somewhere. Put spare time where the picture
  answers the voice: cut about half a second after a line ends (on the beat grid) and let the next
  line start up to 0.8 s into its scene, rather than holding the end of a scene. A take that reads
  well and is slower is also spare time well spent. Measure the gaps between lines against the
  earlier cut and say the number: here 1.21 s at the median against 0.83 s.
- **Move each scene's cues with its words.** A cue between two words keeps its place between them
  (linear between their starts in the old voice and the new); a cue before the first word stays
  where it is in the scene; one after the last word keeps its distance from it. Then set by hand
  the scenes whose picture has its own clock (the music's beats, a cut on a word inside footage,
  an end card on the last hit), and every hard cut back onto the beat grid.
- **Listen for fillers before choosing a take.** Speech models drop "um" and "uh" from a plain
  transcript, so a clean transcript does not mean a clean take. Run whisper.cpp (`whisper-cli`) on
  each take with a prompt full of fillers (for example `--prompt "Um, so, uh, I mean, um."`), which
  makes it write them down. Trust a filler it finds between two words only when two models agree.
  Ignore one at the very start of a take, because the prompt makes the model put a token there in
  almost every take. Choose a take without a filler between words. If none is clean, silence the
  filler in place with a short fade, cutting between the quiet points either side (taken from the
  provider's letter times and the sound's own level, not the model's word times). Then check that
  the next word's first sound is still there. If the filler runs straight into a word, voice the
  line again by itself.

- **Expressive settings put an "ah" at the start of every request, and fillers inside it.** A clone at
  style 0.75 and stability 0.35, voiced by part, opened 14 of 26 requests with a voiced "ah" glued to the
  first word (visible as voicing before a word that starts with "s", "th" or "f"); none of the five lines
  cut from inside a request had one. The owner heard them "every sentence or so". The provider's own
  guidance is style 0 ("can lead to ... the addition of extra sounds") and stability about 0.5. On the
  same passage: 3 to 5 fillers at 0.75 / 0.35, 1 at 0.3 / 0.5, none at 0 / 0.5 with similarity 0.75,
  and the owner chose that last one by ear. `"voice.lead_in"` (for example "All right.") is said first in
  every part's request and cut off: it takes the opening "ah". Where it runs into the first line with no
  pause, `vo.py --parts` leaves that line uncut: voice the part again.
- **After any lead-in cut, check the first word.** Its first letters must have a length above zero in the
  clip's character times, and the clip must not open at full level. A cut that took the start of the first
  word still transcribes as the whole word, from context. Found by a review that listened to the render
  (`references/gemini-review.md`).
- **A word the voice says wrong can be respelled for the voice only.** Change the spelling only in the text
  sent to the provider ("lyve" for the "live" that rhymes with "five", hyphenated letters for an acronym
  read as a word): move the line's clip aside, respell the word in `audio/lines.json`, voice the line,
  and put the script's spelling back. Then set the letters in the clip's JSON (`characters`) back to the
  script's spelling, so the captions do not change. With the same number of letters, put them back one
  for one; where hyphens were added, drop them and keep the first start and the last end.

## Not tested yet

- **Raising stability for a whole film.** It changes the sound the owner picked by ear, so it is
  theirs to choose, with a new listening test.
- **The newer model one line at a time.** `eleven_v4` was voiced by part (`vo.py --parts`), with no
  tags. `previous_text` and `next_text`, and captions from timings that carry tags, were not tried with it.
- **A professional clone on `eleven_multilingual_v2`** once its training for that model is done.
- **The owner's own recording**, plain or re-voiced.

## Models and clones, as read on 2026-12-05

- **`eleven_multilingual_v2`** has the `speed` setting (0.7 to 1.2), `style` and speaker boost, and
  is the provider's steady choice for long text. The pattern uses it because pace is a setting.
- **`eleven_v4`** is the newer family. The provider says clones keep "timbre, cadence, and delivery"
  better on it. It takes only stability and similarity: no speed, no style, no SSML. Pace and pauses
  come from punctuation, ellipses, capitals and audio tags in square brackets. Measured on
  2026-12-07: `speed` from 1.12 to 1.3 gave clips of the same length on v3 and v4, so the pace is
  set afterwards with `voice.tempo`. Emotion tags raised a clone's pitch by several semitones.
- **An instant clone** is the sample steering the model at the moment of speaking, with no training.
  It carries the sample's sound and some of its pace, and may drift from an uncommon accent toward
  the model's average speaker.
- **A professional clone** is a model trained on the owner (30 minutes of audio at the least, hours
  at best, a higher plan, and a verification step only the owner can do). On the newer model it has
  a setting for how much of the owner's accent and manner comes through. It is fine-tuned model by
  model: one trained on 2026-12-07 was ready on every `eleven_v4` variant first, later on
  `eleven_multilingual_v2`, flash and turbo, and was not trained for `eleven_v3` at all. It is the
  first choice in the order above once the owner has one.
- **A voice changer** (speech to speech) re-voices a recording and keeps the speaker's cadence,
  accent and breaths. It is charged by the minute, takes files up to five minutes, and returns no
  timings.
- **Forced alignment** turns audio and its text into word and character times: what the third way
  in the table at the top would need.

Read again before relying on any of it: https://elevenlabs.io/docs/overview/models,
https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning,
https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/professional-voice-cloning,
https://elevenlabs.io/docs/eleven-creative/playground/voice-changer,
https://elevenlabs.io/docs/overview/capabilities/forced-alignment and https://elevenlabs.io/pricing.

## Remaking a finished film in the owner's voice

A new voice changes every clip, so every word time, caption and cue changes with it. That makes it a
new film, not a cut of the old one. This order follows `versions.md`; the section above has what the first
film remade this way found.

1. **A new folder.** Copy the newest film's folder (its `film.json`, `audio/lines.json`, scenes,
   footage and music) and leave `audio/vo/` behind. The line ids can stay, because the old clips
   stay in the old folder. The older film and its published files are not touched: hash them before
   and after.
2. **Set the `voice` block** to the pattern above (`eleven_v4` and a `tempo`), with the id in
   `ELEVENLABS_VOICE_ID` if the config is in git.
3. **Three lines first.** `vo.py --sample` with the film's hardest lines, leveled, to the owner.
   Voice the rest only after they have heard them: `vo.py --dry-run` counts the clips, and
   "Voicing a film by part" is the way to voice them when lines come back like different takes.
4. **Transcribe and read every clip.** A new voice mishears differently: `heard_as` gets only the
   differences that come up.
5. **Lay the film out again.** Keep the scenes and their order, but not their lengths, when the new
   voice is more than about a tenth faster or slower: give each scene the length its line needs,
   and lay the music out again so its turns still fall on their words ("What the first whole film
   found" has how). A film whose lines merely still fit their old scenes has more pauses than the
   one it came from, and its owner will see it. Set each line's start in `at`, a tenth of a second
   or more into its scene, and run `timeline.py`.
6. **Take every cue again** from the new word times, in every scene. A cue left from the old voice
   puts text on the wrong word and nothing fails loudly: the deeper pass is what finds it.
7. **Render, gate, deeper pass**, as for any film, with `deep_audio.py --new` over every line.
   Against the last film the picture should match wherever no cue moved. "What the first whole
   film found" lists what came up the first time this was done.
8. **Hand over** with the seconds to listen at, and upload only on the owner's word.

## What stays for a person

Whether it sounds like them. Everything here narrows that to a few clips and a few seconds; none of
it replaces the owner listening. Say so in the README and in the hand-over.
