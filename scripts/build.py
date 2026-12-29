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
        "projects": ["#56d4c0", "#ffb454", "#8ab4ff", "#f78fb3", "#b99aff", "#8ddb8c", "#ff9e80", "#c9d17a"],
        "ground": "#1c232c", "bars": ["#0e5a50", "#138572", "#26b39b", "#56d4c0"],
    },
    "light": {
        "text": "#1f2328", "muted": "#59636e", "line": "#d1d9e0", "card": "#f6f8fa", "on_accent": "#ffffff",
        "accents": ["#0f766e", "#a15c00", "#2558c4"],
        "projects": ["#0f766e", "#a15c00", "#2558c4", "#b3245f", "#6b3fd4", "#1a7f37", "#c0461f", "#6b6a00"],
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
    "Viva": ["Python", "FastAPI", "PostgreSQL", "Search, RAG", "React", "GitHub Actions"],
    "Neural-Vision": ["Python", "PyTorch and YOLO", "FastAPI", "Docker", "GitHub Actions"],
    "SimplyAid": ["JavaScript", "React", "Node.js, Express", "MongoDB", "Forecasting"],
    "SkillSkirmish": ["JavaScript", "React", "Node.js, Express", "MongoDB", "WebAssembly", "Docker", "GitHub Actions"],
    "Game-portal": ["JavaScript", "React", "Three.js", "Node.js, Express", "MongoDB"],
    "nlpproj": ["Python", "PyTorch and YOLO", "scikit-learn", "Transformers, LoRA"],
    "DevopsProj": ["JavaScript", "React", "Node.js, Express", "Docker", "GitHub Actions"],
    "Jenkins": ["Java", "Jenkins", "Docker", "GitHub Actions"],
}
LEFT = ["JavaScript", "React", "Three.js", "Node.js, Express", "MongoDB", "PostgreSQL", "WebAssembly", "Java"]
RIGHT = ["Python", "PyTorch and YOLO", "scikit-learn", "Transformers, LoRA", "Search, RAG", "Forecasting", "FastAPI", "Docker", "GitHub Actions", "Jenkins"]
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


# ---------------------------------------------------------------- project cards

CARDS = {
    "Viva": ["An AI interviewer that reads your", "project. No mark counts without a", "quote that proves it."],
    "Neural-Vision": ["Finds people without a helmet or", "safety vest, and follows them", "through a video."],
    "SimplyAid": ["Keeps workplace first aid kits", "stocked and in date, and works out", "what to order, and when."],
    "SkillSkirmish": ["Coding rooms and battles, built as a", "team. My part: the IDE that runs", "whole projects in the browser."],
    "Game-portal": ["Logic games in 2D and 3D, bots to", "beat, and a leaderboard that", "replays every game it's sent."],
    "nlpproj": ["Why my 100% score was wrong, and", "how five models really do on", "1,000 unseen reviews."],
}
TAGS = {
    "Viva": "Python · FastAPI · PostgreSQL", "Neural-Vision": "Python · YOLO · OpenCV", "SimplyAid": "React · Node.js · MongoDB",
    "SkillSkirmish": "React · Docker · WebAssembly", "Game-portal": "React · Three.js · Node.js", "nlpproj": "Python · PyTorch · scikit-learn",
}


def draw_viva(t, color):
    """An answer with the sentence that proves the mark."""
    bar = lambda x, y, w, fill, extra="": f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{fill}"{extra}/>'
    return "\n".join([
        bar(340, 44, 88, t["line"]), bar(340, 62, 64, t["line"]),
        f'<rect x="332" y="77" width="104" height="34" rx="6" fill="{color}" fill-opacity=".16"/>',
        bar(340, 83, 86, color, ' class="grow"'), bar(340, 97, 52, color, ' class="grow"'),
        bar(340, 120, 78, t["line"]),
        f'<g class="pop"><circle cx="434" cy="112" r="14" fill="{color}"/><path d="M427.5 112.500l4.5 4.5 8.5-9.5" fill="none" stroke="{t["on_accent"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>',
    ])


def draw_vision(t, color):
    """Two people, one of them without a helmet."""
    ok, warn = t["accents"][:2]
    person = lambda x, fill: f'<circle cx="{x}" cy="78" r="13" fill="{fill}"/><path d="M{x - 23} 132v-12a23 23 0 0 1 46 0v12z" fill="{fill}"/>'
    corners = lambda x, y, w, h, c: (f'<path class="blink" d="M{x} {y + 14}v-14h14M{x + w - 14} {y}h14v14M{x + w} {y + h - 14}v14h-14M{x + 14} {y + h}h-14v-14" '
                                     f'fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    return "\n".join([
        person(356, t["muted"]), f'<path d="M339 75a17 17 0 0 1 34 0z" fill="{ok}"/>', corners(326, 46, 60, 92, ok),
        person(420, t["muted"]), corners(392, 46, 56, 92, warn),
        f'<text x="420" y="38" font-size="13" font-weight="700" fill="{warn}" text-anchor="middle">no helmet</text>',
    ])


def draw_aid(t, color):
    """Stock that falls, and is refilled before it falls short."""
    return "\n".join([
        f'<path d="M330 40v94h112" fill="none" stroke="{t["line"]}" stroke-width="2.5" stroke-linecap="round"/>',
        f'<path d="M332 112h108" stroke="{t["accents"][1]}" stroke-width="2.5" stroke-dasharray="5 5"/>',
        f'<path class="draw" pathLength="100" d="M334 54h13v14h15v15h14v19h13v-48h16v15h14v16h17" fill="none" stroke="{color}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>',
        f'<g class="pop"><circle cx="389" cy="36" r="12" fill="{color}"/><path d="M389 30v12M383 36h12" stroke="{t["on_accent"]}" stroke-width="3.5" stroke-linecap="round"/></g>',
    ])


