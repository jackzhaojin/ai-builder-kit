# The voice: a stock voice, or the owner's own

A film's voice is one clip per line, each with the time of every character, because captions, cues and
the music's ducking are all cut to those times. Any voice that can give that works with these scripts.
This page is about choosing one, and about the request that comes sooner or later: "can it be in my
own voice", "it should sound like me".

Provider facts here were read on 2026-12-05 and move fast: read the provider's pages again before
relying on one. What was measured is marked as measured, and what is a guess as a guess.

## Contents

- [Three ways to voice a film](#three-ways-to-voice-a-film)
- [The pattern: a clone, a clean script, pace from the settings](#the-pattern-a-clone-a-clean-script-pace-from-the-settings)
- [Where the voice id lives](#where-the-voice-id-lives)
- [The listening test](#the-listening-test)
- [What one test found](#what-one-test-found)
- [Not tested yet](#not-tested-yet)
- [Models and clones, as read on 2026-12-05](#models-and-clones-as-read-on-2026-12-05)
- [Remaking a finished film in the owner's voice](#remaking-a-finished-film-in-the-owners-voice)
- [What stays for a person](#what-stays-for-a-person)

## Three ways to voice a film

| Way | What it takes | What the film gets | With these scripts |
|---|---|---|---|
| A stock voice | A voice id | A steady narrator who is nobody in particular | `vo.py` as it is |
| The owner's cloned voice reads the script | A clone the owner made of their own voice, on their own account | Their sound. Pace and delivery come from the settings | `vo.py` as it is: only the `voice` block changes |
| The owner's own recording, as it is or re-voiced by their clone (a voice changer) | A take of them reading the script, again every time a line changes | Their real rhythm, accent and breaths | Not built. A recording has no word times: it needs an alignment step that writes the same `<id>.json` as `vo.py`, and one clip per line |

Take the second when the owner wants to sound like themselves and still wants the script to stay text
that can be reworded. Take the third only when they will record again for every change.

The clone, the plan it needs and anything bought are the owner's: say what to click, and let them do
it. A cloned voice is a person's voice. Use it only for that person, on their word.

## The pattern: a clone, a clean script, pace from the settings

This is what an owner chose by ear in a listening test (below), and the place to start for the next one.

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
     "new-model": {"model": "eleven_v4", "settings": {"stability": 0.5, "similarity_boost": 0.75}}
   }
   ```

   A candidate is a voice id, or an object with any of `voice_id`, `model` and `settings`: what it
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

## Not tested yet

- **One request per line.** The test voiced 35 seconds in one request; a film is one request per
  line, with its neighbours as context. At stability 0.35 the lines may differ from one to the next
  the way takes do. A guess, not a finding: if they do, raise stability a step, and compare the
  clips as numbers with `deep_audio.py --new`.
- **A whole film at this pace.** `plan.py` estimates a line with no clip at 2.9 words a second, so a
  clone at speed 1.12 ends its lines early and leaves air. That is the pause most owners ask for,
  but look at any scene that now idles after its line.
- **The newer model in the pipeline.** `previous_text` and `next_text`, and captions from timings
  that carry tags, were not tried with `eleven_v4`.
- **The owner's own recording**, plain or re-voiced.

## Models and clones, as read on 2026-12-05

- **`eleven_multilingual_v2`** has the `speed` setting (0.7 to 1.2), `style` and speaker boost, and
  is the provider's steady choice for long text. The pattern uses it because pace is a setting.
- **`eleven_v4`** is the newer family. The provider says clones keep "timbre, cadence, and delivery"
  better on it. It takes only stability and similarity: no speed, no style, no SSML. Pace and pauses
  come from punctuation, ellipses, capitals and audio tags in square brackets. If an owner picks it,
  the pace can only be moved through the script.
- **An instant clone** is the sample steering the model at the moment of speaking, with no training.
  It carries the sample's sound and some of its pace, and may drift from an uncommon accent toward
  the model's average speaker.
- **A professional clone** is a model trained on the owner (30 minutes of audio at the least, hours
  at best, a higher plan, and a verification step only the owner can do). On the newer model it has
  a setting for how much of the owner's accent and manner comes through. It is the next step when an
  instant clone does not sound like them at any setting.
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
new film, not a cut of the old one. This order follows `versions.md`; no film had been remade this
way when it was written.

1. **A new folder.** Copy the newest film's folder (its `film.json`, `audio/lines.json`, scenes,
   footage and music) and leave `audio/vo/` behind. The line ids can stay, because the old clips
   stay in the old folder. The older film and its published files are not touched: hash them before
   and after.
2. **Set the `voice` block** to the pattern above, with the id in `ELEVENLABS_VOICE_ID` if the
   config is in git.
3. **Three lines first.** `vo.py --sample` with the film's hardest lines, leveled, to the owner.
   Voice the rest only after they have heard them: `vo.py --dry-run` counts the clips.
4. **Transcribe and read every clip.** A new voice mishears differently: `heard_as` gets only the
   differences that come up.
5. **Lay the lines out again.** Keep the scene list and the music's order when every line still fits
   its scene (`plan.py` says so): then the seams stay on their bars and the footage is not cut
   again. Set each line's start in `at`, a tenth of a second or more into its scene, and run
   `timeline.py`.
6. **Take every cue again** from the new word times, in every scene. A cue left from the old voice
   puts text on the wrong word and nothing fails loudly: the deeper pass is what finds it.
7. **Render, gate, deeper pass**, as for any film, with `deep_audio.py --new` over every line.
   Against the last film the picture should match wherever no cue moved.
8. **Hand over** with the seconds to listen at, and upload only on the owner's word.

## What stays for a person

Whether it sounds like them. Everything here narrows that to a few clips and a few seconds; none of
it replaces the owner listening. Say so in the README and in the hand-over.
