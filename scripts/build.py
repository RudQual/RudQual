"""Draws the pictures on the profile page: python scripts/build.py

Uses only the standard library. Every picture is made twice, for GitHub's dark and light theme.
"""
import re
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

USER = "RudQual"
IMAGES = Path(__file__).parent.parent / "images"
FONT = "font-family=\"'Segoe UI', 'Helvetica Neue', Arial, sans-serif\""
THEMES = {
    "dark": {
        "text": "#e6edf3", "muted": "#9198a1", "line": "#3d444d", "card": "#151b23", "on_accent": "#0d1117",
        "accents": ["#56d4c0", "#ffb454", "#8ab4ff"],
        "projects": ["#56d4c0", "#ffb454", "#8ab4ff", "#f78fb3", "#b99aff", "#8ddb8c", "#ff9e80"],
        "ground": "#1c232c", "bars": ["#0e5a50", "#138572", "#26b39b", "#56d4c0"],
    },
    "light": {
        "text": "#1f2328", "muted": "#59636e", "line": "#d1d9e0", "card": "#f6f8fa", "on_accent": "#ffffff",
        "accents": ["#0f766e", "#a15c00", "#2558c4"],
        "projects": ["#0f766e", "#a15c00", "#2558c4", "#b3245f", "#6b3fd4", "#1a7f37", "#c0461f"],
        "ground": "#e8edf2", "bars": ["#a7e3d8", "#5cc4b2", "#1f9c89", "#0f766e"],
    },
}


def svg(width, height, title, body, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(title)}" {FONT}>
<title>{escape(title)}</title>
<style>{css}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}</style>
{body}
</svg>
"""


# ---------------------------------------------------------------- header

def detection(x, y, w, h, label, color, theme, delay):
    """A box like the ones an object detector draws, with its label on top."""
    outline = 2 * (w + h)
    tag = 16 + 7.3 * len(label)
    return f"""<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{color}" fill-opacity=".07" stroke="{color}" stroke-width="2.5" stroke-dasharray="{outline}" class="box" style="--length:{outline};animation-delay:{delay}s"/>
<g class="tag" style="animation-delay:{delay + .5}s"><rect x="{x - 1.25}" y="{y - 25}" width="{tag:.0f}" height="25" rx="4" fill="{color}"/>
<text x="{x + 7}" y="{y - 8}" font-size="14" font-weight="600" fill="{theme['on_accent']}" textLength="{tag - 16:.0f}">{escape(label)}</text></g>
</g>"""


def header(theme):
    a, b, c = theme["accents"]
    word = lambda x, y, size, text, width, weight=700: (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{theme["text"]}" textLength="{width}" lengthAdjust="spacingAndGlyphs">{text}</text>')
    body = "\n".join([
        word(48, 118, 66, "Rudra Pratap Singh", 600, 800),
        detection(30, 50, 636, 92, "computer science student", a, theme, .1),
        f'<text x="32" y="228" font-size="28" fill="{theme["muted"]}" textLength="76">I build</text>',
        word(140, 228, 28, "web apps", 122), detection(126, 194, 150, 50, "React, Node.js, MongoDB", b, theme, .9),
        word(346, 228, 28, "practical AI", 150), detection(332, 194, 178, 50, "PyTorch, YOLO, scikit-learn", c, theme, 1.3),
        word(604, 228, 28, "pipelines that check it", 290), detection(590, 194, 318, 50, "Docker, GitHub Actions, Jenkins", a, theme, 1.7),
        f'<rect x="0" y="20" width="3" height="236" fill="{a}" class="scan"/>',
    ])
    css = """
