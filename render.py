#!/usr/bin/env python3
"""Build the v2 front page for make.fun: one 1024x1024 image summing up
Wednesday 25 November 2026 in world news.

Newspaper style, dense on purpose: a masthead, a stats strip, three
illustrated lead stories, ten tiles, a world map with pins, a UTC
timeline, a numbered list of the remaining stories, and a date-check box
that names look-alike stories from other days.

Deterministic: every string, coordinate and colour is fixed. No clock,
no random numbers, no network. Run: python3 render.py -> entry.png.
"""
import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# ---------------------------------------------------------------- fonts
def load_font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

SERIF = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
SERIF_IT = ["/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"]
SANS = ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
SANS_PLAIN = ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]

def fb(size):
    return load_font(SERIF, size)

def fbi(size):
    return load_font(SERIF_IT, size)

def sb(size):
    return load_font(SANS, size)

def sr(size):
    return load_font(SANS_PLAIN, size)

# -------------------------------------------------------------- palette
PAPER = (247, 243, 233)
CARD = (255, 255, 255)
INK = (20, 20, 20)
GREY = (96, 96, 92)
FAINT = (205, 198, 182)
NAVY = (16, 42, 68)
NAVY2 = (10, 30, 52)
RED = (186, 45, 32)
RUST = (172, 66, 38)
AMBER = (226, 168, 60)
TEAL = (36, 110, 108)
BLUE = (42, 84, 128)
GREEN = (44, 118, 48)
BROWN = (168, 108, 28)
ORANGE = (204, 84, 8)
PURPLE = (102, 52, 124)
SKY = (214, 228, 238)
LAND = (216, 205, 178)
SEA = (232, 238, 240)

canvas = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(canvas)

