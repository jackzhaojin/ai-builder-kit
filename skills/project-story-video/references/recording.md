# Recordings: what to ask for, and what makes one usable

This skill builds a film from recordings of the project really running. It does not make them. When
there are none yet, or not enough, give the owner a list, and say for each recording what it is for.

## What makes a recording usable

- **Size and rate**: the screen at 1920x1080 or larger, 30 frames a second or more, as a file (MP4 or
  MOV), not a link to a meeting recording. A phone screen at its own resolution, upright. A small
  recording cannot be enlarged past about 2x before it is soft.
- **Large type.** Zoom the browser to 125 or 150 percent and the terminal to 18 to 20 pt. The film
  shows the recording at half its size or less, and type that is fine on the monitor is dust there.
- **Still at both ends.** Two seconds with nothing moving before the first action and three after the
  last, so there is somewhere to cut. One action at a time, with a breath between them.
- **Real waits left in.** Do not pause the recording while something loads. A wait can be sped up and
  labelled; a jump cannot be explained.
- **One thing per recording.** One feature, one flow, one terminal session. Ten short takes are easier
  to cut than one long one.
- **Nothing private in frame**: no keys, tokens or account ids, no dashboard of an account, no home
  path in a prompt, no mail or chat in another tab, no bookmarks bar, no notifications. Use a clean
  browser profile and a short shell prompt, and turn on do-not-disturb.
- **A clean ground.** Hide the dock and the tab strip where you can, or leave a margin: the film crops
  to the part the line is about.
- **Real data, or data said to be made up.** If names in the recording are invented, the film says so.
  If they are real people's, ask before showing them.
- **The cursor moves like a person's**: no circling, no selecting text to point at it.

## The recording list

Write it into the film folder's README while planning, one row per recording:

| Recording | What happens on screen | About | Serves |
|---|---|---|---|
| `search.mp4` | Type the question, press return, the results arrive | 25 s | `ask`, `search`, the hook |
| `outage-replay.mp4` | The replayed outage from its start to the line that caused it | 60 s | `answer`, `real` |

"Serves" names the lines of the script. A line with no recording behind it is either a scene made of
type (the why, the contents, a diagram, the close) or a hole: say which.

Put the recordings in one folder beside the film folder and name it in `film.json` (`footage.src`,
`footage.files`). They stay out of git with the film.

## What a recording can be said to show

Look at every recording before writing a line about it (`scripts/look.py`). A shot proves only what is
in its frame at that second. Ask the owner three things about each one and write the answers in the
README, because the film's "what is real" card is made from them:

- Was this the real system, a local build, or a mock?
- Were the people, the data or the load in it real, simulated or replayed? By what?
- When was it recorded, and has the thing on screen changed since?
