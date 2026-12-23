# Cuts, versions, and adding to a finished film

Feedback on a film arrives as "add this", "say that first", "make it a bit longer". This page is how to
do that without disturbing what the owner has already approved or published.

## Contents

- [Cuts](#cuts)
- [A published file is frozen](#a-published-file-is-frozen)
- [Length comes from the music](#length-comes-from-the-music)
- [Adding a part](#adding-a-part)
- [When adding stops working](#when-adding-stops-working)
- [Saying a line another way](#saying-a-line-another-way)
- [Proving what did not change](#proving-what-did-not-change)
- [When feedback arrives mid-build](#when-feedback-arrives-mid-build)
- [Labels](#labels)

## Cuts

A cut is one key under `cuts` in `film.json`: its `total` length, `at` (the second each line starts),
`scenes`, and `segs` (the order the music's sections play in). The lines of a cut are the lines of
`audio/lines.json` whose id is in its `at`. Name a cut by its length in seconds ("180"). The `main`
cut writes files with no suffix; every other cut writes `mix-<cut>.wav`, `words-<cut>.json`,
`captions-<cut>.srt`, `compositions/captions-<cut>.html`, and renders to `renders/<name>-<cut>s.mp4`.

A project holds one `index.html`, so cuts take turns: `roots.py <cut>`, render, then `roots.py` to put
the main cut back. Say in the README which one is left in place.

Two ways to make a new film, and which applies:

- **A new film, or a new version on another day**: copy the last film's folder to a new dated folder
  and work there. Never run the scripts in an older film's folder to make something new.
- **An addition to the newest film on the same day**: stay in its folder and add a cut.

## A published file is frozen

Once a file is uploaded or sent, it is never rendered over: two renders of the same scenes are not
byte for byte the same. Before starting, hash the published file and its archived copy; after
finishing, hash them again and report that they agree. The change becomes a new file with the next
version number (`SKILL.md`, "Names and versions").

## Length comes from the music

The music bed has phrases (8 seconds at 120 BPM in 4/4, four bars). A film longer than the bed is the
bed's own sections played in a new order: `segs` lists them as `[from, to]` seconds of the bed.

- Join only from one phrase boundary to another, and on a beat of the film. `timeline.py` crossfades
  40 ms and prints each join with the level before, after and across it.
- Use the bed's shape: its breakdown under a quiet beat of the story, its drop on a reveal.
- Look first for length the bed gives for free: letting a section play on to its end can take a join
  away.
- **Put a join under a word.** The ear is on the voice there.
- A new part is therefore one or two phrases long. Voice the new lines first, add up their lengths
  with 0.15 s before and 0.5 s after each, and round up to whole phrases. Do not cut the words to fit
  a length you picked first.

## Adding a part

1. Hash what is published.
2. Write the new lines into `lines.json` where they belong, with new ids. Voice them (`vo.py` makes
   only the missing clips) and measure them.
3. Add the cut to `film.json`: copy the cut it grows from, shift every line and scene after the new
   part by the phrases added, add the new lines' starts and the new scenes, and extend `segs`.
4. Work the starts back from each seam: a line's last caption needs its 1.5 s and must be gone before
   the next cut (last word + 0.45 s before the seam).
5. Build the new scenes, each from a `motion` of its own, with the shapes and colours the film already
   uses. Cut new shots by name (`cut.py <name>`), never all of them again.
6. Run `timeline.py` and `roots.py` for **every older cut** and compare md5 with before: mix, words,
   captions and root must be unchanged.
7. Render the new cut to its own file, test it, and put the main cut's root back.

A part near the start moves everything after it by whole phrases, and the bed plays a phrase again, so
each later scene still sits on the bar it was cut to.

## When adding stops working

Each addition keeps the older scenes on their bars, which is what makes it safe, and it is also what
wears a film out: the music's breakdown and drop stay where the first cut put them while the story
around them moves, a part arrives with no hand-over, and a scene that explained the structure (a
contents list) grows with every part. When the additions are over a third of the film, when a part
has to come out, or when the owner says it no longer hangs together, stop adding. Make a new film in
a new folder from the same clips and scenes, laid out once against the music, with soft seams and a
question at the head of each part. `joins.md`, "When to rebuild as one film", has the steps. The
older films stay as they are: hash them before and after.

## Saying a line another way

A line that is reworded gets a **new id** and a new clip; the old id and clip stay for the cuts that
use them. This is what keeps every older cut reproducible. The same goes for a scene whose copy
changes: copy it under a new name.

A new line can make an older line false as heard, though each is true of its own subject. Reword the
older one for the new cut under a new id, and add a check to the project's `checks.py` that the two
wordings never meet in one script.

## Proving what did not change

- **Sound and captions of older cuts**: md5 before and after.
- **Picture of the new cut against the old**: SSIM frame by frame over the shared stretch, shifted by
  the seconds added. Two encodes of one picture score about 0.999; say the mean and the lowest frame.
  If the new cut has an overlay the old one lacks (a progress bar), crop its strip off both first.
- **Sound of the new cut against the old**: `deep_audio.py --shared` lines the two mixes up sample for
  sample and says how many seconds are the same sound.
- **The true peak is the encoder's as much as the mix's.** The same mix can come out of the AAC encode
  half a decibel hotter in another cut. Look at the true peak of every render; when it sits on the
  limit, lower that cut's `ceil` and render again.

## When feedback arrives mid-build

Finish and test the cut in hand, keep it as a step, and build the next on top with its own number. The
step costs one render and keeps every statement about "the film as it stood" true. In the README the
newest cut comes first and the steps are marked as steps.

## Labels

A version is `vMAJOR.MINOR.PATCH` with its date beside it: "v1.0.1, 2026-03-14". Major for a new
direction, minor for a real addition, patch for a fix. The number tells two files of one day apart, so
no letter goes after the date. It is in the file's name, in the README and, for an upload, in the title
and the description. Every version is kept, and older uploads stay up until the owner says otherwise.
A film that was labelled another way before (`V2`, `2026-03-14b`) keeps its old names; its next version
takes the next number.
