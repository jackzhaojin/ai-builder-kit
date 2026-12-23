---
name: project-story-video
description: >-
  Tell the story of a software project as a short film (90 s to 3.5 minutes) in the order why, what,
  demo, how, from real screen recordings with HyperFrames scenes, a voiceover and a beat-locked
  music bed, driven by one film.json, with a plan check and a test gate for sound and motion. Use
  when the user says "hype video", "promo", "teaser", "submission video", "tell the story of my
  project", "make a video about what I built", "add a part to the video", "add a progress bar",
  "test the video", says a film feels choppy or "not cohesive" or wants smoother transitions, or
  wants a new version or a longer cut of an earlier film or the title, description and chapters for
  its upload. Use it even when they only need to pitch a project to people who have never seen it,
  and when there are no recordings yet (it plans the film and says what to record). Not for narrated
  slide decks (podcast-slides-video) or a click-through of one Playwright spec
  (playwright-demo-video). A project may have its own video skill: read it too.
---

# Tell a project's story as a short film

A stranger gives a project film about ten seconds before deciding whether to keep watching, and has
never seen the project. So the film answers their questions in the order they have them: why should I
care, what is it, show me, and can I believe it. This skill is that order, the method that builds the
film from real recordings and motion graphics, and the scripts that do the mechanical parts. The voice
says the words; the picture shows what they mean, by moving.

Everything about one film that is not code lives in one file, `film.json`, in the film's own folder.
The scripts here hold no project data. A project that makes more than one film keeps its facts (where
the recordings are, what is true of them, what its owner wants) in a project skill of its own, which
points back here for the how.

## The story: why, what, demo, how

| Beat | The viewer's question | About | What it is |
|---|---|---|---|
| Hook | What is this? | 5 s | One image of the real thing and two or three facts of it, nothing explained |
| **Why** | Why should I care? | 8 to 12 s | The problem as the viewer has it, then the "what if" that turns it around |
| **What** | So what is it? | 10 to 12 s | The name, and the solution in one to three spoken sentences over a picture of it working |
| Parts | Where are we? | 3 s each | The voice opens a part on the question it answers ("First question: how does it work?") while the last frame of the scene before takes its place among the film's parts; a progress bar names the parts and stays (films over two minutes, or fast ones) |
| **Demo** | Show me | 25 to 75 s | The real thing, step by step, each step one line and one shot; then, in 10 to 15 s, why it matters |
| **How** | What ran, and what is mocked up? Will it hold? | 20 to 60 s | How it was built and proved: what ran, what is mocked up, how it is tested, what failed or is untested |
| Next | And then? | 0 to 25 s | Where to get it, or the plan, and at most one sentence of where it could go, said as a sketch |
| Close | Who made this? | 10 s | The name, the whole idea once more as a picture, the credit, where to find it |

The four words in bold are the spine, and every film has all four. The others come and go with length:
a 90 second film is hook, why, what, demo, one line of how, close; a two minute film adds a real "how";
a three minute film has all eight. "Parts" is not one place in the order: it is how the demo, the "how" and what is next each begin.

What makes this order work, and what breaks it:

- **The problem comes before the name.** A name is an answer, and an answer to nothing is noise. Say
  what is wrong today in the viewer's terms, then let the name arrive as the way out.
- **The solution is said before it is shown.** Three plain sentences up front let a fast demo be fast.
  Without them the viewer spends the demo working out what they are looking at.
- **The demo is real.** Real recordings of the real thing, nothing staged, nothing composited to look
  like one screen when it was two. Each line of the demo is about what is in its frame.
- **"How" is where trust is won.** Say plainly what was real and what was not. If users, data or load
  were simulated or replayed, the voice says so and a one-word label does too. Show the honest limit: a
  count of what went wrong, or what was not tested, reads better than "nothing failed", which nobody
  believes.
- **A plan is not a promise and a sketch is not a product.** "If it is accepted", "maybe", "imagine",
  "not built yet": keep the owner's hedges on screen and in the voice.
- **The parts are joined, not stacked.** A part opens on the question the viewer has by then, scenes
  leave softly instead of all cutting alike, and the music's breakdown and drop sit on the story's
  turns. A list of contents read out before the demo joins nothing and is the slowest nine seconds of
  a film: keep the progress bar and drop the list. `references/joins.md`.
