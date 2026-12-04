#!/usr/bin/env python3
"""One-page newspaper front page: world news for Friday 4 December 2026.

Draws the whole 1024x1024 front page with Pillow only: masthead, three lead
stories, nine smaller stories, a figures strip, a world map with the twelve
story locations, an ALSO column and a sources footer. Deterministic: one
fixed seed, no clock reads, no network, no files written besides entry.png.
"""

import random

from PIL import Image, ImageDraw, ImageFont

SEED_NUMBER = 20261204
CANVAS_W = 1024
CANVAS_H = 1024
OUT_NAME = "entry.png"
MAX_BYTES = 1048576

# ---- palette (flat newspaper colours) ----
NAVY = (18, 36, 58)
NAVY_SOFT = (148, 175, 205)
PAPER = (247, 244, 236)
CARD = (255, 255, 255)
INK = (26, 26, 26)
MID_GREY = (96, 96, 96)
ACCENT = (178, 38, 30)
HAIRLINE = (208, 208, 200)
OCEAN = (222, 231, 238)
LAND = (233, 226, 211)
LAND_EDGE = (198, 190, 168)
SKY_PALE = (214, 228, 238)
SAND = (232, 214, 175)
GOLD = (214, 164, 48)

FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu/",
    "/usr/share/fonts/dejavu/",
)

_font_cache = {}


def pick_font(size, bold=False):
    """DejaVu Sans (bold or regular); falls back to Pillow's built-in font."""
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    loaded = None
    for folder in FONT_DIRS:
        try:
            loaded = ImageFont.truetype(folder + name, size)
            break
        except OSError:
            continue
    if loaded is None:
        loaded = ImageFont.load_default()
    _font_cache[key] = loaded
    return loaded


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap_lines(draw, text, font, max_w):
    """Greedy word wrap; a single over-long word is hard-split by width."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_w(draw, trial, font) <= max_w or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    fixed = []
    for line in lines:
        while text_w(draw, line, font) > max_w and len(line) > 1:
            cut = len(line) - 1
            while cut > 1 and text_w(draw, line[:cut], font) > max_w:
                cut -= 1
            fixed.append(line[:cut])
            line = line[cut:]
        fixed.append(line)
    return fixed


def fitted(draw, text, start_size, bold, max_w, max_lines, min_size=9):
    """Largest font size (down to min_size) whose wrap fits in max_lines."""
    size = start_size
    while size > min_size:
        font = pick_font(size, bold)
        lines = wrap_lines(draw, text, font, max_w)
        if len(lines) <= max_lines:
            return font, lines
        size -= 1
    font = pick_font(min_size, bold)
    return font, wrap_lines(draw, text, font, max_w)


def paint_lines(draw, x, y, lines, font, colour, leading):
    """Draw stacked lines; returns the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=colour)
        y += leading
    return y


# ---- story data: titles and bodies are quoted verbatim from the brief ----
LEADS = [
    {
        "tag": "RUSSIA",
        "title": "Fire kills 5 at Russia's nuclear arms centre",
        "body": "Gunpowder charge detonates at Sarov arms lab; fire contained, radiation normal.",
        "scene": "sarov",
    },
    {
        "tag": "VENEZUELA",
        "title": "González home after 27 months in exile",
        "body": 'Crowds chant "elections now" as Machado greets the 2024 election winner in Caracas.',
        "scene": "caracas",
    },
    {
        "tag": "GAZA",
        "title": "500 troops for Gaza within 60 days",
        "body": "US-led force to start in Rafah; Morocco, Kosovo, Albania signed up.",
        "scene": "gaza",
    },
]

