# Changelog

What changed in each release of ai-builder-kit, newest first. One version covers the whole repo: it lives in `plugin.json`, `.codex-plugin/plugin.json` and the top of `.claude-plugin/marketplace.json`, and each release is tagged `vX.Y.Z` in git.

From 3.3.1 on, every push that changes a skill or plugin comes with a new version and a section here, so each update has a number. Claude Code skill plugins and `npx skills` installs follow the commit and pick up each push on their next update; the `ai-builder-kit` bundle (in Claude Code and in Codex) and the hook plugin follow the version (see "Keeping it up to date" in [README.md](README.md)).

- **Major**: a skill changes behavior that users have to know about, such as a `!` commit
- **Minor**: a new skill
- **Patch**: fixes, docs and incremental changes to a skill that already exists, a new capability in one included (since 3.3.0; up to then such a change was a minor)

The guarded hook plugin keeps its own version in `plugins/hlx-admin-api-executor-guarded/.claude-plugin/plugin.json`, because its folder only holds a symlink to the skill.

## 3.3.12 - 2026-12-23

### Added

- `project-story-video`: every scene is planned as a move before it has any words. `"motion"` in a cut says, for each scene, what moves in it and what a viewer with the sound off learns from that; `plan.py` names the scenes that have none.
- `project-story-video`: a word budget. `plan.py` and the gate count the words each scene puts on screen, twelve at the most. The gate fails a scene over it when `film.json` names `"max_words"`, as the example now does, and only reports the count when it does not, so a finished film tests as before. `"wordy"` in a cut allows one scene more, with the reason.
- `project-story-video`: the muted test. `scripts/muted.py` writes a sheet of stills for each scene with the captions and the progress bar cropped off, for someone who has not seen the script to say what happened. `references/testing.md` has how to run it and what to do with the answers.
- `project-story-video`: `"captions": {"burn": false}` leaves the captions off the picture and in the `.srt`. `SKILL.md` says when to: a film shown with sound, or uploaded with its `.srt`. Burned in is still the default.
- `project-story-video`: a new starting scene, `evidence.html`: four sheets fly along curves into a claim, one that does not count bounces off, and the claim lands on its bar of a chart, which grows.

### Fixed

- `project-story-video`: the check from 3.3.11 for one sound pulling the other down could fail a right mix where a line is spoken over a breakdown 20 dB or more under the rest of the bed. It now measures a longer stretch there. `references/testing.md` also says what to do when a film with little speech lands under the loudness window.

### Changed

- `project-story-video`: the method now puts the meaning in motion and the words in the voice, because an owner asked for "less words, more beautiful animations". `references/scenes.md` has eleven forms to reach for (a chart that builds, evidence into a claim, a flow, a map with a pulse, a count you can see, a camera move and more), when type may appear, and how to write a scene as a function of time so its moves hang on spoken words. `SKILL.md`, `story.md` and `joins.md` no longer ask for numbered sentences, titles with a line under them, or a question set in large type.
- `project-story-video`: ten of the eleven starting scenes are drawn again around a move, with 2 to 10 words each where five of them had 40 or more. A film's own scenes are copies and do not change; copy a starting scene again only if you want the new one. `question.html` now pulls the last scene back into a strip of the film's parts instead of darkening it behind the question.

## 3.3.11 - 2026-12-23

### Added

- `project-story-video`: the gate measures, on the finished sound, whether one sound pulls the other down. It holds every quarter of a second of the film against the voice by itself and the music by itself, and fails when either loses more than 1 dB (`mix.max_dip`), naming the second. Ducking, a sidechain, or a limiter or normaliser over the two all show, wherever they were put. It also fails a film whose music sits more than 14 dB under the voice (`mix.max_margin`), which is too quiet to notice. `timeline.py --stems` writes each sound by itself for this (`voice-alone.wav`, `music-alone.wav`, in place of `music.wav`), so run it again before the gate.
- `project-story-video`: `"under"` in a cut sets the music for that cut only, so a new cut can be mixed the new way beside older ones.

### Fixed

- `project-story-video`: the voice and the music still pulled each other down after 3.3.7 took the ducking out, because one limiter worked on the sum of the two. With the music at a level you can hear, it took the music down by up to 2.8 dB under loud words, and the voice by up to 1 dB, and the gate could not see it. Now the voice and the music each have a limiter that hears nothing else, and nothing works on the two together.

### Changed

- `project-story-video`: the music is set by how far it sits under the voice, `music.under`, 9 dB by default, measured on the film's own voice and bed. The old default (`music.level` 0.12) came out 15 to 18 dB under, which an owner called "way too quiet". A `film.json` that names `music.level` is mixed byte for byte as before, so finished films keep their mix. The gate does not go easy on it: a film copied from the old example (`"level": 0.12`) that passed before will most likely fail the two new checks when it is tested again. For a new cut, name `music.under`. For a finished film that was approved as it is, set `mix.max_dip` and `mix.max_margin` to what it measures. One that names neither key gets the new mix the next time `timeline.py` runs: to keep its old one, write `"level": 0.12, "duck": 0` into its `music` block. `mix.min_margin`, the floor for the hardest line, is now 5 dB (was 9): take a 9 out of a `film.json` that moves to `music.under`.

