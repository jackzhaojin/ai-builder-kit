#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.48"]
# ///
"""Render frames of a skill story SVG to PNG, so an agent can look at the motion it cannot watch.

  uv run docs/skills/_template/render.py docs/skills/<name>/story.svg --out <scratch dir>

Writes, for light and dark: one frame at each time in --times (seconds into the 18 s loop, by
seeking every CSS animation, so frames are exact), and still.png with reduced motion on, which
is the picture people get without motion and must be complete on its own. Uses the installed
Google Chrome, so nothing is downloaded. Never write frames into the repo.
"""
import argparse
import pathlib

from playwright.sync_api import sync_playwright


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--out", required=True)
    ap.add_argument("--times", default="1.5,4.5,7.5,10.5,13.5,16.5")
    ap.add_argument("--scale", type=float, default=1.0)
    a = ap.parse_args()
    svg = pathlib.Path(a.svg).resolve()
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    times = [float(t) for t in a.times.split(",") if t]
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            page = browser.new_page(viewport={"width": 960, "height": 540}, device_scale_factor=a.scale)
            page.emulate_media(color_scheme=scheme)
            page.goto(svg.as_uri())
            page.wait_for_timeout(300)
            for t in times:
                page.evaluate(
                    "ms => { for (const an of document.getAnimations()) { an.pause(); an.currentTime = ms; } }",
                    int(t * 1000),
                )
                page.wait_for_timeout(180)
                page.screenshot(path=str(out / f"{scheme}-{t:05.1f}s.png"))
            page.emulate_media(color_scheme=scheme, reduced_motion="reduce")
            page.reload()
            page.wait_for_timeout(200)
            page.screenshot(path=str(out / f"{scheme}-still.png"))
            count = page.evaluate("document.getAnimations().length")
            page.close()
            print(f"{scheme}: {len(times)} frames + still (animations running under reduced motion: {count})")
        browser.close()
    print(f"frames in {out}")


if __name__ == "__main__":
    main()