SMALL = [
    {
        "tag": "RUSSIA / UK / FRANCE",
        "title": "Moscow summons UK, French envoys over 'fake' transcript",
        "body": "Lavrov calls Macron–Burnham tape real; London and Paris say it is fake.",
        "scene": "embassy",
    },
    {
        "tag": "UKRAINE",
        "title": "Kyiv mourns after 3 days of strikes",
        "body": "Friday a day of mourning; 33+ killed, mall hit, opera bassist among the dead.",
        "scene": "candles",
    },
    {
        "tag": "CLIMATE",
        "title": "Strongest El Niño on record",
        "body": "WMO: to last till at least March 2027; November first month past 2°C at 2.05°C.",
        "scene": "globe",
    },
    {
        "tag": "SOUTH KOREA",
        "title": "Yoon's term cut to 23 years",
        "body": "Appeals court cuts 30 years to 23 over Pyongyang drone flights.",
        "scene": "courthouse",
    },
    {
        "tag": "HONG KONG",
        "title": "Joshua Wong appeals 10-year term",
        "body": "Hong Kong activist challenges collusion sentence.",
        "scene": "bench",
    },
    {
        "tag": "MARKETS",
        "title": "Bitcoin's sharpest sell-off in 4 years",
        "body": "Sharpest daily slide in four years as support breaks.",
        "scene": "coin",
    },
    {
        "tag": "SPACE",
        "title": "Gaia finds thousands of exoplanets",
        "body": "Plus 23 dormant black holes in its latest sky map.",
        "scene": "stars",
    },
    {
        "tag": "EUROPE",
        "title": "EU summer heat cost €112bn",
        "body": "Extreme summer weather losses double last year's.",
        "scene": "sunfield",
    },
    {
        "tag": "CANADA",
        "title": "Carney drops 2030 climate target",
        "body": "Major-projects bill advances as the target is abandoned.",
        "scene": "parliament",
    },
]

FIGURES = [
    ("5", "killed"),
    ("500", "troops"),
    ("23", "years"),
    ("2.05°C", ""),
    ("€112bn", ""),
    ("27", "months"),
    ("224", "missing"),
    ("23", "black holes"),
]

ALSO_ITEMS = [
    "Senegal: Bargny says 224 missing after migrant boat runs aground off Mauritania",
    "Myanmar strikes kill dozens at wedding venue and school",
    "Abby Choi: ex-husband and in-laws convicted of murder",
    "New York City to ban fast e-bikes after fatal crashes",
    "Tiger Woods returns at Hero World Challenge",
    "Manchester arena evacuated over suspected CS spray",
    "Trump signs permitting overhaul, promotes Keystone XL",
    "Nvidia chief admits chips were smuggled into China at Senate hearing",
    "EU agrees 30,000 relocations or €600M for 2027",
    "Oil slides: Brent $92.94, WTI $84.36",
]

# (number, name, latitude, longitude, label dx, label dy, label side,
#  dot nudge x, dot nudge y). Label side 'L' means the label text starts at
# the anchor; 'R' ends there. Nudges separate dots that would merge.
MAP_SPOTS = [
    (1, "Sarov", 55.0, 54.0, 8, -25, "L", 0, 0),
    (2, "Caracas", 10.0, -67.0, 10, 10, "L", 0, 0),
    (3, "Gaza", 31.0, 34.0, 16, 15, "L", 0, 0),
    (4, "Moscow", 55.0, 37.0, -8, -25, "R", 0, 0),
    (5, "Kyiv", 50.0, 30.0, -38, 33, "L", 0, 0),
    (6, "Geneva", 46.0, 6.0, -33, -24, "R", -6, 4),
    (7, "Seoul", 37.0, 127.0, 10, -6, "L", 0, 0),
    (8, "Hong Kong", 22.0, 114.0, 8, 12, "L", 0, 0),
    (9, "New York", 40.0, -74.0, 10, 8, "L", 4, 4),
    (10, "Darmstadt", 49.8, 8.6, 87, 5, "L", 6, 3),
    (11, "Brussels", 50.8, 4.3, -32, 20, "R", 4, -5),
    (12, "Ottawa", 45.0, -75.0, -12, -6, "R", -4, -4),
]

SOURCES = "AP, Reuters, BBC, Al Jazeera, Yonhap, WMO / Copernicus, Paris Times, Jabulani Radio, iqmia, Horizon"
MASTHEAD = "THE WORLD TODAY"
DATE_LINE = "Friday 4 December 2026"
SUBHEAD = "Sarov fire kills 5 · González home from exile · 500 troops for Gaza"
TICKER = "DEVELOPING TODAY  —  06:32 UTC  AP first reports González home in Caracas  ·  Kyiv marks a day of mourning  ·  WMO confirms strongest El Niño on record"

