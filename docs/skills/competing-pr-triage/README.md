# Two PRs for one task, pick the one to keep

<p align="center"><img src="story.svg" alt="Two agents opened PRs for the same task; the skill reads both diffs and the goal doc, gives each requirement a verdict per PR, flags the PR that rewrote the spec, counts the files that map to no requirement, and recommends PR 42 with a follow-up plan you pick from." width="100%"></p>

**`competing-pr-triage`** · Compares two PRs or branches that different agents made for the same goal and recommends one, with a verdict per requirement, an extras check and a follow-up plan, for anyone running agents in parallel who has to decide what to merge.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | Two agents (or two worktrees) worked on the same goal and came back with different PRs or branches. You ask which one to keep. |
| 02 | Read | It reads both PRs and their diffs (`gh pr view` and `gh pr diff`, or `git diff main..<branch>` for local branches) and the goal doc they worked from. Every verdict must trace to a requirement in that doc, so with no goal doc it asks where the ask lives instead of inventing one. |
| 03 | Verdicts | Each requirement and success criterion gets a status per PR (Implemented, Partial, Not addressed or Reframed) and a verdict: one PR, Tie or Neither. Rewriting the spec instead of implementing it disqualifies a PR, as do silently breaking existing behavior and ticking boxes it did not do. |
| 04 | Extras | A file-level scope audit checks that every file each PR touched maps to a requirement, and counts drive-by refactors, dependency bumps and unasked README edits as extras. A short table of non-functional differences (test evidence, back-compat, blast radius) follows, and a bigger diff never wins on size alone. |
| 05 | Pick | It recommends one branch with a follow-up plan: fixes before merge, requirements still open, whether to close or salvage the other PR, and by default `gh pr merge <N> --merge`, not a squash. It ends with a short menu of next moves, doing nothing included, and runs none of them on its own. |

## Say this

- "compare PR X and PR Y"
- "which branch is better"
- "two agents gave me different PRs for the same task"
- "triage competing PRs"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill competing-pr-triage     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit            # Claude Code, once
claude plugin install competing-pr-triage@ai-builder-kit
```

## Needs

The GitHub CLI (`gh`) to read PRs by number, or plain git for local branches, plus the goal doc or spec the agents worked from.

## Read more

- [SKILL.md](../../../skills/competing-pr-triage/SKILL.md), the instructions the agent follows
- [All skills in motion](../README.md)
