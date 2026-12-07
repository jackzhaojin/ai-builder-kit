# AI docs from every repo, filed by project

<p align="center"><img src="story.svg" alt="You run the harvester on a repo called harbor, or paste a ChatGPT export; it finds CLAUDE.md, ai-docs and local-ai-docs and skips project docs, READMEs and .env, sorts each into spec, prompt log or working doc and waits for your OK, copies them into a private ai-knowledge repo under projects/harbor/harbor/ by type, with dated names and frontmatter, next to projects harvested earlier, then leaves the source untouched, commits locally and never pushes." width="100%"></p>

**`ai-knowledge-harvester`** · Copies the AI docs scattered across your repos (specs, prompt logs, CLAUDE.md and AGENTS.md files, gap analyses, kickoff prompts, agent configs) and pasted AI chat exports into one private knowledge repo, organized by project. For anyone whose AI working notes live in a dozen places.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Ask | You run it on one repo, or paste an export from ChatGPT, Claude web, Clo.ai, Copilot or any other AI tool. The knowledge repo defaults to `ai-knowledge` next to the source repo. |
| 02 | Scan | In a repo it looks for CLAUDE.md and AGENTS.md at every level, `ai-docs/`, `local-ai-docs/`, `local-only/`, and files named like prompt logs, specs, kickoffs, gap analyses and PRDs. It skips what the project needs to work (`docs/`, harness code, SKILL.md files agents load), READMEs, `.env` and lock files, build output, binaries, and anything over 50 MB. |
| 03 | Sort | Each doc gets a type: `spec`, `prompt-log`, `working-doc` (the default when unsure) or `harness-prompt`. It shows you the classified list and waits for your OK. For a paste, it asks for the project, type or title whenever they are unclear. |
| 04 | File | Each doc is copied to `ai-knowledge/projects/<repo>/<sub-project>/<type>/` as `YYYY-MM-DD-NN-slug.md`, dated from git history, with YAML frontmatter (project, type, date, why it is private, source tool and more). A simple repo repeats its name (`harbor/harbor/`), a monorepo gets one folder per sub-project, and a README.md at each level lists what is there, newest first. When a file already exists, the newer one wins and every collision is logged. |
| 05 | Safe | A harvest is a copy, not a move: the source repo is only read, and CLAUDE.md and AGENTS.md are copied with `duplicate: true` and never deleted. It commits in the knowledge repo and never pushes. It cleans up the source only when you ask, shows what it would delete first, and always keeps CLAUDE.md, AGENTS.md, `docs/` and anything the project needs. |

## Say this

In Claude Code the skill has model invocation turned off, so it runs only when you call it by name: start with `/ai-knowledge-harvester`, then say what you want.

- "harvest AI docs from ../harbor"
- "collect my prompt logs"
- "sync AI docs to knowledge repo"
- "organize my ai-docs folder"
- "save this conversation"
- "store this export"
- "add this to my knowledge repo"

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill ai-knowledge-harvester     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit                   # Claude Code, once
claude plugin install ai-knowledge-harvester@ai-builder-kit
```

## Needs

Git, and a local clone of your private knowledge repo (by default `ai-knowledge`, next to the repo you harvest from). Nothing else beyond the agent.

## Read more

- [SKILL.md](../../../skills/ai-knowledge-harvester/SKILL.md), the instructions the agent follows
- [Taxonomy](../../../skills/ai-knowledge-harvester/references/taxonomy.md), the folder layout, README templates and frontmatter
- [Why it exists](../../../skills/ai-knowledge-harvester/references/spirit.md), the design thinking behind it
- [All skills in motion](../README.md)