.box { animation: draw .7s ease-out backwards; }
.tag { animation: show .3s ease-out backwards; }
.scan { opacity: 0; animation: scan 2.4s linear; }
@keyframes draw { from { stroke-dashoffset: var(--length); fill-opacity: 0; } to { stroke-dashoffset: 0; } }
@keyframes show { from { opacity: 0; transform: translateY(6px); } }
@keyframes scan { from { transform: translateX(0); opacity: .7; } to { transform: translateX(940px); opacity: .7; } }"""
    return svg(940, 270, "Rudra Pratap Singh, computer science student. I build web apps, practical AI and pipelines that check it.", body, css)


# ---------------------------------------------------------------- skills

PROJECTS = {
    "Neural-Vision": ["Python", "PyTorch and YOLO", "FastAPI", "Docker", "GitHub Actions"],
    "SimplyAid": ["JavaScript", "React", "Node.js, Express", "MongoDB", "Forecasting"],
    "SkillSkirmish": ["JavaScript", "React", "Node.js, Express", "MongoDB", "WebAssembly", "Docker", "GitHub Actions"],
    "Game-portal": ["JavaScript", "React", "Three.js", "Node.js, Express", "MongoDB"],
    "nlpproj": ["Python", "PyTorch and YOLO", "scikit-learn", "Transformers, LoRA"],
    "DevopsProj": ["JavaScript", "React", "Node.js, Express", "Docker", "GitHub Actions"],
    "Jenkins": ["Java", "Jenkins", "Docker", "GitHub Actions"],
}
LEFT = ["JavaScript", "React", "Three.js", "Node.js, Express", "MongoDB", "WebAssembly", "Java"]
RIGHT = ["Python", "PyTorch and YOLO", "scikit-learn", "Transformers, LoRA", "Forecasting", "FastAPI", "Docker", "GitHub Actions", "Jenkins"]
LABELS = {"PyTorch and YOLO": "PyTorch"}


def skills(theme):
    top, bottom = 58, 452
    place = lambda names: {n: top + i * (bottom - top) / (len(names) - 1) for i, n in enumerate(names)}
    left, right, middle = place(LEFT), place(RIGHT), place(list(PROJECTS))
    lines, nodes = [], []
    for number, (project, used) in enumerate(PROJECTS.items()):
        color, y = theme["projects"][number], middle[project]
        for skill in used:
            if skill in left:
                x1, y1, x2 = 208, left[skill], 382
            else:
                x1, y1, x2 = 732, right[skill], 558
            bend = (x1 + x2) / 2
            path = f"M{x2} {y:.0f} C{bend} {y:.0f} {bend} {y1:.0f} {x1} {y1:.0f}"
            lines.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.8" stroke-opacity=".55"/>')
            lines.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" pathLength="100" class="flow" style="animation-delay:{-number * 1.1 - len(lines) * .13:.1f}s"/>')
        nodes.append(f'<rect x="382" y="{y - 19:.0f}" width="176" height="38" rx="8" fill="{theme["card"]}" stroke="{color}" stroke-width="2"/>'
                     f'<text x="470" y="{y + 6:.0f}" font-size="17" font-weight="600" fill="{theme["text"]}" text-anchor="middle">{project}</text>')
    for names, x, anchor, dot in ((left, 194, "end", 208), (right, 746, "start", 732)):
        for skill, y in names.items():
            used = sum(skill in s for s in PROJECTS.values())
            nodes.append(f'<circle cx="{dot}" cy="{y:.0f}" r="{3 + used}" fill="{theme["text"]}"/>'
                         f'<text x="{x}" y="{y + 6:.0f}" font-size="17" fill="{theme["text"]}" text-anchor="{anchor}">{escape(LABELS.get(skill, skill))}</text>')
    heading = lambda x, text, anchor: f'<text x="{x}" y="20" font-size="14" fill="{theme["muted"]}" text-anchor="{anchor}">{text}</text>'
    body = "\n".join([heading(208, "Languages and web", "end"), heading(470, "Where I used it", "middle"), heading(732, "AI and delivery", "start"), *lines, *nodes])
    css = """