# ---- simplified continent outlines (lon, lat), rough but recognisable ----
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73), (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 32), (-81, 25), (-90, 21), (-97, 16), (-94, 17), (-86, 13), (-83, 9), (-79, 9), (-92, 15), (-105, 20), (-110, 23), (-114, 28), (-120, 34), (-124, 40), (-124, 48), (-130, 55), (-145, 60), (-158, 58), (-165, 60)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -52), (-66, -55), (-68, -50), (-62, -41), (-57, -38), (-52, -33), (-48, -28), (-41, -23), (-35, -9), (-40, -5), (-44, -3), (-50, 0), (-53, 4), (-60, 8), (-70, 11), (-77, 8)]
AFRICA = [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11), (48, 2), (41, -4), (40, -15), (36, -22), (32, -29), (28, -33), (20, -35), (17, -29), (14, -22), (12, -17), (13, -12), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 12), (-17, 20), (-15, 27), (-10, 31)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70), (40, 68), (55, 68), (70, 72), (80, 73), (95, 76), (110, 74), (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59), (142, 55), (140, 50), (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (115, 23), (110, 20), (108, 18), (105, 10), (100, 8), (98, 12), (95, 16), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (70, 23), (66, 25), (62, 25), (58, 26), (55, 27), (52, 28), (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (27, 37), (23, 36), (20, 39), (15, 40), (12, 42), (8, 39), (3, 38), (0, 36)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32), (132, -32), (135, -35), (137, -35), (140, -38), (142, -39), (146, -39), (149, -37), (150, -34), (153, -32), (153, -27), (151, -24), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (117, -20)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA]


# ---- flat scene illustrations (simple shapes, no text, no faces) ----

def _flame(draw, cx, base_y, size, palette):
    """A three-tongue flame centred on cx, sitting on base_y."""
    outer, mid, core = palette
    draw.polygon(
        [(cx - size, base_y), (cx - size * 0.45, base_y - size * 1.5),
         (cx, base_y - size * 0.7), (cx + size * 0.45, base_y - size * 1.6),
         (cx + size, base_y)],
        fill=outer,
    )
    draw.polygon(
        [(cx - size * 0.55, base_y), (cx - size * 0.2, base_y - size * 1.0),
         (cx + size * 0.55, base_y)],
        fill=mid,
    )
    draw.ellipse(
        [cx - size * 0.22, base_y - size * 0.55, cx + size * 0.22, base_y],
        fill=core,
    )


def scene_sarov(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(58, 66, 78))
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(44, 50, 60))
    bx, bw = x + w * 0.16, w * 0.68
    by = y + h - 78
    draw.rectangle([bx, by, bx + bw, y + h - 26], fill=(128, 134, 142))
    draw.rectangle([bx - 6, by - 10, bx + bw + 6, by], fill=(96, 102, 110))
    for i in range(5):
        wx = bx + 12 + i * (bw - 24) / 4
        draw.rectangle([wx, by + 14, wx + 12, by + 30], fill=(232, 196, 90))
    for i in range(3):
        sx = bx + bw * (0.2 + 0.3 * i)
        sy = y + 12 + i * 4
        draw.ellipse([sx, sy, sx + 26, sy + 16], fill=(70, 74, 82))
    for i in range(3):
        cx = bx + bw * (0.25 + 0.3 * i)
        _flame(draw, cx, by - 8, 15, ((224, 92, 26), (240, 150, 40), (250, 210, 90)))
    for i in range(9):
        px = x + 8 + i * (w - 16) / 8
        draw.line([px, y + h - 26, px, y + h - 14], fill=(200, 200, 200), width=2)
    draw.line([x, y + h - 20, x + w, y + h - 20], fill=(200, 200, 200), width=2)


def scene_caracas(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=SKY_PALE)
    draw.ellipse([x + w - 34, y + 8, x + w - 6, y + 36], fill=(250, 214, 110))
    tx, tw = x + w * 0.08, w * 0.84
    ty = y + h - 62
    draw.rectangle([tx, ty, tx + tw, y + h - 26], fill=(238, 232, 218))
    draw.rectangle([tx, ty - 8, tx + tw, ty], fill=(96, 120, 150))
    for i in range(6):
        wx = tx + 10 + i * (tw - 20) / 5.4
        draw.rectangle([wx, ty + 10, wx + 14, ty + 28], fill=(96, 120, 150))
    draw.rectangle([tx + tw * 0.82, ty - 46, tx + tw * 0.82 + 10, ty - 8], fill=(150, 150, 150))
    draw.rectangle([tx + tw * 0.82 - 8, ty - 58, tx + tw * 0.82 + 28, ty - 46], fill=(120, 120, 120))
    by = y + h - 26
    draw.rectangle([x, by, x + w, y + h], fill=(120, 118, 110))
    for i in range(3):
        sx = x + w * (0.18 + 0.32 * i)
        draw.rectangle([sx, by, sx + w * 0.6, by + 7], fill=(240, 200, 40))
        draw.rectangle([sx, by + 7, sx + w * 0.6, by + 14], fill=(40, 90, 180))
        draw.rectangle([sx, by + 14, sx + w * 0.6, by + 21], fill=(200, 50, 40))
    for i in range(9):
        px = x + 14 + i * (w - 28) / 8
        draw.ellipse([px - 3, y + h - 44, px + 3, y + h - 38], fill=(60, 60, 60))
        draw.rectangle([px - 3, y + h - 38, px + 3, y + h - 26], fill=(70, 70, 90))


