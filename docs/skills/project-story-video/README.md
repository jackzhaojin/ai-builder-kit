# Your project, as a short film

<p align="center"><img src="story.svg" alt="You ask for a film about a project you built; it reads your real screen recordings and one film.json and checks the plan, lays out why, what, demo and how on the music's beat grid with the voice over a music bed that you can hear and that holds one level, renders a film with captions and a progress bar, and a test gate measures the finished file." width="100%"></p>

**`project-story-video`** · Tells the story of a software project as a short film (90 s to 3.5 minutes) in the order why, what, demo, how, from real screen recordings, for anyone who has to show a project to people who have never seen it.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You ask for a hype video, a promo, a submission video or the story of your project. It also works before anything is recorded: then it plans the film and tells you what to record. |
| 02 | Plan | It looks at your real screen recordings frame by frame, on contact sheets, and puts everything about the film that is not code into one `film.json`: line timings, the music's beat, the shots, and for every scene what moves in it and what that means. `plan.py` checks the plan with no key and no footage. |
| 03 | Timeline | The story runs why, what, demo, how. Each scene is a HyperFrames composition that starts on the music's beat grid, the voiceover is laid in line by line, and the music sits 9 dB under it at one level. Neither turns the other down. |
| 04 | Film | You get the rendered MP4: real footage in windows on a dark stage and motion graphics that show what the voice says, with a dozen words a scene at the most; captions on the picture or beside it; and, when the cut has one, a progress bar that names the parts. |
| 05 | Gate | `test.py` measures the finished file: captions against the script, every number on screen against its source, loudness, whether the voice or the music pulls the other down, cuts on the beat. An agent cannot hear or watch, so every sheet it writes is still looked at, someone who has not seen the script says what happened in each scene from stills alone, and the hand-over names the seconds a person should listen to. |

## Say this

- "tell the story of my project"
- "make a video about what I built"
- "hype video", "promo", "teaser", "submission video"
- "add a part to the video", "add a progress bar"
- "test the video"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill project-story-video     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install project-story-video@ai-builder-kit
```

## Needs

The HyperFrames CLI (Node 22 or newer), ffmpeg and ffprobe, Python 3.9+ with numpy (or `uv`), and an ElevenLabs API key for the voiceover, which is the only spend. Optional: the owner's own cloned ElevenLabs voice, and a review by Gemini, which needs Google's `agy` CLI and a Google AI Pro subscription and runs only on the owner's word.

## Read more

- [SKILL.md](../../../skills/project-story-video/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
