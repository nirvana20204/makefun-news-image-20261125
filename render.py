#!/usr/bin/env python3
"""Build the v3 front page for make.fun: one 1024x1024 image summing up
Wednesday 25 November 2026 in world news.

Newspaper style, dense on purpose, with real scene illustrations: a
serif date masthead, a stats strip, a "day in numbers" band, three
illustrated lead stories, ten illustrated tiles, a dotted world map with
region-coloured pins, a UTC timeline, a stories-by-region bar chart, a
numbered list of the remaining stories, and a date-check box with a
"how sure" legend.

Deterministic: every string, coordinate and colour is fixed. No clock,
no random numbers, no network. Run: python3 render.py -> entry.png.
"""
import glob
import math
import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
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
MAUVE = (150, 90, 130)
SKY = (214, 228, 238)
LAND_DOT = (178, 166, 138)
SEA = (232, 238, 240)

REGION_COLOR = {
    "North America": BLUE, "Middle East": RED, "East Asia": TEAL,
    "Africa": ORANGE, "Europe": PURPLE, "South Asia": BROWN,
    "South America": GREEN, "Oceania": MAUVE,
}
REGION_SHORT = {
    "North America": "N AM", "Middle East": "M EAST", "East Asia": "E ASIA",
    "Africa": "AFRICA", "Europe": "EUROPE", "South Asia": "S ASIA",
    "South America": "S AM", "Oceania": "OCEANIA",
}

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

def load_art(name):
    """Find a generated illustration by short name and return it as RGB."""
    pat = os.path.join(ASSETS, "media-generation-" + name.replace("_", "-") + "-0-*.png")
    hits = glob.glob(pat)
    if not hits:
        raise FileNotFoundError(pat)
    return Image.open(hits[0]).convert("RGB")