def scene_gaza(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    draw.ellipse([x + w - 40, y + 10, x + w - 12, y + 38], fill=(250, 208, 96))
    for i, (bx, bw, bh) in enumerate([(0.06, 0.2, 34), (0.30, 0.26, 44), (0.60, 0.18, 30)]):
        px = x + w * bx
        draw.rectangle([px, y + h - 62 - bh + 22, px + w * bw, y + h - 40], fill=(196, 178, 150))
        draw.rectangle([px + 6, y + h - 62 - bh + 30, px + w * bw - 6, y + h - 62 - bh + 38], fill=(120, 110, 96))
    draw.rectangle([x, y + h - 40, x + w, y + h], fill=(214, 186, 138))
    for i in range(2):
        vx = x + w * (0.18 + 0.34 * i)
        vy = y + h - 34
        draw.rectangle([vx, vy - 12, vx + 56, vy], fill=(96, 112, 78))
        draw.rectangle([vx + 8, vy - 20, vx + 34, vy - 12], fill=(80, 96, 66))
        for wx in (vx + 10, vx + 40):
            draw.ellipse([wx, vy - 2, wx + 10, vy + 8], fill=(40, 40, 40))
    for i, fx in enumerate((0.78, 0.88)):
        px = x + w * fx
        draw.line([px, y + h - 62, px, y + h - 40], fill=(90, 90, 90), width=2)
        draw.polygon([(px, y + h - 62), (px + 16, y + h - 57), (px, y + h - 52)], fill=(200, 60, 50) if i == 0 else (60, 110, 180))


def scene_embassy(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(206, 218, 228))
    ex, ew = x + w * 0.18, w * 0.64
    ey = y + h - 66
    draw.rectangle([ex, ey, ex + ew, y + h - 18], fill=(236, 228, 208))
    draw.polygon([(ex - 6, ey), (ex + ew / 2, ey - 22), (ex + ew + 6, ey)], fill=(200, 188, 160))
    for i in range(4):
        cx = ex + 10 + i * (ew - 20) / 3.4
        draw.rectangle([cx, ey + 8, cx + 7, y + h - 18], fill=(250, 248, 240))
    draw.rectangle([ex - 4, y + h - 26, ex + ew + 4, y + h - 18], fill=(180, 168, 140))
    for i, fx in enumerate((0.10, 0.68)):
        px = x + w * fx
        draw.line([px, y + 16, px, y + h - 18], fill=(90, 90, 90), width=2)
        if i == 0:
            # Union Jack, simplified: blue field, white cross, red cross.
            draw.rectangle([px, y + 16, px + 22, y + 30], fill=(30, 60, 140))
            draw.line([px + 11, y + 16, px + 11, y + 30], fill=(255, 255, 255), width=7)
            draw.line([px, y + 23, px + 22, y + 23], fill=(255, 255, 255), width=7)
            draw.line([px + 11, y + 16, px + 11, y + 30], fill=(200, 40, 40), width=3)
            draw.line([px, y + 23, px + 22, y + 23], fill=(200, 40, 40), width=3)
        else:
            # Tricolore: three vertical bands.
            for j, c in enumerate(((30, 60, 140), (255, 255, 255), (200, 40, 40))):
                draw.rectangle([px + j * 7, y + 16, px + (j + 1) * 7, y + 30], fill=c)


def scene_candles(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(30, 42, 66))
    dx, dw = x + w * 0.62, w * 0.3
    draw.ellipse([dx, y + 12, dx + dw, y + 12 + dw * 0.9], fill=(52, 62, 88))
    draw.rectangle([dx + dw * 0.3, y + 12 + dw * 0.5, dx + dw * 0.7, y + h - 30], fill=(52, 62, 88))
    draw.rectangle([x, y + h - 30, x + w, y + h], fill=(22, 30, 48))
    for i in range(5):
        cx = x + w * (0.12 + 0.16 * i)
        cy = y + h - 30
        draw.rectangle([cx - 4, cy - 26, cx + 4, cy], fill=(238, 232, 214))
        _flame(draw, cx, cy - 26, 6, ((224, 120, 30), (240, 170, 60), (250, 215, 110)))


def scene_globe(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(178, 206, 228))
    cx, cy, r = x + w * 0.42, y + h * 0.56, min(w, h) * 0.32
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(64, 120, 180))
    draw.ellipse([cx - r * 0.55, cy - r * 0.5, cx + r * 0.1, cy + r * 0.05], fill=(96, 160, 90))
    draw.ellipse([cx - r * 0.1, cy + r * 0.25, cx + r * 0.6, cy + r * 0.7], fill=(96, 160, 90))
    draw.ellipse([cx + r * 0.35, cy - r * 0.6, cx + r * 0.8, cy - r * 0.1], fill=(120, 170, 100))
    for i, wx in enumerate((0.12, 0.30, 0.48)):
        bx = x + w * wx
        top = y + 10 + (i % 2) * 8
        step = max(4, int(w * 0.055))
        pts = []
        for k in range(7):
            pts.append((bx + k * step, top + (10 if k % 2 == 0 else -6) + k * 2))
        draw.line(pts, fill=(210, 70, 30), width=3)
    sx, sy = x + w * 0.78, y + 16
    draw.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(248, 196, 60))
    for a in range(8):
        ang = a * 3.14159 / 4
        draw.line([sx + 15 * _cos(ang), sy + 15 * _sin(ang),
                   sx + 18 * _cos(ang), sy + 18 * _sin(ang)],
                  fill=(248, 196, 60), width=2)


