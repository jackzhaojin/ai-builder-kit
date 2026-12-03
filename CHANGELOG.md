# Changelog

What changed in each release of ai-builder-kit, newest first. One version covers the whole repo: it lives in `plugin.json`, `.codex-plugin/plugin.json` and the top of `.claude-plugin/marketplace.json`, and each release is tagged `vX.Y.Z` in git.

Installs do not wait for a release. Skill entries carry no version, so every push to `main` that touches a skill reaches users on their next update (see "Keeping it up to date" in [README.md](README.md)). A release is a checkpoint that says what those pushes added up to.

- **Major**: a skill changes behavior that users have to know about, such as a `!` commit
- **Minor**: a new skill or a new capability in one
- **Patch**: fixes and docs

The guarded hook plugin keeps its own version in `plugins/hlx-admin-api-executor-guarded/.claude-plugin/plugin.json`, because its folder only holds a symlink to the skill.

## 3.2.0 - 2026-12-02

### Added

- `project-story-video`: a film that grew by adding parts can now be rebuilt as one film instead of a stack of parts. The new `references/joins.md` covers:
  - giving every seam a cause: a hard cut, a soft seam, a carried picture, or no seam because both sides are one scene
  - opening each part on its question over the last frame of the scene before
  - letting the progress bar do the job of a contents scene
  - putting the music's turns where the story turns
  - when to rebuild instead of adding another part
  - what to check when a scene is reused at another length

  New in the scripts:
  - `"seams"` in a cut makes scenes leave softly from the root's own timeline. A cut without it is written exactly as before
  - `roots.py --bare` writes the scenes only
  - `still.py` saves a scene's last frame, for the next scene to open on
  - `bed.py` lays out the music bed bar by bar
  - a starting `question` scene
  - `"on_cut"` in the plan check marks a line that has to start on its scene's first frame
- `project-story-video`: two new checks in the test gate. One compares the render's sound with the mix on disk, which catches a render made before the last timeline run. The other compares a scene that opens on a still with the frame before it.

### Fixed

- `project-story-video`: the test gate takes each scene's full-size frame at the second the cut's `sheet` gives, so the frame no longer lands mid-move. When the handover has not yet copied `captions<suffix>.srt` next to the film, the gate reads it from the film folder and says so. The docs now say what `timeline.py --stems` also rewrites, and that every script except the gate uses the main cut when none is named.

## 3.1.0 - 2026-12-02

### Added

- `project-story-video`: tell a software project's story as a short film in the order why, what, demo, how, from real screen recordings, with HyperFrames scenes, an ElevenLabs voiceover and a beat-locked music bed. One `film.json` per film drives scripts that hold no project data: a plan check that needs no voice or footage (and says what to record when there are no recordings yet), the voice and music mix with captions, footage cuts, the root page and a generated progress bar, several cuts of one film, a test gate on the finished MP4 (captions against a transcript, every on-screen number against a declared source, loudness, cuts on the beat, the progress bar against the clock) with a hook for a project's own checks, and a deeper pass that measures sound and motion an agent cannot hear or watch. It also covers adding a part to a finished film without touching what is published, handing over, and the title, description and chapters of an upload. A project that makes more than one film keeps its facts in a small skill of its own that depends on this one.

## 3.0.0 - 2026-11-16

### Breaking

- `jack-git-commit`: commits and pushes finished work to the current branch by default instead of never pushing. A project that should not push has to say so in its own instructions. Public repos get a read of the diff before the push, critical work still stops to ask, and force-push stays off. The skill also stages exact paths instead of `git add -A`, no longer asks to approve each commit, and splits mixed changes into separate commits without asking.

### Fixed

- `hlx-admin-api-executor-guarded` (plugin 1.1.0): the guard hook only caught `-X POST` written with a space. It now treats any explicit write method, request body or upload as a write (`-XPOST`, `--request=DELETE`, `-d`, `--data-binary`), covers the `api.aem.live` host, and still lets GETs through.
- `hlx-admin-api-executor`: sites authored in Document Authoring accept an Adobe IMS token as `Authorization: Bearer`, so the skill uses that instead of a cookie copied from DevTools, and it names the `api.aem.live` org/sites path form.
- `branded-pptx` and `podcast-slides-video`: their Python scripts declare dependencies inline (PEP 723) and run with `uv run`, so nothing has to be installed into the system Python.
- `excalidraw`: eval benchmark evidence paths are relative.

### Changed

- `hlx-admin-api-executor-guarded` (plugin 1.1.1): the plugin's skill is a symlink to `skills/hlx-admin-api-executor` instead of a copy that could drift, and the hook uses exec form. Its version now lives only in its `plugin.json`.

### Repo

- CI runs `scripts/check-repo.mjs`, the Claude Code plugin validator and ShellCheck on every push to `main` and every PR.
- This changelog and the `vX.Y.Z` release tags. `v2.0.0` was tagged after the fact on the commit that introduced it.
- README and CLAUDE.md refreshed, `AGENTS.md` is a symlink to `CLAUDE.md`, and the docs name `plugin.json` as the manifest Codex reads first.

## 2.0.0 - 2026-09-13

First release with a version number, set when the repo became a Codex marketplace as well (`plugin.json`, `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`). Added the `excalidraw` and `podcast-slides-video` skills.

Skills: `ai-knowledge-harvester`, `branded-pptx`, `chat-conversation-logger`, `competing-pr-triage`, `conversation-logger`, `drawio`, `excalidraw`, `hlx-admin-api-executor`, `jack-git-commit`, `playwright-demo-video`, `podcast-slides-video`. Plugin: `hlx-admin-api-executor-guarded` 1.0.0.

Before 2.0.0 the repo had no version. Its history goes back to 2026-03-22 in `git log`.
