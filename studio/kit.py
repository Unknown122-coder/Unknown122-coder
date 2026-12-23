"""Shared drawing kit: palette, outlined text, and dot fields.

Text is shaped with HarfBuzz and written as outlines, because GitHub serves
README images in a sandbox where a web font would silently fall back.
"""
import math
import random
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent
W = 880

# The palette of akmal-khan.vercel.app. "lit" is the signal and nothing else.
THEMES = {
    "dark": dict(bg="#121214", edge="#2f2f36", ink="#ece8e1", muted="#a39e97",
                 dot="#3a3a42", lit="#f0a35e", chip="#1a1a1e", on_lit="#1a1208"),
    "light": dict(bg="#f4f1ed", edge="#cfc8bf", ink="#17181a", muted="#5e5a56",
                  dot="#cdc5bb", lit="#b4530f", chip="#ede9e3", on_lit="#ffffff"),
}

MOTION = (
    "@keyframes on{from{opacity:0}}"
    "@keyframes off{from{opacity:1}}"
    "@keyframes breathe{50%{opacity:.35}}"
    # Drift and bob return to rest, so every dot still sits on its true place.
    "@keyframes drift{25%{transform:translate(var(--x),var(--y))}50%{transform:none}"
    "75%{transform:translate(calc(var(--x)*-1),calc(var(--y)*-1))}}"
    "@keyframes bob{50%{transform:translateY(var(--y))}}"
    "@keyframes scatter{0%,24%,100%{transform:none}7%,10%{transform:translate(var(--x),var(--y))}}"
    "@keyframes sway{50%{transform:scaleY(var(--s))}}"
    "@keyframes ping{from{transform:scale(.3);opacity:.9}to{transform:scale(1);opacity:0}}"
    "@keyframes beat{50%{transform:scale(1.3)}}"
    "@keyframes flow{to{stroke-dashoffset:-18}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


@lru_cache
def _font(weight):
    face = hb.Face(hb.Blob.from_file_path(str(ROOT / f"fonts/InstrumentSans-{weight}.ttf")))
    return hb.Font(face), face.upem


def _shape(s, size, weight, track):
    font, upem = _font(weight)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    if any(g.codepoint == 0 for g in buf.glyph_infos):
        raise ValueError(f"font has no glyph for part of {s!r}")
    k = size / upem
    x, out = 0.0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((info.codepoint, x + pos.x_offset * k))
        x += pos.x_advance * k + track
    return font, k, out, x - track


def width(s, size, weight=500, track=0):
    return _shape(s, size, weight, track)[3]


def text(s, x, y, size, fill, weight=500, track=0, anchor="start"):
    font, k, glyphs, w = _shape(s, size, weight, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    d = []

    def fmt(v):
        return f"{v:.1f}".rstrip("0").rstrip(".")

    for gid, gx in glyphs:
        p = lambda px, py: f"{fmt(x + gx + px * k)} {fmt(y - py * k)}"
        funcs = hb.DrawFuncs()
        funcs.set_move_to_func(lambda a, b, _: d.append(f"M{p(a, b)}"))
        funcs.set_line_to_func(lambda a, b, _: d.append(f"L{p(a, b)}"))
        funcs.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{p(a, b)} {p(c, e)}"))
        funcs.set_cubic_to_func(lambda a, b, c, e, f, g, _: d.append(f"C{p(a, b)} {p(c, e)} {p(f, g)}"))
        funcs.set_close_path_func(lambda _: d.append("Z"))
        font.draw_glyph(gid, funcs)
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def dots(points, r, color, extra=""):
    """Many equal dots as one path: zero-length strokes with round caps."""
    if not points:
        return ""
    d = "".join(f"M{x:.4g} {y:.4g}h0" for x, y in points)
    return f'<path d="{d}" stroke="{color}" stroke-width="{2 * r:.3g}" stroke-linecap="round" fill="none"{extra}/>'


def rings(points, r, color, extra=""):
    d = "".join(f"M{x - r:.4g} {y:.4g}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0" for x, y in points)
    return f'<path d="{d}" stroke="{color}" stroke-width="1.2" fill="none"{extra}/>'


def anim(name, dur, delay=0, rest="ease-out backwards"):
    return f' style="animation:{name} {dur}s {delay:.2f}s {rest}"'


def moving(name, dur, delay, body, **var):
    """Wrap a drawing in an endless movement. A negative delay starts it mid-way."""
    css = "".join(f"--{k}:{v};" for k, v in var.items() if k != "origin")
    if "origin" in var:
        css += f"transform-origin:{var['origin']};"
    return f'<g style="{css}animation:{name} {dur}s {delay:.2f}s ease-in-out infinite">{body}</g>'


def alive(points, r, color, seed, amp=3.0, groups=12):
    """Dots that each glow and wander a little around their own place."""
    rng, order = random.Random(seed), list(points)
    rng.shuffle(order)
    out = ""
    for g in range(groups):
        a, some = g * math.tau / groups, order[g::groups]
        halo = dots(some, r * 1.7, color, ' opacity=".22"' + anim("breathe", 2.4, -g * 0.37, "ease-in-out infinite"))
        out += moving("drift", 3 + g % 4 * 0.45, -g * 0.61, halo + dots(some, r, color),
                      x=f"{amp * math.cos(a):.1f}px", y=f"{amp * math.sin(a):.1f}px")
    return out


def panel(t, h, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{label}">'
        f"<title>{label}</title><style>{MOTION}</style>"
        f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="20" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
        f"{body}</svg>"
    )


def write(folder, name, draw):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for theme, t in THEMES.items():
        (folder / f"{name}-{theme}.svg").write_text(draw(t), encoding="utf-8", newline="\n")
