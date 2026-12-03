# Scenes

A scene is one HyperFrames composition in `compositions/<id>.html`, one per line of the script. It is a
`<template>` with a style block, a root element (`data-composition-id="<id>"`, 1920x1080) and a paused
GSAP timeline registered as `window.__timelines["<id>"]`. `roots.py` hosts them in `index.html` from the
cut's `scenes` in `film.json`. Read the HyperFrames skills for the format itself; this page is what
makes a story scene work.

All the scenes of a film end up in one page. HyperFrames keeps each scene's styles to that scene: the
starting scenes here share `#root`, `.kicker`, `.title`, `.sub` and `.win` and render side by side as
they are (all ten were hosted in one film to check). Do not count on the same for what a script
reaches: give everything a scene's script animates an id with that scene's own prefix (`sp-` in
`why.html`, `co-` in `step.html`, `cl-` in `close.html`), and pick a new prefix when you copy a
starting scene twice.

## Contents

- [Timing](#timing)
- [The look](#the-look)
- [Patterns](#patterns)
- [Starting points in assets/scenes](#starting-points-in-assetsscenes)
- [Generated scenes: captions and the progress bar](#generated-scenes-captions-and-the-progress-bar)
- [Things that go wrong](#things-that-go-wrong)

## Timing

- Every cue is a word time of the scene's line, from `audio/words<suffix>.json`, **minus the scene's
  start**. Text lands a frame or two before its word (`t - 0.02`), never after.
- Write the times you used in a comment at the top of the script block, so the next person can see
  which word each cue is.
- Scene starts and in-scene hard cuts are on the beat grid (`music.beat`, 0.5 s at 120 BPM). Moves
  run across beats.
- A scene's first frame already has something on it. Elements that are "there from the first frame"
  use `fromTo` with opacity 1 on both ends.
- Give on-screen text about 0.5 s plus 0.3 s a word. `hyperframes check` names lines that get less
  (`line_unread`). A list whose rows light one by one leaves the last row too little time: dim only
  the number and the name, and leave what each row holds readable from the first frame.
- Use `fromTo` for anything that fades in, and `to` for later changes of the same property. No
  `Math.random`: use a fixed sequence so every render draws the same frame.
- Video inside a scene is a `<video class="clip">` with `data-start`, `data-duration` and
  `data-media-start`, times local to the scene.

## The look

Defaults, all changeable in the scenes: ground `#121212`, Inter, one accent (`#eb1000` as a fill,
`#ff4b36` for type), white type, grey `rgba(255,255,255,0.72)` for small lines. A project with its own
brand changes the colours and the font in its scenes and in `film.json` (`look`), and keeps the rest.
The font has to be on the machine that renders, or declared in the scenes with `@font-face`: a missing
font is replaced without a word, and every line measures differently.

- Type sizes used: 32 px for kickers (uppercase, wide tracking), 84 to 120 px for titles, 36 to 54 px
  for lines, never under 28 px (the gate checks `min_type`).
- Left margin 90 to 130 px, kicker at about y 62, title under it, content from about y 260.
- Keep everything above y 890: the caption pill sits at about y 930 to 1016 and the progress bar
  under it at y 1026 to 1068.
- Screens sit in frames: a phone is a rounded dark bezel around its recording; a wide screen is a
  light window with a shadow. They are never full frame unless the scene is that screen.

## Patterns

| Pattern | Use it for | Notes |
|---|---|---|
| Punch-ins on the hook | The first five seconds | Three crops of the real screen, each with one big number, cut on the beat |
| Marks that light | Many of something: services, files, people | A grid of dots; light them in no order, in a wave, or by group with a count beside each group |
| A page that fills | Something being made | Lines arrive in a heap, then are set in order on the word that says so |
| The name, then the system | The what | The name lands large, shrinks to a label, and the real screens rise under it |
| Numbered sentences with rings | The solution in three sentences | Each sentence lights with a ring around the window it is about |
| The question over the last frame | A part's opener | The scene before stays as a still, goes dark and soft, and the question lands word by word; no cut to see (`joins.md`) |
| Numbered rows | A contents scene, when a film has one | Lit as named; the same names label the progress bar |
| Phone on a dark stage | A demo step on a phone | Numbered kicker, title, one small line, the recording in a bezel |
| Crop of a wide screen | A demo step on a big screen | Crop to what the line is about; fade a cut edge into the screen's own grey; chips for counts |
| Time-lapse with a note | Minutes shown in seconds | Say the speed beside it ("30x") |
| Two cards | What is real, what is not | The first holds the middle until the second arrives |
| A count that ticks | Tests passed | A big "18 of 20" with the checks listed as they land, and the two that did not pass named |
| A dated number with a stamp | The honest failure | The number, the quoted log line, what caught it |
| A diagram in the film's type | How it is built | Boxes and one fact each; never a shrunk screenshot of a console |
| Two bars to compare | A sketch of what it could become | The demo's own number beside the bigger one, labelled a sketch |
| End card | The close | Mark and name, three beats, credit, one honest line; also the cover |

## Starting points in assets/scenes

Eleven working scenes with made-up copy (a log viewer called "Harbor"). Copy one into `compositions/`
under your scene's id, set `data-composition-id` and the `window.__timelines` key to that id, replace
the copy, and replace the cue times with your line's. Where one names footage (`assets/footage/...`),
point it at a shot of yours.

They are starting points for layout, timing and motion, not the pictures of your film. The marks and
the page in `why.html` are one project's image of its problem; yours is something else (a wall of
tabs, a queue that grows, the same file in six places). Keep the order and the craft, and draw the
problem you have.

| File | Beat | What it does |
|---|---|---|
| `hook.html` | Hook | Three full-frame punch-ins, each with one big number and two words, cut on the beat |
| `why.html` | Why | A grid of marks lights in no order beside a page with one slow line; then the what-if: a wave of light, dots fly to the page, its lines arrive in a heap and are set in order |
| `what.html` | What | The name with what it is, then three numbered sentences over three windows of footage, each ringed as it is said |
| `question.html` | Parts | A part's opener: the question it answers, over a still of the scene before it (`still.py`), word by word |
| `contents.html` | Contents (optional) | Five numbered rows, each lit as named. Most films are better with question scenes and the bar alone (`story.md`) |
| `step.html` | Demo | One demo step: kicker, title, small line, a phone recording in a bezel |
| `step-wide.html` | Demo | The same for a desktop or a terminal: a wide recording in a window, the line beside it |
| `two-cards.html` | How | What is real and what is not, as two cards; the first holds the middle until the second arrives |
| `count.html` | How | A count that ticks up over a row of marks, with the ones that did not pass named |
| `sketch.html` | Next | Two bars to compare, one big line, the label that says it is a sketch |
| `close.html` | Close | The end card, with the rule drawn on the music's last hit |

## Generated scenes: captions and the progress bar

Never edit these by hand; change the config or the voice and run the script again.

- `index.html`: written by `roots.py` for one cut at a time. When the cut has `seams` it also holds
  the root's own tweens that make each scene leave softly in its last moments (`joins.md`).
- `assets/stills/<scene>-end.png`: written by `still.py`, the last frame of a scene with nothing over
  it, for the scene after it to open on.

- `compositions/captions<suffix>.html` and `captions<suffix>.srt`: written by `timeline.py`. One group
  at a time in a dark pill; each word turns white as it is spoken. Groups are a line's clauses, split
  at punctuation, at least `captions.min_show` on screen, at most `captions.max_chars` wide.
- `compositions/progress-<cut>.html`: written by `roots.py` when the cut has a `bar`. Find the strip
  no scene draws in by measuring a finished render (crop candidate strips from every half second and
  count pixels that are not the ground), not by reading the scenes.

## Things that go wrong

| What you see | Cause | Fix |
|---|---|---|
| The film feels like a stack of slides | Every seam is the same hard cut into a nearly empty frame, and no part is introduced | `seams` in the cut, a question scene per part, the music's turns on the story's (`joins.md`) |
| A jump where a scene opens on a still | The still is older than the scene it shows, or that scene left softly first | `still.py` again; name the opening scene in `seams.cut` |
| Type from two views at once for a few frames | In a scene with two views, a cue of the second was moved before the first had left | Snapshot the swap a tenth of a second apart and order the cues |
| A caption on screen under a second | A short clause between two commas, or a clause over the width that cannot be halved | Change the punctuation or the words and voice the line again |
| A caption still up after the cut | The line ends too close to the seam | Start the line earlier or lengthen the scene by a beat |
| A scene opens on an empty stage | Everything fades in from 0 | Hold one element from the first frame |
| Text cut off at a crop's edge | The crop runs through a column | Move the crop, or fade that edge |
| Soft footage | Enlarged past 2x, or stretched by the browser | Enlarge once in `cut.py` (`footage.up`), or show it smaller |
| A label over the captions | Content below y 890 | Move it up |
| Different frames on each render | `Math.random`, or animation driven by wall time | A fixed sequence, and timeline cues only |
| One scene's animation moves another scene's element | Two scenes' scripts use the same id | A prefix per scene |
| Type is wider or narrower than in the snapshots of another machine | The font is not installed there | Install it, or declare it with `@font-face` |
