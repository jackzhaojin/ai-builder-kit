# Joining the parts

A film can have every scene right and still feel like a stack of pieces. This is how to make the parts
one film: what goes between two scenes, how a part opens, and how the music carries the turns. Read it
when laying out a film of two minutes or more, when the owner says it is choppy, disjointed or "not
cohesive", and before adding a third part to a film that has already grown twice.

## Contents

- [Why a film feels stacked](#why-a-film-feels-stacked)
- [Every seam has a cause](#every-seam-has-a-cause)
- [Soft seams](#soft-seams)
- [A part opens on its question](#a-part-opens-on-its-question)
- [The bar instead of a contents scene](#the-bar-instead-of-a-contents-scene)
- [The music turns with the story](#the-music-turns-with-the-story)
- [When to rebuild as one film](#when-to-rebuild-as-one-film)
- [Reusing a scene at another length](#reusing-a-scene-at-another-length)
- [Looking at the joins](#looking-at-the-joins)

## Why a film feels stacked

Three things do it, and they add up.

- **Every seam is the same hard cut**, from a full frame to a nearly empty one that then builds. One
  such cut is a beat. Thirty in a row is a slide deck.
- **Nothing hands over.** The script's lines are each about their own scene. Where one part ends and
  the next begins, nobody says so, and the viewer is in the next part before they know the last one
  finished.
- **The parts were added one at a time.** Each addition was fitted in by a phrase of the music
  (`versions.md`), which keeps the older scenes where they were and leaves the music's turns wherever
  they fell. After two or three additions the drop lands in the middle of a list and the quiet passage
  under a punchline.

A contents scene does not fix this. It tells the viewer the parts exist; it does not join them, and
nine seconds of a list being read out is the slowest stretch of the film.

## Every seam has a cause

Decide each seam; do not let one default make them all. Four kinds are enough.

| Seam | When | How |
|---|---|---|
| **Hard cut** | The music hits and the picture should too (a drop, the answer arriving, the reveal), or two scenes show the same screen and a fade would look like a mistake | The scene's id in the cut's `seams.cut` |
| **Soft seam** | Everywhere else: one step of the demo to the next, one card to the next | The default once the cut has `seams` |
| **Carried picture** | A new part begins | The next scene opens on a still of this one's last frame (`still.py`), and changes it |
| **Inside one scene** | Two views that belong to one line (a count, then the room it counted) | One composition; the first view leaves and the second arrives on a beat, and nothing of the second lies over the first while it goes |

A hard cut on every beat of a fast passage is right. A hard cut into a quiet card is not.

## Soft seams

Give the cut a `seams` object in `film.json` and `roots.py` makes every scene leave in its last 0.2 s:
it fades and softens (8 px of blur), and the next scene builds on a clean ground. The tweens are the
root's own, on each scene's host element, so no scene has to animate its own exit and an older scene
needs no change.

```json
"seams": { "out": 0.2, "blur": 8, "cut": ["works", "answer", "fair", "how"] }
```

- `out` is how long a scene takes to leave. Under 0.15 s reads as a flicker, over 0.3 s as a pause.
  The seam itself stays on the beat: the exit ends there.
- `cut` lists the scenes that **start** on a hard cut: the scene before each stays whole to its last
  frame. Name every scene that opens on a still here.
- A scene shorter than twice `out` never leaves softly.
- A cut with no `seams` is written exactly as before, so an older cut of the same film still comes out
  byte for byte.

A soft seam softens how a scene leaves, not how the next one arrives: the next scene still starts on
the beat, and if it opens on a full frame (a window that is there from its first frame) the seam is
a quick dip and an arrival, which a scene detector still sees as a cut. Where the next scene builds
from a quiet first frame the detector sees nothing. The test lists both kinds; look at each in the
review strips (below), and where a dip into a full frame reads as a blink, give that scene two or
three frames of entrance or make the seam an honest hard cut.

## A part opens on its question

The viewer has a question at each turn of the story (`story.md`). The voice says it for them, in three
seconds, and the next part is an answer instead of a new topic. The picture does not write the question
out. It shows where in the film the answer is:

| Part | Its question |
|---|---|
| The demo | First question: how does it work? |
| The proof | Next question: what ran, and what's mocked up? |
| How it is built | Next question: how is it built? |

Rules that make these read as one family and not as three title cards:

- **The same move each time**: the last frame pulls back and takes its place in a strip of the film's
  parts, the next part's frame lights on the word that names it, and the camera goes in. One word a part,
  the same as on the progress bar. `assets/scenes/question.html`. A film with a map or a chart that runs
  through it can use that instead: pull back from the place just told, go in on the next.
- **No cut into it.** The scene opens on a still of the scene before, whole, and then moves it:
  `python3 scripts/still.py <scene before> [cut]` writes `assets/stills/<scene>-end.png`
  from a root with no captions, bar or seams. Take it again whenever that scene changes. The test
  compares the frame before the seam with the first frame after it and fails a step.
- **Three seconds, six beats.** "First question" is part of the spoken line. A line under five words is
  voiced too fast to follow ("How does it work?" came back in 0.8 s); "First question: how does it
  work?" takes about two seconds and gives the camera time to get there.
- **Three at the most.** A question before every scene is a tic. The hook, the problem, the name and
  the close need none.
- **The progress bar's part starts on the question scene**, so the label lights as the question is
  asked.

## The bar instead of a contents scene

Keep the progress bar; drop the read-out list. Bring the bar up early (`bar.from`: the scene after the
hook) with labels that explain themselves ("How it works", "The proof", "How it's built"), and let
each question scene light its label. The viewer always knows where they are and how much is left, and
no scene is spent saying so. A contents scene is still possible (`assets/scenes/contents.html`) for a
film whose parts are not questions, such as a release with five unrelated features, but it is the
exception.

## The music turns with the story

A bed has a shape: a groove, a breakdown, a drop, a last hit. `python3 scripts/bed.py` prints it bar by
bar. Lay the cut's `segs` out so the story's turns sit on the bed's:

- the **question** of the trust part on a hit, the answer under the **breakdown** (a quiet bed makes a
  plain statement sound honest);
- the **proof** or the biggest number on the **drop**;
- a failure or a limit under a quiet passage, the recovery on the next drop;
- the end card on the **last hit**.

Joins go only on phrase boundaries of both the film and the bed, and under a word (`versions.md`). A
new cut usually needs different `segs` from the cut it grew out of: work them out again from the scene
list instead of patching the old ones. Small changes to scene lengths (half a second here, a second
there) are how a turn is moved onto its bar; the plan check says whether each line still fits.

## When to rebuild as one film

Adding by phrases is right for the first change or two to a film its owner has approved. Rebuild
instead, as a new film in a new folder with a new name, when:

- the additions together are longer than a third of the film, or
- the owner says it does not hang together, or
- a part has to come out (taking a scene out moves every later seam off its bar).

A rebuild keeps what was approved and proven, and re-lays everything else:

1. Copy the scenes, the voice clips and the `film.json` of the newest cut into the new folder. Keep
   every clip the owner has heard; voice only the lines that are new.
2. Write the scene list fresh: lengths from the voice, parts from the story, then `segs` from the
   bed's shape. Give the cut `seams` and its question scenes.
3. Check every reused scene at its new length (below).
4. Prune the project's own checks on purpose: say which claims left with a scene and which are new.
5. The older films are not touched. Hash their files before and after.

## Reusing a scene at another length

A scene's cues are seconds from its own start, so a scene that is shortened or lengthened is a new
scene until checked:

| What to check | Why |
|---|---|
| Cues near the end | A cue after the new end never runs; text that arrives late has no time to be read (`hyperframes check` reports it as `line_unread`) |
| Every `data-duration` of a video or sub-clip in it | A clip that ends before its scene does leaves a hole, and one cut for the old length shows frames nobody chose |
| The line's start (`at`) | The same offset into a shorter scene may leave no tail before the seam |
| The stills taken from it | A scene that opens on its last frame needs the still again |
| Two views in one scene | Moving one cue can put the second view's first element over the first view's type for a few frames: step through the swap |

## Looking at the joins

- `hyperframes snapshot --review -o <dir>` writes a strip of five frames around every seam of the
  root: the fastest way to see each join. `--at t1,t2,...` with times a frame apart shows one seam
  closely.
- In the test's half-second sheets a join that works is hard to find. Look for the frame that is
  emptier than both its neighbours, and for type from two scenes at once.
- After any change to a scene's timing, `hyperframes check` again, then render, then the gate. The
  gate also checks that the render's sound is the mix on disk: a render made before the last run of
  `timeline.py` has the old timings in it and looks fine.
