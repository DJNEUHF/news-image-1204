"""News image: THE WORLD IN ONE DAY — Friday 4 December 2026.
A 1024x1024 newspaper-style front page drawn with PIL primitives;
deterministic, no network, no clock.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (248, 246, 240)
HEADER = (18, 32, 62)
GOLD = (255, 210, 63)
CARD = (255, 255, 255)
CARD_EDGE = (210, 205, 195)
INK = (25, 25, 25)
SUB = (70, 70, 70)
FOOT = (120, 115, 105)
CONFIRMED = (18, 120, 90)
REPORTED = (180, 110, 20)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BIG_X = [16, 349, 682]
BIG_Y = 144
BIG_W = 325
BIG_H = 218
SCENE_H = 112

_FONT_CACHE = {}


def F(size, bold=False):
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    path = FONT_BOLD if bold else FONT_REG
    try:
        font = ImageFont.truetype(path, size)
    except Exception:
        font = ImageFont.load_default()
    _FONT_CACHE[key] = font
    return font


def _text_width(font, text):
    try:
        return font.getlength(text)
    except AttributeError:
        box = font.getbbox(text)
        return box[2] - box[0]


def wrap(text, font, max_w):
    lines = []
    current = ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if current and _text_width(font, candidate) > max_w:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def tag_chip(d, x, y, status):
    font = F(9, True)
    box = d.textbbox((0, 0), status, font=font)
    text_w = box[2] - box[0]
    chip_w = text_w + 14
    colour = CONFIRMED if status == "CONFIRMED" else REPORTED
    d.rounded_rectangle(
        (x, y, x + chip_w, y + 16),
        radius=8,
        fill=colour,
    )
    tx = x + 7 - box[0]
    ty = y + 8 - (box[1] + box[3]) / 2
    d.text((tx, ty), status, font=font, fill=CARD)


def draw_header(d):
    d.rectangle((0, 0, W, 104), fill=HEADER)
    d.text(
        (24, 8),
        "THE WORLD IN ONE DAY",
        font=F(40, True),
        fill=CARD,
    )
    d.text(
        (24, 54),
        "Friday 4 December 2026",
        font=F(20, True),
        fill=GOLD,
    )
    subtitle = (
        "Sarov fire kills 5 · González home from exile · "
        "500 troops for Gaza"
    )
    d.text((24, 82), subtitle, font=F(13), fill=CARD)


def draw_timeline(d):
    d.text(
        (1000, 112),
        "ALL TIMES UTC",
        font=F(10),
        fill=SUB,
        anchor="ra",
    )
    d.line((24, 124, 1000, 124), fill=(190, 185, 175), width=2)
    points = [
        (24, "00:00"),
        (268, "06:00"),
        (512, "12:00"),
        (756, "18:00"),
        (1000, "24:00 UTC"),
    ]
    for index, (dx, label) in enumerate(points):
        d.ellipse((dx - 5, 119, dx + 5, 129), fill=HEADER)
        anchor = "ra" if index == len(points) - 1 else "ma"
        d.text(
            (dx, 130),
            label,
            font=F(11),
            fill=SUB,
            anchor=anchor,
        )


def scene_sarov(d, x, y, w, h):
    d.rectangle((x, y, x + w, y + 70), fill=(38, 52, 66))
    d.rectangle(
        (x, y + 70, x + w, y + h),
        fill=(18, 24, 32),
    )

    smoke = [
        (50, 17, 65, 27, (102, 110, 116)),
        (59, 10, 77, 21, (116, 123, 128)),
        (71, 4, 91, 15, (127, 133, 137)),
        (85, 1, 101, 10, (137, 142, 145)),
    ]
    for sx, sy, ex, ey, colour in smoke:
        d.ellipse(
            (x + sx, y + sy, x + ex, y + ey),
            fill=colour,
        )

    d.rectangle(
        (x + 45, y + 25, x + 59, y + 67),
        fill=(60, 66, 76),
    )
    d.rectangle(
        (x + 43, y + 23, x + 61, y + 28),
        fill=(91, 99, 107),
    )
    d.rectangle(
        (x + 34, y + 60, x + 278, y + 91),
        fill=(60, 66, 76),
    )
    d.line(
        (x + 32, y + 60, x + 280, y + 60),
        fill=(116, 125, 132),
        width=2,
    )

    dome_gold = (212, 175, 55)
    d.pieslice(
        (x + 140, y + 32, x + 188, y + 80),
        180,
        360,
        fill=dome_gold,
    )
    d.rectangle(
        (x + 140, y + 55, x + 188, y + 66),
        fill=dome_gold,
    )

    for wx in (72, 98, 124, 198, 224):
        d.rectangle(
            (x + wx, y + 70, x + wx + 9, y + 79),
            fill=(232, 196, 106),
        )

    d.ellipse(
        (x + 235, y + 84, x + 278, y + 100),
        fill=(190, 45, 32),
    )
    d.polygon(
        [
            (x + 238, y + 91),
            (x + 242, y + 73),
            (x + 249, y + 80),
            (x + 253, y + 58),
            (x + 260, y + 77),
            (x + 266, y + 67),
            (x + 270, y + 91),
        ],
        fill=(238, 112, 26),
    )
    d.polygon(
        [
            (x + 253, y + 92),
            (x + 261, y + 72),
            (x + 267, y + 80),
            (x + 275, y + 65),
            (x + 274, y + 92),
        ],
        fill=(247, 137, 28),
    )
    d.polygon(
        [
            (x + 245, y + 91),
            (x + 250, y + 78),
            (x + 254, y + 85),
            (x + 258, y + 72),
            (x + 263, y + 91),
        ],
        fill=(255, 214, 64),
    )
    d.polygon(
        [
            (x + 261, y + 92),
            (x + 267, y + 81),
            (x + 271, y + 92),
        ],
        fill=(255, 231, 104),
    )
    for sx, sy in ((244, 51), (263, 45), (273, 53), (255, 38)):
        d.ellipse(
            (x + sx, y + sy, x + sx + 2, y + sy + 2),
            fill=(255, 210, 63),
        )


def scene_caracas(d, x, y, w, h):
    d.rectangle((x, y, x + w, y + 60), fill=(191, 227, 242))
    d.polygon(
        [
            (x, y + 53),
            (x + 35, y + 34),
            (x + 65, y + 47),
            (x + 112, y + 24),
            (x + 152, y + 45),
            (x + 197, y + 29),
            (x + 240, y + 48),
            (x + 281, y + 35),
            (x + w, y + 50),
            (x + w, y + 70),
            (x, y + 70),
        ],
        fill=(74, 120, 86),
    )
    d.rectangle(
        (x, y + 68, x + w, y + h),
        fill=(107, 143, 94),
    )

    d.line(
        (x + 22, y + 18, x + 22, y + 90),
        fill=(90, 100, 100),
        width=2,
    )
    d.rectangle(
        (x + 24, y + 20, x + 66, y + 26),
        fill=(247, 214, 54),
    )
    d.rectangle(
        (x + 24, y + 26, x + 66, y + 32),
        fill=(35, 75, 150),
    )
    d.rectangle(
        (x + 24, y + 32, x + 66, y + 38),
        fill=(205, 50, 45),
    )
    stars = ((31, 28), (37, 27), (43, 27), (49, 28), (55, 29))
    for sx, sy in stars:
        d.ellipse(
            (x + sx, y + sy, x + sx + 1, y + sy + 1),
            fill=CARD,
        )

    d.line(
        (x + 62, y + 80, x + w - 12, y + 80),
        fill=(229, 224, 199),
        width=2,
    )
    for dx in range(72, 310, 28):
        d.line(
            (x + dx, y + 85, x + dx + 14, y + 85),
            fill=(236, 232, 205),
            width=2,
        )

    d.polygon(
        [
            (x + 103, y + 40),
            (x + 91, y + 20),
            (x + 107, y + 22),
            (x + 122, y + 40),
        ],
        fill=CARD,
    )
    d.polygon(
        [
            (x + 158, y + 44),
            (x + 135, y + 29),
            (x + 147, y + 29),
            (x + 187, y + 43),
        ],
        fill=(218, 226, 230),
    )
    d.polygon(
        [
            (x + 163, y + 48),
            (x + 133, y + 68),
            (x + 151, y + 68),
            (x + 192, y + 49),
        ],
        fill=(218, 226, 230),
    )
    d.ellipse((x + 86, y + 37, x + 108, y + 55), fill=CARD)
    d.rectangle((x + 96, y + 37, x + 246, y + 55), fill=CARD)
    d.polygon(
        [
            (x + 246, y + 37),
            (x + 272, y + 46),
            (x + 246, y + 55),
        ],
        fill=CARD,
    )

    for wx in (188, 208, 228):
        d.ellipse(
            (x + wx, y + 41, x + wx + 6, y + 46),
            fill=(65, 115, 145),
        )

    engines = ((151, 172), (185, 206))
    for left, right in engines:
        d.ellipse(
            (x + left, y + 52, x + right, y + 63),
            fill=(210, 220, 225),
        )
        d.ellipse(
            (x + right - 5, y + 54, x + right - 1, y + 61),
            fill=(75, 91, 102),
        )

    people = [
        (42, 92),
        (65, 90),
        (88, 93),
        (111, 91),
        (134, 92),
        (157, 90),
        (180, 93),
        (203, 91),
        (226, 92),
        (249, 90),
        (272, 93),
        (295, 91),
    ]
    body_colours = [
        (172, 54, 48),
        (32, 75, 130),
        (238, 177, 45),
        (50, 120, 90),
        (120, 65, 125),
        (190, 80, 35),
        (40, 100, 150),
        (210, 160, 50),
        (80, 80, 85),
        (160, 45, 60),
        (40, 120, 105),
        (195, 95, 40),
    ]
    skins = ((91, 62, 44), (173, 124, 85), (211, 168, 126))
    for i, (dx, hy) in enumerate(people):
        d.polygon(
            [
                (x + dx - 5, y + hy + 4),
                (x + dx + 5, y + hy + 4),
                (x + dx + 8, y + 110),
                (x + dx - 8, y + 110),
            ],
            fill=body_colours[i],
        )
        d.ellipse(
            (x + dx - 3, y + hy - 3, x + dx + 3, y + hy + 3),
            fill=skins[i % len(skins)],
        )
        if i in (1, 8):
            pole_x = x + dx + 6
            d.line(
                (pole_x, y + hy + 8, pole_x, y + hy - 17),
                fill=(60, 60, 55),
                width=1,
            )
            flag_colour = GOLD if i == 1 else (35, 75, 150)
            d.polygon(
                [
                    (pole_x, y + hy - 17),
                    (pole_x + 12, y + hy - 14),
                    (pole_x, y + hy - 10),
                ],
                fill=flag_colour,
            )


def scene_gaza(d, x, y, w, h):
    d.rectangle((x, y, x + w, y + 55), fill=(232, 214, 180))
    d.rectangle(
        (x, y + 55, x + w, y + h),
        fill=(198, 172, 132),
    )

    flags = (
        (242, 26, (190, 45, 40)),
        (267, 20, (40, 90, 180)),
        (292, 28, (190, 45, 40)),
    )
    for dx, top, colour in flags:
        d.line(
            (x + dx, y + top, x + dx, y + 82),
            fill=(105, 100, 90),
            width=2,
        )
        d.polygon(
            [
                (x + dx, y + top),
                (x + dx + 18, y + top + 3),
                (x + dx + 18, y + top + 11),
                (x + dx, y + top + 9),
            ],
            fill=colour,
        )

    d.polygon(
        [
            (x + 62, y + 91),
            (x + 62, y + 43),
            (x + 70, y + 43),
            (x + 70, y + 34),
            (x + 77, y + 39),
            (x + 84, y + 29),
            (x + 90, y + 37),
            (x + 98, y + 31),
            (x + 104, y + 43),
            (x + 114, y + 36),
            (x + 124, y + 42),
            (x + 124, y + 91),
        ],
        fill=(126, 124, 116),
    )
    d.polygon(
        [
            (x + 12, y + 92),
            (x + 12, y + 41),
            (x + 20, y + 41),
            (x + 20, y + 31),
            (x + 28, y + 37),
            (x + 36, y + 25),
            (x + 43, y + 34),
            (x + 51, y + 28),
            (x + 58, y + 39),
            (x + 67, y + 32),
            (x + 74, y + 40),
            (x + 74, y + 92),
        ],
        fill=(100, 102, 100),
    )

    d.polygon(
        [
            (x + 232, y + 101),
            (x + 251, y + 72),
            (x + 272, y + 101),
        ],
        fill=(218, 199, 160),
    )
    d.polygon(
        [
            (x + 246, y + 101),
            (x + 251, y + 86),
            (x + 257, y + 101),
        ],
        fill=(85, 75, 62),
    )
    d.polygon(
        [
            (x + 270, y + 104),
            (x + 291, y + 77),
            (x + 315, y + 104),
        ],
        fill=(226, 207, 169),
    )
    d.polygon(
        [
            (x + 286, y + 104),
            (x + 291, y + 90),
            (x + 298, y + 104),
        ],
        fill=(85, 75, 62),
    )

    keepers = ((140, 54, 9), (174, 47, 10), (208, 54, 9))
    shoulder = (25, 55, 95)
    helmet = (40, 90, 180)
    band = (120, 180, 225)
    for cx, cy, radius in keepers:
        d.ellipse(
            (
                x + cx - 18,
                y + cy + radius - 1,
                x + cx + 18,
                y + cy + radius + 18,
            ),
            fill=shoulder,
        )
        d.polygon(
            [
                (x + cx - 18, y + cy + radius + 7),
                (x + cx + 18, y + cy + radius + 7),
                (x + cx + 22, y + 100),
                (x + cx - 22, y + 100),
            ],
            fill=shoulder,
        )
        helmet_box = (
            x + cx - radius,
            y + cy - radius,
            x + cx + radius,
            y + cy + radius,
        )
        d.ellipse(helmet_box, fill=helmet)
        d.arc(helmet_box, 5, 175, fill=band, width=2)
        d.line(
            (
                x + cx - radius + 1,
                y + cy + 2,
                x + cx + radius - 1,
                y + cy + 2,
            ),
            fill=band,
            width=2,
        )


BIG_CARDS = [
    {
        "tag": "RUSSIA",
        "title": "Fire kills 5 at Russia's nuclear arms centre",
        "body": (
            "Gunpowder charge detonates at Sarov arms lab; fire contained, "
            "radiation normal."
        ),
        "source": "AP / Reuters",
        "status": "CONFIRMED",
        "scene": scene_sarov,
    },
    {
        "tag": "VENEZUELA",
        "title": "González home after 27 months in exile",
        "body": (
            "Crowds chant \"elections now\" as Machado greets the 2024 "
            "election winner in Caracas."
        ),
        "source": "AP",
        "status": "CONFIRMED",
        "scene": scene_caracas,
    },
    {
        "tag": "GAZA",
        "title": "500 troops for Gaza within 60 days",
        "body": (
            "US-led force to start in Rafah; Morocco, Kosovo, Albania "
            "signed up."
        ),
        "source": "Reuters / Al Jazeera",
        "status": "CONFIRMED",
        "scene": scene_gaza,
    },
]


def draw_big_cards(d):
    for card, cx in zip(BIG_CARDS, BIG_X):
        card_box = (cx, BIG_Y, cx + BIG_W, BIG_Y + BIG_H)
        d.rectangle(card_box, fill=CARD, outline=CARD_EDGE)
        card["scene"](d, cx, BIG_Y, BIG_W, SCENE_H)

        title = card["tag"] + " · " + card["title"]
        title_lines = wrap(title, F(16, True), BIG_W - 24)[:2]
        title_y = BIG_Y + 120
        for index, line in enumerate(title_lines):
            d.text(
                (cx + 12, title_y + index * 20),
                line,
                font=F(16, True),
                fill=INK,
            )

        body_y = BIG_Y + 120 + 2 * 20 + 4
        body_lines = wrap(card["body"], F(12), BIG_W - 24)[:3]
        for index, line in enumerate(body_lines):
            d.text(
                (cx + 12, body_y + index * 14),
                line,
                font=F(12),
                fill=SUB,
            )

        d.text(
            (cx + 12, BIG_Y + BIG_H - 12),
            card["source"],
            font=F(10),
            fill=FOOT,
        )

        status = card["status"]
        chip_font = F(9, True)
        box = d.textbbox((0, 0), status, font=chip_font)
        chip_w = box[2] - box[0] + 14
        chip_x = cx + BIG_W - 12 - chip_w
        chip_y = BIG_Y + BIG_H - 18
        tag_chip(d, chip_x, chip_y, status)
        d.rectangle(card_box, outline=CARD_EDGE)

import math

SMALL_X = [16, 349, 682]
SMALL_Y = [370, 478, 586]
SMALL_W = 325
SMALL_H = 100
SMALL_SCENE_W = 64


def scene_transcript(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 42, 68))
    d.rounded_rectangle([x + 18, y + 28, x + 46, y + 72],
                        radius=5, fill=(255, 255, 255))
    for i in range(4):
        ly = y + 38 + i * 7
        d.line([x + 24, ly, x + 40, ly], fill=(120, 130, 140), width=2)
    d.rounded_rectangle([x + 8, y + 8, x + 38, y + 24],
                        radius=4, fill=(255, 255, 255))
    d.polygon([(x + 14, y + 23), (x + 22, y + 23), (x + 14, y + 31)],
              fill=(255, 255, 255))
    d.rounded_rectangle([x + 30, y + 76, x + 58, y + 92],
                        radius=4, fill=(255, 210, 63))
    d.polygon([(x + 48, y + 77), (x + 54, y + 77), (x + 54, y + 71)],
              fill=(255, 210, 63))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 60], fill=(38, 52, 66))
    d.rectangle([x, y + 60, x + w, y + h], fill=(18, 24, 32))
    d.rectangle([x + 1, y + 52, x + 15, y + h], fill=(14, 20, 28))
    d.rectangle([x + 16, y + 64, x + 32, y + h], fill=(14, 20, 28))
    d.rectangle([x + 44, y + 48, x + 60, y + h], fill=(14, 20, 28))
    win = (232, 196, 106)
    d.rectangle([x + 4, y + 60, x + 7, y + 64], fill=win)
    d.rectangle([x + 9, y + 72, x + 12, y + 76], fill=win)
    d.rectangle([x + 20, y + 70, x + 23, y + 74], fill=win)
    d.rectangle([x + 25, y + 82, x + 28, y + 86], fill=win)
    d.rectangle([x + 48, y + 56, x + 51, y + 60], fill=win)
    d.rectangle([x + 53, y + 68, x + 56, y + 72], fill=win)
    d.ellipse([x + 24, y + 19, x + 40, y + 39], fill=(120, 108, 76))
    d.rectangle([x + 28, y + 34, x + 36, y + 58], fill=(255, 255, 255))
    d.ellipse([x + 29, y + 24, x + 35, y + 34], fill=(255, 210, 63))


def scene_elnino(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(247, 247, 242))
    red = (214, 40, 40)
    sun = (245, 166, 35)
    d.line([x + 50, y + 2, x + 50, y + 5], fill=sun, width=2)
    d.line([x + 58, y + 14, x + 61, y + 14], fill=sun, width=2)
    d.line([x + 39, y + 14, x + 42, y + 14], fill=sun, width=2)
    d.line([x + 50, y + 23, x + 50, y + 26], fill=sun, width=2)
    d.ellipse([x + 43, y + 7, x + 57, y + 21], fill=sun)
    d.ellipse([x + 10, y + 34, x + 54, y + 78], fill=(46, 111, 163))
    d.polygon([(x + 16, y + 50), (x + 24, y + 44), (x + 30, y + 50),
               (x + 26, y + 58), (x + 18, y + 58)], fill=(78, 158, 90))
    d.polygon([(x + 38, y + 60), (x + 46, y + 56), (x + 50, y + 64),
               (x + 44, y + 72), (x + 38, y + 68)], fill=(78, 158, 90))
    d.arc([x + 16, y + 42, x + 48, y + 62], 190, 350,
          fill=(255, 255, 255), width=3)
    d.arc([x + 14, y + 20, x + 26, y + 32], 180, 360, fill=red, width=2)
    d.arc([x + 24, y + 12, x + 36, y + 24], 180, 360, fill=red, width=2)
    d.arc([x + 16, y + 4, x + 28, y + 16], 180, 360, fill=red, width=2)


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 216))
    d.polygon([(x + 10, y + 22), (x + 32, y + 8), (x + 54, y + 22)],
              fill=(176, 158, 120))
    d.rectangle([x + 10, y + 22, x + 54, y + 26], fill=(176, 158, 120))
    for cx0 in (x + 14, x + 29, x + 44):
        d.rectangle([cx0, y + 26, cx0 + 6, y + 58],
                    fill=(200, 184, 146))
    d.rectangle([x + 8, y + 58, x + 56, y + 62], fill=(176, 158, 120))
    d.rectangle([x + 4, y + 62, x + 60, y + 66], fill=(176, 158, 120))
    d.line([x + 24, y + 78, x + 42, y + 96],
           fill=(139, 101, 53), width=3)
    d.polygon([(x + 16, y + 84), (x + 21, y + 89),
               (x + 35, y + 75), (x + 30, y + 70)],
              fill=(107, 74, 46))
    d.arc([x + 36, y + 64, x + 44, y + 72], 270, 360,
          fill=(139, 101, 53), width=2)
    d.arc([x + 8, y + 86, x + 16, y + 94], 90, 180,
          fill=(139, 101, 53), width=2)


def scene_hongkong(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 54))
    twr = (48, 58, 84)
    win = (232, 196, 106)
    d.rectangle([x + 4, y + 40, x + 20, y + h], fill=twr)
    d.rectangle([x + 24, y + 30, x + 40, y + h], fill=twr)
    d.polygon([(x + 24, y + 30), (x + 32, y + 18), (x + 40, y + 30)],
              fill=twr)
    d.rectangle([x + 46, y + 46, x + 60, y + h], fill=twr)
    for wx, wy in [(x + 7, y + 46), (x + 12, y + 54),
                   (x + 7, y + 62), (x + 12, y + 70),
                   (x + 28, y + 36), (x + 33, y + 44),
                   (x + 28, y + 52), (x + 33, y + 60),
                   (x + 50, y + 52), (x + 55, y + 60),
                   (x + 50, y + 68)]:
        d.rectangle([wx, wy, wx + 2, wy + 3], fill=win)
    for bx in (x + 14, x + 30, x + 46):
        d.line([bx, y, bx, y + h], fill=(200, 205, 214), width=2)


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 28, 48))
    d.ellipse([x + 16, y + 14, x + 48, y + 46], fill=(245, 166, 35))
    d.ellipse([x + 21, y + 19, x + 43, y + 41], fill=(200, 130, 20))
    red = (214, 40, 40)
    pts = [(x + 5, y + 52), (x + 13, y + 62), (x + 19, y + 56),
           (x + 27, y + 68), (x + 33, y + 62), (x + 42, y + 74),
           (x + 47, y + 68), (x + 52, y + 82)]
    d.line(pts, fill=red, width=2)
    d.polygon([(x + 58, y + 90), (x + 49, y + 85), (x + 56, y + 80)],
              fill=red)


def scene_gaia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(13, 16, 36))
    for sx, sy in [(x + 6, y + 10), (x + 18, y + 6), (x + 34, y + 14),
                   (x + 56, y + 44), (x + 10, y + 56), (x + 26, y + 92)]:
        d.rectangle([sx, sy, sx + 1, sy + 1], fill=(255, 255, 255))
    d.arc([x + 2, y + 34, x + 62, y + 86], 190, 350,
          fill=(110, 127, 217), width=1)
    d.rectangle([x + 8, y + 70, x + 22, y + 80], fill=(255, 255, 255))
    d.rectangle([x + 0, y + 72, x + 7, y + 78], fill=(46, 74, 138))
    d.rectangle([x + 23, y + 72, x + 32, y + 78], fill=(46, 74, 138))
    d.pieslice([x + 40, y + 10, x + 60, y + 30], 0, 180,
               fill=(212, 175, 55))
    d.line([x + 50, y + 30, x + 50, y + 37],
           fill=(212, 175, 55), width=2)
    d.rectangle([x + 45, y + 37, x + 55, y + 40], fill=(212, 175, 55))


def scene_euheat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 45], fill=(242, 216, 167))
    d.rectangle([x, y + 45, x + w, y + h], fill=(192, 133, 82))
    d.ellipse([x + 34, y + 4, x + 62, y + 32],
              outline=(250, 236, 200), width=2)
    d.ellipse([x + 38, y + 8, x + 58, y + 28], fill=(245, 166, 35))
    ck = (122, 74, 40)
    d.line([(x + 6, y + 52), (x + 14, y + 62), (x + 12, y + 74),
            (x + 20, y + 86)], fill=ck, width=2)
    d.line([(x + 14, y + 62), (x + 24, y + 68)], fill=ck, width=2)
    d.line([(x + 34, y + 48), (x + 30, y + 60), (x + 38, y + 72),
            (x + 34, y + 88)], fill=ck, width=2)
    d.line([(x + 30, y + 60), (x + 22, y + 66)], fill=ck, width=2)
    d.line([(x + 52, y + 50), (x + 48, y + 64), (x + 56, y + 78),
            (x + 50, y + 94)], fill=ck, width=2)
    d.line([(x + 48, y + 64), (x + 40, y + 70)], fill=ck, width=2)


def scene_carney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 222, 230))
    col = (140, 147, 160)
    pts = []
    for i in range(22):
        ang = math.pi * i / 11.0 - math.pi / 2.0
        r = 12.0 if i % 2 == 0 else 5.5
        pts.append((x + 32 + r * math.cos(ang),
                    y + 20 + r * math.sin(ang)))
    d.polygon(pts, fill=(214, 40, 40))
    d.ellipse([x + 26, y + 36, x + 38, y + 48], fill=col)
    d.rectangle([x + 24, y + 44, x + 40, y + 84], fill=col)
    d.rectangle([x + 10, y + 58, x + 24, y + 84], fill=col)
    d.rectangle([x + 2, y + 68, x + 10, y + 84], fill=col)
    d.rectangle([x + 40, y + 58, x + 54, y + 84], fill=col)
    d.rectangle([x + 54, y + 68, x + 62, y + 84], fill=col)
    for lx in (x + 13, x + 17, x + 21, x + 43, x + 47, x + 51):
        d.line([lx, y + 62, lx, y + 80], fill=(216, 222, 230), width=1)
    d.rectangle([x + 2, y + 84, x + 62, y + 88], fill=(140, 147, 160))


SMALL_CARDS = [
    {"tag": "RUSSIA",
     "title": "Moscow summons UK, French envoys over 'fake' transcript",
     "body": "Lavrov calls Macron–Burnham tape real; London and Paris "
            "say it is fake.",
     "source": "Reuters",
     "status": "CONFIRMED",
     "scene": scene_transcript},
    {"tag": "UKRAINE",
     "title": "Kyiv mourns after 3 days of strikes",
     "body": "Friday a day of mourning; 33+ killed, mall hit, opera "
            "bassist among the dead.",
     "source": "BBC",
     "status": "CONFIRMED",
     "scene": scene_kyiv},
    {"tag": "CLIMATE",
     "title": "Strongest El Niño on record",
     "body": "WMO: to last till at least March 2027; November first "
            "month past 2°C at 2.05°C.",
     "source": "WMO / Copernicus",
     "status": "CONFIRMED",
     "scene": scene_elnino},
    {"tag": "SOUTH KOREA",
     "title": "Yoon's term cut to 23 years",
     "body": "Appeals court cuts 30 years to 23 over Pyongyang drone "
            "flights.",
     "source": "Reuters / Yonhap",
     "status": "CONFIRMED",
     "scene": scene_court},
    {"tag": "HONG KONG",
     "title": "Joshua Wong appeals 10-year term",
     "body": "Hong Kong activist challenges collusion sentence.",
     "source": "Paris Times",
     "status": "CONFIRMED",
     "scene": scene_hongkong},
    {"tag": "MARKETS",
     "title": "Bitcoin's sharpest sell-off in 4 years",
     "body": "Sharpest daily slide in four years as support breaks.",
     "source": "iqmia",
     "status": "CONFIRMED",
     "scene": scene_bitcoin},
    {"tag": "SPACE",
     "title": "Gaia finds thousands of exoplanets",
     "body": "Plus 23 dormant black holes in its latest sky map.",
     "source": "iqmia",
     "status": "CONFIRMED",
     "scene": scene_gaia},
    {"tag": "EUROPE",
     "title": "EU summer heat cost €112bn",
     "body": "Extreme summer weather losses double last year's.",
     "source": "iqmia",
     "status": "CONFIRMED",
     "scene": scene_euheat},
    {"tag": "CANADA",
     "title": "Carney drops 2030 climate target",
     "body": "Major-projects bill advances as the target is abandoned.",
     "source": "Jabulani Radio",
     "status": "CONFIRMED",
     "scene": scene_carney},
]


def draw_small_grid(d):
    for i, card in enumerate(SMALL_CARDS):
        cx = SMALL_X[i % 3]
        cy = SMALL_Y[i // 3]
        d.rectangle([cx, cy, cx + SMALL_W, cy + SMALL_H],
                    fill=CARD, outline=CARD_EDGE)
        card["scene"](d, cx, cy, SMALL_SCENE_W, SMALL_H)
        d.line([cx + SMALL_SCENE_W, cy,
                cx + SMALL_SCENE_W, cy + SMALL_H], fill=CARD_EDGE)
        tx = cx + SMALL_SCENE_W + 8
        mw = SMALL_W - SMALL_SCENE_W - 16
        head = card["tag"] + " · " + card["title"]
        tlines = wrap(head, F(12, True), mw)[:2]
        ty = cy + 8
        for ln in tlines:
            d.text((tx, ty), ln, font=F(12, True), fill=INK)
            ty += 15
        blines = wrap(card["body"], F(10, False), mw)[:2]
        by = cy + 8 + len(tlines) * 15 + 2
        for ln in blines:
            d.text((tx, by), ln, font=F(10, False), fill=SUB)
            by += 12
        d.text((tx, cy + SMALL_H - 12), card["source"],
               font=F(8, False), fill=FOOT)
        bw = d.textlength(card["status"], font=F(8, True)) + 10
        bx = cx + SMALL_W - 8 - bw
        byy = cy + SMALL_H - 12
        bc = CONFIRMED if card["status"] == "CONFIRMED" else REPORTED
        d.rounded_rectangle([bx, byy, bx + bw, byy + 11],
                            radius=5, fill=bc)
        d.text((bx + 5, byy + 1), card["status"],
               font=F(8, True), fill=(255, 255, 255))
NUMBERS_TEXT = (
    "5 killed · 500 troops · 23 years · 2.05°C · "
    "€112bn · 27 months · 224 missing · 23 black holes"
)

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 28, 756, 388, 972
MAP_LON0, MAP_LON1 = -170, 190
MAP_LAT0, MAP_LAT1 = 75, -55

CONTINENTS = [
    # North America
    [
        (-168, 65), (-150, 71), (-130, 70), (-110, 68), (-90, 72),
        (-70, 62), (-55, 50), (-65, 43), (-80, 25), (-90, 29),
        (-97, 26), (-105, 20), (-92, 18), (-84, 10), (-77, 8),
        (-88, 16), (-105, 23), (-118, 33), (-125, 48), (-140, 60),
    ],
    # South America
    [
        (-78, 8), (-70, 12), (-60, 8), (-50, 2), (-35, -6),
        (-40, -20), (-48, -28), (-58, -35), (-62, -42), (-65, -52),
        (-70, -55), (-74, -45), (-73, -35), (-71, -20), (-76, -12),
        (-81, -5), (-80, 2),
    ],
    # Europe
    [
        (-9, 37), (-9, 43), (-2, 43), (-5, 48), (2, 51),
        (8, 54), (4, 58), (12, 58), (20, 56), (28, 60),
        (32, 66), (42, 66), (48, 55), (40, 47), (30, 46),
        (28, 41), (18, 40), (12, 45), (3, 43), (-2, 37),
    ],
    # Africa
    [
        (-17, 15), (-16, 22), (-10, 28), (-5, 35), (10, 37),
        (20, 33), (34, 33), (35, 24), (43, 12), (51, 12),
        (42, -2), (40, -15), (35, -22), (25, -34), (18, -34),
        (12, -18), (9, -1), (2, 5), (-8, 5), (-13, 9),
    ],
    # Asia
    [
        (30, 70), (100, 76), (170, 68), (178, 60), (140, 52),
        (132, 43), (127, 37), (124, 30), (119, 24), (112, 20),
        (104, 9), (98, 16), (88, 22), (80, 8), (70, 20),
        (57, 25), (48, 29), (43, 13), (35, 30), (40, 45),
    ],
    # Australia
    [
        (113, -22), (114, -34), (120, -34), (129, -32), (138, -35),
        (145, -38), (150, -35), (153, -28), (146, -19), (142, -11),
        (136, -12), (130, -11), (125, -14), (115, -21),
    ],
]

MAP_POINTS = [
    (60, 57), (-67, 10), (34, 31), (40, 58), (28, 47), (-6, 42),
    (127, 37), (114, 22), (-70, 38), (16, 58), (-2, 55),
    (-82, 48),
]

ALSO_ITEMS = [
    "Senegal: Bargny says 224 missing after migrant boat "
    "runs aground off Mauritania",
    "Myanmar strikes kill dozens at wedding venue and school",
    "Abby Choi: ex-husband and in-laws convicted of murder",
    "New York City to ban fast e-bikes after fatal crashes",
    "Tiger Woods returns at Hero World Challenge",
    "Manchester arena evacuated over suspected CS spray",
    "Trump signs permitting overhaul, promotes Keystone XL",
    "Nvidia chief admits chips were smuggled into China at "
    "Senate hearing",
    "EU agrees 30,000 relocations or €600M for 2027",
    "Oil slides: Brent $92.94, WTI $84.36",
]


def draw_numbers(d):
    d.text((512, 702), NUMBERS_TEXT, font=F(13, True), fill=INK,
           anchor="ma")


def draw_map(d):
    d.rectangle([16, 728, 400, 980], fill=(255, 255, 255),
                outline=CARD_EDGE)
    d.text((28, 736), "WHERE IT HAPPENED", font=F(11, True), fill=INK)
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1],
                fill=(225, 235, 242))

    def px(lon, lat):
        x = MAP_X0 + (lon - MAP_LON0) * (MAP_X1 - MAP_X0) / (
            MAP_LON1 - MAP_LON0)
        y = MAP_Y0 + (MAP_LAT0 - lat) * (MAP_Y1 - MAP_Y0) / (
            MAP_LAT0 - MAP_LAT1)
        return x, y

    for shape in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in shape]
        d.polygon(pts, fill=(200, 210, 220))
        d.line(pts + [pts[0]], fill=(255, 255, 255), width=1)

    for num, (lon, lat) in enumerate(MAP_POINTS, start=1):
        x, y = px(lon, lat)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=HEADER)
        d.text((x, y), str(num), font=F(9, True),
               fill=(255, 255, 255), anchor="mm")


def draw_also(d):
    d.rectangle([408, 728, 1008, 980], fill=(255, 255, 255),
                outline=CARD_EDGE)
    d.text((420, 736), "ALSO ON FRIDAY 4 DECEMBER", font=F(13, True),
           fill=INK)
    for i, item in enumerate(ALSO_ITEMS):
        d.text((420, 756 + i * 16), "• " + item, font=F(11), fill=INK)


def draw_footer(d):
    d.text((16, 996),
           "Sources: AP, Reuters, BBC, Al Jazeera, Yonhap, WMO / "
           "Copernicus, Paris Times, Jabulani Radio, iqmia, Horizon",
           font=F(10), fill=FOOT)
    d.text((1008, 996), "Drawn scenes, not photos", font=F(10, True),
           fill=INK, anchor="ra")


def main():
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out_path = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"],
                                "entry.png")
    else:
        out_path = "entry.png"

    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_timeline(d)
    draw_big_cards(d)
    draw_small_grid(d)
    draw_numbers(d)
    draw_map(d)
    draw_also(d)
    draw_footer(d)
    img.save(out_path, "PNG")
    print(out_path)


if __name__ == "__main__":
    main()
