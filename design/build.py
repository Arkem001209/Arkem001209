# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "brotli", "uharfbuzz"]
# ///
"""Draws the images in assets/. Edit the words below, then run: uv run design/build.py

Text is drawn as outlines because GitHub shows these files as images, which can't load fonts.
"""

import io
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"

THEMES = {
    "light": dict(ink="#17211d", soft="#56635d", line="#d5ddd9", card="#ffffff", art="#eef4f1",
                  faint="#d3e0da", accent="#0b7a5b", on="#ffffff"),
    "dark": dict(ink="#eef4f1", soft="#9dada6", line="#2b3833", card="#111916", art="#17221e",
                 faint="#2a3b34", accent="#45cf9f", on="#0d1512"),
}


class Font:
    def __init__(self, weight):
        self.tt = TTFont(HERE / f"fonts/schibsted-grotesk-latin-{weight}-normal.woff2")
        self.tt.flavor = None
        raw = io.BytesIO()
        self.tt.save(raw)
        self.hb = hb.Font(hb.Face(raw.getvalue()))
        self.glyphs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm

    def draw(self, text, x, y, size, fill, anchor="start"):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        k = size / self.upem
        width = sum(p.x_advance for p in buf.glyph_positions) * k
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = self.tt.getGlyphName(info.codepoint)
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
            x += pos.x_advance * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


BOLD, BODY = Font(700), Font(500)


def curve(points):
    """A smooth line through the points."""
    d = f"M{points[0][0]} {points[0][1]}"
    for i in range(len(points) - 1):
        p0, p1, p2 = points[max(i - 1, 0)], points[i], points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        d += (f"C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {p1[1] + (p2[1] - p0[1]) / 6:.1f} "
              f"{p2[0] - (p3[0] - p1[0]) / 6:.1f} {p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]} {p2[1]}")
    return d


def svg(width, height, css, body):
    # People who ask their device for less motion get the finished picture, standing still.
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}"><style>{css}{still}</style>{body}</svg>\n')


def header(t):
    ridge = curve([(0, 214), (90, 206), (180, 210), (290, 190), (370, 196), (450, 160), (505, 168),
                   (575, 104), (625, 122), (690, 52), (742, 88), (790, 72), (840, 104)])
    css = f"""
.ridge{{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.4,0,.2,1) both}}
.ground{{animation:show 1.6s 1.2s ease-out both}}
.dot{{offset-path:path('{ridge}');offset-rotate:0deg;offset-distance:81%;animation:go 24s 2s ease-in-out infinite both}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes show{{from{{opacity:0}}}}
@keyframes go{{0%{{offset-distance:0%;opacity:0}}4%{{opacity:1}}70%,92%{{offset-distance:81%;opacity:1}}98%,100%{{offset-distance:81%;opacity:0}}}}
@supports not (offset-path:path('M0 0')){{.dot{{display:none}}}}"""
    body = f"""<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['accent']}" stop-opacity=".22"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></linearGradient></defs>
<path class="ground" d="{ridge}V236H0Z" fill="url(#g)"/>
<path class="ridge" pathLength="1" d="{ridge}" fill="none" stroke="{t['accent']}" stroke-width="2.5" stroke-linecap="round"/>
<circle class="dot" r="6.5" fill="{t['accent']}" stroke="{t['card']}" stroke-width="3"/>
{BOLD.draw("Max Arkell", 0, 72, 68, t['ink'])}
{BODY.draw("I build apps around sport, travel", 2, 112, 21, t['soft'])}
{BODY.draw("and a little friendly competition.", 2, 140, 21, t['soft'])}"""
    return svg(840, 236, css, body)


def quest_art(t):
    route = "M92 104V74Q92 66 100 66H204Q212 66 212 58V50Q212 42 220 42H300"
    css = """
.route{stroke-dasharray:1;animation:route 12s ease-in-out infinite}
.end{transform-origin:300px 42px;animation:end 12s ease-out infinite}
@keyframes route{0%{stroke-dashoffset:1}28%,94%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}
@keyframes end{0%,27%{transform:scale(0)}31%{transform:scale(1.12)}34%,94%{transform:scale(1);opacity:1}100%{transform:scale(1);opacity:0}}"""
    streets = "M0 66H410M0 104H410M0 28H200M212 0V132M92 0V132M330 0V132M212 42H410M150 66V132M268 42V104"
    art = f"""<path d="{streets}" stroke="{t['faint']}" stroke-width="7" fill="none"/>
<path class="route" pathLength="1" d="{route}" stroke="{t['accent']}" stroke-width="4" fill="none" stroke-linecap="round"/>
<circle cx="92" cy="104" r="7" fill="{t['card']}" stroke="{t['accent']}" stroke-width="4"/>
<g class="end"><circle cx="300" cy="42" r="17" fill="{t['accent']}"/><path d="M300 51C291 45 290.500 40 292.500 37.500C295 34.800 298.500 35.800 300 38.800C301.500 35.800 305 34.800 307.500 37.500C309.500 40 309 45 300 51Z" fill="{t['on']}"/></g>"""
    return css, art


