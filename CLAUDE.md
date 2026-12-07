# CLAUDE.md

This file provides guidance to AI coding agents working in this repository. Claude Code reads it as CLAUDE.md; `AGENTS.md` is a symlink to it for Codex and others.

## What This Repo Is

A collection of skills, plugins, and hooks for AI coding agents, distributed three ways from the same `skills/` folder: `npx skills add jackzhaojin/ai-builder-kit` (any agent), the Claude Code plugin marketplace (`.claude-plugin/marketplace.json`), and the Codex plugin marketplace (`.agents/plugins/marketplace.json` plus the portable `plugin.json`).

## Architecture

### Skills vs Plugins

- **Skills** (`skills/`): Standalone SKILL.md + optional scripts/references/assets. Self-contained, single-purpose. Installed individually.
- **Plugins** (`plugins/`): Bundle a skill + hooks (e.g., PreToolUse guardrails). Have `.claude-plugin/plugin.json` metadata. Installed as a unit.

### Key Directories

| Path | Purpose |
|------|---------|
| `skills/` | Standalone skills (each has SKILL.md) |
| `plugins/` | Bundled skill + hook packages |
| `.claude-plugin/marketplace.json` | Claude Code marketplace: one entry per skill (`source: ./skills/<name>`, `strict: false`), the `ai-builder-kit` bundle (`source: ./`), and the hook plugins |
| `.agents/plugins/marketplace.json` | Codex marketplace: the `ai-builder-kit` bundle pointing at the repo root |
| `plugin.json` | The bundle's manifest in the portable [Agent Plugins](https://agent-plugins.org) format, with Codex's display fields under `extensions.com.openai`. Codex reads this one first (per the Codex plugin docs, checked 2026-10-25). Claude Code reads its `version` too, as the version of the `ai-builder-kit` bundle (tested 2026-12-06 with Claude Code 2.1.317); the top-level `version` in `.claude-plugin/marketplace.json` is only a label |
| `.codex-plugin/plugin.json` | Codex's older manifest location, still read as a fallback. Keep `name`, `version` and `description` in sync with `plugin.json` (the check script enforces it) |
| `CHANGELOG.md` | What changed in each release, one `## X.Y.Z - yyyy-mm-dd` section per bundle version (the check script requires one for the current version) |
| `scripts/check-repo.mjs` | Convention checks `claude plugin validate` does not cover (README rows, marketplace entries, frontmatter, symlinks, version bumps, manifest sync, changelog section) |
| `docs/` | Docs for people using or maintaining the kit, outside any skill. `docs/skills/<name>/` holds each skill's story: an animated `story.svg` that plays on GitHub and a `README.md` page, with the gallery (`docs/skills/README.md`, `index.html`) built by `docs/skills/_template/gallery.py`. `marketplace-versioning.md` (and its animated `.html`) explains how each install path picks up a push. Nothing here ships to installs as a skill, and a change here needs no version bump |
| `.github/workflows/validate.yml` | CI: check-repo, the Claude Code validator and ShellCheck on every push to `main` and every PR |
| `local-only/` | Local testing/scratch (gitignored) |
| `local-ai-docs/` | Private AI prompt logs (gitignored) |

### Skill Structure

```
skill-name/
├── SKILL.md           # Required. YAML frontmatter (name, description) + markdown body
├── scripts/           # Executable code (Python/Bash)
├── references/        # Deep-dive docs loaded on-demand
└── assets/            # Templates, files used in output
```

SKILL.md frontmatter fields: `name` (slug), `description` (trigger phrases + when-to-use), optionally `context: fork` and `disable-model-invocation: true`.

### Plugin Structure

```
plugin-name/
├── .claude-plugin/plugin.json   # Metadata (name, version, author). Version is required
├── hooks/hooks.json             # Hook registration, exec form: "command": "bash", "args": ["${CLAUDE_PLUGIN_ROOT}/hooks/x.sh"]
├── hooks/*.sh                   # Hook implementations (executable)
└── skills/<name> -> ../../../skills/<name>   # Symlink to the canonical skill, never a copy
```

Claude Code dereferences a symlink that points elsewhere in the marketplace when it installs from GitHub, so the cached plugin is self-contained (verified 2026-10-25 against a git-hosted install). A local-path marketplace skips such links, so test hook plugins with `claude --plugin-dir plugins/<name>`, which follows them in place.

The symlink means a change to the skill does not touch the plugin folder, so the folder's commit SHA does not move. That is why hook plugins pin `version` in their `plugin.json` (and only there, not in the marketplace entry): bump it whenever the hook or a linked skill changes. `node scripts/check-repo.mjs` fails when you forget (against the upstream branch, or `--base <ref>`), and CI runs it against the previous commit.

## Development

### Testing a skill locally

