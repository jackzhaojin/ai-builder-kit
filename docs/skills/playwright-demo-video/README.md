# A Playwright spec, turned into a narrated demo video

<p align="center"><img src="story.svg" alt="You say create a demo video and bring a Playwright spec, or auto-discover writes one; Playwright drags a card across a made-up harbor board while each caption logs its exact time, each caption becomes an ElevenLabs voice clip at that time, a long line freezes the frame so clips never overlap and music goes under at 15 percent to make demo-final.mp4, and it checks before, during and after that the demo shows real data, no error pages and no blank frames." width="100%"></p>

**`playwright-demo-video`** · Turns a Playwright spec of a web app into a demo MP4 with on-screen captions, an ElevenLabs voiceover in sync with the screen and background music, or scans the project and writes the demo spec for you. For anyone who needs to show a web app working without recording and narrating it by hand.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You bring a Playwright spec that calls `startTimestampRecording()` first and `caption()` for each line of narration, or run auto-discover, which reads the project's framework, routes and test IDs and writes the demo spec (`--focus` narrows it to one feature). |
| 02 | Record | `run-pipeline.mjs --record` runs the one test that `--grep` matches. As each caption shows on screen, the spec prints a `__CAPTION_TS__` marker with its exact time, so voice and video line up without guessing. Specs without the markers fall back to estimated times, which drift on long demos. |
| 03 | Voice | The captions become a JSON manifest you can edit, and each one becomes its own ElevenLabs clip (`caption_NN.mp3`, cached so a re-run does not pay twice), set to start 0.5 s before its caption. |
| 04 | Merge | Where a clip would run into the next one, the merge freezes the video frame long enough to fit it, so no two clips overlap and at least 0.3 s of quiet sits between them. Music is looped under the voice at 15% and faded out, which gives `demo-final.mp4`. |
| 05 | Check | Before recording, the app must show real data (it seeds some if needed) and every demo route must render without an error. During, every caption follows an assertion that what it describes is visible. After, it checks frames at 25, 50 and 75% and the bitrate, and does not deliver a blank or broken video. |

## Say this

- "demo video"
- "playwright demo"
- "generate demo"
- "auto-discover demo"
- "voiceover pipeline"
- "freeze frame merge"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill playwright-demo-video     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit                    # Claude Code, once
claude plugin install playwright-demo-video@ai-builder-kit
```

## Needs

ffmpeg and ffprobe, Node.js 18+, Playwright in the target project, and an ElevenLabs API key (`ELEVENLABS_API_KEY` in `.env`) for the voiceover. The pipeline scripts use Node built-ins only.

## Read more

- [SKILL.md](../../../skills/playwright-demo-video/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
