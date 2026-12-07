# Save a Claude.ai chat as a markdown log

<p align="center"><img src="story.svg" alt="You type /log in a Claude.ai chat; it walks the chat from the first turn, copies your prompts verbatim with attachments noted, cuts each of Claude's replies to a Response, Action and Tools line, and hands you a dated chat-prompt-log markdown file to download, with pasted secrets redacted and the /log request left out." width="100%"></p>

**`chat-conversation-logger`** · Turns the current Claude.ai chat into a dated markdown file you can download, with your prompts verbatim and Claude's side cut to a few lines, for people who keep a second brain of their AI work.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | In a Claude.ai chat you type `/log` or "log this conversation". It runs only when you ask, never on its own, even when a chat looks worth keeping. |
| 02 | Walk | Claude.ai has no history file and no per-message times, so it walks the chat itself from the first turn to the one before your request, numbering your prompts in order. |
| 03 | Write | Each prompt is copied verbatim, typos and voice-to-text slips included, under an `**Inputs**:` line that notes attachments such as images, files and pasted documents. Each reply becomes three lines: `→ Response`, `→ Action` and `→ Tools`, which names every tool, artifact and MCP call (as `mcp:server:tool`). |
| 04 | Download | It writes `chat-prompt-log-YYYY-MM-DD-{N}-{topic-slug}.md` with YAML frontmatter (date, stage, platform, topic, tags, prompt count, status) for a second brain to search, and offers it to you as a download with a two or three line note in the chat. |
| 05 | Redact | Pasted secrets such as API keys and tokens come out as `[REDACTED: API key]`, the only change it ever makes to your words. The `/log` request itself is not logged, and if it cannot see earlier turns it asks you instead of making them up. |

## Say this

- "/log"
- "log this conversation"
- "log this session"
- "save conversation log"
- "convo log"
- "archive this chat"

## Install

This one runs in Claude.ai, so it is uploaded there rather than installed with a command: zip the `skills/chat-conversation-logger` folder and add it under your Claude.ai skills. Skills enabled on your Claude.ai account also show up in Claude Code. To keep a copy beside your other skills anyway:

```bash
npx skills add jackzhaojin/ai-builder-kit --skill chat-conversation-logger     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit                       # Claude Code, once
claude plugin install chat-conversation-logger@ai-builder-kit
```

## Needs

A Claude.ai chat where Claude can run commands and create files: it reads the date with `bash_tool`, writes the log with `create_file` and offers it for download with `present_files`.

## Read more

- [SKILL.md](../../../skills/chat-conversation-logger/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