def steps_art(t):
    # The second row overtakes the first.
    css = """
.a{animation:a 12s ease-in-out infinite}.b{animation:b 12s ease-in-out infinite}
.bar{transform-origin:78px 0;animation:bar 12s ease-in-out infinite}
@keyframes a{0%,22%{transform:translateY(-28px)}34%,92%{transform:none}100%{transform:translateY(-28px)}}
@keyframes b{0%,22%{transform:translateY(28px)}34%,92%{transform:none}100%{transform:translateY(28px)}}
@keyframes bar{0%{transform:scaleX(.68)}24%,92%{transform:none}100%{transform:scaleX(.68)}}"""

    def row(y, width, fill, cls="", bar=""):
        return (f'<g class="{cls}"><circle cx="54" cy="{y}" r="9" fill="{fill}"/>'
                f'<rect class="{bar}" x="78" y="{y - 7}" width="{width}" height="14" rx="4" fill="{fill}"/></g>')
    art = (row(24, 278, t['accent'], "b", "bar") + row(52, 226, t['faint'], "a")
           + row(80, 170, t['faint']) + row(108, 112, t['faint']))
    return css, art


def levvl_art(t):
    from math import cos, pi, sin

    def hexagon(radii):
        return " ".join(f"{205 + r * sin(i * pi / 3):.1f},{66 - r * cos(i * pi / 3):.1f}" for i, r in enumerate(radii))
    css = """
.stat{transform-origin:205px 66px;animation:grow 12s cubic-bezier(.3,0,.2,1) infinite}
@keyframes grow{0%{transform:scale(.22)}14%{transform:scale(.22)}24%,34%{transform:scale(.6)}46%,92%{transform:none}100%{transform:scale(.22)}}"""
    art = "".join(f'<polygon points="{hexagon([r] * 6)}" fill="none" stroke="{t["faint"]}" stroke-width="2"/>' for r in (18, 36, 54))
    art += f'<path d="M205 12V120M158.200 39L251.800 93M158.200 93L251.800 39" stroke="{t["faint"]}" stroke-width="2"/>'
    art += (f'<polygon class="stat" points="{hexagon([52, 30, 40, 46, 26, 38])}" fill="{t["accent"]}" fill-opacity=".28" '
            f'stroke="{t["accent"]}" stroke-width="3" stroke-linejoin="round"/>')
    return css, art


def slo_art(t):
    beat = [66, 58, 70, 60, 74, 63, 55, 68]
    trace = curve([(i * 41, beat[i % 8]) for i in range(20)])
    css = """
.trace{animation:run 26s linear infinite}
@keyframes run{to{transform:translateX(-328px)}}"""
    art = f"""<path d="M0 22H410M0 110H410" stroke="{t['faint']}" stroke-width="2"/>
<rect y="44" width="410" height="44" fill="{t['accent']}" fill-opacity=".16"/>
<path class="trace" d="{trace}" fill="none" stroke="{t['accent']}" stroke-width="3" stroke-linejoin="round"/>
{BODY.draw("Zone 2", 16, 38, 14, t['soft'])}"""
    return css, art


CARDS = {
    "ihaveaquest": ("IHaveAQuest", ["Two partners send each other quests on a", "shared map, and score points for doing them."],
                    "Vue, FastAPI, Postgres", quest_art),
    "fh-steps": ("FH Steps", ["Monthly step-count leaderboards for", "workplaces, on mobile, Slack and Chrome."],
                 "React Native, TypeScript, Supabase", steps_art),
    "levvl": ("Levvl", ["A fitness RPG where Strava workouts grow", "your character's level and six stats."],
              "React, Express, Supabase", levvl_art),
    "slo": ("Slo", ["Works out your Zone 2 heart rate band, to", "keep your easy training properly easy."],
            "React Native, FastAPI, Supabase", slo_art),
}


def card(t, name, lines, stack, art):
    css, picture = art(t)
    body = f"""<defs><clipPath id="c"><path d="M1 132V13Q1 1 13 1H397Q409 1 409 13V132Z"/></clipPath></defs>
<rect x="1" y="1" width="408" height="258" rx="12" fill="{t['card']}"/>
<g clip-path="url(#c)"><rect width="410" height="132" fill="{t['art']}"/>{picture}</g>
<rect x="1" y="1" width="408" height="258" rx="12" fill="none" stroke="{t['line']}" stroke-width="1.500"/>
{BOLD.draw(name, 20, 167, 23, t['ink'])}
{BODY.draw(lines[0], 20, 193, 16, t['soft'])}
{BODY.draw(lines[1], 20, 214, 16, t['soft'])}
{BODY.draw(stack, 20, 243, 14, t['accent'])}"""
    # The extra 8 below the card keeps the cards apart when they stack on a phone.
    return svg(410, 268, css, body)


OUT.mkdir(exist_ok=True)
for theme, colors in THEMES.items():
    (OUT / f"header-{theme}.svg").write_text(header(colors))
    for slug, details in CARDS.items():
        (OUT / f"{slug}-{theme}.svg").write_text(card(colors, *details))