def crop_to(im, tw, th, focus=0.5):
    """Crop an image to the target aspect, then resize to (tw, th).

    focus is the vertical centre of the crop window as a fraction of the
    image height (0.5 = middle). Used to keep a subject out of the cut.
    """
    w, h = im.size
    target = tw / th
    if w / h > target:
        nw = int(h * target)
        x0 = (w - nw) // 2
        box = (x0, 0, x0 + nw, h)
    else:
        nh = int(w / target)
        cy = int(focus * h)
        y0 = min(max(cy - nh // 2, 0), h - nh)
        box = (0, y0, w, y0 + nh)
    return im.crop(box).resize((tw, th), Image.LANCZOS)

def paste_art(name, x0, y0, x1, y1, focus=0.5):
    """Paste a generated illustration into a box, cropped to its aspect."""
    im = crop_to(load_art(name), x1 - x0, y1 - y0, focus)
    canvas.paste(im, (x0, y0))

# --------------------------------------------------------------- data
# (number, dateline, sources, accent, headline, sub, status, art, focus)
LEADS = [
    (1, "WASHINGTON, US · TRADE", "REUTERS · AP", RUST,
     "US proposes new tariffs on 14 economies",
     "China faces up to 20% after an 8-month probe; allies warn of "
     "retaliation as markets slide.",
     "REPORTED", "lead_ship", 0.5),
    (2, "RIYADH, SAUDI ARABIA · MIDDLE EAST", "REUTERS · AP", RED,
     "Houthi drone hits Riyadh's tallest tower",
     "11 hurt in the PIF Tower strike; the refinery at Ras Tanura "
     "was also claimed hit.",
     "REPORTED", "lead_tower", 0.38),
    (3, "JIUQUAN, CHINA · SPACE", "XINHUA · REUTERS", BLUE,
     "Shenzhou-24 lifts off with a first for Tiangong",
     "Zeeshan Ali of Pakistan is the first foreigner aboard the "
     "Chinese station.",
     "CONFIRMED", "lead_rocket", 0.5),
]

# (number, dateline, source, accent, headline, status, art, focus)
TILES = [
    (4, "BROOKLYN, US · TECH", "REUTERS", RED,
     "Huawei guilty on 10 counts", "CONFIRMED", "tile_court", 0.55),
    (5, "CAIRO, EGYPT · FIRE", "AP", ORANGE,
     "Tanker fire kills 31 on Cairo ring road", "REPORTED", "tile_tanker", 0.5),
    (6, "DHAKA, BANGLADESH · LABOUR", "AFP", GREEN,
     "Garment pay up 36% to $139", "CONFIRMED", "tile_garment", 0.5),
    (7, "TEHRAN, IRAN · ENERGY", "REUTERS", BROWN,
     "Iran says mines hit two tankers", "CLAIM", "tile_strait", 0.5),
    (8, "SAMARA, RUSSIA · UKRAINE", "REUTERS", BLUE,
     "Drones hit two Samara refineries", "REPORTED", "tile_refinery", 0.5),
    (9, "CARTAGENA, COLOMBIA · RESCUE", "AP", TEAL,
     "Cartagena hostages freed", "REPORTED", "tile_rescue", 0.5),
    (10, "NEW YORK, US · PARADE", "AP", BROWN,
     "Macy's parade postponed", "CONFIRMED", "tile_parade", 0.45),
    (11, "WARSAW, POLAND · DEFENCE", "REUTERS", NAVY,
     "Poland plans border no-fly zone", "REPORTED", "tile_border", 0.45),
    (12, "JERUSALEM, ISRAEL · COURTS", "REUTERS", PURPLE,
     "Judges urge dropping Netanyahu case", "REPORTED", "tile_courthouse", 0.5),
    (13, "SHANGHAI, CHINA · POLITICS", "REUTERS", RED,
     "Shanghai chief Chen Jining probed", "REPORTED", "tile_govt", 0.5),
]

# (number, region, city, source, one-line story) — stories 14..33
REST = [
    (14, "Middle East", "BAGHDAD", "REUTERS", "Iraq court lets troops deploy"),
    (15, "Africa", "DAMAZIN", "REUTERS", "RSF drones kill 19 in Blue Nile"),
    (16, "Middle East", "GAZA", "REUTERS", "Israel kills Hamas security chief"),
    (17, "Middle East", "TEHRAN", "REUTERS", "US tells citizens to leave Iran"),
    (18, "Middle East", "HODEIDAH", "REUTERS", "Coalition strikes Hodeidah port"),
    (19, "Middle East", "HASAKA", "REUTERS", "IS attack kills 2 in Hasaka"),
    (20, "Africa", "NIAMEY", "REUTERS", "Saudi national kidnapped in Niger"),
    (21, "North America", "WASHINGTON", "BEA", "US GDP revised up to 4.3%"),
    (22, "East Asia", "SEOUL", "REUTERS", "Asian stocks tumble; KOSPI -6.2%"),
    (23, "North America", "NEW YORK", "REUTERS", "Nvidia down 3.9% in AI rout"),
    (24, "North America", "NEW YORK", "REUTERS", "Dell posts record AI quarter"),
    (25, "North America", "REDMOND", "REUTERS", "Microsoft declares 'Code Red'"),
    (26, "Europe", "BRUSSELS", "REUTERS", "EU sanctions 15 Russian entities"),
    (27, "Europe", "BERLIN", "REUTERS", "Germany to spend €4bn on Patriots"),
    (28, "Africa", "CAPE TOWN", "REUTERS", "Court ends Ramaphosa case"),
    (29, "Africa", "ABUJA", "REUTERS", "Nigeria holds rate at 23%"),
    (30, "South America", "CARACAS", "REUTERS", "Venezuela signs $400m Shell deal"),
    (31, "Oceania", "HONIARA", "AP", "Solomons sign Australia pact"),
    (32, "Middle East", "NEW YORK", "UN", "UN warns of new Israeli attacks"),
    (33, "North America", "HAVANA", "WHO", "WHO urges end to US fuel blockade"),
]

LEAD_REGIONS = ["North America", "Middle East", "East Asia"]
TILE_REGIONS = ["North America", "Africa", "South Asia", "Middle East",
                "Europe", "South America", "North America", "Europe",
                "Middle East", "East Asia"]
ALL_REGIONS = (LEAD_REGIONS + TILE_REGIONS
               + [r for (_, r, _, _, _) in REST])
N_STORIES = 3 + 10 + len(REST)
REGIONS = Counter(ALL_REGIONS)
SOURCES = sorted({s for (_, _, s, _, _, _, _, _, _) in LEADS}
                 | {s for (_, _, s, _, _, _, _, _) in TILES}
                 | {s for (_, _, _, s, _) in REST})

NUMBERS = [
    ("20%", "TOP RATE ON CHINA"),
    ("14", "ECONOMIES HIT"),
    ("11", "HURT IN RIYADH"),
    ("31", "KILLED IN CAIRO"),
    ("36%", "PAY RISE, DHAKA"),
    ("100", "MACY'S PARADE"),
]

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
d.rectangle([14, 14, 1010, 116], fill=NAVY)
put_spaced(512, 22, "THE WORLD IN ONE DAY", sb(12), AMBER, gap=4)
put_centre(512, 38, "Wednesday 25 November 2026", fb(40), (255, 255, 255))
d.text((512 - d.textlength(
    "Tariffs hit 14 economies, a drone strikes Riyadh's tallest tower, "
    "and Shenzhou-24 carries the first foreigner to Tiangong.",
    font=fbi(13)) / 2, 90),
    "Tariffs hit 14 economies, a drone strikes Riyadh's tallest tower, "
    "and Shenzhou-24 carries the first foreigner to Tiangong.",
    font=fbi(13), fill=(255, 190, 170))

# -------------------------------------------------------------- stats
for x0, label in zip((14, 360, 706),
                     [f"{N_STORIES} STORIES", f"{len(REGIONS)} REGIONS",
                      f"{len(SOURCES)} SOURCES"]):
    d.rectangle([x0, 122, x0 + 300, 146], outline=NAVY, width=2)
    put_centre(x0 + 150, 127, label, sb(15), RED)

# ------------------------------------------- region chips (coloured)
chip_items = sorted(REGIONS.items(), key=lambda kv: -kv[1])
chip_w = []
for region, count in chip_items:
    label = f"{region} {count}"
    chip_w.append(d.textlength(label, font=sb(11)) + 18)
gap = 8
total = sum(chip_w) + gap * (len(chip_w) - 1)
x = 512 - total / 2
for (region, count), w in zip(chip_items, chip_w):
    d.rounded_rectangle([x, 150, x + w, 168], radius=9,
                        fill=REGION_COLOR[region])
    put_centre(x + w / 2, 153, f"{region} {count}", sb(11), (255, 255, 255))
    x += w + gap

# -------------------------------------------- the day in numbers
put_spaced(512, 172, "THE DAY IN NUMBERS", sb(10), GREY, gap=3)
CELL_W = 996 / len(NUMBERS)
for i, (num, cap) in enumerate(NUMBERS):
    cx = 14 + CELL_W * (i + 0.5)
    put_centre(cx, 184, num, sb(24), RED)
    put_centre(cx, 208, cap, sb(9), GREY)

# ------------------------------------------------------------ leads
LEAD_Y, LEAD_H = 220, 220
LEAD_W, LEAD_GAP = 324, 12
for i, (num, dateline, srcs, accent, head, sub, status, art, focus) in enumerate(LEADS):
    x0 = 14 + i * (LEAD_W + LEAD_GAP)
    x1, y0, y1 = x0 + LEAD_W, LEAD_Y, LEAD_Y + LEAD_H
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=NAVY, width=2)
    # generated scene illustration on top
    paste_art(art, x0 + 2, y0 + 2, x1 - 2, y0 + 102, focus)
    # number badge + dateline
    d.ellipse([x0 + 8, y0 + 108, x0 + 30, y0 + 130], fill=RED)
    put_centre(x0 + 19, y0 + 112, str(num), sb(13), (255, 255, 255))
    d.text((x0 + 36, y0 + 112), dateline, font=sb(11), fill=accent)
    # headline, two lines max
    fy = y0 + 132
    for ln in text_wrap(head, fb(20), LEAD_W - 24)[:2]:
        d.text((x0 + 12, fy), ln, font=fb(20), fill=INK)
        fy += 22
    # sub, two lines max
    for ln in text_wrap(sub, sr(12), LEAD_W - 24)[:2]:
        d.text((x0 + 12, fy), ln, font=sr(12), fill=GREY)
        fy += 14
    d.text((x0 + 12, y1 - 14), f"SOURCE: {srcs}", font=sb(10), fill=GREY)
    tag_chip(x1 - 78, y1 - 16, status, TAG_FILL[status])

# ------------------------------------------------------------- tiles
TILE_W, TILE_H, TILE_GAP = 192, 112, 9
TILE_Y0, TILE_Y1 = 448, 566
for i, (num, dateline, src, accent, head, status, art, focus) in enumerate(TILES):
    col, row = i % 5, i // 5
    x0 = 14 + col * (TILE_W + TILE_GAP)
    y0 = TILE_Y0 + row * (TILE_H + 6)
    x1, y1 = x0 + TILE_W, y0 + TILE_H
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=FAINT, width=1)
    # generated scene illustration strip on top
    paste_art(art, x0, y0, x1, y0 + 44, focus)
    # number badge + dateline
    d.ellipse([x0 + 8, y0 + 50, x0 + 24, y0 + 66], fill=accent)
    put_centre(x0 + 16, y0 + 53, str(num), sb(10), (255, 255, 255))
    d.text((x0 + 28, y0 + 53), dateline, font=sb(10), fill=accent)
    # headline, two lines max
    fy = y0 + 68
    for ln in text_wrap(head, sb(13), TILE_W - 16)[:2]:
        d.text((x0 + 8, fy), ln, font=sb(13), fill=INK)
        fy += 15
    d.text((x0 + 8, y1 - 14), src, font=sb(9), fill=GREY)
    tag_chip(x1 - 66, y1 - 15, status, TAG_FILL[status])

