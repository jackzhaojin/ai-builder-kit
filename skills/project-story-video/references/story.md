# The story, beat by beat

The order is why, what, demo, how. This page says what each beat has to do, what moves in it, how long it
gets, and where films go wrong. The sentences here are for the voice: the picture shows what they mean and
does not write them out (`scenes.md`, "Plan the motion first"). The example throughout is made up: "Harbor", a log viewer a small team built, with
invented numbers. Take the order from it, not the pictures: every project needs its own image of its
own problem.

## Contents

- [Budget](#budget)
- [Hook](#hook)
- [Why: the problem and the what-if](#why-the-problem-and-the-what-if)
- [What: the solution in three sentences](#what-the-solution-in-three-sentences)
- [The parts: questions and the progress bar](#the-parts-questions-and-the-progress-bar)
- [Demo](#demo)
- [Why it matters](#why-it-matters)
- [How: built and proved](#how-built-and-proved)
- [Next: the plan and the sketch](#next-the-plan-and-the-sketch)
- [Close](#close)
- [When the project is a library or a tool](#when-the-project-is-a-library-or-a-tool)
- [A skeleton](#a-skeleton)
- [Wording traps](#wording-traps)

## Budget

Two rates, and they are not the same thing:

- **While it speaks**, the voice runs at about 2.9 words a second (3.1 is the most that still sounds
  unhurried). A line starts a tenth of a second or more after its scene does and ends half a second
  before the scene ends, so its last caption is gone before the cut. A 10 second scene therefore holds
  about 27 words, not 30. Use this rate to size one scene, and to estimate cues before a voice exists.
- **Over a whole film**, with the breaths between lines and the moments where the picture speaks, it
  comes to about 2.1 words a second. Use this rate for the length of the script.

| Film | Beats | Words in the script |
|---|---|---|
| 90 s | hook, why, what, demo, one line of how, close | about 190 |
| 2:00 | those, with a real "how" (what is real, how it was tested) | about 250 |
| 2:30 | those, with what is next, and each part opened by its question | about 310 |
| 3:00 to 3:30 | all eight | 380 to 440 |

Longer than three and a half minutes is a talk, not a film. When in doubt cut a step from the demo, not
the why or the how. `scripts/plan.py` prints both rates for a plan and names each line that would not
fit its scene.

## Hook

Five seconds. One image of the real thing and the three facts that make someone look twice, spoken as
fragments: "Forty services. One window. Two seconds." Nothing is explained yet, and nothing is claimed
that the demo will not show. Cut it from the best moments of the footage, as punch-ins on the beat.

**What moves**: the real thing, at its best three seconds. A number may sit on each; nothing else does.

## Why: the problem and the what-if

Eight to twelve seconds, two sentences.

1. **The problem, as the viewer has it.** Not what the product lacks: what the viewer's day lacks. Say
   where the thing they need already is and why they cannot reach it. "The answer is already in your
   logs, spread across forty services."
2. **The what-if**, which is the product's two halves as a question. "What if one search read them
   all, and showed you the line that matters?"

The framing carries no number of its own. It is a way of seeing, and the demo is its proof.

**What moves**: the problem as a picture with one thing wrong in it, then the same picture put right, out of
its own pieces, as the question is asked. This scene teaches the film its shapes: whatever stands for the
many things and the one place here stands for them to the end.

Tell the why before the name. A "why it matters" that comes only after the demo is too late: the
viewer has already watched the answer without knowing the question.

## What: the solution in three sentences

Ten to twelve seconds, at most three sentences, each doing one job:

1. **What it is.** "This is Harbor: one window onto every log."
2. **Who does what.** "You ask in plain words."
3. **What the machine does and where it lands.** "It searches every service and puts the answer on
   one page."

**What moves**: the name lands here, large and alone, and turns into the real system: its mark opens into the
window. Then the attention goes round the system in the order it works, one place a sentence, with one word
on each at the most. The sentences themselves are not on screen. The test of the beat is that the viewer
can repeat the idea to someone else, and they repeat what they saw happen.

If the owner dictates a sentence with a round number in it ("searches a thousand files..."), the number is
usually the shape of the sentence, not a figure. Say what the system is for; let the part on what was
real say who used it and how many.

## The parts: questions and the progress bar

For a film over two minutes, and any film that moves fast, the viewer needs to know where they are.
Two things do it, and neither is a list read out loud.

**A part opens on its question.** Three seconds: "First question: how does it work?" before the demo,
"Next question: what ran, and what's mocked up?" before the proof, "Next question: how is it built?"
before the diagram. The question is the one the viewer has by then, so the part that follows is an
answer and not a new topic. The voice asks it. **What moves**: the last frame of the scene before pulls back
into a strip of the film's parts, the next part lights as it is asked about, and the camera goes into it,
so there is no cut and the viewer sees where they are. Three at the most; the hook, the why, the name and
the close need none. `joins.md` has the scene, the still and the rules that keep them one family.

**A progress bar names the parts** and stays to the close: each part as wide as it lasts, filling as
the film plays, the current part's name bright. Bring it up with the scene after the hook
(`bar.from`). Nobody reads its labels out, so they explain themselves: "How it works", "The proof",
"How it's built", not "Part 2". It is generated from the scene list (`roots.py`, the cut's `bar` in
`film.json`), so a part cannot start at another second than its first scene, and the test measures
its fill against the clock. It is not drawn over a scene that fills the frame with a light colour,
and it is gone before the end card.

A contents scene (up to nine seconds: "Here's what's coming. How it works. The proof. ...", each part
lit as it is named, `bar.named`) is still possible, for a film whose parts are not questions. It is
the exception: it is the slowest stretch of a film, it tells the viewer the parts exist without
joining them, and owners cut it.

## Demo

Twenty-five to forty seconds of a 90 second film, forty-five to seventy-five of a longer one. The
real thing, in the order a user meets it. Each step is one
line and one shot, with its number and one word beside it so the steps add up ("01 Ask", "02 Search").

**What moves**: the recording. Then a ring that closes on the place the line is about, and the camera going in
to it. A title and a sentence beside the screen take the eye off the one thing that is real. Rules:

- A shot proves only what is in its frame. A count on screen halfway through a run is not the count at
  its end.
- Speed-ups are labelled. Crops never cut a line of text.
- The moment of payoff (the answer appears, the build goes green, the page is published) lands on the
  music's drop.
- A side feature, however charming, is a small beat and never the climax. The climax is the thing the
  product exists for.

## Why it matters

Ten to fifteen seconds after the payoff, while it is fresh: what the result means for the people in
it, in two or three short reasons. This is the value restated as something just seen, not as a promise. In
a 90 second film it is one line.

**What moves**: the proof, into a chart. What was measured flies in as small sheets, one number each, and
makes the claim; the claim lands on its bar and the bar grows beside the other one (`evidence.html`). A
case that does not count is seen to be turned away.

## How: built and proved

Twenty to sixty seconds that a submission or a pitch needs and a teaser can cut to one line. It
answers "what here is made up?" and "will it hold?".

- **Ask the question out loud, in plain words.** "Next question: what ran, and what's mocked up?" Not
  "Is it real?": an owner who heard it in film after film called it "too cheesy" (2026-12-21). Name
  the part "The proof", and say what ran and what is mocked up without the word "real".
- **What ran, what is mocked up.** What ran, on what, where. If the users, the data or the load were
  simulated or replayed, the voice says so here and says who or what played them, read from the run's own
  report and not from memory. **What moves**: the pieces of the demo leave each other; what ran stays solid,
  what did not goes hollow, under one word each ("Ran", "Replayed"). From here on hollow means that.
- **How it was tested** (**what moves**: every case, one by one, through the product; the ones that passed
  land and light, the ones that did not bounce off and stay on the floor, in sight), as counts with their units, and at least one thing that failed and what
  caught it. With a count of failures, say when they fell: two misses before the last fix read
  differently from two misses last night.
- **How it is built**, as one map in the film's own shapes: the three or four places a stranger needs, one
  word each. **What moves**: one request, as a light that runs through the map and shows what it touches, in
  the order it happens. Take the facts from the code and config, not from docs, which lag.
- A number from another run than the one on screen carries its date.

When nothing failed that you know of, do not invent a failure and do not say "nothing failed". Say
what was not tested: one machine, one browser, a tenth of the real load.

## Next: the plan and the sketch

- **The plan**: where to get it, or what happens next if the film does its job. A plan is conditional
  ("once it is out of beta", "if the pilot goes ahead") and its footage is labelled for what it is ("a rehearsal, with test
  data").
- **The sketch**: one sentence on where this could go beyond the demo, for a viewer who asks "so
  what?". It starts with "imagine", shows the demo's own size beside the bigger one (one team's logs
  beside a whole company's), and carries a label from its first frame that it is a sketch and not built. It
  keeps the product's two halves, so it reads as the same idea at another size, not as a new product.
  **What moves**: the camera, back, until the demo is one small part of the picture.

Give this part its own label on the progress bar ("What's next") so it is not a coda nobody was told about.

## Close

Ten seconds: the voice says the name and the idea in three beats. In type: the name, where to find it (one
short address or one command, never read out letter by letter), who made it, and, if the footage needs it,
one honest label (replayed data, a rehearsal), small. **What moves**: the film's own shapes, one last time,
doing the whole idea in three seconds and coming to rest over the name. The last music hit lands on that
picture, and the frame holds long enough to be the cover image.

A project with no logo sets its name in the film's own type. Do not draw a mark for it.

## When the project is a library or a tool

Something with no screen of its own (a library, a command line tool, a set of skills, an API) still
has the four parts. They bend like this:

- **Why**: the chore, shown as it is done by hand today: the same block pasted into every project, one
  after another, until one of them no longer matches.
- **What**: "What it is. What you give it. What you get back." The second sentence is the input, not
  a person's action.
- **Demo**: there is often no single climax. Show three uses, each one line and one shot (a terminal
  in a window, a diff, the output opening), and make the payoff the before and after side by side.
  Record the terminal large; a real run with its real wait, sped up and labelled, beats a typed
  simulation.
- **How**: the tests and what they cover, what it depends on, what it does not do. Download counts
  and stars are numbers like any other: source them or leave them out.
- **Next**: where to get it. This is the beat such a film exists for, so give it room: its own scene
  in a film of two minutes or more, the last five seconds before the close in a 90 second one, or the
  close itself, with the install command set in type.

## A skeleton

Made up, for shape only. Ids are the scene names; times are for a 3:00 film.

| Id | From | Voice |
|---|---|---|
| `hook` | 0:00 | Forty services. One window. Two seconds. |
| `why` | 0:05 | The answer is already in your logs, spread across forty services. What if one search read them all, and showed you the line that matters? |
| `what` | 0:14 | This is Harbor: one window onto every log. You ask in plain words. It searches every service and puts the answer on one page. |
| `works` | 0:26 | First question: how does it work? |
| `ask` ... `answer` | 0:29 | (the demo, four or five steps) |
| `matters` | 1:20 | (why it matters, with proofs) |
| `fair` | 1:35 | Next question: what ran, and what's mocked up? |
| `real` | 1:38 | The search ran on the full index. The outage on screen was replayed from a recording. |
| `tests` | 1:50 | (how it was tested, what failed, what caught it) |
| `how` | 2:07 | Next question: how is it built? |
| `built` | 2:10 | (the diagram) |
| `plan` | 2:30 | (where to get it, or what happens next, if) |
| `sketch` | 2:42 | Imagine a whole company's logs, not one team's: the same search, a bigger haystack. |
| `close` | 2:50 | Harbor. Every log. One window. One answer. |

`assets/film.example.json` and `assets/lines.example.json` are an 88 second version of this, to copy
and replace. It is a specimen of the config, not a model script: it has every beat but the question scenes,
each kept short, so its demo is three steps and its script is lighter (155 words) than a real 90
second film's. Its length shows one more thing: a cut can be any length that ends on the beat. Whole
phrases of the music matter only where the music is joined.

## Wording traps

| Trap | Why it bites | Instead |
|---|---|---|
| "Every user", "everything is found" | Rarely true of the run on screen | Say what the system lets people do, and give the real count later |
| "The first", "the only", "10x", "90% faster" | A claim with no source | A framing, or a measured number with its source |
| A contrast heard as a claim ("no scripts here" when the load was scripted) | The listener hears the wider meaning | Say the thing meant, and add the line that keeps the rest true |
| A new line that makes an older line false as heard ("three services" just before "only two are deployed") | Each is true of its own subject; together they jar | Reword the older line under a new id for the new cut |
| "Nothing failed" | Not believed, and usually not true | The count that failed, or what was not tested |
| Calling a scripted test "real users", or a replay "live" | Overclaims | Read who or what played each part from the run's own report |
| A sketch in the present tense | Heard as a product | "Imagine", "not built yet" |
| The script set in type as it is spoken | The viewer reads instead of watching, and the picture has nothing to do | What moves, and what it means; then names, numbers and one-word labels |
| Naming the people who gave feedback | Their names are theirs | "A friend", "a colleague" |
| The same phrase in three lines running | Heard as a stutter | Read each new line beside its neighbours |
| A line of three or four words ("How does it work?") | The voice says it in under a second | Give it a lead-in that is part of the line: "First question: how does it work?" |