Claude Code does not load `skills/` from a repo root, only `.claude/skills/`. To try a skill while editing it, symlink it into the target project: `.claude/skills/<name>` for Claude Code, `.agents/skills/<name>` for Codex and OpenCode. Do not `npx skills add` a local path over an existing GitHub install of the same skill; the lock file would then point at the clone instead of GitHub.

### Testing a plugin locally

Enable in `.claude/settings.local.json`:
```json
{
  "enabledPlugins": {
    "plugin-name@ai-builder-kit": true
  }
}
```

### Installing skills from this repo

```bash
npx skills add jackzhaojin/ai-builder-kit --list          # List available
npx skills add jackzhaojin/ai-builder-kit --skill <name>   # Install one
```

### Testing branded-pptx

Requires `uv` (the script's inline metadata pulls Python 3.12+ and defusedxml) and the [anthropic pptx skill](https://github.com/anthropics/skills) installed globally. Test templates go in `local-only/` (gitignored):

```bash
uv run skills/branded-pptx/scripts/analyze_template.py \
  local-only/test/template.pptx --output-dir local-only/test/runs --run-id
```

Each run creates a timestamped folder with manifests, template copy, and `output/` for generated .pptx/.pdf.

### Testing playwright-demo-video

Requires ffmpeg/ffprobe (`brew install ffmpeg`), Node.js 18+, and a target web project with Playwright installed. Voiceover needs `ELEVENLABS_API_KEY`. Pipeline scripts are zero-dependency Node (`node --check skills/playwright-demo-video/scripts/*.mjs` to syntax-check). Demo output goes in the target project, not this repo.

### Testing project-story-video

Requires the HyperFrames CLI (`hyperframes`, Node 22+), ffmpeg/ffprobe and Python 3.9+ with numpy (or `uv`, which reads each script's inline metadata). The voiceover needs `ELEVENLABS_API_KEY` (and takes the voice from `ELEVENLABS_VOICE_ID` when `film.json` names none); nothing else spends. The scripts hold no project data: everything comes from a `film.json` in the film folder, and they run with that folder as the current directory. A smoke test that needs no voice, footage or key:

```bash
mkdir -p local-only/story/audio && cd local-only/story
cp ../../skills/project-story-video/assets/film.example.json film.json
cp ../../skills/project-story-video/assets/lines.example.json audio/lines.json
python3 ../../skills/project-story-video/scripts/plan.py         # checks the plan: scenes on the beat grid, every line in its scene
python3 ../../skills/project-story-video/scripts/roots.py        # writes index.html and the progress bar
python3 ../../skills/project-story-video/scripts/vo.py --dry-run # lists the clips it would make, calls nothing
```

The scripts were split out of a real film's own scripts and proven against it: with that film's `film.json` they rewrote its seven cuts byte for byte (mix, captions, word times, root, progress bar) and its test gate reported the same values. That film is private, so it is not in this repo. When changing `timeline.py`, `roots.py` or `test.py`, keep their output formats: the gate reads the timeline's printed "music splice at ..." lines and the markup of the generated captions and bar. `vo.py --parts --recut` and `unscripted.py` call nothing and need no key, so a change to how a part is cut or a clip is measured can be proven on a film's saved audio (`audio/parts/`, `audio/vo/`, `audio/takes/`) before any request is made. Never put a film's facts into the skill: it is public, and a project's facts belong in that project's own video skill.

## Release checklist

1. Before changing an existing skill, decide what the change means for people who already use it (see "Versioning a change" below). Then edit it. Keep `SKILL.md` under 500 lines; move detail to `references/`.
2. Validate: `node scripts/check-repo.mjs` (it also compares with the upstream branch and fails when `skills/` or `plugins/` changed without a version bump), `claude plugin validate skills --strict` and `claude plugin validate .claude-plugin/marketplace.json --strict`. Codex has no validator CLI; check-repo confirms the Codex and portable manifests agree. CI runs all of this plus ShellCheck.
3. New skill: add a README.md row (alphabetical, with the Last Modified date) and a `.claude-plugin/marketplace.json` entry (copy an existing skill entry, no `version`). Changed skill: bump its Last Modified date, and if a hook plugin symlinks it, bump that plugin's `version`. Either way, bump the bundle version in the same push (see "Cutting a release"), and make sure the skill's story in `docs/skills/<name>/` still tells the truth: a new skill gets one (see `docs/skills/_template/README.md`), and a changed one gets its beats checked.
4. Commit in Conventional Commits format with provenance footers (the `jack-git-commit` skill), then push it with its release tag. This repo is public, so read the diff first.
5. Consumers get it on their next update (see "Keeping it up to date" in README.md). Jack's laptop: run the `update-skills` skill or `../jack-dev-server-configs/local/update-skills.sh`.

### Versioning a change

Every push that changes anything under `skills/` or `plugins/` bumps the bundle version in the same push, so every update has a number (Jack, 2026-12-05). Claude Code skill plugins and `npx skills` installs carry no version: a skill plugin's version is the marketplace's latest commit, and `npx skills` compares each skill folder's hash, so they see each push either way. The bundle is different: Claude Code and Codex both take its version from `plugin.json`, so bundle users see nothing, new skills included, until the number moves, and the number is how anyone else tells there is an update. How each install path picks up a change, with an animated sequence: [docs/marketplace-versioning.md](docs/marketplace-versioning.md). `check-repo.mjs` fails when the number did not move. Decide which number before you edit an existing skill, not after.

| Change | What to do |
|--------|------------|
| New skill | Minor bump in the same push. Add it any time: nobody depends on it yet, so it cannot break anyone. Pick a name and trigger phrases that do not collide with the existing skills, since bundle users get it in every session |
| Fix or doc change, same behavior | Patch bump in the same push |
| Incremental change to an existing skill: a new capability, flag, script or reference, old behavior unchanged (the same inputs give the same output) | Patch bump in the same push, like a fix. An incremental change gets an incremental version (3.3.0 to 3.3.1), never a minor one, however large the diff (Jack, 2026-12-05) |
| Changes what users already rely on: a trigger, step, script flag, file format, output or default is renamed, removed or changed | Look for a way to make it opt-in first, the way `"seams"` in `project-story-video` leaves a cut without it byte for byte the same. If it has to break, make it a `!` commit with a major bump in the same push, and a Breaking changelog bullet that says what users have to do |
| Only the repo's own files change (README, CLAUDE.md, CI, `scripts/`) | No bump: installs do not change. Note it under Repo in the next release |
| Skill is symlinked into a hook plugin | Also bump that plugin's `version` (check-repo fails if you forget) |

### Cutting a release

Every push that changes `skills/` or `plugins/` is a release. Several commits in one push share one bump; two pushes get two numbers.

1. Pick the number from the changes since the last tag (`git log v<last>..HEAD --oneline`): major when a skill changes behavior users have to know about, minor only for a new skill, patch for everything else: fixes, docs and incremental changes to a skill that already exists. v3.3.0 was cut as a minor for an incremental change before this rule was written; do not take it as the example.
2. Set it in all three places: `plugin.json`, `.codex-plugin/plugin.json` and the top-level `version` in `.claude-plugin/marketplace.json`. Never on individual skill entries.
3. Add a `## X.Y.Z - yyyy-mm-dd` section at the top of `CHANGELOG.md`, grouped as Breaking, Added, Fixed, Changed and Repo, one bullet per skill that names it in backticks. Write it for someone who installed the skill, not for a reviewer of the code.
4. Run `node scripts/check-repo.mjs` (it fails without the changelog section), commit as `chore(release): vX.Y.Z`, then tag and push both: `git tag -a vX.Y.Z -m "vX.Y.Z"`, `git push`, `git push origin vX.Y.Z`.

## Conventions

- SKILL.md descriptions must include trigger phrases ("Use when the user says...")
- Keep SKILL.md body under 500 lines; split detail into `references/` files
- Edge cases go in situation → action tables, not prose
- Safety rules in bold with "Never..." prefix
- Skills that depend on other skills declare it in SKILL.md description and body (no formal dependency mechanism exists yet)
- Adding a skill: create `skills/<name>/SKILL.md`, add a README.md table row (with Last Modified date), add a marketplace entry to `.claude-plugin/marketplace.json` (copy an existing skill entry), and add its story in `docs/skills/<name>/` from the template, then run `uv run docs/skills/_template/gallery.py`. The Codex bundle picks it up automatically.
- Do not add `version` to skill entries in `.claude-plugin/marketplace.json`: with no version, Claude Code uses the marketplace's latest commit SHA as the version, so every push to main is an update for skill plugins
- Validate before committing: `node scripts/check-repo.mjs`, `claude plugin validate .claude-plugin/marketplace.json --strict` and `claude plugin validate skills --strict`
- Share files with symlinks, never copies, and keep the Claude-side path canonical: `skills/<name>` is the real folder, hook plugins link to it, and `AGENTS.md` is a symlink to `CLAUDE.md`
- Hook commands use exec form (`"command": "bash", "args": [...]`) so a path with spaces cannot split; the validator warns on unquoted `${CLAUDE_PLUGIN_ROOT}`
- Keep skills Codex-compatible: only `name` and `description` in frontmatter are portable, Codex ignores Claude-only keys such as `allowed-tools` and `context`, and the SKILL.md body should not depend on Claude-only tools without a plain-shell fallback
- Python scripts in skills carry PEP 723 inline metadata (`# /// script` block) and run with `uv run <script>`; never create or commit a `.venv`, `node_modules` or `pyproject.toml` inside a skill folder. OpenCode scans every nested `SKILL.md`, and a Playwright venv once leaked three skills
- Pin CDN imports in render templates (see `skills/excalidraw/scripts/render_template.html`); an unpinned "latest" broke rendering on 2026-09-13
- Commit and push finished work without asking. This repo is public, so read the diff for secrets and personal data first. Never force-push
