# Log a coding session as a dated prompt file

<p align="center"><img src="story.svg" alt="You call conversation-logger in Claude Code or Codex; it reads each prompt's real time from the agent's history file, names the log with today's next stage number so the folder lists in time order, keeps your prompts word for word with one line each for Claude's side, and starts a new file at stage 0 on a new day." width="100%"></p>

**`conversation-logger`** · Saves a Claude Code or Codex session as a markdown prompt log with your prompts in full and their real times, for anyone who wants a readable timeline of how a project was built.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | In Claude Code you call it by name, `/conversation-logger` (or `/conversation-logger:conversation-logger` after a plugin install), because the skill is set never to start on its own there. In Codex, "log this session" or "convo log" is enough. It checks `$CLAUDECODE` and `~/.codex/` to tell which agent it is running in. |
| 02 | Read | It reads each prompt's time from that agent's history file (`~/.claude/history.jsonl` or `~/.codex/history.jsonl`) instead of guessing. Where there is no history file, as with GitHub Copilot, it uses the current time and notes that earlier times are approximate. |
| 03 | Number | The file is `prompt-log-YYYY-MM-DD-{N}-{topic-slug}.md`, where `{N}` is the highest stage number already in the folder for today, plus one (or 0 for the first log). Sorting by name then lists the logs in time order. It saves into `ai-docs/` or `docs/` when they exist, and asks when the place is not clear. |
| 04 | Log | Each prompt gets a heading with its time, then your words in full, file paths and code included. Claude's side gets one `→ Response:` line and one `→ Action:` line, with no summary sections. |
| 05 | New day | A new calendar day always starts a new file at `N = 0`; it never appends to yesterday's log. A clear change of phase also starts the next file, and a gap of more than two hours usually does. |

## Say this

- `/conversation-logger`, or `/conversation-logger:conversation-logger` after a plugin install (in Claude Code it runs only when you call it by name)
- "log this session"
- "convo log"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill conversation-logger     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit                  # Claude Code, once
claude plugin install conversation-logger@ai-builder-kit
```

## Needs

Claude Code or the Codex CLI, and `python3` to read the agent's history file. GitHub Copilot works too, with approximate times.

## Read more

- [SKILL.md](../../../skills/conversation-logger/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