.flow { stroke-dasharray: 5 95; animation: flow 6s linear infinite; }
@keyframes flow { from { stroke-dashoffset: 105; } to { stroke-dashoffset: 5; } }"""
    title = "Skills and the projects that show them. " + " ".join(f"{p}: {', '.join(LABELS.get(s, s) for s in u)}." for p, u in PROJECTS.items())
    return svg(940, 480, title, body, css)


# ---------------------------------------------------------------- contributions

def contributions():
    """The last year from the public profile page: {date: (level 0 to 4, number)}"""
    request = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-page"})
    with urllib.request.urlopen(request, timeout=30) as response:
        page = response.read().decode()
    counts = {}
    for target, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        number = re.match(r"\s*([\d,]+) contribution", text)
        counts[target] = int(number[1].replace(",", "")) if number else 0
    days = {}
    for cell in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        attribute = lambda name: re.search(rf'\b{name}="([^"]*)"', cell)[1]
        days[date.fromisoformat(attribute("data-date"))] = (int(attribute("data-level")), counts[attribute("id")])
    if len(days) < 360:
        raise SystemExit(f"Only found {len(days)} days. GitHub may have changed its page.")
    return days


def shade(color, factor):
    return "#" + "".join(f"{round(int(color[i:i + 2], 16) * factor):02x}" for i in (1, 3, 5))


def skyline(theme, days):
    """The contribution calendar as a city: one tile per day, taller for busier days."""
    first = min(days)
    start = first.toordinal() - (first.weekday() + 1) % 7  # weeks begin on Sunday
    w, h = 13, 5  # half the width and height of a tile
    blocks = []
    for day, (level, count) in sorted(days.items(), key=lambda d: ((d[0].toordinal() - start) // 7 + (d[0].toordinal() - start) % 7)):
        week, weekday = divmod(day.toordinal() - start, 7)
        x, y = 30 + (week - weekday + 7) * w, 88 + (week + weekday) * h
        tall = 0 if not count else 8 + min(count, 30) * 2.4
        color = theme["bars"][level - 1] if level else theme["ground"]
        roof = f'<path d="M{x:.0f} {y - tall - h:.1f}l{w} {h}l-{w} {h}l-{w} -{h}z" fill="{color}"/>'
        if not count:
            blocks.append(roof)
            continue
        walls = (f'<path d="M{x - w:.0f} {y - tall:.1f}l{w} {h}v{tall:.1f}l-{w} -{h}z" fill="{shade(color, .62)}"/>'
                 f'<path d="M{x + w:.0f} {y - tall:.1f}l-{w} {h}v{tall:.1f}l{w} -{h}z" fill="{shade(color, .8)}"/>')
        note = f"{count} on {day:%d %b %Y}"
        blocks.append(f'<g class="rise" style="animation-delay:{week * .02:.2f}s"><title>{note}</title>{walls}{roof}</g>')
    total, active = sum(c for _, c in days.values()), sum(c > 0 for _, c in days.values())
    side = f'<text x="620" y="60" font-size="44" font-weight="800" fill="{theme["text"]}">{total:,}</text>' \
           f'<text x="620" y="86" font-size="17" fill="{theme["muted"]}">contributions in the last year</text>' \
           f'<text x="620" y="112" font-size="17" fill="{theme["muted"]}">on {active} days</text>'
    css = "\n.rise { animation: rise .6s ease-out backwards; }\n@keyframes rise { from { transform: translateY(14px); opacity: 0; } }"
    return svg(940, 420, f"{total} contributions on {active} days in the last year, drawn as a city", side + "\n" + "\n".join(blocks), css)


def main():
    IMAGES.mkdir(exist_ok=True)
    days = contributions()
    for name, theme in THEMES.items():
        pictures = {"header": header(theme), "skills": skills(theme), "skyline": skyline(theme, days)}
        for picture, content in pictures.items():
            (IMAGES / f"{picture}-{name}.svg").write_text(content, encoding="utf8", newline="\n")
    print(f"Drew {len(days)} days, {sum(c for _, c in days.values())} contributions")


if __name__ == "__main__":
    sys.exit(main())
