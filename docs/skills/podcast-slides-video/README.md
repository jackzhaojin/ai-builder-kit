# Narrated audio and a deck, cut into one video

<p align="center"><img src="story.svg" alt="You say put my slides to this audio and hand over a recording and a four-slide deck; the skill renders the slides and transcribes the audio with a time on every word, brings each slide in about 0.3 seconds before the sentence that introduces it, renders an MP4 with YouTube chapters and the cue sheet behind every cut, and hands it over only when a validator passes every cut, the audio and the anchor sentences, with a contact sheet to look at." width="100%"></p>

**`podcast-slides-video`** · Turns narrated audio (a NotebookLM audio overview, a recorded talk, a narrated walkthrough) plus the deck it talks about (PDF or PPTX) into a YouTube-ready MP4 where the right slide is on screen while it is being talked about. For anyone with a recording and a deck who wants a video they can upload.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You hand over the audio file and the deck. It checks the audio length and the page count first, and tells you if the audio talks about slides that are not in this version of the deck. |
| 02 | Transcribe | `prep.sh` renders each slide to a 1920x1080 PNG, dumps the deck text, and transcribes the audio with Whisper, with a timestamp on every word, into a readable `transcript.md`. |
| 03 | Cue | The one judgment step. The agent reads the deck and the whole transcript, then writes `slide-timeline.json`: one cue per slide change, starting about 0.3 s before the sentence that introduces the slide, each with that anchor sentence, a note on why, and a chapter title where a YouTube chapter should begin. The title card holds through a cold open, an earlier slide comes back when the audio does, and the closing recap is cut as a montage. |
| 04 | Render | `build_video.py` turns the cue sheet into the MP4 with crossfades (`--dry-run` checks the math first), copying AAC source audio instead of re-encoding it. `make_chapters.py` writes `youtube-chapters.txt`, and the cue sheet stays as the edit decision list: to move a cut, change one time and re-render. |
| 05 | Check | `validate_video.py` must end with `ALL CHECKS PASSED`: container settings, the right slide on screen after and before every cut, the fade-out, and audio identical to the source. It writes a contact sheet with one frame per cue for a person to look at, and `check_anchors.sh` transcribes windows of the finished MP4 again to confirm each anchor sentence lands. A wrong cut is fixed in the cue sheet and re-rendered, never patched in the video, and nothing is uploaded. |

## Say this

- "put my slides to this audio"
- "turn the NotebookLM podcast into something I can upload"
- "sync the deck to the narration"
- "make a YouTube version of my talk from the deck and this recording"
- "the audio kind of maps to the slides"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill podcast-slides-video     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit                   # Claude Code, once
claude plugin install podcast-slides-video@ai-builder-kit
```

## Needs

ffmpeg and ffprobe, poppler (`pdftoppm`, `pdftotext`), Python 3, and `uv`, which runs MLX Whisper on demand and brings the validator's Pillow and numpy. Whisper assumes Apple Silicon. LibreOffice (`soffice`) only when the deck is a PPTX.

## Read more

- [SKILL.md](../../../skills/podcast-slides-video/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