- **Every number has a source.** A number goes into `film.json` (`numbers`) or the project's claims
  with the file it was read from before it goes into a line or a scene. The test fails a number on
  screen with no source.
- **No "every", "first" or "only" unless it is measured.** Framings carry no figure of their own.

The order is the fixed part. The pictures are not: each project needs its own image of its problem and
its own shots. `references/story.md` has each beat in detail, how the beats bend for a library or a
tool with no single climax, a worked skeleton, and the wording traps.

## The picture: something moves, and it means something

One owner's words: "less words, more beautiful animations. images and animations tell much better story
than words appearing at right timing".

- **Say what moves before any word goes on screen.** Every scene gets two sentences in the cut's `motion`
  in `film.json`: what moves, and what a viewer with the sound off learns from it. A fade, a slide-in or a
  row that lights up is a way to show type, not an answer.
- **Reach for a form that does what the line says**: a chart that builds, evidence that flies into a claim
  and the claim onto its bar, a flow, a map with a pulse running through it, before and after, a count
  shown as dots, one thing turning into another, a camera that pulls back, a wrong thing that bounces off
  and falls.
- **A shape or a colour means one thing for the whole film.** What the viewer learned in the problem needs
  no label in the proof.
- **Twelve words a scene at the most**: names, numbers, one-word labels. Type appears only as the thing the
  motion is about, with it and never on its own. No headline and sentence on a scene, no list that explains
  itself, no text card over the picture.
- **The muted test** before the film is shown: someone who has not seen the script looks at stills with no
  sound and no captions and says what happened in each scene. A scene they cannot tell gets another
  picture, not another word.

`references/scenes.md` has the forms, the word budget, how to write a scene as a function of time so its
moves hang on spoken words, and twelve starting points.

## What you need

| Tool | For | Notes |
|---|---|---|
| HyperFrames CLI | Scenes, snapshots, render, transcripts, beat tracking | `hyperframes` on Node 22 or newer. Use an installed launcher, not `npx`, so the version does not drift mid-film. Read its own skills or docs for the composition format |
| ffmpeg and ffprobe | Cutting footage, measuring, sheets | `brew install ffmpeg` |
| Python 3.9+ with numpy | The scripts here | `uv run <script>` installs numpy by itself (it needs the network the first time); plain `python3` works if numpy is there |
| ElevenLabs API key | The voiceover (and a music bed, once) | `ELEVENLABS_API_KEY` in the environment or a `.env` in the film folder or above it. It is the only spend. Never print it. `scripts/eleven.py` says where it found the key, and calls nothing. `ELEVENLABS_VOICE_ID` beside it names the voice when `film.json` does not: the place for a cloned voice's id when the film's files are public |
| Recordings | The demo | Screen recordings of the project really running. This skill does not film them; when there are none yet it says what to record |
| A music bed | The beat everything is cut to | Bring one (and the right to use it), or `scripts/music.py` makes one from `music.prompt` in `film.json` |
| The network, at render time | The root page loads GSAP from a pinned CDN address, and the scenes name a font (Inter by default) | Install the font on the machine or declare it in the scenes; without the network, vendor GSAP beside the root |

If a tool or the key is missing, stop and say so. Do not swap in another method: the film's files have
to be reproducible.

## The film folder

```
<film>/
  film.json             everything about the film that is not code (references/film-json.md)
  audio/lines.json      the script: [{"id": "why", "vo": "One sentence."}, ...] in spoken order
  audio/vo/<id>.mp3     one voice clip per line, with its word timings in <id>.json
  audio/takes/<id>/     a cloned voice's other takes of a line: t1.mp3 + t1.json, t2, ...
  audio/parts/<part>/   a part of the film said in one request, as it came back (vo.py --parts)
  audio/music_raw.mp3   the music bed
  compositions/         one HyperFrames scene per line; captions and the progress bar are generated
  assets/footage/       the shots, cut from the recordings by cut.py
  index.html            the root HyperFrames renders, written by roots.py for one cut at a time
  renders/              finished files
  .film/                the scripts' own work: stems, logs, sheets, reports (film.json "work" renames it)
  README.md             script table, sources of every number, test results, what was not verified
```

