"""Writes README.md, so each image keeps its dark, light and alt variants in step."""
from build import CHIPS, slug
from kit import ROOT

LIVE = "https://raw.githubusercontent.com/Unknown122-coder/Unknown122-coder/output"
GH = "https://github.com/Unknown122-coder"
HREF = {
    "Portfolio": "https://akmal-khan.vercel.app",
    "LinkedIn": "https://www.linkedin.com/in/akmal-khan-ba3945307",
    "Email": "mailto:148akmalkhan@gmail.com",
}


def pic(path, alt, attrs=""):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{path}-dark.svg">'
            f'<img src="{path}-light.svg" alt="{alt}"{attrs}></picture>')


def wide(path, alt, href):
    return f'<a href="{href}">{pic(path, alt, " width=\"100%\"")}</a>'


def chips(group):
    out = []
    for label, _ in CHIPS[group]:
        img = pic(f"assets/chips/{slug(label)}", label)
        out.append(f'<a href="{HREF[label]}">{img}</a>' if label in HREF else img)
    return "\n".join(out)


def tools():
    rows = [f'<tr><th align="left">{g.replace("&", "&amp;")}</th><td>\n{chips(g)}\n</td></tr>' for g in CHIPS if g != "links"]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


# Counts every load of the profile, so repeat visits count too.
VIEWS = "https://komarev.com/ghpvc/?username=Unknown122-coder&label=Profile+views&color=b4530f&style=flat-square"

# GitHub links any bare image to its own file. "#" keeps the banner on this page.
README = f"""\
<p align="right"><a href="#"><img src="{VIEWS.replace("&", "&amp;")}" alt="Profile views"></a></p>

{wide("assets/hero", "Akmal Khan. ML, AI and data engineer. I build systems that find the signal and show the evidence. Jaipur, India. Open to roles.", "#")}

<p align="center">
{chips("links")}
</p>

Most of what I build has the same job: take something noisy, find the few things that matter, and show the evidence. If the evidence isn't there, it says so.

I'm studying B.Tech Computer Science (Data Science) at Manipal University Jaipur, class of 2027, and was an ML intern at Plasmid in summer 2025.

## Selected work

{wide("assets/vexpath", "vexpath: 68 of 146 vulnerability findings cleared as unreachable, across five real repositories.", f"{GH}/vexpath")}

**[vexpath](https://github.com/Unknown122-coder/vexpath)** tells you which vulnerabilities in your dependencies your code can actually reach, and shows the call path. If it can't read a package's source, it says "under investigation" and never clears it.<br>
`pip install vexpath` · [GitHub Action](https://github.com/marketplace/actions/vexpath) · [Live platform](https://vexpath.onrender.com) (free hosting, so allow up to a minute to wake)

{wide("assets/pvsignal", "pvsignal: 34 of 53 drug risks flagged by the FDA had already shown up as signals here.", f"{GH}/pvsignal")}

**[pvsignal](https://github.com/Unknown122-coder/pvsignal)** looks for drug safety signals in 20 million FDA adverse event reports, going back to 2004. The FDA comparison above is a look back, run after those lists came out. A signal is a statistical association, not proof of harm.<br>
[Explore the signals](https://pvsignal.vercel.app) · [How it's validated](https://pvsignal.vercel.app/validation) · [Open dataset](https://doi.org/10.57967/hf/12466)

{wide("assets/rag", "enterprise-multimodal-rag: a claim with no verified quote is dropped, and not_found is a real answer.", f"{GH}/enterprise-multimodal-rag")}

**[enterprise-multimodal-rag](https://github.com/Unknown122-coder/enterprise-multimodal-rag)** answers questions about company documents. Each claim carries a quote that is checked against the source text, and when the evidence is weak it answers `not_found` without calling a model.

{wide("assets/fraud", "credit-card-fraud-detection-system: about 1 in 581 payments in the data is fraud, so the threshold is set by cost.", f"{GH}/credit-card-fraud-detection-system")}

**[credit-card-fraud-detection-system](https://github.com/Unknown122-coder/credit-card-fraud-detection-system)** puts a price on both kinds of mistake, then picks the threshold that loses the least money. A false alarm costs \\$10. A missed fraud costs the payment plus \\$25.

**Also:** [adaptive-dynamic-island](https://github.com/Unknown122-coder/adaptive-dynamic-island), a Windows overlay that any script can push live progress into.

## Tools I Use

{tools()}

## Activity

{pic(f"{LIVE}/activity", "My GitHub contributions over the last year and the languages in my public repositories, redrawn daily.", ' width="100%"')}

<sub>Every image here is drawn by <a href="studio">a few Python scripts</a> in this repo. In the project panels, each dot in a count is one real finding, quarter or payment. The document sketch is an illustration.</sub>
"""

(ROOT.parent / "README.md").write_text(README, encoding="utf-8", newline="\n")
