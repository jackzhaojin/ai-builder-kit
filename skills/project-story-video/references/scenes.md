# Scenes

A scene is one HyperFrames composition in `compositions/<id>.html`, one per line of the script. It is a
`<template>` with a style block, a root element (`data-composition-id="<id>"`, 1920x1080) and a paused
GSAP timeline registered as `window.__timelines["<id>"]`. `roots.py` hosts them in `index.html` from the
cut's `scenes` in `film.json`. Read the HyperFrames skills for the format itself; this page is what
makes a story scene work.

All the scenes of a film end up in one page. HyperFrames keeps each scene's styles to that scene: the
starting scenes here share `#root`, `.kicker`, `.title`, `.sub` and `.win` and render side by side as
they are (all twelve were hosted in one film to check). Do not count on the same for what a script
reaches: give everything a scene's script animates an id with that scene's own prefix (`sp-` in
`why.html`, `co-` in `step.html`, `cl-` in `close.html`), and pick a new prefix when you copy a
starting scene twice.

## Contents

- [Plan the motion first](#plan-the-motion-first)
- [Forms to reach for](#forms-to-reach-for)
- [Words on screen](#words-on-screen)
- [A scene as a function of time](#a-scene-as-a-function-of-time)
- [Timing](#timing)
- [The look](#the-look)
- [Starting points in assets/scenes](#starting-points-in-assetsscenes)
- [Generated scenes: captions and the progress bar](#generated-scenes-captions-and-the-progress-bar)
- [Things that go wrong](#things-that-go-wrong)

## Plan the motion first

The voice carries the words. The picture carries the meaning. In one owner's words: "less words, more
beautiful animations. images and animations tell much better story than words appearing at right timing".

So before a scene has any type, write two sentences for it, in the cut's `motion` in `film.json`:

- **moves**: what moves on the stage, from where to where. A thing, not a fade.
- **means**: what a viewer with the sound off now knows that they did not know before.

```json
"motion": {
  "why":     { "moves": "marks light in no order while one line is written slowly; then all they hold flies to one page and is set in order",
               "means": "the answer is spread over many places and one person reads them one at a time; here they come to one page" },
  "matters": { "moves": "four timed incidents fly into one claim, a drill bounces off, the claim lands on its bar and the bar grows",
               "means": "the big number is made of four real cases, and the product's bar beside it is tiny" }
}
```

`plan.py` asks for the scenes that have none. Three questions tell a real entry from an empty one:

- **Could the move belong to any film?** "The title slides in", "the cards appear one by one" and "the text
  lights up" are ways to show type, not motion that means something. Start again from the thing itself.
- **What is the verb?** Fill, fall, split, land, grow, bounce, pass through, gather, pull back. If the line
  has a verb ("it searches them all", "two were missed"), the picture does that verb.
- **What changes?** The last frame differs from the first in the way the line says the world changed.

**Give each shape and colour one meaning and keep it for the whole film.** Write the list in the README
before the first scene: here a dot is a service, a light page is where answers land, red is the thing that
matters, solid ran, hollow was replayed or does not count. A shape the viewer learned in the problem needs
no label in the demo, and the close can say the whole idea with it.

A demo scene has its motion already: the recording. Say what happens in it and where to look, and move
only what points there: a ring that closes on the place, the camera going in.

What an owner sent back, so do not build it:

- A text card laid over the picture at each beat: the card hid the thing it was about.
- A list of bullets that explains itself, lit line by line.
- A headline and a sentence on every scene. The voice was already saying both.
- A word that pops up at an odd moment with nothing in the picture to belong to.

## Forms to reach for

| Form | The line says | What moves |
|---|---|---|
| **A chart that builds** | How much, how much less | Bars or dots grow from nothing, the bigger one first. The number rides on its bar |
| **Evidence into a claim** | Where a number comes from | Small sheets, an icon and one number each, fly along curves into one shape, which fills as they land. The claim flies on and lands on the exact bar it is about, and that bar grows |
| **A flow** | What goes in, what comes out | Things travel a path through the product and leave it changed: lit, sorted, fewer |
| **A map with a pulse** | What a change touches | A light runs from the point that changed along the lines, and what it reaches lights in turn |
| **Before and after** | What is different now | One picture in two states, the second made out of the first's own pieces. Not two pictures side by side |
| **A count you can see** | How many | Every one is there as a dot or a square, and lands or lights. The number only names what was counted |
| **A transformation** | This becomes that | One shape turns into the next: a mark opens into a window, a heap is set in order |
| **A camera move** | Where we are, how big it is | Pull back to show the whole, go in on the one place. The film's parts as a strip of frames the camera travels |
| **A thing that fails** | What was missed, what does not count | It bounces off, falls and stays on the floor, in sight. Nobody has to say "failed" |
| **Sorting** | What is what | The pieces of one thing leave each other and settle in two places; the ones that are not real go hollow |
| **The real screen** | Show me | The recording, a ring that closes on the place, a push in. Say a speed-up beside it ("30x") |

Pick the form from what the line claims, not from the last scene's look. Two scenes running may share a
form when they share a picture (the same chart gains a bar), and otherwise should not.

## Words on screen

**The budget is names, numbers and one-word labels, twelve words a scene at the most.** A number counts as
one word. Captions are not counted, and neither is type inside a recording.

- **Type appears only as the thing the motion is about**: the number on the bar that grew, the name of the
  shape that landed. It arrives with its shape and leaves with it. Never as decoration, never at a moment
  when nothing in the picture has just happened.
- **Never set what the voice says at that moment.** The viewer reads one and loses the other.
- **A label is there from the first frame or lands with its thing.** It does not blink in halfway.
- **What must stay in type**: the name of the product, where to find it, a number the viewer should
  remember, and the honest label ("Replayed", "Sketch, not built"). An honest label is said by the voice as
  well.
- Over the budget, look for the picture the sentence was standing in for. When a scene does need more, give
  it a number of its own and a reason in the cut's `wordy`: `[["close", 16, "the end card names three makers"]]`.

`plan.py` counts the words in each scene's page, and the gate fails a scene over the `max_words` that
`film.json` names (`film-json.md`). The count sees the page's own HTML and SVG type. It does not see type that a script
writes, so keep type in the page and let the script move it.

Then the **muted test** (`testing.md`): someone who has not seen the script looks at stills with no sound
and no captions and says what happened. Where they cannot, change the picture, not the label.

## A scene as a function of time

For a scene where many things move and one leads to the next, write one function that draws the whole
picture at a second, `draw(t)`, and let the timeline move only the clock:

```js
const part = (t, from, length) => Math.min(1, Math.max(0, (t - from) / length));   // how far a move has got, 0 to 1
const clock = { now: 0, set t(v) { this.now = v; draw(v); }, get t() { return this.now; } };
tl.fromTo(clock, { t: 0 }, { t: LENGTH, duration: LENGTH, ease: "none" }, 0);
draw(0);
```

- Each move is a start and a length, and the start is a constant at the top of the script
  (`const LAND = 3.8;`), so a move hangs on a spoken word and follows it when the voice changes.
- A move can depend on where another one has got to: the claim fills by how many sheets have landed.
- Any second can be drawn by itself, which is what a renderer that seeks needs. Keep no state between
  calls, no `Math.random` and no wall clock.
- Draw from a setter, as here, not from `onUpdate`: GSAP's `seek` leaves callbacks out unless it is told
  not to, and a value it moves is always set. The setter is what the starting scenes were rendered with.
- `along(from, bend, to, p)` in `evidence.html` is a curve between two places. Things that travel on curves
  read as going somewhere; things that slide on straight lines read as slides.

`evidence.html` and `count.html` are written this way.

## Timing

- Every cue is a word time of the scene's line, from `audio/words<suffix>.json`, **minus the scene's
  start**. A move that a word names lands on that word, a frame or two before it (`t - 0.02`) and never
  after, so it starts earlier: a thing that takes 0.7 s to fly leaves 0.7 s before its word.
- Write the times you used in a comment at the top of the script block, so the next person can see
  which word each cue is.
- Scene starts and in-scene hard cuts are on the beat grid (`music.beat`, 0.5 s at 120 BPM). Moves
  run across beats.
- A scene's first frame already has something on it. Elements that are "there from the first frame"
  use `fromTo` with opacity 1 on both ends.
- After a move lands, leave it alone for half a second or more before the next one starts. Two things
  that move at once are one thing (a flock, a wave) or a mistake.
- Give on-screen type about 0.5 s plus 0.3 s a word. `hyperframes check` names lines that get less
  (`line_unread`).
- Use `fromTo` for anything that fades in, and `to` for later changes of the same property. Set where
  things start with `gsap.set` outside the timeline: a `tl.set` at 0 does not show on the first frame. No
  `Math.random`: use a fixed sequence so every render draws the same frame.
- Video inside a scene is a `<video class="clip">` with `data-start`, `data-duration` and
  `data-media-start`, times local to the scene.

## The look

Defaults, all changeable in the scenes: ground `#121212`, Inter, one accent (`#eb1000` as a fill,
`#ff4b36` for type), white type, grey `rgba(255,255,255,0.72)` for small lines. A project with its own
brand changes the colours and the font in its scenes and in `film.json` (`look`), and keeps the rest.
The font has to be on the machine that renders, or declared in the scenes with `@font-face`: a missing
font is replaced without a word, and every line measures differently.

- Type sizes used: 200 px for the name and the biggest number, 52 to 80 px for a number or a label on its
  shape, 36 to 46 px for a small label, never under 28 px (the gate checks `min_type`).
- The picture has the whole stage above y 890, centred, with 90 px at the sides. No strip is kept for a
  title. When half of the stage empties, move what is left to the middle.
- Keep everything above y 890: the caption pill sits at about y 930 to 1016 and the progress bar
  under it at y 1026 to 1068. With no captions on the picture (`captions.burn`), the picture may go down
  to y 1000.
- Screens sit in frames: a phone is a rounded dark bezel around its recording; a wide screen is a
  light window with a shadow. They are never full frame unless the scene is that screen.

## Starting points in assets/scenes

Twelve working scenes with made-up copy (a log viewer called "Harbor"), none over the word budget. Each
says in a comment what moves and what it means. Copy one into `compositions/` under your scene's id, set `data-composition-id` and the `window.__timelines` key to that id, replace
the copy, and replace the cue times with your line's. Where one names footage (`assets/footage/...`),
point it at a shot of yours.

They are starting points for motion, timing and layout, not the pictures of your film. The marks and
the page in `why.html` are one project's image of its problem; yours is something else (a wall of
tabs, a queue that grows, the same file in six places). Keep the order and the craft, and draw the
problem you have. The shapes mean the same thing in all of them, which is the part to copy first.

| File | Beat | What moves, and what it means | Words |
|---|---|---|---|
| `hook.html` | Hook | Three punch-ins on the real screen, cut on the beat, each with one big number | 6 |
| `why.html` | Why | Marks light in no order while one line is written slowly; then light crosses them, what they hold flies to the page, lands in a heap and is set in order | 4 |
| `what.html` | What | The mark lands with its name, opens into the window of the real system, and a ring goes from window to window in the order it works | 5 |
| `question.html` | Parts | The last frame of the scene before pulls back into a strip of the film's parts; the next part lights as the voice asks about it and the camera goes in | 3 |
| `contents.html` | Contents (optional) | The film as one line cut into parts, each as wide as it lasts, each rising as it is named. Most films are better with question scenes and the bar alone (`story.md`) | 10 |
| `step.html` | Demo | A phone recording, a ring that closes on the place, a push in | 2 |
| `step-wide.html` | Demo | The same for a desktop or a terminal | 2 |
| `evidence.html` | Why it matters | Four sheets fly along curves into a claim, one that does not count bounces off and falls, the claim lands on its bar of a chart and the bar grows. One function of time | 11 |
| `two-cards.html` | How | The demo's pieces leave each other: what ran stays solid, what was replayed goes hollow | 8 |
| `count.html` | How | Twenty cases pass through the product; eighteen land lit on the board, two bounce off and stay on the floor. One function of time | 5 |
| `sketch.html` | Next | The camera pulls back from one team's dots until it is one block among many, and the same search sweeps them all | 8 |
| `close.html` | Close | The opening's dots gather into the page and become its lines; the name, where to find it, a beat on the music's last hit | 8 |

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
| It moves, and says nothing | The move is a way to bring type in (a slide, a fade, a pop) | "Plan the motion first": start from the verb in the line |
| The watcher of the muted test read the labels and guessed | The label carries the scene | Take the label off and see what is left; then draw that |
| Two things cover each other while a third is told | A piece waits where another one lands | Look at the frame in the middle of every move, not only at its ends |
| The first frame shows everything in the corner | Where things start was set with `tl.set` at 0 | `gsap.set` outside the timeline |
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
