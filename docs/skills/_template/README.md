# Making a skill story

Every skill in this kit gets a short motion graphic that tells what it does, plus a page that GitHub renders with the graphic playing. This folder holds the template and the render check. Follow it for a new skill, and when a skill's behavior changes, check its story still tells the truth.

## What each skill gets

```
docs/skills/<skill-name>/
├── story.svg    # the motion graphic: one 18 s loop, plays as an image on GitHub
└── README.md    # the page GitHub shows when you open the folder
```

## story.svg

Start from [story.svg](story.svg) in this folder. Keep its frame, header, caption line, beat rail, colors and timing classes; replace the stage.

**Hard rules, because GitHub shows the file as an `<img>`:**

- No `<script>`, no `<foreignObject>`, no external fonts, images or links. Everything is inline. Motion is CSS `@keyframes` inside the SVG's own `<style>`, wrapped in `<![CDATA[ ... ]]>`.
- Never put `var(...)` in an SVG attribute such as `fill="var(--ok)"`: browsers do not read it there. Give the element a class and set the color in the `<style>`.
- The base styles are the finished frame. Animations only start elements from hidden. With reduced motion on, every animation is switched off and the still must tell the whole story on its own.
- Light and dark both work: colors come only from the custom properties on `.abk`, which the template redefines under `prefers-color-scheme: dark`. Draw the background rect, so the graphic never depends on the page behind it.
- Fonts fall back from Jack's faces (Playfair Display, Inter, JetBrains Mono) to Georgia, the system sans and the system mono, which is what most GitHub readers see. Leave room for the fallback to be wider.
- Under 40 KB. No unique ids are needed beyond the title and desc, since each file is its own image.

**Look (Jack's design system v3, "Editorial Field Notes"):** warm paper and ink, one lavender accent, hairline borders, no drop shadows, labels in uppercase mono, radius 4, 6 or 10. Green and red only for a real pass or fail. Use the topic colors (cyan, amber, rose, blue) only when a picture needs to tell categories apart.

**Story:** 4 to 6 beats, 5 by default: usually what you ask, what it reads, what it does, what you get, and the check or guardrail that makes it trustworthy. Show the work as pictures: cards, files, terminals, arrows, slides, waveforms, tables. Do not fill the stage with paragraphs. Each beat has one caption line of at most about 80 characters, and the rail at the bottom names the beats in one or two words.

**Words:** plain English, true to the skill's `SKILL.md`. No feature the skill does not have. No em or en dashes, no exclamation marks, no "seamless", "powerful", "leverage" or "effortless". The repo is public: example data is made up (an `acme-site`, a `harbor` app), never a real project, person, email or path.

## README.md

```markdown
# <What it does, in a few plain words>

<p align="center"><img src="story.svg" alt="<the whole story in one sentence>" width="100%"></p>

**`<skill-name>`** · <one sentence: what it does and who it is for>

## The story

| | Beat | What happens |
|---|---|---|
| 01 | <rail word> | <one or two sentences, true to SKILL.md> |
| ... | | |

## Say this

- "<a real trigger phrase from the SKILL.md description>"
- ...

## Install

` ` `bash
npx skills add jackzhaojin/ai-builder-kit --skill <skill-name>     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install <skill-name>@ai-builder-kit
` ` `

## Needs

<what it needs to run, from the skill's Requires line, or "Nothing beyond the agent.">

## Read more

- [SKILL.md](../../../skills/<skill-name>/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
```

## Checking it

```bash
xmllint --noout docs/skills/<skill-name>/story.svg
uv run docs/skills/_template/render.py docs/skills/<skill-name>/story.svg --out <a scratch folder outside the repo>
```

`render.py` seeks the animation to exact times and saves frames in light and dark, plus `still.png` with reduced motion on. Look at every frame: nothing overlaps or runs out of its card, text stays between x 48 and 912, the caption and rail match the beat on screen, and the still is complete.