# ------------------------------------------------- map + timeline
MAP_X0, MAP_X1 = 14, 470
MAP_Y0, MAP_Y1 = 684, 786
TL_X0, TL_X1 = 478, 1010

d.text((MAP_X0, MAP_Y0 + 2), "WHERE IT HAPPENED — PINS 1–13", font=sb(12), fill=NAVY)
d.text((MAP_X0 + 268, MAP_Y0 + 2), "(4 AND 10 SHARE NEW YORK)", font=sr(10), fill=GREY)
d.text((TL_X0, MAP_Y0 + 2), "THE DAY IN UTC", font=sb(12), fill=NAVY)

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
    y = MAP_Y0 + 20 + (78 - lat) / 136.0 * (MAP_Y1 - MAP_Y0 - 20)
    return (x, y)

def inside(lon, lat, poly):
    """Ray-casting point-in-polygon test."""
    inside_flag = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xin = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xin:
                inside_flag = not inside_flag
        j = i
    return inside_flag

# dotted land: sample a grid, draw a dot wherever it falls on land
d.rectangle([MAP_X0, MAP_Y0 + 18, MAP_X1, MAP_Y1], fill=SEA, outline=FAINT, width=1)
lon = -168
while lon <= 172:
    lat = -54
    while lat <= 78:
        if any(inside(lon, lat, poly) for poly in CONTINENTS):
            px, py = project(lon, lat)
            d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=LAND_DOT)
        lat += 3
    lon += 4