## 3.3.10 - 2026-12-21

### Fixed

- `project-story-video`: with music whose phrase is not a whole number of seconds (9.6 s at 100 BPM), the gate (`test.py`) failed every music join as off a phrase boundary, and `bed.py` left some phrase boundaries out of its list: both compared `seconds % phrase == 0` in floating point, where `28.8 % 9.6` comes out a hair over zero. Both now allow a millionth of a phrase. Films whose phrases are whole seconds (8 s at 120 BPM) test as before.

## 3.3.9 - 2026-12-21

### Changed

- `project-story-video`: the part that shows what ran and what is mocked up no longer opens on "Is it real?", which an owner who heard it in film after film called "too cheesy". `references/story.md` and `references/joins.md` now ask "Next question: what ran, and what's mocked up?", label the part "The proof" on the progress bar, and say to tell what ran and what is mocked up without the word "real". The examples (`assets/lines.example.json`, `assets/film.example.json`) and the `contents`, `two-cards` and `close` scenes say the same. No script changed.

## 3.3.8 - 2026-12-15

### Changed

- `project-story-video`: names and versions are written down as a default. Files are `yyyy-mm-dd-<topic>-vMAJOR.MINOR.PATCH`, with ISO dates and dashes; major is a new direction, minor a real addition, patch a fix; every version is kept. An upload carries its version and date in the title, inside the first 50 characters where no player cuts them off, and in the description, always when it is unlisted. This replaces the `Version 2026-03-14b.` labels. No script changed.

## 3.3.7 - 2026-12-15

### Added

- `project-story-video`: the gate measures that the music holds one level: its gain in the mix may move 0.5 dB over the film unless `film.json` asks for ducking. `timeline.py --stems` writes a third stem, `music.wav`, for it, and says in its output when ducking is on.

### Changed

- `project-story-video`: the music holds one level for the whole film instead of going down under every line and back up after it. The defaults are now `music.level` 0.12 and `music.duck` 0 (they were 0.36 and 0.75). A `film.json` that names both keys mixes as before; one that names neither gets the steady music the next time `timeline.py` runs. To keep an older film's mix, write `"level": 0.36, "duck": 0.75` into its `music` block. Ducking stays available for an owner who asks for it.

## 3.3.6 - 2026-12-09

### Added

- `project-story-video`: `scripts/gemini_review.py --prompt FILE` runs the Gemini review with a prompt of the film's own in place of the built-in one. The prompt still has to tell the model to open `film.mp4` with `read_file`; the script stops when it does not.

### Changed

