# Handing over and uploading

## Contents

- [What to hand over](#what-to-hand-over)
- [The README of a film](#the-readme-of-a-film)
- [The message](#the-message)
- [Uploading](#uploading)
- [Title, description, chapters, tags](#title-description-chapters-tags)
- [After the upload](#after-the-upload)

## What to hand over

| File | How | Why |
|---|---|---|
| The master | `renders/<name>.mp4` (the name has the date and the version), H.264 1920x1080 30 fps yuv420p, AAC, moov atom first | The file of record |
| Captions | `cp captions<suffix>.srt renders/<name>.srt` | For players that take a sidecar. With no captions on the picture (`captions.burn`) this file is the only place they are: upload it with the film |
| Contact sheet | `python3 <skill>/scripts/sheet.py renders/<name>.mp4` | The whole film at a glance |
| Cover | `ffmpeg -ss <a second of the end card> -i renders/<name>.mp4 -frames:v 1 -vf scale=1280:720:flags=lanczos -q:v 2 renders/<name>-cover.jpg` | A thumbnail; under 2 MB |
| Phone copy | `ffmpeg -i renders/<name>.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -c:a copy -movflags +faststart renders/<name>-preview.mp4` | About 13 MB for three minutes; a master is often too large to send to a phone |
| New-sound reel | The stretches with new sound only, audio cut from the mix before encoding | A minute of listening instead of the whole film |
| Reports | The gate's `report.md`, the claims table, the deeper pass | The proof |

Copy the finals and reports to wherever the owner keeps masters, compare each copy byte for byte, and
never work inside that folder.

## The README of a film

Written for the owner and for whoever makes the next film. Newest cut first.

1. What the film is, why it was made (the owner's words), and where it is published.
2. The script as a table: time, line id, voice, what is on screen.
3. What was chosen and why, including what was not said.
4. Where every number and claim comes from (the claims script's output).
5. Voice (takes, and why a take was set aside), music (each join with its levels), mix.
6. How to make it again, command by command.
7. Test results point by point, including every allowance added to a check and why.
8. **What was not verified**, plainly: nobody has listened; it was watched as frames.
9. What a viewer could still misread.
10. The upload record: the text exactly as uploaded, and what was read back.

## The message

- **First lines**: the link or path to the film, a phone-sized copy, what is new, whether it is
  published, whether anything needs the owner. If the report may be relayed or cut short, the first
  few hundred characters must stand alone.
- **Then what the owner has not seen**: wording chosen for them (title, description), a choice made
  between two readings of their words, anything loosened or gone wrong (a needless retake, an
  allowance added to a test).
- **Then the proof, short**: counts and hashes.
- Quote the owner where their words decided something. Where a dictated phrase was read as another
  word, show it in brackets; where a phrase was not understood, say it was not acted on.
- Say what is still for their ear, with the seconds to listen at.

## Uploading

**An upload needs the owner's own words, and who can see it.** A yes to an older question names the
older file: ask again when the film has changed. When the owner says "upload" without a visibility,
prepare the least public one the earlier versions had, and have their word before it goes. Never
public on a guess; changing visibility later is theirs too.

Use the owner's own upload tool or the platform's API with their sign-in. Before any call that
writes: do a dry run and read all of it, so that exactly one video will be created and none changed;
and give the upload a long timeout, because a run killed after the upload but before its id is
recorded will upload a second copy next time. If sign-in is refused, stop: signing in is the owner's.

A new version is a new video beside the old ones, which stay up as they are. Do not notify
subscribers for drafts.

## Title, description, chapters, tags

Worth doing even for an unlisted video, so it is ready the day it is made public.

- **Title**, 100 characters at most. Lead with the hook and carry the terms people search for; the
  product's name can come last. Players cut titles at about 60 characters, so the first 60 must say it.
- **The version and the date are in the title and in the description**, always for an unlisted video:
  the owner will have several versions up and has to tell them apart in a list. Keep the hook short
  and put both right after it, inside the first 50 characters, so no player cuts them off:
  "One search for every log (v1.0.1, 2026-03-14): how Harbor finds the line that matters". Count the
  characters. For a public video, ask whether the version belongs in the title; the description has it.
- **Description.** Its first two lines are what a search result shows: the question the film asks and
  what the thing is in one sentence, then "v1.0.1, 2026-03-14" at the start of the second line. Then
  a short paragraph per part of the story. Say what was simulated and what is made up. Say a plan is a plan and a sketch is a sketch. Then the chapters, a
  paragraph on what the footage is, a line that says what this version changed and which came before
  it ("v1.0.1, 2026-03-14: the music holds one level. v1.0.0 came first."), the credit, and
  up to three hashtags. No angle brackets.
- **Chapters**: the first at 0:00, at least three, each 10 seconds or longer (two that are closer
  become one), every chapter line also in the description.
- **Tags**: lead with what people search; about 500 characters in all.
- **Cover**: the end card works.

## After the upload

Read the video back from the platform and compare: who can see it, the file's size in bytes against
the master, title and description character for character, every chapter line, the cover. Read back
the earlier videos too and confirm nothing else changed. Hash the master and its archived copy again:
from now on that file is never rendered over. Record the id and the text as uploaded in the film's
README and in the project's skill.