# -------------------------------------------------------------- helpers
def text_wrap(text, font, max_w):
    """Greedy word wrap, returns list of lines that fit max_w."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out

def put_centre(cx, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text((cx - w / 2, y), text, font=font, fill=fill)

def put_spaced(cx, y, text, font, fill, gap=5):
    """Centre a caps string with extra tracking between letters."""
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill)
        x += w + gap

def tag_chip(x, y, label, fill, txt=(255, 255, 255)):
    """Small filled status tag; returns its right edge."""
    f = sb(10)
    w = d.textlength(label, font=f) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=fill)
    d.text((x + 5, y + 2), label, font=f, fill=txt)
    return x + w

TAG_FILL = {"REPORTED": (70, 110, 150), "CONFIRMED": (44, 118, 48),
            "ONGOING": (204, 120, 8), "CLAIM": (150, 90, 130)}

# --------------------------------------------------------------- data
# (number, region, source, kicker, colour, headline, sub, status, icon)
LEADS = [
    (1, "North America", "REUTERS", "TRADE", RUST,
     "US proposes new tariffs on 14 economies",
     "China faces up to 20% after an 8-month probe.",
     "REPORTED", "ship"),
    (2, "Middle East", "REUTERS", "MIDDLE EAST", RED,
     "Houthi drone hits Riyadh's tallest tower",
     "11 hurt; the refinery was also claimed hit.",
     "REPORTED", "tower"),
    (3, "East Asia", "XINHUA", "SPACE", BLUE,
     "Shenzhou-24 lifts off with a first for Tiangong",
     "Zeeshan Ali is the first foreigner aboard.",
     "CONFIRMED", "rocket"),
]

TILES = [
    (4, "North America", "REUTERS", "TECH", RED,
     "Huawei guilty on 10 counts",
     "Bank fraud and trade secrets", "CONFIRMED", "phone"),
    (5, "Africa", "AP", "EGYPT", ORANGE,
     "Tanker fire kills 31 on Cairo ring road",
     "27 vehicles burn; 21 hurt", "REPORTED", "flame"),
    (6, "South Asia", "AFP", "LABOUR", GREEN,
     "Garment pay up 36% to $139",
     "Weeks of protests shut factories", "CONFIRMED", "shirt"),
    (7, "Middle East", "REUTERS", "HORMUZ", BROWN,
     "Iran says mines hit two tankers",
     "No authority has confirmed it", "CLAIM", "mine"),
    (8, "Europe", "REUTERS", "UKRAINE", BLUE,
     "Drones hit two Samara refineries",
     "Syzran and Kuibyshev ablaze", "REPORTED", "bolt"),
    (9, "South America", "AP", "COLOMBIA", TEAL,
     "Cartagena hostages freed",
     "Police storm it; captor killed", "REPORTED", "shop"),
    (10, "North America", "AP", "THANKSGIVING", BROWN,
     "Macy's parade postponed",
     "A first in 100 years", "CONFIRMED", "rain"),
    (11, "Europe", "REUTERS", "POLAND", NAVY,
     "Poland plans border no-fly zone",
     "After Russian incursions", "REPORTED", "shield"),
    (12, "Middle East", "REUTERS", "ISRAEL", PURPLE,
     "Judges urge dropping Netanyahu case",
     "'Unlikely to convict'", "REPORTED", "scales"),
    (13, "East Asia", "REUTERS", "CHINA", RED,
     "Shanghai chief Chen Jining probed",
     "A rising star under investigation", "REPORTED", "flag"),
]

# (number, region, source, one-line story) — stories 14..33
REST = [
    (14, "Middle East", "REUTERS", "Iraq court lets troops deploy at borders, oversee oil fields"),
    (15, "Africa", "REUTERS", "RSF drones kill 19 in Sudan's Blue Nile state"),
    (16, "Middle East", "REUTERS", "Israeli strike kills senior Hamas security chief in Gaza"),
    (17, "Middle East", "REUTERS", "US tells citizens to leave Iran after Gulf attacks"),
    (18, "Middle East", "REUTERS", "Coalition strikes Hodeidah port; Houthis threaten Jeddah"),
    (19, "Middle East", "REUTERS", "IS attack kills 2 Syrian security staff in Hasaka"),
    (20, "Africa", "REUTERS", "Saudi national kidnapped by suspected IS men in Niger"),
    (21, "North America", "BEA", "US GDP revised up to 4.3% in the third quarter"),
    (22, "East Asia", "REUTERS", "Asian stocks tumble; KOSPI sinks 6.2%"),
    (23, "North America", "REUTERS", "Nvidia down 3.9% as the AI rout deepens"),
    (24, "North America", "REUTERS", "Dell posts record quarter; AI servers hit $22bn"),
    (25, "North America", "REUTERS", "Microsoft declares 'Code Red' after historic outage"),
    (26, "North America", "REUTERS", "US consumer confidence at a near two-year high"),
    (27, "North America", "FAA", "O'Hare ground stops snarl Thanksgiving travel"),
    (28, "North America", "REUTERS", "Abrego Garcia flies to Spain after deportation fight"),
    (29, "North America", "REUTERS", "NY court upholds Mayor Mamdani's rent freeze"),
    (30, "North America", "AP", "Army detonates explosives stockpile in Iowa"),
    (31, "Oceania", "AP", "Solomons sign security pact with Australia"),
    (32, "Middle East", "UN", "UN warns of new Israeli attacks in Gaza"),
    (33, "North America", "WHO", "WHO urges end to US fuel blockade on Cuba"),
]

ALL = LEADS + TILES + [(n, r, s, "", None, t, "", "", "") for (n, r, s, t) in REST]
N_STORIES = len(ALL)
REGIONS = Counter(story[1] for story in ALL)
SOURCES = sorted({story[2] for story in ALL})

TIMELINE = [
    ("00:18", "Shenzhou-24 lifts off from Jiuquan"),
    ("11:58", "RSF drones kill 19 in Sudan's Blue Nile"),
    ("16:59", "Houthis claim Ras Tanura refinery hit"),
    ("18:55", "Cairo tanker fire reported; 31 killed"),
    ("19:22", "Poland plans Ukraine-border no-fly zone"),
    ("19:28", "Judges urge dropping Netanyahu case"),
]

DATECHECK = [
    ("Nvidia restates Jensen Huang", "24 Nov"),
    ("Senegal regains CAN-2025 title", "24 Nov"),
    ("Dow closes above 50,000", "24 Nov"),
    ("Iran flogs singer Parastoo Ahmadi", "23 Nov"),
]

# -------------------------------------------------------------- frame
d.rectangle([8, 8, W - 9, H - 9], outline=NAVY, width=3)

# ------------------------------------------------------------ masthead
d.rectangle([14, 14, 1010, 106], fill=NAVY)
put_centre(512, 20, "THE WORLD IN ONE DAY", fb(46), (255, 255, 255))
put_spaced(512, 70, "WEDNESDAY  •  25 NOVEMBER 2026", sb(16), AMBER, gap=4)
put_centre(512, 92, "Tariffs, a tower strike and a guilty verdict — plus a launch, a parade postponed and 28 more stories.",
           fbi(13), (220, 225, 232))

# -------------------------------------------------------------- stats
# three boxes + region breakdown line
BOXES = [(14, 190), (360, 190), (706, 190)]
LABELS = [f"{N_STORIES} STORIES", f"{len(REGIONS)} REGIONS", f"{len(SOURCES)} SOURCES"]
for (x0, _), label in zip(BOXES, LABELS):
    d.rectangle([x0, 112, x0 + 300, 136], outline=NAVY, width=2)
    put_centre(x0 + 150, 117, label, sb(15), RED)
# rainbow strip
STRIP = [RED, ORANGE, AMBER, GREEN, TEAL, BLUE, PURPLE]
sw = 996 / len(STRIP)
for i, col in enumerate(STRIP):
    d.rectangle([14 + i * sw, 140, 14 + (i + 1) * sw, 146], fill=col)
region_line = "  ·  ".join(f"{r} {REGIONS[r]}" for r in
                           sorted(REGIONS, key=lambda k: -REGIONS[k]))
put_centre(512, 150, region_line, sr(11), GREY)

# ------------------------------------------------- lead illustrations
# Each scene is drawn in a box (x0, y0, x1, y1). Keep them flat and bold:
# big shapes, two or three colours, no fine detail.

def scene_ship(x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    d.rectangle([x0, y1 - 16, x1, y1], fill=(52, 96, 132))
    # hull
    d.polygon([(x0 + 18, y1 - 40), (x1 - 18, y1 - 40), (x1 - 44, y1 - 16),
               (x0 + 44, y1 - 16)], fill=(24, 48, 70))
    # two rows of containers, kept clear of the big "20%" at top left
    cols = [RUST, TEAL, AMBER, (90, 110, 130)]
    for i, c in enumerate(cols):
        cx = x0 + 112 + i * 52
        d.rectangle([cx, y1 - 68, cx + 46, y1 - 42], fill=c,
                    outline=(255, 255, 255), width=2)
    for i, c in enumerate([TEAL, AMBER]):
        cx = x0 + 138 + i * 52
        d.rectangle([cx, y1 - 92, cx + 46, y1 - 70], fill=c,
                    outline=(255, 255, 255), width=2)
    d.text((x0 + 12, y0 + 8), "20%", font=sb(34), fill=(255, 255, 255))

def scene_tower(x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(28, 34, 44))
    for i in range(5):
        d.rectangle([x0 + 14 + i * 62, y1 - 12, x0 + 30 + i * 62, y1 - 6], fill=(200, 170, 90))
    # PIF tower silhouette
    d.polygon([(x0 + 120, y1 - 12), (x0 + 128, y0 + 26), (x0 + 150, y0 + 8),
               (x0 + 172, y0 + 26), (x0 + 180, y1 - 12)], fill=(120, 140, 165))
    d.polygon([(x0 + 132, y0 + 30), (x0 + 150, y0 + 14), (x0 + 168, y0 + 30)],
              fill=(200, 170, 90))
    for wy in range(y0 + 44, y1 - 20, 16):
        for wx in (138, 152, 166):
            d.rectangle([x0 + wx - 3, wy, x0 + wx + 3, wy + 7], fill=(255, 235, 170))
    # drone + burst
    d.ellipse([x0 + 228, y0 + 26, x0 + 244, y0 + 42], fill=(255, 255, 255))
    d.line([x0 + 222, y0 + 34, x0 + 250, y0 + 34], fill=(255, 255, 255), width=2)
    d.line([x0 + 236, y0 + 20, x0 + 236, y0 + 48], fill=(255, 255, 255), width=2)
    for ang in range(0, 360, 45):
        import math
        r = 12
        x2 = x0 + 236 + int(r * math.cos(math.radians(ang)))
        y2 = y0 + 34 + int(r * math.sin(math.radians(ang)))
        d.line([x0 + 236, y0 + 34, x2, y2], fill=AMBER, width=2)
    d.text((x0 + 12, y0 + 8), "11 HURT", font=sb(20), fill=(255, 255, 255))

def scene_rocket(x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(12, 24, 48))
    for (sx, sy) in [(x0 + 30, y0 + 18), (x0 + 260, y0 + 30), (x0 + 90, y0 + 10),
                     (x0 + 210, y0 + 60), (x0 + 50, y0 + 70), (x0 + 290, y0 + 78)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    d.ellipse([x0 + 60, y1 - 30, x1 - 60, y1], fill=(52, 96, 132))
    d.ellipse([x0 + 90, y1 - 18, x1 - 90, y1], fill=(36, 110, 108))
    # rocket body
    cx = (x0 + x1) // 2
    d.polygon([(cx, y0 + 6), (cx - 14, y0 + 30), (cx + 14, y0 + 30)], fill=RED)
    d.rectangle([cx - 14, y0 + 30, cx + 14, y1 - 46], fill=(240, 240, 238))
    d.ellipse([cx - 6, y0 + 36, cx + 6, y0 + 48], outline=BLUE, width=2)
    d.polygon([(cx - 14, y1 - 58), (cx - 27, y1 - 34), (cx - 14, y1 - 44)], fill=RED)
    d.polygon([(cx + 14, y1 - 58), (cx + 27, y1 - 34), (cx + 14, y1 - 44)], fill=RED)
    d.polygon([(cx - 8, y1 - 46), (cx + 8, y1 - 46), (cx, y1 - 24)], fill=ORANGE)
    d.polygon([(cx - 4, y1 - 46), (cx + 4, y1 - 46), (cx, y1 - 32)], fill=AMBER)
    d.text((x0 + 12, y0 + 8), "1ST FOREIGNER", font=sb(16), fill=(255, 255, 255))

LEAD_SCENES = {"ship": scene_ship, "tower": scene_tower, "rocket": scene_rocket}

# ------------------------------------------------------------ leads
LEAD_Y, LEAD_H = 168, 200
LEAD_W, LEAD_GAP = 324, 12
for i, (num, region, src, kick, accent, head, sub, status, icon) in enumerate(LEADS):
    x0 = 14 + i * (LEAD_W + LEAD_GAP)
    x1, y0, y1 = x0 + LEAD_W, LEAD_Y, LEAD_Y + LEAD_H
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=NAVY, width=2)
    # illustration strip on top
    LEAD_SCENES[icon](x0 + 2, y0 + 2, x1 - 2, y0 + 88)
    # number badge + kicker
    d.ellipse([x0 + 8, y0 + 92, x0 + 30, y0 + 114], fill=RED)
    put_centre(x0 + 19, y0 + 96, str(num), sb(13), (255, 255, 255))
    d.text((x0 + 36, y0 + 96), kick, font=sb(13), fill=accent)
    # headline, two lines max, then one sub line, then source + tag
    fy = y0 + 118
    for ln in text_wrap(head, fb(21), LEAD_W - 24)[:2]:
        d.text((x0 + 12, fy), ln, font=fb(21), fill=INK)
        fy += 23
    d.text((x0 + 12, y0 + 164), sub, font=sr(12), fill=GREY)
    d.text((x0 + 12, y1 - 16), f"SOURCE: {src}", font=sb(10), fill=GREY)
    tag_chip(x1 - 78, y1 - 18, status, TAG_FILL[status])

# ------------------------------------------------------- tile icons
# Each icon draws inside a ~40px square centred on (cx, cy).
def ic_phone(cx, cy, col):
    d.rounded_rectangle([cx - 13, cy - 17, cx + 13, cy + 17], radius=4, fill=NAVY)
    d.rectangle([cx - 9, cy - 12, cx + 9, cy + 9], fill=(235, 240, 245))
    d.rectangle([cx - 4, cy - 8, cx + 4, cy + 4], fill=col)
    d.ellipse([cx - 2, cy + 12, cx + 2, cy + 16], fill=(255, 255, 255))

def ic_flame(cx, cy, col):
    d.polygon([(cx, cy - 18), (cx + 6, cy - 7), (cx + 11, cy + 2),
               (cx + 8, cy + 12), (cx - 8, cy + 12), (cx - 11, cy + 2),
               (cx - 6, cy - 7)], fill=col)
    d.polygon([(cx, cy - 6), (cx + 4, cy + 1), (cx + 3, cy + 9),
               (cx - 3, cy + 9), (cx - 4, cy + 1)], fill=(255, 200, 60))

def ic_shirt(cx, cy, col):
    d.polygon([(cx - 5, cy - 14), (cx + 5, cy - 14), (cx + 5, cy - 10),
               (cx + 14, cy - 5), (cx + 14, cy + 2), (cx + 8, cy - 1),
               (cx + 8, cy + 16), (cx - 8, cy + 16), (cx - 8, cy - 1),
               (cx - 14, cy + 2), (cx - 14, cy - 5), (cx - 5, cy - 10)], fill=col)

def ic_mine(cx, cy, col):
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=col)
    for ang in range(0, 360, 45):
        import math
        x2 = cx + int(14 * math.cos(math.radians(ang)))
        y2 = cy + int(14 * math.sin(math.radians(ang)))
        d.line([cx, cy, x2, y2], fill=col, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))

def ic_bolt(cx, cy, col):
    d.polygon([(cx + 2, cy - 18), (cx - 8, cy + 2), (cx - 1, cy + 2),
               (cx - 3, cy + 18), (cx + 8, cy - 3), (cx + 1, cy - 3)], fill=col)

def ic_shop(cx, cy, col):
    d.rectangle([cx - 14, cy - 6, cx + 14, cy + 16], fill=col)
    d.polygon([(cx - 16, cy - 6), (cx + 16, cy - 6), (cx + 12, cy - 14),
               (cx - 12, cy - 14)], fill=col)
    d.rectangle([cx - 8, cy + 2, cx + 8, cy + 8], fill=(255, 255, 255))

def ic_rain(cx, cy, col):
    d.ellipse([cx - 13, cy - 12, cx - 1, cy + 0], fill=col)
    d.ellipse([cx - 3, cy - 12, cx + 13, cy + 0], fill=col)
    d.rectangle([cx - 13, cy - 6, cx + 13, cy - 1], fill=col)
    for dx in (-9, 0, 9):
        d.line([cx + dx, cy + 6, cx + dx - 2, cy + 14], fill=BLUE, width=2)

def ic_shield(cx, cy, col):
    d.polygon([(cx, cy - 16), (cx + 12, cy - 11), (cx + 12, cy + 2),
               (cx, cy + 17), (cx - 12, cy + 2), (cx - 12, cy - 11)], fill=col)
    d.line([cx - 5, cy, cx - 1, cy + 5], fill=(255, 255, 255), width=2)
    d.line([cx - 1, cy + 5, cx + 6, cy - 6], fill=(255, 255, 255), width=2)

def ic_scales(cx, cy, col):
    d.line([cx, cy - 15, cx, cy + 14], fill=col, width=3)
    d.line([cx - 12, cy - 12, cx + 12, cy - 12], fill=col, width=2)
    for sx in (-12, 12):
        d.line([cx + sx, cy - 12, cx + sx, cy - 4], fill=col, width=2)
        d.polygon([(cx + sx - 6, cy - 4), (cx + sx + 6, cy - 4),
                   (cx + sx, cy + 4)], fill=col)
    d.rectangle([cx - 13, cy + 14, cx + 13, cy + 17], fill=col)

def ic_flag(cx, cy, col):
    d.line([cx - 8, cy - 16, cx - 8, cy + 16], fill=NAVY, width=2)
    d.polygon([(cx - 8, cy - 16), (cx + 12, cy - 11), (cx - 8, cy - 6)], fill=col)

ICONS = {"phone": ic_phone, "flame": ic_flame, "shirt": ic_shirt,
         "mine": ic_mine, "bolt": ic_bolt, "shop": ic_shop,
         "rain": ic_rain, "shield": ic_shield, "scales": ic_scales,
         "flag": ic_flag}

# ------------------------------------------------------------- tiles
TILE_W, TILE_H, TILE_GAP = 192, 108, 9
TILE_Y0, TILE_Y1 = 376, 490
for i, (num, region, src, kick, accent, head, sub, status, icon) in enumerate(TILES):
    col, row = i % 5, i // 5
    x0 = 14 + col * (TILE_W + TILE_GAP)
    y0 = TILE_Y0 + row * (TILE_H + 6)
    x1, y1 = x0 + TILE_W, y0 + TILE_H
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=FAINT, width=1)
    d.rectangle([x0, y0, x1, y0 + 4], fill=accent)
    # number badge + kicker
    d.ellipse([x0 + 8, y0 + 10, x0 + 26, y0 + 28], fill=accent)
    put_centre(x0 + 17, y0 + 13, str(num), sb(11), (255, 255, 255))
    d.text((x0 + 31, y0 + 13), kick, font=sb(11), fill=accent)
    # icon disc on the right
    icx, icy = x1 - 26, y0 + 24
    d.ellipse([icx - 18, icy - 18, icx + 18, icy + 18], fill=(238, 236, 228))
    ICONS[icon](icx, icy, accent)
    fy = y0 + 34
    for ln in text_wrap(head, sb(14), TILE_W - 16)[:2]:
        d.text((x0 + 8, fy), ln, font=sb(14), fill=INK)
        fy += 17
    for ln in text_wrap(sub, sr(11), TILE_W - 16)[:1]:
        d.text((x0 + 8, fy + 1), ln, font=sr(11), fill=GREY)
    d.text((x0 + 8, y1 - 16), src, font=sb(9), fill=GREY)
    tag_chip(x1 - 66, y1 - 17, status, TAG_FILL[status])

# ------------------------------------------------- map + timeline
MAP_X0, MAP_X1 = 14, 470
MAP_Y0, MAP_Y1 = 604, 728
TL_X0, TL_X1 = 478, 1010

d.text((MAP_X0, MAP_Y0 + 4), "WHERE IT HAPPENED — PINS 1–13", font=sb(12), fill=NAVY)
d.text((MAP_X0 + 268, MAP_Y0 + 4), "(4 AND 10 SHARE NEW YORK)", font=sr(10), fill=GREY)
d.text((TL_X0, MAP_Y0 + 4), "THE DAY IN UTC", font=sb(12), fill=NAVY)

# simplified continents as (lon, lat) outlines, equirectangular
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 68), (-95, 69), (-85, 70),
     (-75, 72), (-65, 62), (-60, 52), (-55, 47), (-65, 43), (-70, 41),
     (-74, 38), (-76, 34), (-80, 28), (-84, 30), (-90, 21), (-95, 18),
     (-100, 16), (-105, 20), (-112, 24), (-117, 32), (-124, 40),
     (-125, 49), (-135, 58), (-150, 60), (-160, 58)],
    [(-58, 64), (-48, 60), (-42, 64), (-38, 70), (-45, 75), (-55, 76), (-62, 72)],
    [(-80, 9), (-72, 11), (-62, 8), (-52, 4), (-44, -3), (-35, -8),
     (-40, -20), (-48, -27), (-55, -35), (-62, -41), (-68, -50), (-72, -54),
     (-74, -44), (-73, -30), (-77, -18), (-81, -8)],
    [(-10, 36), (-8, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 55),
     (18, 56), (21, 59), (25, 60), (28, 62), (30, 70), (35, 68), (40, 66),
     (42, 60), (38, 55), (32, 50), (28, 45), (24, 40), (20, 40), (15, 38),
     (10, 37), (5, 36), (0, 36), (-5, 36)],
    [(-17, 15), (-15, 25), (-10, 31), (-5, 35), (0, 36), (8, 37), (11, 34),
     (15, 32), (20, 32), (25, 32), (30, 31), (33, 28), (35, 24), (38, 18),
     (42, 12), (48, 11), (51, 10), (46, 4), (42, -2), (40, -10), (36, -18),
     (32, -26), (28, -32), (22, -35), (18, -32), (15, -27), (12, -18),
     (12, -8), (10, 0), (5, 4), (-2, 5), (-8, 5), (-13, 8)],
    [(40, 68), (45, 68), (55, 70), (65, 72), (75, 73), (85, 74), (95, 76),
     (105, 77), (115, 74), (125, 72), (135, 71), (145, 70), (155, 68),
     (162, 64), (168, 60), (170, 60), (162, 55), (155, 52), (148, 48),
     (142, 42), (138, 38), (132, 34), (128, 30), (122, 28), (118, 24),
     (112, 20), (108, 15), (105, 10), (100, 8), (98, 12), (95, 16),
     (92, 18), (88, 22), (85, 20), (80, 14), (78, 8), (76, 10), (74, 20),
     (70, 24), (66, 25), (60, 25), (56, 26), (52, 28), (48, 30), (44, 32),
     (42, 36), (40, 40), (40, 48), (40, 56), (40, 64)],
    [(95, 0), (100, -4), (105, -6), (110, -7), (115, -8), (120, -6),
     (125, -4), (128, -2), (125, 2), (120, 5), (115, 2), (110, 0),
     (105, 2), (100, 5)],
    [(113, -22), (118, -20), (122, -14), (128, -13), (134, -12), (140, -11),
     (144, -14), (148, -18), (150, -22), (153, -27), (152, -32), (150, -37),
     (146, -39), (140, -38), (135, -35), (130, -32), (125, -33), (120, -34),
     (115, -33), (113, -27)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (142, 42), (144, 44), (142, 44), (140, 40), (138, 36), (135, 33), (132, 31)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 54), (-2, 51)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (46, -24), (44, -22)],
    [(167, -45), (170, -42), (174, -39), (176, -37), (174, -41), (170, -44)],
]

def project(lon, lat):
    x = MAP_X0 + (lon + 170) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + 24 + (78 - lat) / 136.0 * (MAP_Y1 - MAP_Y0 - 24)
    return (x, y)

d.rectangle([MAP_X0, MAP_Y0 + 22, MAP_X1, MAP_Y1], fill=SEA, outline=FAINT, width=1)
for poly in CONTINENTS:
    d.polygon([project(lon, lat) for lon, lat in poly], fill=LAND,
              outline=(170, 158, 130))

PINS = [("1", -95, 38), ("2", 47, 25), ("3", 100, 40), ("4·10", -74, 41),
        ("5", 31, 30), ("6", 90, 24), ("7", 56, 26), ("8", 50, 53),
        ("9", -75, 10), ("11", 19, 52), ("12", 35, 32), ("13", 121, 31)]
for label, lon, lat in PINS:
    px, py = project(lon, lat)
    if len(label) > 2:
        d.ellipse([px - 13, py - 7, px + 13, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        put_centre(px, py - 6, label, sb(8), (255, 255, 255))
    else:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        put_centre(px, py - 6, label, sb(9), (255, 255, 255))

# timeline rows
ty = MAP_Y0 + 24
for t, what in TIMELINE:
    d.text((TL_X0, ty), t, font=sb(12), fill=NAVY)
    d.text((TL_X0 + 52, ty), what, font=sr(12), fill=INK)
    ty += 17

# ------------------------------------------------------- the list
d.text((14, 734), "AND ALSO — STORIES 14–33", font=sb(13), fill=NAVY)
ly = 754
for i, (num, region, src, text) in enumerate(REST):
    col = i // 10
    row = i % 10
    x0 = 14 + col * 508
    y = ly + row * 17
    d.text((x0, y), f"{num}.", font=sb(12), fill=RED)
    d.text((x0 + 26, y), text, font=sr(12), fill=INK)
    tw = d.textlength(text, font=sr(12))
    d.text((x0 + 26 + tw + 5, y), f"— {src}", font=sb(10), fill=GREY)

# ------------------------------------------------------ date check
d.rectangle([14, 930, 1010, 1006], outline=RED, width=2)
d.text((24, 936), "DATE CHECK — THESE ARE NOT 25 NOVEMBER", font=sb(12), fill=RED)
for i, (what, when) in enumerate(DATECHECK):
    col, row = i % 2, i // 2
    x0 = 30 + col * 490
    y = 956 + row * 17
    d.text((x0, y), "×", font=sb(13), fill=RED)
    d.text((x0 + 16, y), what, font=sr(12), fill=INK)
    ww = d.textlength(what, font=sr(12))
    d.text((x0 + 16 + ww + 6, y), f"— {when}", font=sb(11), fill=GREY)
put_centre(512, 992,
           "Every story here happened or was first reported on Wednesday 25 November 2026. Sources are named on each story.",
           sr(10), GREY)

canvas.save(OUT, "PNG", optimize=True)
print("saved", OUT, os.path.getsize(OUT), "bytes",
      "| stories:", N_STORIES, "| regions:", len(REGIONS),
      "| sources:", len(SOURCES))
