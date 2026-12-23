"""Draws every fixed image in the README. Run: python studio/build.py"""
import json
import random
import re
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont

from kit import ROOT, W, anim, dots, panel, rings, text, width, write

OUT = ROOT.parent / "assets"


def hero(t):
    """The name as a halftone, condensing out of a field of noise."""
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
    name, noise = defaultdict(list), defaultdict(list)
    for j in range(rows):
        for i in range(cols):
            p = (x0 + i * pitch, y0 + j * pitch)
            c = cover[i, j] / 255
            if c > 0.12:
                name[i * 20 // cols, max(1, round(c * 4))].append(p)
            elif j < rows - 15 and rng.random() < 0.62:
                noise[rng.randrange(8), rng.choice((0.6, 0.85, 1.15))].append(p)
    out = []
    for (g, r), pts in noise.items():
        out.append(dots(pts, r, t["dot"], anim("breathe", 5 + g, -g * 1.3, "ease-in-out infinite")))
    for (band, lv), pts in name.items():
        out.append(dots(pts, 0.75 + lv * 0.45, t["ink"], anim("on", 0.7, 0.35 + band * 0.07)))
    y = h - 62
    out.append(text("ML, AI and data engineer", 40, y, 27, t["ink"], 600, -0.4))
    out.append(text("I build systems that find the signal and show the evidence.", 40, y + 30, 18, t["muted"], 500))
    out.append(dots([(W - 46, y - 8)], 6, t["lit"], anim("breathe", 3, 0, "ease-in-out infinite")))
    out.append(text("Open to roles", W - 62, y - 2, 18, t["ink"], 600, anchor="end"))
    out.append(text("Jaipur, India", W - 40, y + 30, 18, t["muted"], 500, anchor="end"))
    return panel(t, h, "Akmal Khan. ML, AI and data engineer. I build systems that find the signal and show the evidence. Jaipur, India. Open to roles.", "".join(out))


def figure(t, title, big, lines, label, field, h=270):
    body = [text(title, 40, 58, 22, t["muted"], 600), text(big, 37, 146, 76, t["ink"], 700, -2.5)]
    body += [text(s, 40, 188 + i * 26, 19, t["ink"], 500) for i, s in enumerate(lines)]
    return panel(t, h, label, "".join(body) + field)


def vexpath(t):
    pts = [(486 + (i % 19) * 19.5, 62 + (i // 19) * 19.5) for i in range(146)]
    gone = set(random.Random(4).sample(range(146), 68))
    keep = [p for i, p in enumerate(pts) if i not in gone]
    drop = [p for i, p in enumerate(pts) if i in gone]
    f = dots(keep, 6, t["lit"]) + rings(drop, 5, t["dot"])
    for g in range(6):
        f += dots(drop[g::6], 6, t["lit"], f' opacity="0"' + anim("off", 0.8, 0.8 + g * 0.25))
    f += text("One dot per finding. Hollow means no path reaches it.", 480, 238, 15, t["muted"])
    return figure(t, "vexpath", "68 of 146", ["vulnerability findings cleared,", "because the code can't be reached"],
                  "vexpath: 68 of 146 vulnerability findings cleared as unreachable, across five real repositories.", f)


def pvsignal(t):
    items = json.loads((ROOT / "fda_leads.json").read_text(encoding="utf-8"))
    leads = sorted((i["lead"] for i in items), reverse=True)
    assert len(leads) == 53 and sum(v > 0 for v in leads) == 34
    # One column per FDA item; one dot per quarter, stacked back in time.
    base, px, py = 208, 7.1, 3.0
    f, early = "", defaultdict(list)
    for c, v in enumerate(leads):
        for q in range(v):
            early[c // 4].append((480 + c * px, base - 7 - q * py))
    for g, p in early.items():
        f += dots(p, 1.25, t["lit"], anim("on", 0.6, 0.3 + g * 0.12))
    f += dots([(480 + c * px, base) for c, v in enumerate(leads) if v], 2.6, t["ink"])
    f += rings([(480 + c * px, base) for c, v in enumerate(leads) if not v], 2.2, t["muted"])
    f += text("One column per FDA item. Height is how many", 480, 232, 15, t["muted"])
    f += text("quarters it was already a signal.", 480, 251, 15, t["muted"])
    f += text(f"{leads[0]} quarters", 502, 44, 15, t["ink"], 600)
    return figure(t, "pvsignal", "34 of 53", ["drug risks the FDA flagged had", "already shown up as signals here"],
                  "pvsignal: 34 of 53 clinical items on the FDA's potential-signal lists had already shown up as signals here.", f)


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
    f += dots(plain, 1.7, t["dot"]) + dots(quote, 2.2, t["lit"], anim("on", 0.8, 0.5))
    f += f'<path d="M644 127C676 127 668 82 700 82" fill="none" stroke="{t["lit"]}" stroke-width="2"{anim("on", 0.8, 1.0)}/>'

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

    f += claim(69, t["ink"], 3) + text("quote found, shown", 711, 122, 15, t["ink"], 600)
    f += f'<g opacity=".75">{claim(164, t["dot"], 5)}</g>'
    f += f'<path d="M710 177H840" stroke="{t["muted"]}" stroke-width="2"{anim("on", 0.6, 1.6)}/>'
    f += text("no quote, dropped", 711, 217, 15, t["muted"], 600)
    return figure(t, "enterprise-multimodal-rag", "not_found", ["is a real answer here: no claim is", "shown without a quote to back it"],
                  "enterprise-multimodal-rag: claims without a verified quote are dropped, and not_found is a real answer.", f)


def fraud(t):
    n, cols = 581, 34
    pts = [(480 + (i % cols) * 10.9, 38 + (i // cols) * 9.7) for i in range(n)]
    hit = 11 * cols + 23
    f = dots([p for i, p in enumerate(pts) if i != hit], 2.3, t["dot"])
    f += dots([pts[hit]], 5.5, t["lit"], anim("breathe", 3, 0, "ease-in-out infinite"))
    f += text("581 transactions. Always guessing “fine” is 99.8%", 480, 227, 15, t["muted"])
    f += text("accurate and catches nothing.", 480, 246, 15, t["muted"])
    return figure(t, "credit-card-fraud-detection", "1 in 581", ["payments in the data is fraud, so the", "threshold is set by cost, not accuracy"],
                  "credit-card-fraud-detection-system: about 1 in 581 card payments is fraud, so the threshold is set by cost.", f)


CHIPS = {
    "links": [("Portfolio", None), ("LinkedIn", "linkedin"), ("Email", "gmail")],
    "stack": [("Python", "python"), ("SQL", None), ("TypeScript", "typescript"),
              ("scikit-learn", "scikitlearn"), ("XGBoost", None), ("SHAP", None), ("MLflow", "mlflow"),
              ("LangChain", "langchain"), ("Hugging Face", "huggingface"), ("Qdrant", None),
              ("FastAPI", "fastapi"), ("Pydantic", "pydantic"), ("PostgreSQL", "postgresql"), ("DuckDB", "duckdb"),
              ("Docker", "docker"), ("GitHub Actions", "githubactions"), ("Astro", "astro"), ("React", "react")],
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower())


def chip(label, icon, primary):
    def draw(t):
        ink, bg = (t["on_lit"], t["lit"]) if primary else (t["ink"], t["chip"])
        x = 15
        body = ""
        if icon:
            d = re.search(r' d="([^"]+)"', (ROOT / f"icons/{icon}.svg").read_text(encoding="utf-8")).group(1)
            body = f'<path transform="translate({x} 10) scale(.667)" fill="{ink}" d="{d}"/>'
            x += 24
        body += text(label, x, 23, 14.5, ink, 600)
        w = round(x + width(label, 14.5, 600) + 15)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 36" width="{w}" height="36" role="img" aria-label="{label}">'
                f'<title>{label}</title><rect x=".5" y=".5" width="{w - 1}" height="35" rx="17.5" fill="{bg}" stroke="{bg if primary else t["edge"]}"/>{body}</svg>')
    return draw


if __name__ == "__main__":
    for f in (hero, vexpath, pvsignal, rag, fraud):
        write(OUT, f.__name__, f)
    for group, items in CHIPS.items():
        for label, icon in items:
            write(OUT / "chips", slug(label), chip(label, icon, label == "Portfolio"))
