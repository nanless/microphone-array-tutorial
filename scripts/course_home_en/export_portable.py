#!/usr/bin/env python3
"""Export the portable English course introduction and GitHub cover SVGs from course_home_en and shared sources."""
import argparse
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(__file__).resolve().parent
SHARED = ROOT / "scripts/course_home/shared"
I18N_PATH = ROOT / "scripts/i18n/en.json"
DEST = ROOT / "assets/readme"
REPOSITORY = "https://github.com/nanless/microphone-array-tutorial"
RELEASES = REPOSITORY + "/releases/latest"
BLOB = REPOSITORY + "/blob/main/"
PAGES = "https://nanless.github.io/microphone-array-tutorial/"
CASE_SOURCES = {
    "https://zenodo.org/records/3630471",
    "https://arxiv.org/pdf/1909.01008#page=14",
    "https://doi.org/10.1109/MSP.2012.2205285",
}


def load_course_home_i18n(path=I18N_PATH):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if "courseHome" not in data or not isinstance(data["courseHome"], dict):
        raise ValueError(f"Missing 'courseHome' object in i18n file: {path}")
    return data["courseHome"]


def serialize_i18n_tag(course_home_i18n):
    payload = json.dumps(course_home_i18n, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/json" id="course-home-i18n">{payload}</script>'


def load_sources():
    template = (SOURCE / "index.html").read_text(encoding="utf-8")
    css = (SHARED / "home.css").read_text(encoding="utf-8")
    script = (SHARED / "home.js").read_text(encoding="utf-8")
    course_home_i18n = load_course_home_i18n()
    return template, css, script, course_home_i18n


def portable(template, css, script, course_home_i18n=None):
    if course_home_i18n is None:
        course_home_i18n = load_course_home_i18n()

    def link(match):
        path = match[1]
        if path in ("#main-content", "#audio-assets"):
            # Overview sections hosted on the interactive Pages homepage.
            path = PAGES + "site_en/index.html" + path
        elif re.fullmatch(r"\.\./assets/readme/lab/[a-z0-9-]+\.html(?:[?#].*)?", path):
            path = PAGES + path[3:]
        elif re.fullmatch(r"\.\./dist/microphone-array-tutorial(?:-en)?\.pdf", path):
            path = PAGES + path[3:]
        elif re.fullmatch(r"\.\./assets/readme/cases/.+\.(?:svg|wav)", path):
            path = PAGES + path[3:]
        elif path.startswith("../"):
            # Repository source/catalog/license files stay on GitHub blob view.
            path = BLOB + path[3:]
        elif path == "micro_toys/index.html":
            # Portable single-file course intro links to the GitHub English micro_toys guide.
            path = BLOB + "micro_toys/README_EN.md"
        elif re.fullmatch(r"research/[a-z0-9_-]+\.html(?:#[a-z0-9-]+)?", path):
            # All research manuals resolve consistently to the interactive Pages site.
            path = PAGES + "site_en/" + path
        elif re.fullmatch(r"\d{2}[a-z]?_[a-z-]+\.html(?:#[a-z0-9-]+)?", path):
            # All chapter links (with or without anchor) resolve consistently to Pages.
            path = PAGES + "site_en/" + path
        elif path.startswith(PAGES + "site/") or path.startswith(PAGES + "site_en/"):
            pass
        elif path not in (REPOSITORY, RELEASES) and path not in CASE_SOURCES and not path.startswith("#"):
            raise ValueError(f"Unmapped portable link: {path}")
        return f'href="{escape(path, quote=True)}"'

    template = re.sub(r'href="([^"]+)"', link, template)
    template = re.sub(r' data-lang-peer="[^\"]+"', "", template)
    template = template.replace('src="../assets/readme/cases/', f'src="{PAGES}assets/readme/cases/')
    root_open = '<div class="course" id="course-home" tabindex="-1">'
    if not template.startswith(root_open) or not template.endswith("</div>\n"):
        raise ValueError("Course home EN template must be wrapped in div#course-home and end with '</div>\\n'")
    template = (
        '<main class="course" id="course-home" tabindex="-1">'
        + template[len(root_open):-len("</div>\n")]
        + "</main>\n"
    )
    i18n_tag = serialize_i18n_tag(course_home_i18n)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Microphone Array Signal Processing · From Fundamentals to Industrial Practice</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,sans-serif}}
.skip-link{{position:fixed;inset:8px auto auto 10px;z-index:30;background:#fff;color:#1C1E21;
  padding:8px 12px;border:2px solid #B84A2E;transform:translateY(calc(-100% - 8px))}}
.skip-link:focus{{transform:none}}
{css}</style>
</head>
<body>
<a class="skip-link" tabindex="0" href="#course-title">Skip to course content</a>
{template}{i18n_tag}
<script>{script}</script>
</body>
</html>
"""


def cover(template, still):
    svg = re.search(r"<svg\b[\s\S]*?</svg>", template).group()
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    style = """
.course-out-b,.course-out-caption-left,.course-out-caption-right,.course-out-b-leak,.course-polar-left,.course-polar-right,.course-cards-left,.course-cards-right,.course-wave,.course-hits circle{display:none}
"""
    if not still:
        style += """
@media (prefers-reduced-motion:no-preference) {
.course-wave-a{display:block;opacity:0;transform-origin:68px 168px;animation:spread 2.8s linear 3}
.course-hits circle{display:block;opacity:0;animation:hit 2.8s ease-out 3}
.course-hits circle:nth-child(1){animation-delay:.38s}
.course-hits circle:nth-child(2){animation-delay:.72s}
.course-hits circle:nth-child(3){animation-delay:1.06s}
.course-hits circle:nth-child(4){animation-delay:1.40s}
@keyframes spread{0%{opacity:0;transform:scale(.4)}16%{opacity:.9}72%{opacity:.54}86%,100%{opacity:0;transform:scale(2.1)}}
@keyframes hit{0%,20%,100%{opacity:0}6%{opacity:1}}
}
"""
    return svg.replace("</defs>", "</defs>\n<style>" + style + "</style>", 1) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    template, css, script, course_home_i18n = load_sources()
    for name, output in {
        "course-intro-en.html": portable(template, css, script, course_home_i18n),
        "course-cover-en.svg": cover(template, still=False),
        "course-cover-still-en.svg": cover(template, still=True),
    }.items():
        target = DEST / name
        data = output.encode("utf-8")
        if args.check:
            if not target.is_file() or target.read_bytes() != data:
                raise SystemExit(f"Portable English course asset differs: {target}")
        else:
            target.write_bytes(data)
    print("Portable English course and GitHub diagram checked" if args.check else "Portable English course and GitHub diagram exported")


if __name__ == "__main__":
    main()
