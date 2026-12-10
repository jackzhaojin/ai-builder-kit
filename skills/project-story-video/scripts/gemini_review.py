#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""An optional review of a finished film by Gemini, through Google's Antigravity CLI (agy). See references/gemini-review.md.

  python3 gemini_review.py renders/<name>.mp4 [--model M] [--timeout 15m] [--prompt FILE] [--dry-run] [--film DIR]
  python3 gemini_review.py --parse <out.ndjson> [-o DIR]

It copies the render into .film/gemini/<name>-<time>/ as film.mp4, writes prompt.txt there, runs agy in that folder
and keeps its stream as out.ndjson. Then it checks that the only tool used was read_file on film.mp4, takes the JSON
out of the answer and writes review.json and review.md (the findings by time). --dry-run prints the command and the
prompt and copies and calls nothing. --parse reads a saved out.ndjson again and calls nothing. The run sends the film
to Google and uses the owner's Gemini quota: run it only on their word. Every finding is a lead to verify, not a verdict.
"""
import datetime, json, pathlib, re, shutil, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

PROMPT = """Open film.mp4 in this folder with your read_file tool, so that the video itself (its picture and its \
audio track) is given to you. Use no other tool: no run_command, ffmpeg, whisper or anything else, and write no \
files. Then review the film, picture and sound together.

Return a JSON object with "overall_readiness" (1 to 10), "summary", and "defects": an array of objects with \
"timestamp" (mm:ss or mm:ss-mm:ss), "category", "severity" (low, medium or high), "description" and \
"fix_suggestion". Check for:
- Audio-visual sync and pacing: dead air over 1.5 s, cuts mid-breath, rushed transitions.
- Audio quality: clipping, echo, background noise, uneven volume between parts.
- Visual readability: small or blurry text, captions covering content, glitches, black frames.
- Delivery and narrative: filler words, repeated points, words that do not match what is on screen.
Also flag every word that is mispronounced, and every word whose start or end is cut off, with its timestamp.