# pins, coloured by the story's region
PIN_REGIONS = {"1": "North America", "2": "Middle East", "3": "East Asia",
               "4·10": "North America", "5": "Africa", "6": "South Asia",
               "7": "Middle East", "8": "Europe", "9": "South America",
               "11": "Europe", "12": "Middle East", "13": "East Asia"}
PINS = [("1", -95, 38), ("2", 47, 25), ("3", 100, 40), ("4·10", -74, 41),
        ("5", 31, 30), ("6", 90, 24), ("7", 56, 26), ("8", 50, 53),
        ("9", -75, 10), ("11", 19, 52), ("12", 35, 32), ("13", 121, 31)]
for label, lon, lat in PINS:
    px, py = project(lon, lat)
    col = REGION_COLOR[PIN_REGIONS[label]]
    if len(label) > 2:
        d.ellipse([px - 13, py - 7, px + 13, py + 7], fill=col,
                  outline=(255, 255, 255), width=1)
        put_centre(px, py - 6, label, sb(8), (255, 255, 255))
    else:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col,
                  outline=(255, 255, 255), width=1)
        put_centre(px, py - 6, label, sb(9), (255, 255, 255))

# timeline rows
ty = MAP_Y0 + 20
for t, what in TIMELINE:
    d.text((TL_X0, ty), t, font=sb(12), fill=NAVY)
    d.text((TL_X0 + 52, ty), what, font=sr(12), fill=INK)
    ty += 13

