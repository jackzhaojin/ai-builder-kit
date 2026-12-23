#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Write index.html, the root page the renderer plays, from the cut's list of scenes in film.json.

  python3 roots.py [cut] [--film DIR]

A project may hold only one root, so every cut is index.html, one at a time: run this for a cut before it is
checked or rendered. A scene is [composition id, start, duration] and plays compositions/<id>.html; start every scene
on a beat of the music. The captions (compositions/captions<suffix>.html) and the mix (assets/mix<suffix>.wav) are
the ones timeline.py writes for the same cut.

From film.json: "look" (the page's ground and ink colours, its font, an accent colour, and a comment for the CSS),
"note" (a comment for every root, after the cut's own "note"), and for the cut "total", "scenes", "note" and "bar".

A cut with a "bar" also gets compositions/progress-<cut>.html, a progress bar over the scenes and under the captions:
  "parts"  [[label, first scene id], ...] the parts of the film, each drawn as wide as it lasts
  "from"   the scene at whose start the bar comes up (without it: the first scene)
  "to"     the scene at whose start it is gone (without it: the end of the film)
  "hide"   scenes it is not drawn over
  "named"  seconds into the "from" scene at which the voice names parts 2 to n: each label answers its name

A cut with "seams" gets soft seams: in the last "out" seconds before the next scene starts, a scene leaves (it fades,
with "blur" px of blur), so the stage is never cut from full to nearly empty; the next scene builds as it always did.
  "out"    seconds a scene takes to leave (0.2)
  "blur"   px of blur it leaves with (8; 0 for none)
  "cut"    scenes that are entered by a hard cut all the same: a hit on the music's drop, a scene that shows the same
           screen as the one before it, a scene that opens on the last frame of the one before it (still.py)
Without "seams" every seam is a hard cut, and the root is the same bytes as before.

"captions": {"burn": false} leaves the captions off the picture: the .srt that timeline.py writes carries them.

  --bare   write the root with the scenes only: no captions, no progress bar, no sound, no soft seams. still.py uses it
           to take a scene's frame with nothing over it. Run roots.py again without it before a check or a render.
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import film

esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")


def head(look, w, h):
    comment = f"      /* {look['comment']} */\n" if look["comment"] else ""
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{comment}      :root {{
        --ground: {look['ground']};
        --ink: {look['ink']};
        --font-display: {look['font']};
      }}
      * {{
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }}
      html,
      body {{
        margin: 0;
        width: {w}px;
        height: {h}px;
        overflow: hidden;
        background: var(--ground);
      }}
      #root {{
        position: relative;
        width: 100%;
        height: 100%;
        background: var(--ground);
        font-family: var(--font-display);
      }}
    </style>
  </head>
"""


def leaving(scenes, seams):
    """The root's own tweens for soft seams: [(scene id, second it starts to leave, seconds, px of blur)]."""
    if not seams:
        return []
    out, blur, cut = float(seams.get("out", 0.2)), float(seams.get("blur", 8)), set(seams.get("cut", []))
    unknown = [s for s in cut if s not in {sid for sid, _, _ in scenes}]
    if unknown:
        sys.exit(f'"seams": "cut" names scenes the cut does not have: {", ".join(unknown)}')
    return [(sid, start + dur - out, out, blur) for (sid, start, dur), (nxt, _, _) in zip(scenes, scenes[1:]) if nxt not in cut and dur > 2 * out]


def root(look, w, h, total, scenes, suffix, notes, bar=None, seams=None, bare=False, burn=True):
    rows = [f'''      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
        data-start="{start:g}" data-duration="{dur:g}" data-track-index="1" data-track-kind="graphics" data-width="{w}" data-height="{h}" style="z-index: 1"></div>'''
            for sid, start, dur in scenes]
    if bar:   # the progress bar: over the scenes, under the captions, from its first second to its last
        rows.append(f'''      <div id="{bar[0]}" class="clip" data-composition-id="{bar[0]}" data-composition-src="compositions/{bar[3]}"
        data-start="{bar[1]:g}" data-duration="{bar[2] - bar[1]:g}" data-track-index="2" data-track-kind="graphics" data-width="{w}" data-height="{h}" style="z-index: 5"></div>''')
    cid = "captions" + suffix.replace("-", "")
    note = "\n         ".join(n for n in notes if n) or "Written by roots.py from film.json."
    over = "" if bare else ("" if not burn else f'''
      <div id="{cid}" class="clip" data-composition-id="{cid}" data-composition-src="compositions/captions{suffix}.html"
        data-start="0" data-duration="{total:g}" data-track-index="3" data-track-kind="captions" data-width="{w}" data-height="{h}" style="z-index: 10"></div>''') + f'''
      <audio id="mix" class="clip" src="assets/mix{suffix}.wav" data-start="0" data-duration="{total:g}" data-track-index="5" data-volume="1"></audio>'''
    soft = [] if bare else leaving(scenes, seams)
    if soft:      # each scene named leaves before the next one starts: the root's own timeline moves the scene's host
        fog = lambda blur: f', filter: "blur({blur:g}px)"' if blur else ""
        tl = "const tl = gsap.timeline({ paused: true });\n" + "".join(
            f'      tl.to("#{sid}", {{ opacity: 0{fog(blur)}, duration: {d:g}, ease: "power2.in" }}, {t:g});\n' for sid, t, d, blur in soft
        ) + '      window.__timelines["main"] = tl;'
    else:
        tl = 'window.__timelines["main"] = gsap.timeline({ paused: true });'
    return head(look, w, h) + f'''  <body>
    <!-- {note} -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:g}" data-width="{w}" data-height="{h}">
''' + "\n".join(rows) + over + f'''
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      {tl}
    </script>
  </body>
</html>
'''


