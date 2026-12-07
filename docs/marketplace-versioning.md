# How one push reaches every install

The same `skills/` folder ships five ways: one Claude Code plugin per skill, the Claude Code bundle, a hook plugin, the Codex bundle and `npx skills`. Each one decides "is there an update?" by looking at something different. This page follows one change through all five.

**The animated version:** [marketplace-versioning.html](marketplace-versioning.html), in Jack's design system, with a step-by-step sequence (play, pause, step) and a "forgot the bump" scenario. GitHub shows HTML as source, so open it from a clone: `open docs/marketplace-versioning.html`.

Checked 2026-12-06 with Claude Code 2.1.317 and Codex CLI 0.162.1, by installing from GitHub into a throwaway Claude Code config. The bundle was at 3.3.3.

## Five things that look like a version

| Signal | Example | Lives in | Read by |
|--------|---------|----------|---------|
| Head commit | `4b95a77` | Git. Every push makes one | Claude Code skill plugins (`excalidraw@ai-builder-kit`). Claude Code keeps a one-commit clone of the marketplace and uses its head as the version of any plugin that names none |
| Version in `plugin.json` | `3.3.3` | The root `plugin.json`, copied to `.codex-plugin/plugin.json` and the top of `.claude-plugin/marketplace.json` (where it is only a label) | The `ai-builder-kit` bundle, in Claude Code and in Codex |
| Hook plugin version | `1.1.1` | `plugins/hlx-admin-api-executor-guarded/.claude-plugin/plugin.json` | Claude Code, for that plugin. Its skill is a symlink, so nothing else in its folder moves |
| Folder hash | per skill | GitHub's tree, saved in the `npx skills` lock file | `npx skills update`, one skill at a time |
| Git tag | `v3.3.3` | Git | People. No installer checks it, unless someone pins the marketplace to it (`#v3.3.3`) |

## One change, step by step

You change `project-story-video`, bump 3.3.3 to 3.3.4 and push. Five people then update, each through a different path. Nobody's install changes until its owner asks: auto-update is off by default for marketplaces outside Anthropic's.

```mermaid
sequenceDiagram
    autonumber
    actor You
    participant GH as GitHub main
    participant CI as CI check-repo
    participant CS as Claude Code skill plugin
    participant CB as Claude Code bundle
    participant CH as Claude Code hook plugin
    participant CX as Codex bundle
    participant NX as npx skills
    You->>You: edit skills/project-story-video
    You->>You: bump plugin.json 3.3.3 to 3.3.4, changelog section
    You->>GH: push, tag v3.3.4
    GH->>CI: check-repo against the commit before the push
    CI-->>GH: passes, skills changed and the version moved
    CS->>GH: update excalidraw
    GH-->>CS: new head commit, reinstall
    CB->>GH: update ai-builder-kit
    GH-->>CB: 3.3.4 is not 3.3.3, reinstall
    CH->>GH: update the guarded plugin
    GH-->>CH: still 1.1.1, nothing to do
    CX->>GH: codex plugin marketplace upgrade (was at 3.1.0)
    GH-->>CX: 3.3.4 is not 3.1.0, straight to 3.3.4
    NX->>GH: npx skills update
    GH-->>NX: only project-story-video's folder changed, download it
```

Had the bump been forgotten, `check-repo` would fail before the push and CI would go red after it, but the commit would already be on `main`. Skill plugin and `npx skills` users would get the change on their next update. Every bundle user, in Claude Code and in Codex, would not, because the number they compare did not move.

## Who gets which push

| Install path | Compares | README-only push | Skill change, version bumped | Skill change, no bump |
|--------------|----------|------------------|------------------------------|-----------------------|
| Claude Code skill plugin | The marketplace's head commit | Updates (same files) | Updates | Updates |
| Claude Code bundle | `version` in the root `plugin.json` | No | Updates | Misses it |
| Claude Code hook plugin | Its own `plugin.json` version | No | Only if its own number moved | Misses it |
| Codex bundle | `version` in the root `plugin.json` (seen on a real install) | No | Updates | Misses it |
| `npx skills` | Each skill folder's hash | No | Only the skills that changed | Only the skills that changed |

## People on different versions

Nobody walks through the releases in between. An update fetches the head of `main` and compares one value, so an install last updated at 3.1.0 lands on the newest version in one move, the same as one updated yesterday. An install that is not updated stays where it is. To stay behind on purpose in Claude Code, pin the marketplace to a tag: `/plugin marketplace add jackzhaojin/ai-builder-kit#v3.3.3`.

## The rule in this repo

Every push that changes `skills/` or `plugins/` bumps the version in the same push, with a changelog section and a tag, so every path above sees it. A push that only touches the repo's own files (README, CI, these docs) needs no bump.

| Change | Bump |
|--------|------|
| Fix, docs, or more in an existing skill (old inputs give the same output) | Patch, 3.3.3 to 3.3.4 |
| A new skill | Minor, 3.3.4 to 3.4.0 |
| Changes what users rely on | Major, with a `!` commit and a Breaking note |
| The hook plugin's skill changed | The hook plugin's own number too, 1.1.1 to 1.1.2 |

`node scripts/check-repo.mjs` compares with `origin/main` before the push and fails when a skill changed without a bump. CI runs it again against the commit before each push. The steps are in [CLAUDE.md](../CLAUDE.md) under "Versioning a change" and "Cutting a release".

## Sources

- [Claude Code: versions and updates](https://code.claude.com/docs/en/plugins/loading.md): version order (plugin manifest, then marketplace entry, then the source's commit), the cache keyed by version, auto-update defaults
- [Claude Code: keep users up to date](https://code.claude.com/docs/en/plugins/host-marketplace.md): a fixed version string with new commits means users do not receive them
- Tested 2026-12-06: with no version anywhere, the bundle falls back to the commit; with a `version` in the root `plugin.json`, Claude Code uses it; the marketplace's top-level `version` is not used
