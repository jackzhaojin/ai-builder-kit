# Commits you can query later

<p align="center"><img src="story.svg" alt="You say commit; the skill reads git status, checks .gitignore, stages only its own files by path, sweeps in the prompt log, splits the work into a feat commit and a docs commit with Goal, Step, Worker, Skill and Tools footers, pushes the branch, and git log --grep finds both commits later." width="100%"></p>

**`jack-git-commit`** · For any agent or person committing work: Conventional Commits with metadata footers, pushed to the branch, so `git log --grep` works as a ledger of what was done, why and by which agent, skill or tool.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You say "commit", or a worker finishes a step of its goal and needs to record it. |
| 02 | Read | It reads `git status`, the staged diff and the last few commits, and checks that `.gitignore` covers entries like `node_modules/` and `.env`. With no `.gitignore` at all, it warns and asks before going on. |
| 03 | Stage | It stages the files this work changed by path, never with `git add -A`, leaves other agents' changes alone and sweeps in untracked prompt logs, session records and retros. Mixed concerns become one commit each, in dependency order. |
| 04 | Commit | Each commit gets a Conventional Commit summary and footers for what is actually known: Goal, Step, Worker, and the Skill, Plugin, MCP server and notable Tools that shaped the change. Then it pushes the current branch unless the project says not to, and stops to ask first when the work is critical. |
| 05 | Ledger | Later, `git log --grep "Goal: ..."` finds every commit for a goal. It never runs `git add -A`, never skips hooks with `--no-verify`, and never force-pushes unless you ask. |

## Say this

- "commit"
- "/jack-git-commit"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill jack-git-commit     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install jack-git-commit@ai-builder-kit
```

## Needs

Git, and a remote to push to. Nothing else beyond the agent.

## Read more

- [SKILL.md](../../../skills/jack-git-commit/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
