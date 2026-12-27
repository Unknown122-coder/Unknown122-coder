"""Writes README.md, so each image keeps its dark, light and alt variants in step."""
from build import ALT, LINKS, TOOLS_ALT, slug
from kit import ROOT

LIVE = "https://raw.githubusercontent.com/Unknown122-coder/Unknown122-coder/output"
GH = "https://github.com/Unknown122-coder"
HREF = {
    "Portfolio": "https://akmal-khan.vercel.app",
    "LinkedIn": "https://www.linkedin.com/in/akmal-khan-ba3945307",
    "Email": "mailto:148akmalkhan@gmail.com",
    # GitHub Pages serves this repo's `resume` branch, so it opens in the browser's PDF viewer.
    "Resume": "https://unknown122-coder.github.io/Unknown122-coder/Akmal_Khan_Resume.pdf",
}


def pic(path, alt, attrs=""):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{path}-dark.svg">'
            f'<img src="{path}-light.svg" alt="{alt}"{attrs}></picture>')


def wide(path, alt, href):
    return f'<a href="{href}">{pic(path, alt, " width=\"100%\"")}</a>'


def links():
    return "\n".join(f'<a href="{HREF[n]}">{pic(f"assets/chips/{slug(n)}", n)}</a>' for n, _ in LINKS)


# Counts every load of the profile, so repeat visits count too.
VIEWS = "https://komarev.com/ghpvc/?username=Unknown122-coder&label=Profile+views&color=b4530f&style=flat-square"

# GitHub links any bare image to its own file. "#" keeps the banner on this page.
README = f"""\
<p align="right"><a href="#"><img src="{VIEWS.replace("&", "&amp;")}" alt="Profile views"></a></p>

{wide("assets/hero", "Akmal Khan. ML, AI and data engineer. I build systems that find the signal and show the evidence. Jaipur, India. Open to roles.", "#")}

<p align="center">
{links()}
</p>

{wide("assets/billblame", ALT["billblame"], f"{GH}/billblame")}

{wide("assets/vexpath", ALT["vexpath"], f"{GH}/vexpath")}

{wide("assets/pvsignal", ALT["pvsignal"], f"{GH}/pvsignal")}

{wide("assets/rag", ALT["rag"], f"{GH}/enterprise-multimodal-rag")}

{wide("assets/fraud", ALT["fraud"], f"{GH}/credit-card-fraud-detection-system")}

{wide("assets/tools", TOOLS_ALT.replace("&", "&amp;"), "#tools")}

{wide(f"{LIVE}/activity", "My GitHub contributions over the last year and the languages in my public repositories, redrawn daily.", "#activity")}
"""

(ROOT.parent / "README.md").write_text(README, encoding="utf-8", newline="\n")