# ---------------------------------------------- stories by region
BAR_Y0, BAR_Y1 = 792, 834
d.text((14, BAR_Y0 + 6), "STORIES BY REGION", font=sb(10), fill=NAVY)
bar_items = sorted(REGIONS.items(), key=lambda kv: -kv[1])
COL_W = (1010 - 210) / len(bar_items)
for i, (region, count) in enumerate(bar_items):
    cx = 210 + COL_W * (i + 0.5)
    put_centre(cx, BAR_Y0 + 2, str(count), sb(9),
               REGION_COLOR[region])
    hgt = 3 + count * 2
    d.rectangle([cx - 13, BAR_Y1 - 10 - hgt, cx + 13, BAR_Y1 - 10],
                fill=REGION_COLOR[region])
    put_centre(cx, BAR_Y1 - 8, REGION_SHORT[region], sb(8), GREY)
d.line([200, BAR_Y1 - 10, 1010, BAR_Y1 - 10], fill=FAINT, width=1)

# ------------------------------------------------------- the list
d.text((14, 840), "AND ALSO — STORIES 14–33", font=sb(13), fill=NAVY)
LIST_COLS = [14, 348, 682]
ly = 858
overflow = []
for i, (num, region, city, src, text) in enumerate(REST):
    col, row = i // 7, i % 7
    x0 = LIST_COLS[col]
    y = ly + row * 14
    d.text((x0, y), f"{num}.", font=sb(10), fill=RED)
    d.text((x0 + 22, y), city, font=sb(10), fill=INK)
    cw = d.textlength(city, font=sb(10))
    d.text((x0 + 22 + cw + 4, y), "— " + text, font=sr(10), fill=INK)
    tw = d.textlength("— " + text, font=sr(10))
    d.text((x0 + 22 + cw + 4 + tw + 4, y), "— " + src, font=sb(9), fill=GREY)
    total_w = 22 + cw + 4 + tw + 4 + d.textlength("— " + src, font=sb(9))
    if total_w > 318:
        overflow.append((num, round(total_w)))

# ------------------------------------------------------ date check
d.rectangle([14, 958, 1010, 1012], outline=RED, width=2)
d.text((24, 962), "DATE CHECK — THESE ARE NOT 25 NOVEMBER", font=sb(12), fill=RED)
for i, (what, when) in enumerate(DATECHECK):
    col, row = i % 2, i // 2
    x0 = 30 + col * 490
    y = 976 + row * 12
    d.text((x0, y), "×", font=sb(13), fill=RED)
    d.text((x0 + 16, y), what, font=sr(11), fill=INK)
    ww = d.textlength(what, font=sr(11))
    d.text((x0 + 16 + ww + 6, y), f"— {when}", font=sb(10), fill=GREY)
d.text((24, 1000),
       "HOW SURE:  OFFICIAL = government or institution  ·  REPORTED = wire or two sources  ·  "
       "CLAIM = one side's claim  ·  ONGOING = still unfolding",
       font=sr(9), fill=GREY)

canvas.save(OUT, "PNG", optimize=True)
print("saved", OUT, os.path.getsize(OUT), "bytes",
      "| stories:", N_STORIES, "| regions:", len(REGIONS),
      "| sources:", len(SOURCES), "| list overflow:", overflow)