def _cos(a):
    import math
    return math.cos(a)


def _sin(a):
    import math
    return math.sin(a)


def scene_courthouse(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(216, 222, 228))
    cx, cw = x + w * 0.14, w * 0.72
    cy = y + h - 64
    draw.rectangle([cx, cy, cx + cw, y + h - 22], fill=(210, 200, 178))
    draw.polygon([(cx - 5, cy), (cx + cw / 2, cy - 20), (cx + cw + 5, cy)], fill=(180, 168, 142))
    for i in range(4):
        px = cx + 8 + i * (cw - 16) / 3.4
        draw.rectangle([px, cy + 6, px + 6, y + h - 22], fill=(246, 244, 236))
    for i in range(3):
        sy = y + h - 22 + i * 7
        draw.rectangle([x + 6, sy, x + w - 6, sy + 6], fill=(170, 166, 156))
    mx, my = x + w * 0.70, y + 14
    draw.line([mx, my, mx, my + 26], fill=(120, 100, 60), width=3)
    draw.line([mx - 13, my + 4, mx + 13, my + 4], fill=(120, 100, 60), width=3)
    draw.polygon([(mx - 13, my + 4), (mx - 6, my + 16), (mx - 20, my + 16)], fill=(150, 120, 60))
    draw.polygon([(mx + 13, my + 4), (mx + 6, my + 16), (mx + 20, my + 16)], fill=(150, 120, 60))
    draw.ellipse([mx - 3, my + 26, mx + 3, my + 32], fill=(120, 100, 60))


def scene_bench(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(122, 96, 70))
    draw.rectangle([x, y, x + w, y + 26], fill=(96, 74, 52))
    draw.rectangle([x + w * 0.08, y + h - 52, x + w * 0.92, y + h - 12], fill=(74, 54, 36))
    draw.rectangle([x + w * 0.08, y + h - 58, x + w * 0.92, y + h - 52], fill=(96, 70, 46))
    gx, gy = x + w * 0.30, y + h - 66
    draw.line([gx, gy, gx + 34, gy - 12], fill=(90, 62, 36), width=5)
    draw.rectangle([gx + 30, gy - 20, gx + 52, gy - 6], fill=(120, 84, 48))
    draw.ellipse([x + w * 0.62, y + h - 62, x + w * 0.78, y + h - 52], fill=(150, 110, 66))
    draw.rectangle([x + w * 0.62, y + h - 58, x + w * 0.78, y + h - 54], fill=(120, 88, 52))


