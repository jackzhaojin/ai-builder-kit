#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Rebuild the skills gallery from the skill story folders.

  uv run docs/skills/_template/gallery.py

Reads docs/skills/<name>/README.md (its "# title" and its "**`name`** · one line" line) for every
skill in skills/, then writes docs/skills/README.md (for GitHub, where the stories play as images)
and docs/skills/index.html (the same gallery in Jack's design system). Run it after adding a skill
or changing a story's title or one line. A skill with no story yet is listed as missing.
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs" / "skills"
REPO = "https://github.com/jackzhaojin/ai-builder-kit"

GROUPS = [
    ("Diagrams", ["excalidraw", "drawio"]),
    ("Video", ["project-story-video", "podcast-slides-video", "playwright-demo-video"]),
    ("Decks", ["branded-pptx"]),
    ("Git and review", ["jack-git-commit", "competing-pr-triage"]),
    ("Logs and knowledge", ["conversation-logger", "chat-conversation-logger", "ai-knowledge-harvester"]),
    ("AEM Edge Delivery", ["hlx-admin-api-executor"]),
]


def story(name: str) -> dict:
    page = DOCS / name / "README.md"
    if not page.exists() or not (DOCS / name / "story.svg").exists():
        return {"name": name, "missing": True}
    text = page.read_text()
    title = re.search(r"^# (.+)$", text, re.M)
    line = re.search(rf"^\*\*`{re.escape(name)}`\*\* · (.+)$", text, re.M)
    return {
        "name": name,
        "title": title.group(1).strip() if title else name,
        "line": line.group(1).strip() if line else "",
        "missing": False,
    }


def main() -> None:
    skills = sorted(p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").exists())
    grouped = {n for _, names in GROUPS for n in names}
    groups = GROUPS + ([("More", [n for n in skills if n not in grouped])] if set(skills) - grouped else [])
    data = [(g, [story(n) for n in names if n in skills]) for g, names in groups]
    total = sum(len(s) for _, s in data)
    missing = [s["name"] for _, ss in data for s in ss if s["missing"]]

    # ---------------------------------------------------------------- README.md (GitHub)
    md = [
        "# Skills in motion",
        "",
        f"Every skill in this kit as a short motion graphic: what you ask, what it reads, what it does, what you get and how it checks itself. {total} skills, one loop each. The graphics play right here on GitHub; the [gallery page](index.html) shows the same set in Jack's design system (open it from a clone: `open docs/skills/index.html`).",
        "",
        "Each graphic links to its page, with the beats written out, the phrases that start the skill, and how to install it.",
        "",
    ]
    for group, ss in data:
        md += [f"## {group}", ""]
        for s in ss:
            if s["missing"]:
                md += [f"### `{s['name']}`", "", "No story yet.", ""]
                continue
            md += [
                f"### [{s['title']}]({s['name']}/)",
                "",
                f'<a href="{s["name"]}/"><img src="{s["name"]}/story.svg" alt="{html.escape(s["title"])}" width="100%"></a>',
                "",
                f"**`{s['name']}`** · {s['line']}",
                "",
            ]
    md += [
        "## Making one",
        "",
        "The template, the rules and the render check for a new skill's story are in [_template](_template/).",
        "",
    ]
    (DOCS / "README.md").write_text("\n".join(md))

    # ---------------------------------------------------------------- index.html (design system)
    def card(s: dict) -> str:
        if s["missing"]:
            return f'<article class="card is-missing"><div class="card__body"><span class="label">{s["name"]}</span><p class="muted">No story yet.</p></div></article>'
        n = html.escape(s["name"])
        return (
            f'<article class="card" id="{n}">'
            f'<a class="card__media" href="{REPO}/tree/main/docs/skills/{n}" aria-label="{html.escape(s["title"])}">'
            f'<img src="{n}/story.svg" alt="{html.escape(s["title"])}" loading="lazy" width="960" height="540"></a>'
            f'<div class="card__body"><span class="label">{n}</span><h3>{html.escape(s["title"])}</h3>'
            f'<p>{html.escape(s["line"])}</p>'
            f'<p class="card__links"><a href="{REPO}/tree/main/docs/skills/{n}">The story, step by step</a>'
            f'<a href="{REPO}/blob/main/skills/{n}/SKILL.md">SKILL.md</a></p></div></article>'
        )

    nav = "".join(f'<a class="chip" href="#g-{i}">{html.escape(g)}<span>{len(ss)}</span></a>' for i, (g, ss) in enumerate(data))
    sections = "".join(
        f'<section class="group" id="g-{i}" aria-labelledby="g-{i}-h"><div class="group__head"><span class="num">{i + 1:02d}</span>'
        f'<h2 id="g-{i}-h">{html.escape(g)}</h2></div><div class="grid">{"".join(card(s) for s in ss)}</div></section>'
        for i, (g, ss) in enumerate(data)
    )
    page = (DOCS / "_template" / "gallery.html").read_text()
    page = page.replace("{{TOTAL}}", str(total)).replace("{{NAV}}", nav).replace("{{SECTIONS}}", sections)
    (DOCS / "index.html").write_text(page)

    print(f"{total} skills, {total - len(missing)} with a story" + (f"; missing: {', '.join(missing)}" if missing else ""))
    if missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