Reply with only the JSON object."""


def seconds(stamp):
    """The first mm:ss (or h:mm:ss) of a timestamp, in seconds; anything else sorts last."""
    m = re.search(r"(\d+(?::\d+)+(?:\.\d+)?)", str(stamp))
    if not m:
        return float("inf")
    t = 0.0
    for part in m.group(1).split(":"):
        t = t * 60 + float(part)
    return t


def parse(ndjson, out):
    """Check the run's tools, take the answer's JSON, write review.json and review.md. Returns the exit code."""
    tools, result = [], None
    for line in ndjson.read_text().splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        step = e.get("step_update") or {}
        if step.get("step_type") == "tool" and step.get("state") == "DONE":
            p = (step.get("tool_info") or {}).get("parameters") or {}
            p = json.loads(p) if isinstance(p, str) else p
            tools.append((step.get("tool_name"), str(p.get("Path", ""))))
        if e.get("event") == "result":
            result = e["result"]
    if result is None:
        print(f"{ndjson}: no result event, so the run did not finish (see err.txt beside it)."); return 1
    if result.get("status") != "SUCCESS":
        print(f"{ndjson}: the run ended with status {result.get('status')}."); return 1
    wrong = [t for t in tools if t[0] != "read_file" or not t[1].endswith("film.mp4")]
    if not tools or wrong:
        print("Tools used: " + (", ".join(f"{n} {p}" for n, p in tools) or "none") +
              ". Only read_file on film.mp4 gives Gemini the video itself: this answer is not a review of the film.")
        return 1
    text = result.get("response", "")
    (out / "response.txt").write_text(text)
    a, b = text.find("{"), text.rfind("}")
    try:
        review = json.loads(text[a:b + 1])
    except ValueError:
        print(f"No JSON object in the answer: read {out / 'response.txt'}."); return 1
    defects = sorted(review.get("defects", []), key=lambda d: seconds(d.get("timestamp")))
    (out / "review.json").write_text(json.dumps(review, indent=2) + "\n")
    cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
    rows = [f"| {cell(d.get('timestamp', ''))} | {cell(d.get('severity', ''))} | {cell(d.get('category', ''))} | "
            f"{cell(d.get('description', ''))} | {cell(d.get('fix_suggestion', ''))} |" for d in defects]
    md = (f"# Gemini review: leads to verify, not verdicts\n\nReadiness {review.get('overall_readiness', '?')} of 10, "
          f"{len(defects)} findings. {review.get('summary', '')}\n\n| Time | Severity | Category | Finding | Suggested fix |\n"
          "|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    (out / "review.md").write_text(md)
    secs = result.get("duration_seconds")
    print(f"{len(defects)} findings, readiness {review.get('overall_readiness', '?')} of 10" +
          (f", {secs:.0f} s" if isinstance(secs, (int, float)) else "") + f". {out / 'review.md'}")
    for d in defects:
        print(f"  {cell(d.get('timestamp', '')):>11}  {cell(d.get('severity', '')):<6}  {cell(d.get('description', ''))[:110]}")
    print("Verify each one against the script, the stems and the frames before acting on it or passing it on.")
    return 0


argv = film.args()
saved, argv = film.option(argv, "--parse")
if saved:
    dest, argv = film.option(argv, "-o")
    saved = pathlib.Path(saved).resolve()
    out = pathlib.Path(dest).resolve() if dest else saved.parent
    out.mkdir(parents=True, exist_ok=True)
    sys.exit(parse(saved, out))

HERE = film.film_dir()
model, argv = film.option(argv, "--model", "gemini-4-carbon-high")
timeout, argv = film.option(argv, "--timeout", "15m")
pfile, argv = film.option(argv, "--prompt")       # a prompt of this film's own (references/gemini-review.md says what to put in one)
if pfile and not pathlib.Path(pfile).is_file():
    sys.exit(f"No such prompt file: {pfile}")
prompt = pathlib.Path(pfile).read_text().strip() if pfile else PROMPT
if "read_file" not in prompt or "film.mp4" not in prompt:
    sys.exit("The prompt has to tell the model to open film.mp4 with its read_file tool: a mention of the file attaches nothing.")
dry = "--dry-run" in argv
argv = [a for a in argv if a != "--dry-run"]
if len(argv) != 1:
    sys.exit(__doc__)
mp4 = pathlib.Path(argv[0]).resolve()
if not mp4.is_file():
    sys.exit(f"No such file: {mp4}")
out = film.work_dir(HERE) / "gemini" / f"{mp4.stem}-{datetime.datetime.now():%Y%m%d-%H%M%S}"
agy = shutil.which("agy") or str(pathlib.Path.home() / ".local/bin/agy")
cmd = [agy, "-p", prompt, "--model", model, "--output-format", "stream-json", "--print-timeout", timeout]
if dry:
    print(f"Would copy {mp4} to {out / 'film.mp4'} and run there, stdin from /dev/null, stdout to out.ndjson:")
    print("  " + " ".join(cmd[:2] + ['"$(cat prompt.txt)"'] + cmd[3:]))
    print(("agy found: " + agy) if pathlib.Path(agy).is_file() else "agy is not installed: see references/gemini-review.md.")
    print("\nprompt.txt:\n" + prompt)
    sys.exit(0)
if not pathlib.Path(agy).is_file():
    sys.exit("agy is not installed. Installing it and signing in are the owner's call: references/gemini-review.md.")
out.mkdir(parents=True)
shutil.copy2(mp4, out / "film.mp4")
(out / "prompt.txt").write_text(prompt + "\n")
print(f"Gemini ({model}) is watching {mp4.name} in {out}. A film of about three minutes took about five.")
with open(out / "out.ndjson", "w") as so, open(out / "err.txt", "w") as se:
    subprocess.run(cmd, cwd=out, stdin=subprocess.DEVNULL, stdout=so, stderr=se)
sys.exit(parse(out / "out.ndjson", out))