def scene_coin(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(52, 54, 60))
    cx, cy, r = x + w * 0.26, y + h * 0.52, min(w, h) * 0.30
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    draw.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78],
                 fill=(232, 188, 80))
    draw.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
                 fill=(214, 164, 48))
    pts = [(x + w * 0.48, y + h * 0.30), (x + w * 0.60, y + h * 0.42),
           (x + w * 0.70, y + h * 0.36), (x + w * 0.82, y + h * 0.52),
           (x + w * 0.90, y + h * 0.72)]
    draw.line(pts, fill=(224, 70, 55), width=4)
    ex, ey = pts[-1]
    draw.polygon([(ex - 2, ey - 12), (ex + 10, ey + 2), (ex - 10, ey + 4)], fill=(224, 70, 55))
    for gy in (0.30, 0.50, 0.70):
        yy = y + h * gy
        draw.line([x + w * 0.46, yy, x + w * 0.94, yy], fill=(90, 92, 98), width=1)


def scene_stars(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    for _ in range(46):
        sx = x + rng.uniform(4, w - 4)
        sy = y + rng.uniform(4, h - 4)
        r = rng.choice((1, 1, 2))
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(235, 238, 245))
    for (px, py, pr, col) in ((0.30, 0.68, 9, (200, 120, 80)), (0.82, 0.30, 7, (120, 170, 220)),
                              (0.62, 0.78, 5, (210, 200, 160))):
        cx, cy = x + w * px, y + h * py
        draw.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=col)
        if px == 0.82:
            draw.ellipse([cx - pr - 12, cy - 3, cx + pr + 12, cy + 3], outline=col, width=2)
    tx, ty = x + w * 0.48, y + h * 0.34
    draw.line([tx, ty, tx + 24, ty - 12], fill=(220, 224, 230), width=4)
    draw.polygon([(tx + 24, ty - 12), (tx + 36, ty - 6), (tx + 28, ty + 2)], fill=(180, 186, 196))
    draw.rectangle([tx - 8, ty - 2, tx + 4, ty + 8], fill=(150, 156, 166))


def scene_sunfield(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(250, 232, 170))
    sx, sy = x + w * 0.62, y + h * 0.26
    draw.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], fill=(240, 140, 40))
    for a in range(8):
        ang = a * 3.14159 / 4
        draw.line([sx + 24 * _cos(ang), sy + 24 * _sin(ang),
                   sx + 28 * _cos(ang), sy + 28 * _sin(ang)],
                  fill=(240, 140, 40), width=3)
    draw.rectangle([x, y + h * 0.58, x + w, y + h], fill=(214, 168, 80))
    for i in range(4):
        yy = y + h * (0.62 + 0.11 * i)
        draw.line([x, yy, x + w, yy], fill=(180, 138, 58), width=2)
    tx, ty = x + w * 0.12, y + h * 0.16
    draw.rectangle([tx, ty, tx + 12, ty + 44], fill=(240, 240, 236))
    draw.ellipse([tx - 3, ty + 40, tx + 15, ty + 54], fill=(210, 60, 45))
    draw.rectangle([tx + 4, ty + 22, tx + 8, ty + 46], fill=(210, 60, 45))


def scene_parliament(draw, x, y, w, h, rng):
    draw.rectangle([x, y, x + w, y + h], fill=(188, 200, 212))
    for i, (cx, cy, rx, ry) in enumerate(((0.22, 0.24, 18, 9), (0.55, 0.14, 34, 12), (0.78, 0.30, 16, 8))):
        px, py = x + w * cx, y + h * cy
        draw.ellipse([px - rx, py - ry, px + rx, py + ry], fill=(238, 240, 242))
    bx, bw = x + w * 0.10, w * 0.80
    by = y + h - 40
    draw.rectangle([bx, by, bx + bw, y + h], fill=(74, 82, 92))
    draw.rectangle([bx + bw * 0.42, by - 44, bx + bw * 0.58, by], fill=(64, 72, 82))
    draw.polygon([(bx + bw * 0.40, by - 44), (bx + bw * 0.50, by - 60), (bx + bw * 0.60, by - 44)],
                 fill=(54, 62, 72))
    ccx, ccy = bx + bw * 0.50, by - 28
    draw.ellipse([ccx - 7, ccy - 7, ccx + 7, ccy + 7], fill=(238, 238, 230))
    draw.line([ccx, ccy, ccx, ccy - 5], fill=(40, 40, 40), width=1)
    draw.line([ccx, ccy, ccx + 4, ccy], fill=(40, 40, 40), width=1)
    for i in range(5):
        wx = bx + 8 + i * (bw - 16) / 4.6
        draw.rectangle([wx, by + 8, wx + 9, by + 22], fill=(210, 200, 120))


