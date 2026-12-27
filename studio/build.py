"""Draws every fixed image in the README. Run: python studio/build.py"""
import json
import random
import re
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont

from kit import ROOT, W, alive, anim, dots, moving, panel, rings, text, width, write

OUT = ROOT.parent / "assets"
ALT = {
    "billblame": "billblame traces a cloud cost spike to the commit that caused it. It found 91 of 120 simulated cost anomalies, at about one false alert a week.",
    "vexpath": "vexpath finds the vulnerabilities your code can reach. 68 of 146 findings were cleared as unreachable, across five real repositories.",
    "pvsignal": "pvsignal finds drug safety signals in 20 million FDA reports. Looking back, 34 of 53 risks on the FDA's lists were already signals here.",
    "rag": "enterprise-multimodal-rag answers questions from documents with checked quotes. not_found is a real answer when the evidence is missing.",
    "fraud": "credit-card-fraud-detection-system picks the threshold that loses the least money. About 1 in 581 payments in the data is fraud.",
}


def hero(t):
    """The name as a halftone. An amber dot sweeps across it: dots scatter, then return.

    GitHub shows README images with no access to the mouse, so the sweep stands in
    for a hover."""
    h, pitch = 380, 5.5
    cols, rows = int((W - 24) / pitch), int((h - 24) / pitch)
    x0, y0 = (W - (cols - 1) * pitch) / 2, (h - (rows - 1) * pitch) / 2
    ss = 8
    img = Image.new("L", (cols * ss, rows * ss))
    font = ImageFont.truetype(str(ROOT / "fonts/InstrumentSans-700.ttf"), 10)
    size = 10 * (cols - 14) * ss / font.getlength("Akmal Khan")
    font = ImageFont.truetype(str(ROOT / "fonts/InstrumentSans-700.ttf"), size)
    ImageDraw.Draw(img).text((cols * ss / 2, 27 * ss), "Akmal Khan", 255, font, anchor="mm")
    cover = img.resize((cols, rows), Image.BOX).load()

    rng = random.Random(7)
    BANDS, LOOP, SWEEP, mid = 44, 11, 4.2, y0 + 27 * pitch
    name, noise = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for j in range(rows):
        for i in range(cols):
            p = (x0 + i * pitch, y0 + j * pitch)
            c = cover[i, j] / 255
            if c > 0.12:
                side = -1 if p[1] < mid else 1
                name[i * BANDS // cols, side, rng.randrange(3)][max(1, round(c * 4))].append(p)
            elif j < rows - 15 and rng.random() < 0.62:
                noise[rng.randrange(8), rng.choice((0.6, 0.85, 1.15))].append(p)
    out = []
    for (g, r), pts in noise.items():
        out.append(dots(pts, r, t["dot"], anim("breathe", 5 + g, -g * 1.3, "ease-in-out infinite")))
    for (band, side, _), levels in name.items():
        body = "".join(dots(pts, 0.75 + lv * 0.45, t["ink"]) for lv, pts in levels.items())
        body = f'<g{anim("on", 0.7, 0.3 + band * 0.03)}>{body}</g>'
        out.append(moving("scatter", LOOP, 2.4 + band / BANDS * SWEEP, body,
                          x=f"{rng.uniform(-34, 46):.0f}px", y=f"{side * rng.uniform(14, 74):.0f}px"))
    # The sweeping dot peaks each band's scatter just as it passes.
    out.append(f'<g opacity="0" style="animation:sweep {LOOP}s 2.8s linear infinite">'
               + dots([(0, mid)], 17, t["lit"], ' opacity=".2"') + dots([(0, mid)], 8, t["lit"]) + "</g>")
    stop = SWEEP / LOOP * 100
    out.append(f"<style>@keyframes sweep{{0%{{transform:translateX(12px);opacity:0}}3%{{opacity:1}}{stop - 3:.0f}%{{opacity:1}}"
               f"{stop:.0f}%,100%{{transform:translateX({W - 12}px);opacity:0}}}}</style>")
    y = h - 62
    out.append(text("ML, AI and data engineer", 40, y, 27, t["ink"], 600, -0.4))
    out.append(text("I build systems that find the signal and show the evidence.", 40, y + 30, 18, t["muted"], 500))
    out.append(dots([(W - 46, y - 8)], 6, t["lit"], anim("breathe", 3, 0, "ease-in-out infinite")))
    out.append(text("Open to roles", W - 62, y - 2, 18, t["ink"], 600, anchor="end"))
    out.append(text("Jaipur, India", W - 40, y + 30, 18, t["muted"], 500, anchor="end"))
    return panel(t, h, "Akmal Khan. ML, AI and data engineer. I build systems that find the signal and show the evidence. Jaipur, India. Open to roles.", "".join(out))


def down(x, y, size, ink, weight=1.8):
    """A downward arrow with its tip at y."""
    k = size * 0.42
    return (f'<path d="M{x + k:.1f} {y - size - 1:.1f}v{size + 1}m{-k:.1f} {-k:.1f}l{k:.1f} {k:.1f}l{k:.1f} {-k:.1f}" fill="none" stroke="{ink}" '
            f'stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(x, y, size, ink, weight=1.8):
    """A diagonal arrow with its tail at x, y."""
    return (f'<path d="M{x:.1f} {y:.1f}l{size} {-size}m{-size * .82:.1f} 0h{size * .82:.1f}v{size * .82:.1f}" fill="none" stroke="{ink}" '
            f'stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round"/>')


def figure(t, name, what, big, meaning, label, field, h=250):
    """A project card: its name, what it does in one line, one number and its picture."""
    body = [text(name, 40, 62, 28, t["ink"], 700, -0.5), text(what, 40, 92, 18, t["muted"], 500),
            arrow(40 + width(name, 28, 700, -0.5) + 14, 60, 13, t["muted"], 2.4),
            text(big, 38, 178, 64, t["ink"], 700, -2), text(meaning, 40, 210, 18, t["muted"], 500)]
    return panel(t, h, label, "".join(body) + f'<g transform="translate(0 {(h - 270) / 2 + field[1]})">{field[0]}</g>')


def billblame(t):
    """Hourly cost of one service, recorded from the project: it jumps at a commit."""
    d = json.loads((ROOT / "billblame_cost.json").read_text(encoding="utf-8"))
    cost, step = d["cost_usd"], d["step"]
    usual = sum(cost[:step]) / step
    base, px, py = 212, 9.4, 7.2
    unit = max(cost) / 20
    level = -int(-usual // unit)  # dots in an ordinary hour, rounded up
    f, calm, over = "", [], defaultdict(list)
    for c, v in enumerate(cost):
        for q in range(max(level, round(v / unit))):
            (over[c] if q >= level else calm).append((484 + c * px, base - q * py))
    f += dots(calm, 2.3, t["dot"])
    top = base - level * py
    for c, p in over.items():
        f += moving("sway", 2.2, -c * 0.16, dots(p, 2.6, t["lit"], anim("on", 0.6, 0.3 + (c - step) * 0.05)),
                    s=(0.8, 0.88, 0.84)[c % 3], origin=f"0 {top + py:.1f}px")
    # The commit that did it.
    x, y = 484 + (step - 2) * px, top - 40
    f += f'<path d="M{x:.1f} {y + 8:.1f}V{base + 4}" stroke="{t["muted"]}" stroke-width="1.5" stroke-dasharray="1 5" stroke-linecap="round"/>'
    f += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="none" stroke="{t["lit"]}" stroke-width="2" opacity="0" '
          f'style="transform-origin:{x:.1f}px {y:.1f}px;animation:ping 2.4s ease-out infinite"/>')
    f += dots([(x, y)], 5, t["lit"]) + text(f"commit {d['commit']}", x - 16, y + 5, 15, t["muted"], 600, anchor="end")
    return figure(t, "billblame", "Traces a cloud cost spike to its commit", "91 of 120", "simulated cost anomalies found",
                  ALT["billblame"], (f, 0))


def vexpath(t):
    pts = [(486 + (i % 19) * 19.5, 62 + (i // 19) * 19.5) for i in range(146)]
    gone = set(random.Random(4).sample(range(146), 68))
    keep = [p for i, p in enumerate(pts) if i not in gone]
    drop = [p for i, p in enumerate(pts) if i in gone]
    f = alive(keep, 5.6, t["lit"], 9) + rings(drop, 5, t["dot"])
    for g in range(6):
        f += dots(drop[g::6], 6, t["lit"], f' opacity="0"' + anim("off", 0.8, 0.8 + g * 0.25))
    return figure(t, "vexpath", "Finds the vulnerabilities your code can reach", "68 of 146", "findings cleared as unreachable",
                  ALT["vexpath"], (f, 4))


def pvsignal(t):
    items = json.loads((ROOT / "fda_leads.json").read_text(encoding="utf-8"))
    leads = sorted((i["lead"] for i in items), reverse=True)
    assert len(leads) == 53 and sum(v > 0 for v in leads) == 34
    # One column per FDA item; one dot per quarter, stacked back in time.
    base, px, py = 208, 7.1, 3.0
    f, early = "", defaultdict(list)
    for c, v in enumerate(leads):
        for q in range(v):
            early[c].append((480 + c * px, base - 7 - q * py))
    # Columns only ever dip below their true height, never above it.
    for c, p in early.items():
        f += moving("sway", 1.9, -c * 0.17, dots(p, 1.3, t["lit"], anim("on", 0.6, 0.3 + c * 0.03)),
                    s=(0.62, 0.74, 0.68)[c % 3], origin=f"0 {base - 5}px")
    f += dots([(480 + c * px, base) for c, v in enumerate(leads) if v], 2.6, t["ink"])
    f += rings([(480 + c * px, base) for c, v in enumerate(leads) if not v], 2.2, t["muted"])
    f += text(f"a signal for {leads[0]} quarters", 502, 44, 15, t["muted"], 600)
    return figure(t, "pvsignal", "Drug safety signals in 20M FDA reports", "34 of 53", "FDA risks were already signals, looking back",
                  ALT["pvsignal"], (f, 10))


def rag(t):
    """A page, the quote that supports a claim, and a claim with no quote."""
    rng = random.Random(11)
    f = f'<rect x="480" y="40" width="172" height="186" rx="10" fill="none" stroke="{t["edge"]}"/>'
    plain, quote = [], []
    for row in range(13):
        x = 496
        while x < 632:
            n = rng.randint(2, 6)
            for _ in range(n):
                if x < 638:
                    (quote if row in (5, 6) else plain).append((x, 58 + row * 12.6))
                    x += 5.6
            x += 6
    f += dots(plain, 1.7, t["dot"]) + "".join(
        moving("bob", 1.6, x * 0.011 - 9, dots([p for p in quote if p[0] == x], 2.3, t["lit"]), y="-4px")
        for x in sorted({p[0] for p in quote}))
    # The evidence flows from the quote to the claim it supports.
    f += (f'<path d="M644 127C676 127 668 82 700 82" fill="none" stroke="{t["lit"]}" stroke-width="4.4" '
          f'stroke-linecap="round" stroke-dasharray="0 9" style="animation:flow 1.1s linear infinite"/>')

    def claim(y, color, seed):
        r, pts = random.Random(seed), []
        for row in range(3):
            x = 714
            while x < (832 if row < 2 else 790):
                for _ in range(r.randint(2, 5)):
                    pts.append((x, y + row * 13))
                    x += 5.6
                x += 6
        return dots([p for p in pts if p[0] < 838], 1.9, color)

    f += claim(69, t["ink"], 3) + text("quote found", 711, 122, 15, t["ink"], 600)
    f += f'<g opacity=".75">{claim(164, t["dot"], 5)}</g>'
    f += f'<path d="M710 177H840" stroke="{t["muted"]}" stroke-width="2"{anim("on", 0.6, 1.6)}/>'
    f += text("no quote", 711, 217, 15, t["muted"], 600)
    return figure(t, "enterprise-multimodal-rag", "Answers from documents, with checked quotes", "not_found", "is a real answer when the evidence is missing",
                  ALT["rag"], (f, 2))


def fraud(t):
    n, cols = 581, 34
    pts = [(480 + (i % cols) * 10.9, 38 + (i // cols) * 9.7) for i in range(n)]
    hit = 11 * cols + 23
    f = dots([p for i, p in enumerate(pts) if i != hit], 2.3, t["dot"])
    x, y = pts[hit]
    at = f"{x:.1f}px {y:.1f}px"
    for k in range(3):
        f += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="40" fill="none" stroke="{t["lit"]}" stroke-width="2.5" opacity="0" '
              f'style="transform-origin:{at};animation:ping 3s {k}s ease-out infinite"/>')
    dot = dots([pts[hit]], 11, t["lit"], ' opacity=".25"') + dots([pts[hit]], 6, t["lit"])
    f += moving("drift", 4, 0, moving("beat", 1, 0, dot, origin=at), x="4px", y="-3px")
    return figure(t, "credit-card-fraud-detection", "Picks the threshold that loses the least money", "1 in 581", "payments in the data is fraud",
                  ALT["fraud"], (f, 16))


LINKS = [("Portfolio", None), ("LinkedIn", "linkedin"), ("Email", "gmail"), ("Resume", None)]
TOOLS = {
    "Languages": [("Python", "python"), ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("SQL", None)],
    "Frameworks": [("FastAPI", "fastapi"), ("Pydantic", "pydantic"), ("React", "react"), ("Next.js", "nextdotjs"), ("Astro", "astro"),
                   ("Svelte", "svelte"), ("Streamlit", "streamlit")],
    "Databases": [("PostgreSQL", "postgresql"), ("DuckDB", "duckdb"), ("ClickHouse", "clickhouse"), ("Qdrant", None), ("dbt", "dbt")],
    "Cloud & DevOps": [("Docker", "docker"), ("GitHub Actions", "githubactions"), ("Vercel", "vercel"), ("Render", "render")],
    "AI / ML": [("scikit-learn", "scikitlearn"), ("XGBoost", None), ("SHAP", None), ("MLflow", "mlflow"),
                ("LangChain", "langchain"), ("LangGraph", "langgraph"), ("Hugging Face", "huggingface")],
    "Testing": [("pytest", "pytest"), ("Playwright", None), ("Vitest", "vitest"), ("Hypothesis", None)],
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower())


def glyph(icon, x, y, size, ink):
    d = re.search(r' d="([^"]+)"', (ROOT / f"icons/{icon}.svg").read_text(encoding="utf-8")).group(1)
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.3f})" fill="{ink}" d="{d}"/>'


def link(label, icon, primary):
    def draw(t):
        ink, bg = (t["on_lit"], t["lit"]) if primary else (t["ink"], t["chip"])
        x, body = 15, ""
        if icon:
            body = glyph(icon, x, 10, 16, ink)
            x += 24
        body += text(label, x, 23, 14.5, ink, 600)
        x += width(label, 14.5, 600)
        body += down(x + 9, 23.5, 10, ink) if label == "Resume" else arrow(x + 9, 22.5, 8.5, ink)
        w = round(x + 33)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 36" width="{w}" height="36" role="img" aria-label="{label}">'
                f'<title>{label}</title><rect x=".5" y=".5" width="{w - 1}" height="35" rx="17.5" fill="{bg}" stroke="{bg if primary else t["edge"]}"/>{body}</svg>')
    return draw


TOOLS_ALT = "Tools I use. " + " ".join(f"{g}: {', '.join(n for n, _ in items)}." for g, items in TOOLS.items())


def tools(t):
    """One row per category, wrapping when the chips run out of room."""
    left, right, high, gap, size = 218, W - 36, 42, 9, 17
    y, out, n = 92, [text("Tools I Use", 40, 62, 28, t["ink"], 700, -0.5)], 0
    for g, (group, items) in enumerate(TOOLS.items()):
        if g:
            out.append(f'<path d="M40 {y}H{W - 40}" stroke="{t["edge"]}"/>')
            y += 16
        out.append(text(group, 40, y + 27, 18, t["muted"], 600))
        x = left
        for label, icon in items:
            w = width(label, size, 600) + 34 + (27 if icon else 0)
            if x + w > right:
                x, y = left, y + high + gap
            body = (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{high}" rx="{high / 2}" '
                    f'fill="{t["chip"]}" stroke="{t["edge"]}"/>')
            if icon:
                body += glyph(icon, x + 17, y + 11.5, 19, t["ink"])
            body += text(label, x + (44 if icon else 17), y + 27, size, t["ink"], 600)
            out.append(f'<g{anim("on", 0.6, 0.2 + n * 0.04)}>{body}</g>')
            x += w + gap
            n += 1
        y += high + 16
    return panel(t, y + 18, TOOLS_ALT.replace("&", "&amp;"), "".join(out))


if __name__ == "__main__":
    for f in (hero, billblame, vexpath, pvsignal, rag, fraud, tools):
        write(OUT, f.__name__, f)
    for label, icon in LINKS:
        write(OUT / "chips", slug(label), link(label, icon, label == "Portfolio"))