Run every script from the film folder (or pass `--film DIR`): `python3 <this skill>/scripts/plan.py`.
Start a new film by copying `assets/film.example.json` to `film.json` and `assets/lines.example.json`
to `audio/lines.json` (when you rename its cut, change `main` too). The recordings can live anywhere:
`footage.src` is their folder, as a path from the film folder. Films are large: keep the folder out of
git and copy the finished files to wherever the owner keeps video masters.

A film can have several **cuts** (a 90 s cut and a 3 minute cut, or a new version beside one that is
already published). Each cut is a key in `film.json`, named by its length, with its own line times,
scenes and music order; every file written for a cut but the main one carries its name (`mix-120.wav`).

## When there are no recordings yet

Plan first; it costs nothing and it tells the owner exactly what to record.

1. Write the script and the cut in `film.json`, with scene lengths from the budget in
   `references/story.md` and line starts a tenth of a second or more into each scene. Until the voice
   exists every cue is an estimate at about 2.9 words a second: say so in the scenes' comments.
2. `scripts/plan.py [cut]` checks the plan with no key and no footage: the scenes tile the cut on the
   beat grid, each line can be spoken in its scene (for a line with no voice yet: WRONG over 3.1 words
   a second, TO DO when it is tight; once a line has its clip only its real end counts, whatever the
   pace), the music covers the cut, the bar's parts exist, and it lists what is still to make. Work
   until nothing is wrong and no line is tight. It also lists the scenes with no `motion` yet and counts the
   words each scene puts on screen. Leave `footage.shots` empty until recordings exist.
3. Give the owner a recording list in the README: for each recording, what to do on screen, for how
   long, and which lines it serves. `references/recording.md` has what makes a recording usable.
4. Set up the scenes you can from `assets/scenes/`, and stop before the voice: the owner reads the
   script first. The voice is the only spend, and a reworded line is a new clip.

## The method

Work in this order. The order matters because each step fixes something the next one measures.

1. **Look at the footage.** `scripts/look.py NAME FILE START STEP COUNT [WIDTH] [COLS] [crop=w:h:x:y]`
   makes contact sheets: the whole recording coarsely, then every moment you may use, frame by frame.
   Find where each thing really is on screen, to the tenth of a second. Screens fade in: check a
   clip's first frames.
2. **Write the script and the motion together.** The script goes in `audio/lines.json`, one line per scene,
   in the story's order. For each line write the scene's `motion` in `film.json` at the same time: what
   moves, and what it means. A line with no picture is usually a line to cut or join to its neighbour. Then
   list what each shape and colour stands for. Check every claim against its source before any voice is
   made. Read each new line beside its neighbours: the same phrase three times in ten seconds is heard as
   a stutter. Then `scripts/plan.py`.
3. **Music, once per project.** Bring a bed or make one (`scripts/music.py`). Find where its beats
   fall and set `music.lead` so they land on the grid, and learn its shape (`scripts/bed.py` prints it
   bar by bar: where it breaks down, where it drops, where it ends): the film is cut to it, and the
   story's turns go on the bed's. `references/versions.md`, "Length comes from
   the music".