def progress(here, look, w, h, cut, total, scenes, bar):
    """compositions/progress-<cut>.html and the bar's (id, first second, last second, file name) on the film's clock."""
    parts = bar["parts"]
    sc = {sid: (start, dur) for sid, start, dur in scenes}
    unknown = [s for s in [first for _, first in parts] + [bar.get("from"), bar.get("to")] + bar.get("hide", []) if s and s not in sc]
    if unknown:
        sys.exit(f"cut {cut}: the bar names scenes the cut does not have: {', '.join(unknown)}")
    t0 = sc[bar["from"]][0] if bar.get("from") else scenes[0][1]
    t1 = sc[bar["to"]][0] if bar.get("to") else total
    edges = [sc[first][0] for _, first in parts] + [t1]
    width, gap = w - 180, 8
    px = [(b - a) / (t1 - edges[0]) * (width - gap * (len(parts) - 1)) for a, b in zip(edges, edges[1:])]
    segs = "\n".join(f'      <div class="pg-s" style="width: {w_:.1f}px"><div id="pg-l{i}" class="pg-l">{esc(name)}</div><div class="pg-b"><div id="pg-f{i}" class="pg-f"></div></div></div>'
                     for i, ((name, _), w_) in enumerate(zip(parts, px)))
    js = []
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        if b <= t0:      # a part that is over when the bar comes up
            js.append(f'    tl.set("#pg-f{i}", {{ scaleX: 1 }}, 0);')
            continue
        a_ = max(a, t0)
        js.append(f'    tl.fromTo("#pg-f{i}", {{ scaleX: {(a_ - a) / (b - a):.4f} }}, {{ scaleX: 1, duration: {b - a_:g}, ease: "none" }}, {a_ - t0:g});')
        if a > t0:
            js.append(f'    tl.to("#pg-l{i}", {{ color: "#ffffff", duration: 0.2 }}, {a - t0:g});')
        else:
            js.append(f'    tl.set("#pg-l{i}", {{ color: "#ffffff" }}, 0);')
        if b < t1:
            js.append(f'    tl.to("#pg-l{i}", {{ color: DIM, duration: 0.2 }}, {b - t0:g});')
    for i, t in enumerate(bar.get("named", []), start=1):   # as the voice names the parts, each label answers its name
        js.append(f'    tl.to("#pg-l{i}", {{ color: "#ffffff", duration: 0.16 }}, {t:g}); tl.to("#pg-l{i}", {{ color: DIM, duration: 0.4 }}, {t + 0.9:g});')
    for sid in bar.get("hide", []):
        a, d = sc[sid]
        js.append(f'    tl.set("#pg", {{ opacity: 0 }}, {a - t0:g}); tl.set("#pg", {{ opacity: 1 }}, {a + d - t0:g});')
    html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #pg {{ position: absolute; left: 90px; bottom: 12px; width: {width}px; display: flex; gap: {gap}px; opacity: 0; }}
    .pg-l {{ font-family: {look['font']}; font-weight: 700; font-size: 28px; line-height: 32px; white-space: nowrap; color: rgba(255, 255, 255, 0.5); }}
    .pg-b {{ height: 6px; margin-top: 4px; border-radius: 3px; background: rgba(255, 255, 255, 0.2); overflow: hidden; }}
    .pg-f {{ width: 100%; height: 100%; border-radius: 3px; background: {look['accent']}; transform-origin: left center; transform: scaleX(0); }}
  </style>
  <!-- Where the film is: its parts, each as long as it lasts, filling as it plays. Under the captions, in the strip
       no scene draws in. Generated by scripts/roots.py from the scene list; do not edit by hand. -->
  <div id="root" data-composition-id="progress{cut}" data-width="{w}" data-height="{h}" data-layout-allow-caption-zone>
    <div id="pg">
{segs}
    </div>
  </div>
  <script>
    const DIM = "rgba(255, 255, 255, 0.5)";
    const tl = gsap.timeline({{ paused: true }});
    tl.to("#pg", {{ opacity: 1, duration: 0.4, ease: "power2.out" }}, 0.15);
{chr(10).join(js)}
    tl.to("#pg", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {t1 - t0 - 0.3:g});
    window.__timelines["progress{cut}"] = tl;
  </script>
</template>
"""
    (here / "compositions").mkdir(exist_ok=True)
    (here / f"compositions/progress-{cut}.html").write_text(html)
    return (f"progress{cut}", t0, t1, f"progress-{cut}.html")


if __name__ == "__main__":
    here = film.film_dir()
    f = film.load(here)
    cut = film.cut_of(f, film.args())
    c = f["cuts"][cut]
    scenes, w, h = film.scenes(f, cut), f["width"], f["height"]
    bare = "--bare" in film.args()
    bar = progress(here, f["look"], w, h, cut, c["total"], scenes, c["bar"]) if c.get("bar") and not bare else None
    (here / "index.html").write_text(root(f["look"], w, h, c["total"], scenes, film.suffix(f, cut), [c.get("note", ""), f["note"]], bar, c.get("seams"), bare, f["captions"]["burn"]))
    soft = [] if bare else leaving(scenes, c.get("seams"))
    print(f"wrote index.html: cut {cut}, {c['total']:g} s, {len(scenes)} scenes" + (f", and compositions/{bar[3]}" if bar else "")
          + (f"; {len(soft)} soft seams, {len(scenes) - 1 - len(soft)} hard cuts" if soft else "") + (" (bare: scenes only)" if bare else "" if f["captions"]["burn"] else "; no captions on the picture (captions.burn)"))