SCENES = {
    "sarov": scene_sarov,
    "caracas": scene_caracas,
    "gaza": scene_gaza,
    "embassy": scene_embassy,
    "candles": scene_candles,
    "globe": scene_globe,
    "courthouse": scene_courthouse,
    "bench": scene_bench,
    "coin": scene_coin,
    "stars": scene_stars,
    "sunfield": scene_sunfield,
    "parliament": scene_parliament,
}


# ---- card and panel rendering ----

MARGIN = 16
GUTTER = 13
CARD_W = 322
BIG_X = (16, 351, 686)
BIG_Y = 144
BIG_H = 218
BIG_SCENE_H = 112
SMALL_ROWS_Y = (374, 488, 602)
SMALL_H = 104
SMALL_SCENE_W = 84


def card_frame(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=HAIRLINE, width=1)


def draw_lead(draw, story, x, rng):
    """One of the three big lead cards."""
    y = BIG_Y
    card_frame(draw, x, y, CARD_W, BIG_H)
    SCENES[story["scene"]](draw, x + 1, y + 1, CARD_W - 2, BIG_SCENE_H, rng)
    tx = x + 12
    tw = CARD_W - 24
    draw.text((tx, y + BIG_SCENE_H + 6), story["tag"],
              font=pick_font(11, True), fill=ACCENT)
    head_y = y + BIG_SCENE_H + 24
    font, lines = fitted(draw, story["title"], 21, True, tw, 2)
    end_y = paint_lines(draw, tx, head_y, lines, font, INK, 24)
    body_room = (y + BIG_H - 6) - (end_y + 4)
    max_body = max(1, body_room // 15)
    bfont, blines = fitted(draw, story["body"], 13, False, tw, min(3, max_body))
    paint_lines(draw, tx, end_y + 4, blines, bfont, MID_GREY, 15)


def draw_small(draw, story, x, y, rng):
    """One of the nine small cards: scene strip left, text right."""
    card_frame(draw, x, y, CARD_W, SMALL_H)
    SCENES[story["scene"]](draw, x + 1, y + 1, SMALL_SCENE_W - 1, SMALL_H - 2, rng)
    tx = x + SMALL_SCENE_W + 10
    tw = CARD_W - SMALL_SCENE_W - 20
    draw.text((tx, y + 6), story["tag"], font=pick_font(10, True), fill=ACCENT)
    head_y = y + 21
    font, lines = fitted(draw, story["title"], 15, True, tw, 3)
    end_y = paint_lines(draw, tx, head_y, lines, font, INK, 17)
    body_room = (y + SMALL_H - 5) - (end_y + 2)
    max_body = max(1, body_room // 14)
    bfont, blines = fitted(draw, story["body"], 12, False, tw, min(2, max_body))
    paint_lines(draw, tx, end_y + 2, blines, bfont, MID_GREY, 14)


def draw_header(draw):
    draw.rectangle([0, 0, CANVAS_W, 104], fill=NAVY)
    draw.text((MARGIN, 12), MASTHEAD, font=pick_font(44, True), fill=(255, 255, 255))
    date_font = pick_font(15, True)
    dw = text_w(draw, DATE_LINE, date_font)
    draw.text((CANVAS_W - MARGIN - dw, 24), DATE_LINE, font=date_font, fill=(255, 255, 255))
    draw.text((MARGIN, 70), SUBHEAD, font=pick_font(15, False), fill=NAVY_SOFT)
    draw.rectangle([0, 104, CANVAS_W, 106], fill=ACCENT)


def draw_ticker(draw):
    font, lines = fitted(draw, TICKER, 13, False, CANVAS_W - 2 * MARGIN, 1)
    draw.text((MARGIN, 116), lines[0], font=font, fill=INK)
    draw.line([MARGIN, 136, CANVAS_W - MARGIN, 136], fill=HAIRLINE, width=1)


def draw_figures(draw):
    """Eight figures across the strip: red bold number, grey label, dots."""
    y = 716
    num_font = pick_font(20, True)
    lab_font = pick_font(12, False)
    dot_font = pick_font(14, True)
    pieces = []
    total = 0
    for number, label in FIGURES:
        nw = text_w(draw, number, num_font)
        lw = text_w(draw, label, lab_font) if label else 0
        gap = 5 if label else 0
        pieces.append((number, label, nw, lw, gap))
        total += nw + gap + lw
    sep_w = text_w(draw, "·", dot_font)
    total += sep_w * (len(pieces) - 1)
    gaps = (CANVAS_W - 2 * MARGIN - total) / max(1, len(pieces) - 1)
    cx = MARGIN
    for i, (number, label, nw, lw, gap) in enumerate(pieces):
        if i > 0:
            draw.text((cx, y + 3), "·", font=dot_font, fill=MID_GREY)
            cx += sep_w + gaps
        draw.text((cx, y), number, font=num_font, fill=ACCENT)
        cx += nw
        if label:
            cx += gap
            draw.text((cx, y + 5), label, font=lab_font, fill=MID_GREY)
            cx += lw
    draw.line([MARGIN, 742, CANVAS_W - MARGIN, 742], fill=HAIRLINE, width=1)


def project(lon, lat, x0, y0, w, h):
    """Equirectangular: lon -180..180 across, lat 85..-60 down."""
    px = x0 + (lon + 180.0) / 360.0 * w
    py = y0 + (85.0 - lat) / 145.0 * h
    return px, py


def draw_map(draw):
    px, py, pw, ph = 16, 750, 556, 222
    card_frame(draw, px, py, pw, ph)
    draw.text((px + 12, py + 8), "WORLD MAP", font=pick_font(13, True), fill=INK)
    note = "12 stories · numbered as they appear"
    nfont = pick_font(11, False)
    nw = text_w(draw, note, nfont)
    draw.text((px + pw - 12 - nw, py + 10), note, font=nfont, fill=MID_GREY)
    mx, my, mw, mh = px + 12, py + 30, pw - 24, ph - 42
    draw.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    for continent in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in continent]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    lab_font = pick_font(10, True)
    for number, name, lat, lon, dx, dy, side, ndx, ndy in MAP_SPOTS:
        cx, cy = project(lon, lat, mx, my, mw, mh)
        cx += ndx
        cy += ndy
        label = "%d %s" % (number, name)
        lw = text_w(draw, label, lab_font)
        if side == "L":
            lx, ly = cx + dx, cy + dy
            anchor = (lx, ly + 5)
        else:
            lx, ly = cx + dx - lw, cy + dy
            anchor = (lx + lw, ly + 5)
        draw.line([cx, cy, anchor[0], anchor[1]], fill=(120, 120, 120), width=1)
        draw.text((lx, ly), label, font=lab_font, fill=INK)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=ACCENT, outline=(255, 255, 255), width=2)