- `project-story-video`: `references/gemini-review.md` gains "A film cut from a recording of a person: review every cut": what six reviews of one such film found that the gate and the deeper pass had passed (a clip ending inside a word at a stop consonant, the first sound of the next word after a clip's last, a tag on the wrong sentence in a caption, a blink that read as a glitch), how each was confirmed, what the reviews said again and again that never held, and what to put in a prompt written for one cut. `SKILL.md` points to it from the deeper pass.

## 3.3.5 - 2026-12-07

### Added

- `project-story-video`: `voice.tempo` in `film.json` (and on a `--sample` candidate) makes `vo.py` speed every clip and part take up afterwards with ffmpeg's `atempo`, keeping the pitch, with the character times divided to match and the provider's sound kept in `audio/raw/`. It is for `eleven_v4`, which ignores the `speed` setting. Without `tempo` nothing changes.

### Changed

- `project-story-video`: `references/voice.md` now puts the voices in the order an owner chose by ear after hearing whole films: their professional voice clone on `eleven_v4`, else their instant clone on `eleven_v4`, both with no audio tags and sped up 1.15 to 1.2x. The instant clone on `eleven_multilingual_v2` (the earlier pattern) was heard as "too flat", and emotion tags such as `[excited]` as shouting. It has the `voice` block, how to pick the tempo by ear and match it by measure, and the passion test behind it: pitch range, mean pitch and likeness for each take. `SKILL.md` and `references/film-json.md` point to it.

## 3.3.4 - 2026-12-06

### Fixed

- `chat-conversation-logger`: `scripts/validate_log.py` rejected every log named the way the skill says to name it, because its filename check left out the `chat-prompt-log-` prefix. It now requires `chat-prompt-log-YYYY-MM-DD-{N}-{slug}.md`, as `SKILL.md` does, and the skill's README, its examples and the repo README name files the same way.

### Repo

- `docs/skills/`: every skill as a short motion graphic that plays on GitHub, each with a page of its beats, trigger phrases and install lines, plus a gallery (`docs/skills/README.md`, and `index.html` in Jack's design system).
- `docs/marketplace-versioning.md` and its animated page explain how each install path picks up a push. Writing it showed that Claude Code takes the bundle's version from `plugin.json`, as Codex does; the docs now say so.

## 3.3.3 - 2026-12-06

### Added

- `project-story-video`: an optional review by Gemini after the test gate, for owners who have Google's Antigravity CLI (`agy`) and a Google AI Pro subscription. Gemini watches and listens to the render itself and can catch what a transcript cannot, such as a word whose start was cut off or a word said with the wrong vowel. The new `references/gemini-review.md` covers asking the owner first (the film goes to Google and uses their quota), how to hand it the video (its `read_file` tool, not an `@` mention), a probe clip for a new setup, the prompt, cost and time, and how far to trust it: on one film 2 of 16 findings were real defects nothing else caught and about half were false, so every finding is checked before anyone acts on it. `scripts/gemini_review.py` runs it, checks that only `read_file` was used, and writes the findings in order of time; `--dry-run` and `--parse` call nothing. Nothing else in the skill changes, and nothing needs `agy`.
- `project-story-video`: `references/voice.md` says how to fix a word the voice says wrong by respelling it only for the voice and putting the script's spelling back in the clip's character times, and to check the first word of a clip after a lead-in cut.

## 3.3.2 - 2026-12-05

### Added

- `project-story-video`: `"voice.lead_in"` in `film.json` (optional, for example `"All right."`). `vo.py --parts` says it first in every request and cuts it off at the pause after it, so the "ah" an expressive clone tends to open a request with lands there, not on the film's first line. Films without it are voiced exactly as before. `references/voice.md` says what it fixed, and which settings add fillers inside a request (style above 0, low stability).

## 3.3.1 - 2026-12-05

### Changed

- `project-story-video`: `references/voice.md` has a new section on what a whole film voiced by part found. `vo.py --parts` has now been run against the provider on a whole film (measured, cut and rendered, not yet heard by its owner), so it is off the "Not tested yet" list. The section covers:
  - choosing the tone on one part by ear, trying `style` in small steps
  - where part takes cut cleanly (only at a pause), and voicing a line alone when it ran into the next
  - checking any word that takes far longer than its letters, since whole-clip transcripts miss stutters and fillers
  - listening for "um" and "uh" with whisper.cpp and a prompt full of fillers before choosing a take, and fading one out only between the quiet points either side
  - deciding `heard_as` from the voice by itself, not the finished mix
  - how a slower voice moves a music drop by a whole phrase, where the spare seconds go, and moving each scene's cues with its words
  - budgeting about three times the script's characters for a film voiced by part

### Repo

- Versioning: a new capability or any other incremental change to an existing skill now gets a patch release. Minor is only for a new skill. Under this rule 3.3.0 would have been a patch.

## 3.3.0 - 2026-12-05

### Added

- `project-story-video`: a film can be narrated in its owner's own cloned voice. The new `references/voice.md` covers the three ways to voice a film, the pattern one owner chose by ear (an instant clone, a plain script, the likeness from the settings), a listening test to run before any line is voiced, what two whole films found, and how to remake a finished film in a new voice.

  New in the scripts:
  - with no real `voice_id` in `film.json`, the voice comes from `ELEVENLABS_VOICE_ID` in the environment or a `.env`, so a cloned voice's id stays out of git. An id in `film.json` always wins
  - a candidate for `vo.py --sample` can carry its own model and settings, to try one voice several ways
  - `"level_lines"` in the `voice` block brings every line to the level of the middle one, for a voice whose clips come back at different levels
  - `"ends"` in the `voice` block leaves out a sound that a clip carries after its last word
- `project-story-video`: `vo.py --parts` says each part of a film in one request and cuts it into one clip per line, for a cloned voice whose lines come back like different takes when each is its own request. `"parts"` in the `voice` block names the lines of each part. Every take is kept (`audio/parts/`, `audio/takes/`) and a clip that is already there is left alone. Where the voice ran one line into the next with no pause, neither line is cut, and `vo.py` without `--parts` then says those lines. `--recut` cuts saved takes again and calls nothing. This was proven on one film's saved audio and against a stand-in for the provider: it has not yet made a real request, and nobody has listened to a clip it cut. Without `--parts`, `vo.py` does what it did before.
- `project-story-video`: `unscripted.py` lists the sound in a voice clip that the script does not have, by line and second: a held word or a hesitation between two words, and a sound after the last word, with the second to put in `"ends"`. `--takes` sets a line's takes side by side. It only reports and never fails a film. `timeline.py` prints the same findings in one line of its output and writes the same files as before.

### Fixed

- `project-story-video`: with a fast voice, a caption too long for one line could not be split into two halves that each stay the minimum time. It is now split where both halves get the most time, and a caption's time is measured to the next caption of its line instead of to the line's end. An earlier film, checked when this was made, came out byte for byte the same.

### Changed

- `project-story-video`: for a film remade in a voice more than about a tenth faster or slower, `references/voice.md` now says to give each scene the length its line needs and lay the music out again. Keeping the old scene lengths left more pauses than the film it came from.

### Repo

- `CLAUDE.md` asks for the version impact of a change to an existing skill before the edit, with a table from new skill to breaking change.
- CI runs on `actions/checkout`, `actions/setup-node` and `actions/setup-python` version 7.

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
