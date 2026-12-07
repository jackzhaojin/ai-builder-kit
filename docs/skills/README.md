# Skills in motion

Every skill in this kit as a short motion graphic: what you ask, what it reads, what it does, what you get and how it checks itself. 12 skills, one loop each. The graphics play right here on GitHub; the [gallery page](index.html) shows the same set in Jack's design system (open it from a clone: `open docs/skills/index.html`).

Each graphic links to its page, with the beats written out, the phrases that start the skill, and how to install it.

## Diagrams

### [Hand-drawn diagrams, rendered and looked at before they ship](excalidraw/)

<a href="excalidraw/"><img src="excalidraw/story.svg" alt="Hand-drawn diagrams, rendered and looked at before they ship" width="100%"></a>

**`excalidraw`** · Writes `.excalidraw` diagrams in Jack's hand-drawn brand style from your description, and renders and looks at each one before handing it over, for anyone who wants architecture or process sketches that read like a whiteboard.

### [draw.io diagrams in swimlanes, checked one version at a time](drawio/)

<a href="drawio/"><img src="drawio/story.svg" alt="draw.io diagrams in swimlanes, checked one version at a time" width="100%"></a>

**`drawio`** · Writes `.drawio` XML diagrams in Jack's brand style from your description, then exports each version to PNG and checks it, for anyone who wants diagrams they can keep editing in draw.io or diagrams.net.

## Video

### [Your project, as a short film](project-story-video/)

<a href="project-story-video/"><img src="project-story-video/story.svg" alt="Your project, as a short film" width="100%"></a>

**`project-story-video`** · Tells the story of a software project as a short film (90 s to 3.5 minutes) in the order why, what, demo, how, from real screen recordings, for anyone who has to show a project to people who have never seen it.

### [Narrated audio and a deck, cut into one video](podcast-slides-video/)

<a href="podcast-slides-video/"><img src="podcast-slides-video/story.svg" alt="Narrated audio and a deck, cut into one video" width="100%"></a>

**`podcast-slides-video`** · Turns narrated audio (a NotebookLM audio overview, a recorded talk, a narrated walkthrough) plus the deck it talks about (PDF or PPTX) into a YouTube-ready MP4 where the right slide is on screen while it is being talked about. For anyone with a recording and a deck who wants a video they can upload.

### [A Playwright spec, turned into a narrated demo video](playwright-demo-video/)

<a href="playwright-demo-video/"><img src="playwright-demo-video/story.svg" alt="A Playwright spec, turned into a narrated demo video" width="100%"></a>

**`playwright-demo-video`** · Turns a Playwright spec of a web app into a demo MP4 with on-screen captions, an ElevenLabs voiceover in sync with the screen and background music, or scans the project and writes the demo spec for you. For anyone who needs to show a web app working without recording and narrating it by hand.

## Decks

### [Decks that stay on brand](branded-pptx/)

<a href="branded-pptx/"><img src="branded-pptx/story.svg" alt="Decks that stay on brand" width="100%"></a>

**`branded-pptx`** · Builds new PowerPoint slides from a brand's own template, in its theme, slide master and layouts, for anyone who needs a deck that looks like the brand team made it.

## Git and review

### [Commits you can query later](jack-git-commit/)

<a href="jack-git-commit/"><img src="jack-git-commit/story.svg" alt="Commits you can query later" width="100%"></a>

**`jack-git-commit`** · For any agent or person committing work: Conventional Commits with metadata footers, pushed to the branch, so `git log --grep` works as a ledger of what was done, why and by which agent, skill or tool.

### [Two PRs for one task, pick the one to keep](competing-pr-triage/)

<a href="competing-pr-triage/"><img src="competing-pr-triage/story.svg" alt="Two PRs for one task, pick the one to keep" width="100%"></a>

**`competing-pr-triage`** · Compares two PRs or branches that different agents made for the same goal and recommends one, with a verdict per requirement, an extras check and a follow-up plan, for anyone running agents in parallel who has to decide what to merge.

## Logs and knowledge

### [Log a coding session as a dated prompt file](conversation-logger/)

<a href="conversation-logger/"><img src="conversation-logger/story.svg" alt="Log a coding session as a dated prompt file" width="100%"></a>

**`conversation-logger`** · Saves a Claude Code or Codex session as a markdown prompt log with your prompts in full and their real times, for anyone who wants a readable timeline of how a project was built.

### [Save a Claude.ai chat as a markdown log](chat-conversation-logger/)

<a href="chat-conversation-logger/"><img src="chat-conversation-logger/story.svg" alt="Save a Claude.ai chat as a markdown log" width="100%"></a>

**`chat-conversation-logger`** · Turns the current Claude.ai chat into a dated markdown file you can download, with your prompts verbatim and Claude's side cut to a few lines, for people who keep a second brain of their AI work.

### [AI docs from every repo, filed by project](ai-knowledge-harvester/)

<a href="ai-knowledge-harvester/"><img src="ai-knowledge-harvester/story.svg" alt="AI docs from every repo, filed by project" width="100%"></a>

**`ai-knowledge-harvester`** · Copies the AI docs scattered across your repos (specs, prompt logs, CLAUDE.md and AGENTS.md files, gap analyses, kickoff prompts, agent configs) and pasted AI chat exports into one private knowledge repo, organized by project. For anyone whose AI working notes live in a dozen places.

## AEM Edge Delivery

### [AEM admin changes, one call at a time](hlx-admin-api-executor/)

<a href="hlx-admin-api-executor/"><img src="hlx-admin-api-executor/story.svg" alt="AEM admin changes, one call at a time" width="100%"></a>

**`hlx-admin-api-executor`** · Runs AEM Edge Delivery Services Admin API work (`admin.hlx.page`, `api.aem.live`) one request at a time, with your review before every write and every request and response logged in `EXECUTION.md`. For admin changes where a mistake is costly, not for bulk automation.

## Making one

The template, the rules and the render check for a new skill's story are in [_template](_template/).
