# film.json

Everything about one film that is not code. It sits at the top of the film folder; every script reads
it through `scripts/film.py` and none holds project data. `assets/film.example.json` is a small one to
start from. Only `name` and `cuts` are required: everything else has a default. A key the scripts do
not know is ignored, so a project can keep notes of its own in the file; a misspelled key is ignored
too, and its default is used without a word.

## Contents

- [Top level](#top-level)
- [cuts](#cuts)
- [bar: the progress bar](#bar-the-progress-bar)
- [seams: how scenes leave](#seams-how-scenes-leave)
- [voice](#voice)
- [music and mix](#music-and-mix)
- [captions](#captions)
- [look](#look)
- [footage](#footage)
- [What the test gate reads](#what-the-test-gate-reads)

## Top level

| Key | Meaning | Default |
|---|---|---|
| `name` | Base name of the finished files, with the date and the version (`2026-03-14-harbor-story-v1.0.0`; `SKILL.md`, "Names and versions"): `renders/<name>.mp4` for the main cut, `renders/<name>-<cut>s.mp4` for the others | required |
| `main` | The cut whose files carry no suffix | the first cut |
| `fps`, `width`, `height` | The film's frame rate and size | 30, 1920, 1080 |
| `note` | A comment written into every root page | none |
| `cuts` | The film's cuts, by name | required |
| `checks` | Path, from the film folder, of the project's own test checks (see [What the test gate reads](#what-the-test-gate-reads)) | none |
| `max_words` | The most words of its own type a scene may show, a number counted as one. Named here, the gate fails a scene over it; without the key `plan.py` and the gate count against 12 and only report. Start with 12 | 12, reported |
| `work` | The folder, in the film folder, where the scripts keep what is not the film: stems, logs, sheets, test and deep-test reports. Keep it out of git | `.film` |

## cuts

`"cuts": {"90": {...}, "180": {...}}`. Name a cut by its length in seconds. A script takes the cut
from its command line (`timeline.py 180`) and the main cut when none is named; `test.py`, `sheet.py`
and the deep scripts find the cut from the length of the file they are given.

| Key | Meaning |
|---|---|
| `total` | The cut's length in seconds |
| `at` | `{line id: second}`: when each line's first word starts. The lines of the cut are the lines of `audio/lines.json` whose id is here, in the file's order |
| `scenes` | `[[composition id, start, duration], ...]` in order. Starts are on the beat grid |
| `motion` | `{scene id: {"moves": "...", "means": "..."}}`: for every scene, what moves in it and what a viewer with the sound off learns from that. Written before the scene is built; `plan.py` names the scenes that have none, and `muted.py` puts it in the key of the muted test |
| `wordy` | `[[scene id, words, why], ...]`: a scene that may show more words than `max_words`, how many, and the reason, which the gate prints |
| `segs` | `[[from, to], ...]`: the sections of the music bed, in seconds of the bed, in the order they play. A section that does not start where the last one ended is a join (40 ms crossfade) |
| `note` | A comment written into this cut's root page |
| `under` | `music.under` for this cut only: a new cut can set its music without changing the older cuts in the file |
| `ceil` | The limiter's ceiling for this cut, when its render's true peak sat on the limit (default `mix.ceil`) |
| `bar` | The progress bar, if the cut has one (below) |
| `sheet` | `{scene id: second}` (or a list of seconds): the frame of each scene the contact sheet shows, and the gate's full-size frame of it (a list gives `full-<scene>.png`, `full-<scene>-2.png`, ...). Default: 62% into the scene |
| `quiet` | `[[line before, line after, why], ...]`: pauses between lines that are meant to be long |
| `line_scene` | `{line id: scene id}` for a line that is spoken in a scene with another id (two lines in one scene) |
| `on_cut` | `[line id, ...]`: lines meant to start on their scene's first frame (two words on a drop, in a scene too short for a lead), so `plan.py` does not ask for a tenth of a second |
| `seams` | How scenes leave, if they leave softly (below). Without it every seam is a hard cut and the root is written as it always was |
| `numbers` | Extra `{number: source}` for this cut only |

## bar: the progress bar

`roots.py` writes `compositions/progress-<cut>.html` from this and adds it to the root on its own
track, over the scenes and under the captions.

| Key | Meaning |
|---|---|
| `parts` | `[[label, first scene id], ...]`: each part starts with a scene and lasts until the next part's first scene; parts are as wide as they last |
| `from` | The scene at whose start the bar appears (the scene after the hook, or a contents scene). Default: the first scene |
| `to` | The scene at whose start it is gone (the close). Default: the end |
| `hide` | Scenes it is not drawn over (a scene that fills the frame with a light colour) |
| `named` | Seconds into the `from` scene at which the voice names parts 2 to n: each label answers its name. Only for a film with a contents scene |

## seams: how scenes leave

`roots.py` writes one tween per soft seam into the root's own timeline, on the leaving scene's host
element, so no scene animates its own exit. `joins.md` says which seam wants which kind.

| Key | Meaning | Default |
|---|---|---|
| `out` | Seconds a scene takes to leave (it fades and softens), ending on the seam | 0.2 |
| `blur` | Pixels of blur at the end of the exit; 0 for a plain fade | 8 |
| `cut` | Scenes that **start** on a hard cut: the scene before each stays whole to its last frame. Name every scene that opens on a still (`still.py`) | none |

A scene shorter than twice `out` does not leave softly. `roots.py` stops on a name in `cut` that the
cut does not have.

## voice

| Key | Meaning | Default |
|---|---|---|
| `voice_id` | The ElevenLabs voice. Leave it out to take the voice from `ELEVENLABS_VOICE_ID` (the environment, or a `.env` found like the key's): the place for a cloned voice's id when this file is in git. An id here always wins | `ELEVENLABS_VOICE_ID` |
| `voice_name` | Its name, for the README | none |
| `model` | The speech model | `eleven_multilingual_v2` |
| `output_format` | | `mp3_44100_128` |
| `settings` | Passed as `voice_settings`: `stability`, `similarity_boost`, `style`, `use_speaker_boost`, `speed` | the provider's |
| `tempo` | How much faster every clip and part take is made after it comes back (ffmpeg `atempo`, pitch kept; character times divided by it; the provider's sound kept in `audio/raw/`). For `eleven_v4`, which ignores `speed`: 1.15 to 1.2 for one owner's clones (`voice.md`) | 1, as it came |
| `candidates`, `sample_lines` | `{name: voice id}` and line ids for `vo.py --sample NAME`, to try a voice before choosing. A candidate can also be `{"voice_id": ..., "model": ..., "settings": {...}, "tempo": ...}` to try a model or settings on the same voice: what it leaves out is the film's | none |
| `level_lines` | `true`: `timeline.py` brings every line to the level of the middle one (the spoken part of each clip, measured). For a voice whose clips come back at different levels, as a cloned voice at a low stability does; a stock voice does not need it | off: the clips are mixed as they are |
| `ends` | `{line id: second of its clip}`: where the line really ends, for a clip that came back with a sound after its last word. `timeline.py` leaves the rest of the clip out. `unscripted.py` finds them and names the second | none |
| `parts` | `{part name: [line id, ...]}`: the lines each request of `vo.py --parts` says together, for a cloned voice whose lines come back like different takes when each is its own request. A part's lines are in the order of `audio/lines.json`, and no line is in two parts. A line in no part is left to `vo.py` without `--parts`, which does not read this key | none |

Each line is sent with its neighbours in `lines.json` as context, so a line voiced while it sits
between the wrong neighbours may be read with the wrong rise or fall. A part is sent as one text,
with a blank line between its lines and no neighbours.

`vo.py --parts` keeps what each request returned in `audio/parts/<part>/t<n>.mp3` with its timings
and a `t<n>.cut.json` (where it was cut, and which take each line became), writes each line it
could cut as a take, `audio/takes/<line id>/t<n>.mp3` + `.json`, and gives a line with no clip in
`audio/vo` that take as its clip. `voice.md`, "Voicing a film by part", has the steps.

`voice.md` has the settings an owner chose for their own cloned voice, and the listening test.

## music and mix

| Key | Meaning | Default |
|---|---|---|
| `music.file` | The bed | `audio/music_raw.mp3` |
| `music.lead` | Seconds trimmed from the bed's start so its beats fall on the grid | 0 |
| `music.beat` | The beat grid in seconds (0.5 at 120 BPM): scene seams and hard cuts sit on it | 0.5 |
| `music.phrase` | The bed's phrase in seconds (8 at 120 BPM, 4/4, four bars): joins go from one phrase boundary to another | 8 |
| `music.under` | How far the music sits under the voice, in dB, measured over the spoken parts of the film. One gain for the whole film, so it is the same under a line and between lines. Raise it a dB or two when a line's margin is under `mix.min_margin` | 9 |
| `music.level` | The way to set the music before 3.3.11: a share of its loudest sample. A film that names it and not `music.under` gets the older mix (below). Leave it out of a new film | none |
| `music.duck` | Leave it at 0. How far the music goes down under each line (0.75 = down to a quarter), only for an owner who asks for ducking: music that keeps getting quieter and louder is distracting | 0 |
| `music.crossfade` | Seconds of crossfade at a join | 0.04 |
| `music.prompt`, `music.seconds` | For `music.py`, which makes a bed once: what it should sound like, and its length. Make the bed at least as long as the longest cut, or plan to play sections of it twice (`segs`) | none |
| `mix.lufs` | Target loudness of the mix | -13.8 |
| `mix.ceil` | The highest the mix may peak (0.79 is -2 dBFS). The voice's limiter and the music's share it | 0.79 |
| `mix.min_margin` | The least the voice must sit over the music, in dB, in any line | 5 |
| `mix.max_margin` | The furthest the music may sit under the voice, in dB, over the whole film. Past it the music is too quiet to notice, and the gate fails | 14 |
| `mix.max_dip` | What either sound may lose to the other in any quarter of a second, in dB, before the gate fails | 1 |
| `mix.window` | `[low, high]`: the loudness the finished file must measure, in LUFS | `[-15.0, -13.5]` |
| `mix.true_peak` | The highest true peak the finished file may have, in dBTP | -1.0 |

**How the mix is made.** `timeline.py` measures the voice where it speaks and sets the music
`music.under` dB below it, so the distance is the same whatever voice and bed a film has (a share of the
music's loudest sample, as `music.level` is, came out anywhere from 15 to 18 dB under for one bed and two
voices). The voice then goes through a limiter that hears only the voice, and the music through one that
hears only the music. Their two ceilings add up to `mix.ceil`, so the sum cannot pass it and nothing has
to work on the two together. One limiter over the sum is a hidden ducker: at a level where the music can
be heard, it took the music down by up to 2.8 dB and the voice by up to 1 dB, a quarter of a second at a
time, in a test with made-up sound.

The voice is pushed at most 8 dB over its limiter's ceiling. Past that a limiter squashes a voice more
than it lifts it, so a film with long stretches of music and no voice can land under `mix.lufs`:
`timeline.py` says by how much.

**An older film keeps its mix.** A `film.json` that names `music.level` and not `music.under` is mixed
exactly as it was, byte for byte, with one limiter over the sum. A film that names neither was mixed
at `"level": 0.12, "duck": 0` from 3.3.7 to 3.3.10, and at `"level": 0.36, "duck": 0.75` before that:
write those two in to get its mix again. To give an older film the mix of today, name `music.under`,
and take out a `mix.min_margin` of 9 that came with the old example: it is the floor for the hardest
line, and with the music 9 dB under on average some lines are closer than that.

To find `lead`, look at where the bed's first hits fall and trim so that each lands on a multiple of
`beat`. A beat that is also a frame boundary (0.5 s at 30 fps) lets every cut be on the beat and on a
frame.

## captions

| Key | Meaning | Default |
|---|---|---|
| `max_chars` | A clause wider than this is split in two near its middle | 48 |
| `min_show` | The least a caption stays on screen, in seconds | 1.5 |
| `hold` | How long a caption stays after its last word when nothing follows at once | 0.45 |
| `burn` | `false` leaves the captions off the picture: `roots.py` does not host them and the gate and the deeper pass do not look for them there. The `.srt` is written as always and goes up with the film. `true` for a film that plays muted in a feed or in a player with no captions of its own | `true` |
| `band` | `[top, height]` in px of the strip the captions sit in, where the gate looks for each one in the picture | `[922, 96]` |

A caption is one clause of a line, split at its punctuation. A clause that would be on screen under
`min_show` is joined to the next one (the last clause of a line to the one before it), and a caption
wider than `max_chars` is then halved near its middle. A clause can be too short to stand alone and
too wide once joined: `timeline.py` prints every caption under `min_show`, and the gate fails on one.
Change the words or the punctuation, not the rule.

## look

`ground` and `ink` (the page's background and type colours), `font` (the CSS font family of the root,
the captions and the bar's labels), `accent` (the bar's fill), `comment` (a comment for the root's
CSS). Scenes carry their own styles; these are only what the generated pages need.

## footage

| Key | Meaning |
|---|---|
| `src` | The folder of recordings, as a path from the film folder (`../recordings`). They can be anywhere; they are read, never changed |
| `files` | `{short name: file name}` |
| `shots` | `{shot name: [file short name, source start, seconds on screen, speed, crop or null]}`, empty until the recordings exist and have been looked at; crop is `[x, y, w, h]` in the source's pixels. `cut.py` writes `assets/footage/<shot name>.mp4` at 30 fps with a keyframe every 10 frames |
| `up` | `{shot name: width}`: enlarge a crop once, here, to the width it is shown at |
| `stills` | `{name: [file in <src>/stills, [x, y, w, h]]}`: crops of still images |

## What the test gate reads

| Key | Meaning |
|---|---|
| `numbers` | `{"1,204": "where it comes from"}`: every number that appears in the scenes' own type. A number on screen that is not here fails the gate |
| `heard_as` | Regular expressions for differences between the script and a speech model's transcript that are spellings of the same sounds (`"'forty' heard as '40'"`). A difference passes only if one matches. Add one only for a difference that came up |
| `never_say` | `[{"pattern": "...", "why": "...", "flags": "i"}]`: wordings that must not be in the scenes, the script or the root. The pattern is run over the raw files (everything under `compositions/`, so every cut's scenes and generated captions, `audio/lines.json`, and the `index.html` on disk, which is the root of the cut `roots.py` wrote last), comments and markup included, so write it for the wording and not for a word that a class name could hold |
| `max_words`, each cut's `wordy` | How many words of its own type a scene may show ([top level](#top-level), [cuts](#cuts)) |
| `min_type` | The smallest type size allowed in the scenes, the captions and the bar, in px (default 28) |
| `checks` | The project's hook. The gate imports this file and calls `run(ctx)`; `ctx` has `here` (the film folder), `film` (this file, loaded), `cut`, `suffix` (what the cut's files carry, empty for the main cut), `mp4`, `out` (the folder the gate writes to), `words`, `lines`, `scenes`, `script`, and the functions `check(ok, text)` and `say(text)` |