def draw_ide(t, color):
    """An editor with two people typing."""
    a, b, c = t["accents"]
    row = lambda x, y, w, fill: f'<rect x="{x}" y="{y}" width="{w}" height="7" rx="3.5" fill="{fill}"/>'
    return "\n".join([
        f'<rect x="328" y="38" width="116" height="98" rx="8" fill="{t["ground"]}" stroke="{t["line"]}" stroke-width="2"/>',
        *(f'<circle cx="{341 + i * 12}" cy="51" r="3.5" fill="{x}"/>' for i, x in enumerate((a, b, c))),
        row(340, 68, 28, c), row(374, 68, 40, t["muted"]), row(352, 84, 46, t["muted"]), row(352, 100, 22, b), row(380, 100, 34, t["muted"]), row(340, 116, 18, c),
        f'<rect class="caret" x="402" y="81" width="3" height="14" fill="{color}"/>',
        f'<rect class="caret" style="animation-delay:.500s" x="418" y="97" width="3" height="14" fill="{a}"/>',
    ])


def draw_games(t, color):
    """2048 in 3D: higher tiles are worth more."""
    out = []
    for number, (column, row, tall) in enumerate([(0, 0, 8), (1, 0, 20), (0, 1, 32), (2, 0, 44), (1, 1, 12), (0, 2, 6), (2, 1, 24), (1, 2, 16), (2, 2, 8)]):
        x, y, w, h = 386 + (column - row) * 20, 76 + (column + row) * 12, 18, 10.8
        out.append(f'<g class="rise" style="animation-delay:{number * .07:.2f}s">'
                   f'<path d="M{x - w} {y - tall}l{w} {h}v{tall}l-{w} -{h}z" fill="{shade(color, .55)}"/><path d="M{x + w} {y - tall}l-{w} {h}v{tall}l{w} -{h}z" fill="{shade(color, .75)}"/>'
                   f'<path d="M{x} {y - tall - h}l{w} {h}l-{w} {h}l-{w} -{h}z" fill="{color}"/></g>')
    return "\n".join(out)


def draw_scores(t, color):
    """The accuracies from the project's README. The dashed bar is the 100% that wasn't real."""
    out = [f'<rect x="330" y="38" width="16" height="96" rx="3" fill="none" stroke="{t["accents"][1]}" stroke-width="2" stroke-dasharray="4 4"/>',
           f'<path d="M325 100l26-26" stroke="{t["accents"][1]}" stroke-width="3" stroke-linecap="round"/>']
    for i, accuracy in enumerate((85.8, 88.3, 89.4, 90.0, 94.1)):
        tall = accuracy * .96
        out.append(f'<rect class="tall" style="animation-delay:{i * .1:.1f}s" x="{354 + i * 19}" y="{134 - tall:.1f}" width="14" height="{tall:.1f}" rx="3" fill="{color}"/>')
    return "\n".join([*out, f'<path d="M326 135h124" stroke="{t["line"]}" stroke-width="2"/>'])


DRAWINGS = {"Viva": draw_viva, "Neural-Vision": draw_vision, "SimplyAid": draw_aid, "SkillSkirmish": draw_ide, "Game-portal": draw_games, "nlpproj": draw_scores}


def card(theme, project):
    color = theme["projects"][list(PROJECTS).index(project)]
    lines = "\n".join(f'<text x="24" y="{76 + i * 23}" font-size="16.5" fill="{theme["muted"]}">{escape(line)}</text>' for i, line in enumerate(CARDS[project]))
    body = "\n".join([
        f'<rect x="1" y="1" width="466" height="172" rx="12" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.5"/>',
        f'<text x="24" y="45" font-size="23" font-weight="700" fill="{color}">{project}</text>', lines,
        f'<text x="24" y="153" font-size="14" font-weight="600" fill="{theme["text"]}">{escape(TAGS[project])}</text>',
        DRAWINGS[project](theme, color),
    ])
    css = """
.grow, .tall, .rise, .pop { transform-box: fill-box; }
.grow { transform-origin: left; animation: grow .8s ease-out backwards; }
.tall { transform-origin: bottom; animation: tall .6s ease-out backwards; }
.rise { animation: rise .5s ease-out backwards; }
.pop { transform-origin: center; animation: pop .4s .8s ease-out backwards; }
.draw { stroke-dasharray: 100; animation: draw 1.6s ease-out backwards; }
.blink { animation: blink 3s ease-in-out infinite; }
.caret { animation: caret 1s steps(2, jump-none) infinite; }
@keyframes grow { from { transform: scaleX(0); } }
@keyframes tall { from { transform: scaleY(0); } }
@keyframes rise { from { transform: translateY(-16px); opacity: 0; } }
@keyframes pop { from { transform: scale(0); } }
@keyframes draw { from { stroke-dashoffset: 100; } }
@keyframes blink { 50% { opacity: .45; } }
@keyframes caret { from { opacity: 1; } to { opacity: 0; } }"""
    return svg(468, 174, f"{project}: {' '.join(CARDS[project])}", body, css)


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
        pictures = {"header": header(theme), "skills": skills(theme), "skyline": skyline(theme, days),
                    **{f"card-{p.lower()}": card(theme, p) for p in CARDS}}
        for picture, content in pictures.items():
            (IMAGES / f"{picture}-{name}.svg").write_text(content, encoding="utf8", newline="\n")
    print(f"Drew {len(days)} days, {sum(c for _, c in days.values())} contributions")


if __name__ == "__main__":
    sys.exit(main())