def also_total_height(draw, size):
    """Total pixel height of the ALSO list at a given font size."""
    font = pick_font(size, False)
    width = 1008 - 12 - 610
    total = 0
    for item in ALSO_ITEMS:
        lines = wrap_lines(draw, item, font, width)
        total += len(lines) * (size + 2) + 3
    return total


def draw_also(draw):
    px, py, pw, ph = 584, 750, 424, 222
    card_frame(draw, px, py, pw, ph)
    draw.text((px + 12, py + 8), "ALSO TODAY", font=pick_font(13, True), fill=INK)
    size = 12
    while size > 10 and also_total_height(draw, size) > ph - 34:
        size -= 1
    font = pick_font(size, False)
    leading = size + 2
    width = px + pw - 12 - 610
    cy = py + 32
    for item in ALSO_ITEMS:
        lines = wrap_lines(draw, item, font, width)
        draw.rectangle([px + 12, cy + 4, px + 19, cy + 11], fill=ACCENT)
        paint_lines(draw, 610, cy, lines, font, INK, leading)
        cy += len(lines) * leading + 3


def draw_footer(draw):
    draw.text((MARGIN, 992), SOURCES, font=pick_font(11, False), fill=MID_GREY)
    tail = DATE_LINE + "  ·  THE WORLD TODAY"
    tfont = pick_font(11, True)
    tw = text_w(draw, tail, tfont)
    draw.text((CANVAS_W - MARGIN - tw, 992), tail, font=tfont, fill=MID_GREY)


def build_page():
    rng = random.Random(SEED_NUMBER)
    page = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(page)
    draw_header(draw)
    draw_ticker(draw)
    for story, x in zip(LEADS, BIG_X):
        draw_lead(draw, story, x, rng)
    for row, y in enumerate(SMALL_ROWS_Y):
        for col in range(3):
            story = SMALL[row * 3 + col]
            draw_small(draw, story, BIG_X[col], y, rng)
    draw_figures(draw)
    draw_map(draw)
    draw_also(draw)
    draw_footer(draw)
    page.save(OUT_NAME, format="PNG", optimize=True)
    return OUT_NAME


if __name__ == "__main__":
    build_page()
