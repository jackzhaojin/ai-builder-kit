# Hand-drawn diagrams, rendered and looked at before they ship

<p align="center"><img src="story.svg" alt="You describe an order flow; the skill asks what is missing, studies two worked examples, sketches an .excalidraw file with frames and a 7-color palette, renders it to PNG, spots a label running out of its box, tightens it and looks again." width="100%"></p>

**`excalidraw`** · Writes `.excalidraw` diagrams in Jack's hand-drawn brand style from your description, and renders and looks at each one before handing it over, for anyone who wants architecture or process sketches that read like a whiteboard.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You describe what to diagram: the parts and how they connect. It works from that description and does not go read a codebase on its own. |
| 02 | Clarify | It asks only what is missing: process or architecture, simple, medium or complex, the main components, and which frames connect. Then it reads all its references and studies two or three of its six worked examples, PNG and JSON side by side. |
| 03 | Sketch | It plans the frames first, then writes the `.excalidraw` JSON: roughness 1, Nunito, one box size, a frame per subsystem, elbowed arrows colored by their source, and a legend top-left from a 7-color semantic palette. |
| 04 | Render | It renders the file to PNG with `render_excalidraw.py` (headless Chromium and the real Excalidraw library) and reads the image for arrows through shapes, clipped text, alignment, spacing, frames and the legend. Here a label runs out of its box. |
| 05 | Fix | It tightens the label instead of resizing the box, renders again and looks again, 2 to 4 passes. A diagram nobody has looked at does not ship. |

## Say this

- "Create a process diagram showing our build pipeline from git push to deploy"
- "Draw the architecture of our order service"
- "Visualize this workflow as an Excalidraw diagram"
- "Diagram the data pipeline, with a frame for each subsystem"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill excalidraw     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install excalidraw@ai-builder-kit
```

## Needs

`uv`, plus a one-time `uv run --with playwright playwright install chromium` to download the browser the renderer uses.

## Read more

- [SKILL.md](../../../skills/excalidraw/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
