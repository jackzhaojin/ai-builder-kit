# Decks that stay on brand

<p align="center"><img src="story.svg" alt="You hand it a branded PowerPoint template and ask for on-brand slides; it takes the template apart into theme colors, fonts, the slide master and layouts with shape sizes and text capacity, writes manifests to a timestamped run folder, fills the template's own layouts with new slides, and checks each slide against the template." width="100%"></p>

**`branded-pptx`** · Builds new PowerPoint slides from a brand's own template, in its theme, slide master and layouts, for anyone who needs a deck that looks like the brand team made it.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You hand it a branded template (`.pptx`) and ask for on-brand slides. The template is the single source of brand truth. |
| 02 | Take apart | It reads the template's theme colors and fonts, its slide masters and every layout, with each shape's position and size and an estimate of how much text fits in it. |
| 03 | Manifest | `analyze_template.py` writes all of it to a timestamped run folder: `brand-manifest.md`, which is read first, then theme, layouts, masters and example slides, beside a copy of the template and an `output/` folder. |
| 04 | Build | New slides fill the template's own layouts, or copies of its example slides when the template builds everything on blank slides, in theme colors and fonts. The pptx skill does the file work. |
| 05 | Check | Each slide is compared with the template's example slides: text against its capacity, brand colors and fonts, shapes that moved, and charts or images whose data is now stale, which are flagged for an update. |

## Say this

- "branded deck"
- "use this template to create"
- "make a presentation matching this brand"
- "on-brand slides"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill branded-pptx     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install branded-pptx@ai-builder-kit
```

## Needs

The [pptx](https://github.com/anthropics/skills) skill from anthropics/skills, which does all the reading and writing of the file, and `uv`, which runs the analyzer with its own Python 3.12+. Through the pptx skill: Python 3.12, markitdown, Pillow, lxml, LibreOffice and Poppler.

## Read more

- [SKILL.md](../../../skills/branded-pptx/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
