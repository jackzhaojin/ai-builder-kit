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
- [A film cut from a recording of a person: review every cut](#a-film-cut-from-a-recording-of-a-person-review-every-cut)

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
python3 <skill>/scripts/gemini_review.py renders/<name>.mp4 --prompt my-prompt.txt   # this film's own prompt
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

## A film cut from a recording of a person: review every cut

When the voice is a recording of a person cut into clips, and not lines a voice model said, every edge of
every clip is a place where a word can be cut, and the skill's own checks are at their weakest there. One
such film (a person on camera, two recordings, about twenty clips) was reviewed after each of six cuts. The
owner watched the cut made before a review and the cut made after it and called the difference between them
"really good". So for such a film, ask once for a standing yes, and then run the review after every cut
that moves a clip's edge, on the tested render, before the owner watches it.

What it found there that the gate and the deeper pass had passed, each one confirmed afterwards:

| Found | Why the other checks missed it | How it was confirmed |
|---|---|---|
| A clip that began on the last syllable of a false start ("Some, I decided") | A speech model reading the whole clip wrote "I decided" | The same model on the two seconds around the clip's head, alone |
| A clip that ended inside a word ("prompt injec-") | The word has a stop in it: a tenth of a second of silence before its last syllable, which a level meter reads as the word's end | The level 10 ms at a time across three seconds of the tail, and a speech model on those seconds alone |
| The first sound of the speaker's next word after a clip's last word | He goes straight on, the level only dips, and a 30 ms fade further in chops a vowel at full level | The same. The fix is to end in the dip with a fade of 60 to 90 ms through the word's end |
| A caption that put a tag on the wrong sentence ("Right here, we have ..." for "..., right? Here, we have ...") | Both readings are the same words | The pitch: it falls through "right" and resets on "here" |
| Nearly a second of the speaker sitting silent before a title card | Under the gate's bound for a gap between two lines | The level of the take after the clip's last word |
| A subtitle on screen for half a second; a graphic that stayed after he had moved on to the next thing | Each scene's own timing was as written | Frames at those seconds |
| A blink of his picture that read as a glitch, because the graphic beside it barely changed | The rule the film was cut by (a change of clip lands on a change of picture) was met to the letter | Frames; the small change became a scene of its own |

What it said in review after review that never held: a "jump cut" inside one unbroken stretch of a take
(at one frame a second, a person shifting in a chair looks like one); a word "missing" from a caption that
is on the frames; a difference of microphone between two recordings whose levels and spectra match; another
wording for a fast passage where two speech models on that stretch alone agree with the caption.

Write the prompt for the cut, and pass it with `--prompt`:

- Say what the film is, what the cut before it got wrong in the owner's words, and the rules this cut was
  made by. A reviewer that knows the rule ("a change from one stretch of him to another must fall on a change
  of the picture") reports the places that break it.
- Ask for lists the gate cannot make, each with timestamps: `dead_space` (every stretch over a second with
  no voice, and what is on screen), `graphic_without_words` (a graphic on screen while he talks about
  something else), `words_cut_or_joined_badly`, `jump_cuts_that_show`, `freezes`. For a film with the
  speaker in a small picture beside the graphics: every blink or change of that picture and whether it reads
  as a deliberate beat or a glitch, words mouthed and not heard, and graphics too small to read beside it.
- Ask for scores it can only give by watching (pace, choppiness with its reason, the strongest and the
  weakest ten seconds) and compare them from cut to cut. Do not read one of them as a measurement.
- Keep the two lines that make it a review of the film: open `film.mp4` with `read_file`, use no other tool.

Say in the film's own notes which render each review watched. A fix made after a review is in a render the
reviewer has not seen.