4. **Voice.** `scripts/vo.py` makes the clips that are missing (`--dry-run` lists them and calls
   nothing). Then transcribe them and read the words. To say a line again, move its two files aside
   first. A line of three or four words comes back too fast to follow: give it a lead-in ("First
   question: how does it work?") before voicing it. A clip the owner has approved is never made again: a line said another way gets a new id.
   When the film should be in the owner's own voice, read `references/voice.md` before any line is voiced:
   a cloned voice is voiced by part (`vo.py --parts`) and measured (`scripts/unscripted.py`).
5. **Mix and timings.** Set each line's start in the cut's `at`, then `scripts/timeline.py [cut]`
   writes the mix, the word times, the `.srt` and the captions scene. It puts the music's beats on the
   beat grid, sets the music `music.under` dB under the voice (9) with one gain from start to end, and takes
   the mix to about -14 LUFS. The voice and the music each have a limiter of their own and nothing works on
   the two together, so neither can pull the other down.
   Let the voice decide the lengths: voice first, measure, then lay out scenes.
6. **Cut the footage.** Shots in `film.json` (`footage.shots`), then `scripts/cut.py [name ...]`.
   Speed-ups and crops are baked in. `scripts/clips.py` shows the first, middle and last frame of each.
7. **Scenes.** One composition per line in `compositions/`, built from its `motion`: the shapes and the
   moves first, with every move landing on its word (the line's word times minus the scene's start), and
   type last, only where a shape needs a name or a number. `scripts/roots.py [cut]` writes `index.html`
   and, if the cut has a `bar`, the progress bar. `references/scenes.md` has the forms and the look rules;
   `assets/scenes/` has twelve starting points. Then join them (`references/joins.md`): give the cut `seams` so scenes
   leave softly, name the scenes that start on a hard cut, and open each part from a still of the scene
   before (`scripts/still.py`).
8. **Check, snapshot, render.** `hyperframes check --json` until there is no error and no warning in
   layout, contrast, runtime or craft. `hyperframes snapshot --at t1,t2,... --no-end -o <dir>` and look
   at every scene before rendering, and `hyperframes snapshot --review -o <dir>` for five frames across
   every seam. Render only after the last run of `timeline.py` and `roots.py` (a render made before
   it carries the old mix, and looks fine). Then render in the background:
   `hyperframes render -o renders/<name>.mp4 -q delivery --video-frame-format png` (under `caffeinate -i`
   on a Mac).
9. **Test.** `scripts/timeline.py [cut] --stems > .film/timeline-<cut>.log`, then
   `scripts/test.py renders/<name>.mp4`. The first writes the stems the gate measures, and writes the
   cut's mix, word times and captions again as it does (the same bytes when nothing changed, so it is
   safe on a finished cut). Name the cut: with none named, every script but the gate takes `main`. The
   second is the gate: frames, captions against the script and a
   transcript, numbers against their sources, type sizes, the words each scene puts on screen, loudness, whether the music can be heard, whether
   the voice and the music each hold their level while the other plays (measured on the finished sound), the
   music's joins, the render's sound against the mix on disk, cuts on the beat, a part's opening
   still against the frame before it, the progress bar against the clock, the file itself, and the
   project's own checks. Then look at every sheet it writes. Then the muted test:
   `scripts/muted.py renders/<name>.mp4` makes the stills, and someone who has not seen the script (a
   person, or a fresh agent given only that folder) says what happened in each scene.
   `references/testing.md` has what each check tells you.
10. **Fix, render, test again.** Any fix means a new render, a new run and a new look. One clean pass
    with nothing found is the bar, for each cut.
