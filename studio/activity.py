"""Draws the activity panel from live GitHub data. A daily workflow runs it.

Usage: GITHUB_TOKEN=... python studio/activity.py <login> <output folder>
"""
import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import date

from kit import anim, dots, moving, panel, text, write

QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
  repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{
    languages(first:20){edges{size node{name}}}}}}}"""


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def draw(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    peak, active = max(max(counts), 1), sum(c > 0 for c in counts)
    langs = Counter()
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
    total = sum(langs.values()) or 1
    top = [(n, s / total) for n, s in langs.most_common(5)]
    today = date.today()

    def render(t):
        h, px, py = 330, 15.4, 15.4
        x0 = (880 - (len(weeks) - 1) * px) / 2
        out, seen, last = [], None, -99
        quiet = []
        for i, w in enumerate(weeks):
            lit = {}
            for d in w["contributionDays"]:
                day = date.fromisoformat(d["date"])
                p = (x0 + i * px, 86 + ((day.weekday() + 1) % 7) * py)
                c = d["contributionCount"]
                if c:
                    # Area, not radius, follows the count.
                    lit.setdefault(round(2.4 + 4.6 * (c / peak) ** 0.5, 1), []).append(p)
                else:
                    quiet.append(p)
            if lit:
                body = "".join(dots(pts, r, t["lit"]) for r, pts in lit.items())
                glow = "".join(dots(pts, r * 1.5, t["lit"], ' opacity=".2"') for r, pts in lit.items())
                glow = f'<g{anim("breathe", 2.6, -i * 0.21, "ease-in-out infinite")}>{glow}</g>'
                # A wave that travels along the year.
                out.append(moving("bob", 2.6, i * 0.13 - 9, f'<g{anim("on", 0.6, 0.2 + i * 0.03)}>{glow}{body}</g>', y="-5px"))
            first = date.fromisoformat(w["contributionDays"][0]["date"])
            if first.month != seen:
                if i - last >= 3 and i < len(weeks) - 1:
                    out.append(text(first.strftime("%b"), x0 + i * px - 4, 208, 15, t["muted"]))
                    last = i
                seen = first.month
        out.insert(0, dots(quiet, 1.5, t["dot"]))
        out.append(text(f"{cal['totalContributions']:,} contributions in the last year", 36, 48, 24, t["ink"], 600, -0.3))
        out.append(text(f"{active} active days", 844, 48, 18, t["muted"], 500, anchor="end"))
        x = 36
        shades = (1, 0.62, 0.4, 0.26, 0.16)
        out.append(f'<clipPath id="b"><rect x="36" y="238" width="808" height="10" rx="5"/></clipPath><g clip-path="url(#b)"><rect x="36" y="238" width="808" height="10" fill="{t["dot"]}" opacity=".5"/>')
        for (n, share), o in zip(top, shades):
            out.append(f'<rect x="{x:.1f}" y="238" width="{max(share * 808 - 2, 1):.1f}" height="10" fill="{t["ink"]}" opacity="{o}"/>')
            x += share * 808
        out.append("</g>")
        for i, ((n, share), o) in enumerate(zip(top, shades)):
            cx = 36 + i * 165
            pct = f"{share:.0%}" if share >= 0.01 else "under 1%"
            out.append(f'<circle cx="{cx + 5}" cy="279" r="5" fill="{t["ink"]}" opacity="{o}"/>')
            out.append(text(n, cx + 18, 285, 17, t["ink"], 600))
            out.append(text(pct, cx + 18, 306, 15, t["muted"]))
        label = f"{cal['totalContributions']} contributions in the last year on {active} active days. Languages: " + ", ".join(f"{n} {s:.0%}" for n, s in top)
        return panel(t, h, label, "".join(out))

    return render


if __name__ == "__main__":
    login, folder = sys.argv[1:3]
    write(folder, "activity", draw(fetch(login)))
