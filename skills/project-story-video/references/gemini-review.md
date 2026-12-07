# An optional review by Gemini

The skill's own checks read the film as numbers: a transcript, levels, frames. A speech model writes a word
from its context even when its first sound was cut off, and it writes the word that was meant even when the
voice said it with the wrong vowel. A model that watches and listens to the render itself can catch those.
Gemini can, through Google's Antigravity CLI (`agy`). This page is how to run it and how far to trust it.

It is optional and never part of the gate. Run it after the test gate is clean and the deeper pass is done,
only when the owner has `agy` and a Google AI Pro subscription, and only on their word. Its findings are
leads to verify, not verdicts.

## Contents

- [Before anything: ask](#before-anything-ask)
- [Install and sign in](#install-and-sign-in)
- [Give it the video, not a mention of it](#give-it-the-video-not-a-mention-of-it)
- [Probe a new setup first](#probe-a-new-setup-first)
- [Run the review](#run-the-review)
- [The prompt](#the-prompt)
- [Cost and time](#cost-and-time)
- [How far to trust it](#how-far-to-trust-it)
- [Verify every finding](#verify-every-finding)

## Before anything: ask

The review sends the whole film to Google and spends the owner's Gemini quota. Everything else in this skill
is local, so this is the one step that needs its own yes, every time:

| Situation | What to do |
|---|---|
| `agy` is not installed | Say what it is for and ask whether to install it. Installing and signing in are the owner's call |
| `agy` is there and signed in | Ask before each review: which render, and that it goes to Google |
| The film is private or under embargo | Say so when asking. A no is the end of it: the film is done without this pass |
| `agy` is missing or the owner says no | Skip the pass. It is never a reason to stop |

## Install and sign in

`curl -fsSL https://antigravity.google/cli/install.sh | bash` downloads one binary to `~/.local/bin/agy`,
checks its SHA-512 and runs `agy install` to put it on the PATH. The owner then runs `agy` once in a terminal
and signs in with Google. Headless runs reuse that sign-in.

- `agy models` lists the models (Gemini 4 Carbon, Neon and Hydrogen, each with an effort suffix, such as
  `gemini-4-carbon-high`).
- `agy usage` shows the five-hour and weekly quota left. With no Google AI credits balance there is no
  overage charge: past the quota it stops.

## Give it the video, not a mention of it

A mention in the prompt such as `@film.mp4` attaches nothing: the model gets only the text, and may say so
or may review a film it never saw. What works is telling it to open the file with its `read_file` tool and
to use no other tool (no `run_command`, ffmpeg or whisper). `read_file` hands the mp4 to Gemini as native
video: about one frame a second and the whole audio track.

So it hears everything, and it sees one frame a second. It cannot judge lip sync, or anything on screen for
less than about a second.

## Probe a new setup first

Before trusting a new install, a new model or a new version of `agy`, make a 6 s clip it cannot guess: a
spoken sentence (`say -o word.aiff "..."` on a Mac), a line of text that appears at 3 s, a coloured
background. Ask for the sentence, the text and when it appears, and the colour. When all three come back
exact, the video and its sound reached the model. The probe costs very little quota.

## Run the review

`scripts/gemini_review.py` does it, from the film folder:

```
python3 <skill>/scripts/gemini_review.py renders/<name>.mp4 --dry-run   # the command and the prompt; copies and calls nothing
python3 <skill>/scripts/gemini_review.py renders/<name>.mp4 [--model gemini-4-carbon-high] [--timeout 15m]
python3 <skill>/scripts/gemini_review.py --parse <out.ndjson>          # read a saved run again; calls nothing
```

It copies the render into `.film/gemini/<name>-<time>/` as `film.mp4` (agy works in its current folder),
writes `prompt.txt` and runs:

```
agy -p "$(cat prompt.txt)" --model gemini-4-carbon-high --output-format stream-json --print-timeout 15m < /dev/null > out.ndjson
```

The stream is one JSON event a line: `init`, then `step_update` events (a tool step carries `tool_name`
and its parameters), then one `result` event with `status` and `response`, the model's text. The script
fails the run when there is no `result`, when `status` is not `SUCCESS`, or when any tool but `read_file`
on `film.mp4` was used, because then the answer is not a review of the film. It takes the JSON out of the
answer and writes `review.json` and `review.md`, the findings in order of time.

## The prompt

Ask for JSON only:

- `overall_readiness` 1 to 10, `summary`, and `defects`, each with `timestamp`, `category`, `severity`,
  `description` and `fix_suggestion`.
- Categories:
  - audio-visual sync and pacing: dead air over 1.5 s, cuts mid-breath, rushed transitions
  - audio quality: clipping, echo, noise, uneven volume
  - visual readability: small or blurry text, captions covering content, glitches, black frames
  - delivery and narrative: fillers, repeated points, words that do not match the screen
- One more line: flag every mispronounced word and every word whose start or end is cut off.

The script's prompt is exactly this. Leave out what it cannot judge at one frame a second (lip sync).

## Cost and time

A film of 164 s at 1080p took about five minutes and used about 4% of the weekly and 8% of the five-hour
Gemini quota on AI Pro. Check `agy usage` before a run and tell the owner what is left.

## How far to trust it

One film's review had 16 findings:

- **2 were real** and every other check had missed them. The first word of a line had its start clipped,
  where a lead-in sentence was cut off: the transcript still wrote the word, from context. And a word was
  said with the wrong vowel ("live" as in "give" where "live" as in "five" was meant). That one can be
  measured: the right vowel glides in its first formant and the wrong one stays flat.
- **About half were false.** A date typo in small on-screen text that is not there, "spliced" words in a
  voice that was never spliced, dead air and black frames that `silencedetect` and `blackdetect` do not
  find, captions said to cover content that they do not cover.
- **The rest were true but deliberate**: choices the owner made.

So it finds what nothing else here can, and it invents with the same confidence.

**Never pass its table to the owner unverified.** Report only what you checked, and say what you checked
it against.

## Verify every finding

| Finding | Check it against |
|---|---|
| A word cut off at its start or end | The clip's character times: the first letters have a length above zero, and the clip does not open at full level. Cut the seconds around it from the voice stem and ask two speech models |
| A mispronounced word | The voice stem by itself, a few seconds around it. Listen if you can; else compare the vowel with the same word said right elsewhere |
| Dead air, black frames | `silencedetect` and `blackdetect` on the render, and the deeper pass's reports |
| Text on screen (a typo, a wrong number) | A full-resolution frame of that second, and the scene's source |
| Captions covering content, small text | Frames at that second, and the scene's layout |
| Uneven volume, clipping | `deep_audio.py` and the mix's levels |
| Pacing, repeats, words against the picture | The script and the cut. Often a choice the owner made: say so, do not "fix" it |

Then fix the real ones as for any other finding (`references/voice.md` has how to fix a word said wrong
and a clipped first word), render, and run the gate again.
