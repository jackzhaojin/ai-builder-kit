# draw.io diagrams in swimlanes, checked one version at a time

<p align="center"><img src="story.svg" alt="You ask for a draw.io diagram of a checkout; the skill asks the two choices you left open, builds swimlanes with a 4-color palette and a database cylinder, exports cart-v1.png with the draw.io CLI, finds an edge crossing a box, and saves a fixed v2 beside v1 for you to pick." width="100%"></p>

**`drawio`** · Writes `.drawio` XML diagrams in Jack's brand style from your description, then exports each version to PNG and checks it, for anyone who wants diagrams they can keep editing in draw.io or diagrams.net.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You ask for a draw.io diagram and describe the parts. It works from your description and does not analyze a codebase. |
| 02 | Interview | It checks eight decisions (type, complexity, frames, components, data stores, cross-cutting concerns, color axis, exception paths) and asks only the ones you left open, as multiple choice with a Recommended default. Say "defaults" to take them all. |
| 03 | Build | It plans the frames, then writes the XML one swimlane at a time, cross-frame edges last: rounded boxes in a 4-color semantic palette (User, Deterministic, Agentic, Mix) with matching stroke and font, cylinders for data stores, orthogonal edges, and dashed lines only for replies. |
| 04 | Export | It exports `cart-v1.png` with the draw.io CLI, never with `-e`, which breaks the agent's image reader, and reads the image. The first check: no edge may cross a box it does not connect. Here one does. |
| 05 | Fix | It fixes the layout instead of adding waypoints: it moves the boxes and saves `cart-v2.drawio` and `cart-v2.png` beside v1, never over it. When the checks pass you pick the winner, and that version is copied to `cart.drawio`. |

## Say this

- "Draw our system architecture in draw.io"
- "Make a diagrams.net diagram of this workflow"
- "Diagram the deploy pipeline as a .drawio file"
- "Visualize these services as draw.io XML, one swimlane per subsystem"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill drawio     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install drawio@ai-builder-kit
```

## Needs

The draw.io desktop app, whose command-line export makes the PNG (`/Applications/draw.io.app/Contents/MacOS/draw.io` on macOS, `drawio` on Linux).

## Read more

- [SKILL.md](../../../skills/drawio/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