11. **The deeper pass**, before the film goes to its owner: `scripts/deep_frames.py`, `deep_audio.py`
    and `deep_sync.py` measure what an agent cannot hear or watch. See below. Optional, and only on the
    owner's word: when they have Google's `agy` CLI and a Google AI Pro subscription, Gemini can watch and
    listen to the render and catch a clipped or mispronounced word (`references/gemini-review.md`). Its
    findings are leads to verify, never verdicts; without `agy`, skip it. A film cut from a recording of a
    person gains the most: with a standing yes, review every cut (that page's last section).
12. **Hand over.** `scripts/sheet.py renders/<name>.mp4`, a phone copy, a README, the files where the
    owner keeps them, and a message that leads with the link. `references/handover.md`.
13. **Upload only when the owner says to, naming who can see it.** `references/handover.md` has the
    title, description, chapters and tags.

## What makes it look right

- **Captions own the bottom, when they are on the picture.** The caption pill sits low; keep every window
  above it. The 56 px under it are the progress bar's. Burn them in for a film that will play muted in a
  feed, or in a player with no captions of its own. Leave them off (`"captions": {"burn": false}`) when it
  is shown with sound in a room, or uploaded where the `.srt` goes up beside it: words at the bottom pull
  the eye off the motion. The `.srt` is written either way, and goes with the film.
- **Windows on a dark stage.** Recordings read as screens when they sit in a frame on a dark ground: a
  phone in a bezel, a desktop or a terminal in a window.
- **Crop to what the line is about**, never through a line of text.
- **Show a speed-up as one**: a small label beside the window ("30x").
- **Cuts on beats, moves across them.** Scene seams on the beat grid; a move lands on the word that names it.
- **Every seam has a cause.** A hard cut where the music hits or two scenes share a screen; a soft
  exit everywhere else; a carried picture where a part begins. One kind of seam thirty times over is
  a slide deck.
- **What type there is needs time**: about half a second plus 0.3 s a word. Captions stay 1.5 s or more:
  the timeline joins a short clause to its neighbour and halves a caption that is too wide, and a
  clause can be too short to stand alone and too wide once joined. When the timeline prints a short
  caption, change the words or the punctuation, not the rule.
- **No empty stage.** A scene's first frame already has something on it, and nothing leaves half the
  frame empty for seconds: when half of it empties, what is left moves to the middle.
- **A voice line starts inside its scene**, a tenth of a second or more after the cut. A line that is
  the cut itself (two words shouted on a drop, in a scene too short for anything else) is named in
  the cut's `on_cut`.
- **Neither sound ducks the other.** The voice keeps its level while the music plays, and the music keeps
  one level while the voice speaks: no ducking under lines, no swelling back between them, and no limiter,
  compressor or normaliser over the two together, which ducks both without saying so. Music that keeps
  getting quieter and louder pulls the ear off the voice, and an owner called it "VERY distracting".
- **The music is there to be heard.** It sits about 9 dB under the voice (`music.under`). The same owner
  called a bed 18 dB under "way too quiet". If a line is hard to make out, raise `music.under` by a dB or
  two for the whole film, or give that line a quieter part of the bed; never turn the music down under it.
  `music.duck` is only for an owner who asks for it.
- **Enlarge once, when cutting**, never by stretching in the browser. Past about 2x it is soft.
- **Nothing private on screen**: no key, token, account id, dashboard of an account, or home path.
  Diagrams are drawn again in the film's own shapes, not shown as shrunk screenshots.

## Names and versions

Unless the owner names files another way:

- **Dates are ISO with dashes**, `yyyy-mm-dd` (`2026-03-14`), in folder names, file names, titles and
  text. Never `20260314`, `03-14` or "March 14".
- **Every film file says its date, its topic and its version**, in that order:
  `2026-03-14-harbor-story-v1.0.0.mp4`. The date is the day that version was made. Its captions, cover,
  phone copy and sheet carry the same name with their own ending (`-cover.jpg`, `-preview.mp4`). The
  film's folder is `yyyy-mm-dd-<topic>/`, dated the day the film was started.
- **Versions are `vMAJOR.MINOR.PATCH`**, and the first cut the owner sees is `v1.0.0`.

  | Goes up | When | From v1.2.3 |
  |---|---|---|
  | Major | The film takes a new direction: another story, another structure | v2.0.0 |
  | Minor | A real addition: a new part, a new scene, a longer cut | v1.3.0 |
  | Patch | A fix: the mix, a caption, a typo, a cue that landed early | v1.2.4 |

- **Keep every version.** A new one goes beside the old ones; none is renamed over, replaced or deleted.
- **An upload shows its version and date in the title and in the description**, always when it is
  unlisted, because several versions of one film will sit side by side. Players cut long titles, so
  both belong in the title's first 50 characters: `references/handover.md`.

## Changing a finished film

Films get feedback, and feedback arrives as "add this", not "start over". Treat what the owner has
approved as fixed, and prove it stayed fixed.

- **A published file is never rendered over.** A new render is not byte for byte the same. A change is
  a new file with the next version number.
- **A line said another way gets a new id**, and the old clip stays, so every older cut still comes
  out byte for byte (compare md5 before and after: mix, captions, words, root).
- **Add by the music's phrases.** A new part is one or two phrases long, and the bed plays a phrase
  again or plays on, so every later scene keeps its bar. Put the join under a word.
- **Prove what did not change**: frame by frame against the last cut, shifted, with any overlay's
  strip cropped off.

- **Rebuild when it stops hanging together.** Adding by phrases keeps the old scenes in place and
  leaves the music's turns wherever they fall. After two or three additions, or when the owner calls
  it choppy, make a new film from the same clips and scenes, laid out once: `references/joins.md`,
  "When to rebuild as one film".

`references/versions.md` has the whole procedure and what it taught.

## In the owner's own voice

"Can it be in my voice" and "it should sound like me" have an answer that keeps the script as text:
the owner's own cloned voice reads it. `references/voice.md` has the pattern, and the listening test
that chose it.

- **The owner makes the clone and buys what it needs.** Say what to click. A cloned voice is used
  only for its own person, on their word.
- **Which voice, in the order one owner chose by ear**: their professional clone on `eleven_v4`,
  else their instant clone on `eleven_v4`, both with no audio tags and sped up afterwards
  (`voice.tempo`, 1.15 to 1.2). The instant clone on `eleven_multilingual_v2` came out "too flat",
  and v3 or v4 with an `[excited]` tag came out "screaming". `references/voice.md` has the
  `voice` block, the measures and how to pick the tempo.
- **A clean script.** Plain sentences, as for any voice: fillers written in to sound natural are
  heard as tics.
- **Pauses are the timeline's.** The air between lines is each line's start in `at`, not tags or
  dots in the text.
- **The id stays out of git**: `ELEVENLABS_VOICE_ID` in `.env`, and only `voice_name` in `film.json`.
- **Let them pick by ear before the film is voiced**: a few lines made several ways with
  `vo.py --sample`, leveled to one loudness, each transcribed and read. Then change one thing and ask again.
- **Voice it by part, then measure what the clone added.** One request per line gives clips like
  different takes, with held words and sounds after a line that a transcript does not show.
  `vo.py --parts` says each part of the film (`voice.parts`) in one request and cuts it into its
  lines where there is a pause; `vo.py` then says the lines it could not cut. `unscripted.py`
  lists the sound the script does not have, by line and second, for every take: pick per line,
  then set `"level_lines": true`.
- **A finished film in a new voice is a new film** in a new folder: every clip, word time and cue changes.

## The deeper pass

An agent cannot hear, and sees a film as frames, not motion. It can measure everything a listener or
a viewer would notice, say what each test can and cannot tell, and cut the owner's own listening down
to the minute that is new. Run it on the delivered file and change nothing while testing.

- `scripts/deep_frames.py <mp4> [--ref <last film> --shift S --from A --to B]`: every frame for
  single-frame flashes, jumps off the beat and stillness; the progress bar on every frame; each
  caption word against the voice; and all of it against the last film at the same moments, so a quirk
  of the footage is not reported as new.
- `scripts/deep_audio.py <mp4> [--ref <last film> --shared ... --new <line ids>]`: how much of the
  sound is the last film's, sample for sample; the new voice clips against the old ones as numbers
  (pace, level, pitch, brightness, pauses); the music's joins on the music alone; pictures of the sound.
- `scripts/deep_sync.py <mp4>`: each voice clip found in the finished sound, the streams and
  keyframes, flashes.
- Also: several local speech models on each new clip and on the mix; strips of every new animation
  and five frames across every cut, looked at; the file played to the end in a real browser.

Then say what is still for a person, and make it short for them: how the new lines are said, whether
a turn of the music feels right. Cut a reel of only the stretches with new sound. `references/testing.md`.

## Handing over

- **Lead with the link** to the film, and a copy small enough for a phone. Then what is new, whether
  it is published, and whether anything needs the owner.
- **Then what they have not seen**: wording you chose for them (a title, a description), a choice
  between two readings of their words, anything loosened or gone wrong. It goes above the proof.
- **Then the proof, short**: counts and hashes.
- **Quote the owner** where their words decided something. Spoken or dictated requests are not text:
  read for the sense, mark a corrected word, and do not stop to ask about a phrase that changes nothing.
- **Never publish on a guess.** An upload needs the owner's own words and who can see it. When they
  say "upload" with no visibility, prepare the least public one and have their word first.

## A project's own video skill

When a project will have more than one film, give it a small skill of its own beside its code. It
depends on this one and holds only what is true of that project:

- what its owner wants from these films, in their words, and what they have already approved;
- where the recordings are, and what is true of them (who is in them, what was simulated);
- `film.json` and `lines.json` of the newest film, its scenes, and a table of films, cuts and where
  each is published;
- `claims.py`: every number and claim with the file it is read from, and `checks.py`: the project's
  own test checks, which `scripts/test.py` runs when `film.json` names it (`"checks": "checks.py"`);
- where finished files go, and how uploads are done there.

State the dependency in its description and its first paragraph ("read `project-story-video` first").
Keep the two apart on purpose: this skill is public and holds no project's facts.

## What cannot be checked

The sound cannot be heard and motion cannot be watched. Say so in the README and in the hand-over,
say what was measured instead, and name the seconds the owner should listen at.
