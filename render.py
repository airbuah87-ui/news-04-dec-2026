#!/usr/bin/env python3
"""Render THE WORLD TODAY — Friday 4 December 2026 — as a 1024x1024 PNG.

A newspaper front page drawn from scratch with Pillow (stdlib + PIL only).
Every story is dated 4 December 2026 and was verified against independent
sources the morning of 4 December 2026 (see ../news-04dec-research.md).

Deterministic: fixed palette, fixed fonts (DejaVu, shipped with the OS),
fixed text, no timestamps, no randomness. Running this script twice must
produce byte-identical PNGs.

Usage: python3 render.py [output-path]   (default: entry.png)
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
CONTENT = W - 2 * MARGIN  # 952

PAPER = (246, 241, 229)
INK = (25, 21, 18)
RED = (163, 51, 39)
NAVY = (31, 58, 95)
BLUE = (43, 94, 167)
TEAL = (46, 111, 106)
ORANGE = (217, 123, 41)
GOLD = (201, 162, 39)
GREY = (107, 101, 90)
LIGHT = (232, 226, 210)
DARKPANEL = (34, 48, 74)
UKR_BLUE = (0, 87, 183)
UKR_YELLOW = (255, 215, 0)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SERIF = FONT_DIR + "DejaVuSerif.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x, y, w, color=INK, thickness=1):
    draw.rectangle([x, y, x + w, y + thickness - 1], fill=color)


def kicker(draw, x, y, text, color=RED, size=16):
    draw.text((x, y), text, font=font(SANS_B, size), fill=color)
    return y + size + 8


# ---------------------------------------------------------------- graphics

def draw_flag_panel(draw, x, y, w, h):
    """Kyiv: a Ukrainian flag at half-mast over a dark skyline."""
    draw.rectangle([x, y, x + w, y + h], fill=DARKPANEL)
    # stars / sky dots
    for sx, sy in [(28, 22), (70, 44), (130, 18), (180, 40), (230, 24),
                   (300, 36), (330, 20), (90, 60), (260, 58)]:
        draw.ellipse([x + sx - 2, y + sy - 2, x + sx + 2, y + sy + 2],
                     fill=(200, 205, 220))
    # skyline silhouette
    base = y + h - 46
    for bx, bw, bh in [(0, 52, 44), (56, 40, 70), (100, 62, 52), (166, 44, 84),
                       (214, 58, 58), (276, 46, 76), (326, 42, 50)]:
        draw.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(16, 22, 38))
    # flagpole
    px = x + w - 78
    draw.rectangle([px - 2, y + 18, px + 2, base], fill=(210, 205, 190))
    draw.ellipse([px - 5, y + 12, px + 5, y + 22], fill=GOLD)
    # flag at half-mast: blue over yellow, hanging from the pole's middle
    fy = y + 62
    fw, fh = 74, 30
    draw.rectangle([px - fw, fy, px, fy + fh // 2], fill=UKR_BLUE)
    draw.rectangle([px - fw, fy + fh // 2, px, fy + fh], fill=UKR_YELLOW)
    draw.line([px, y + 18, px, fy], fill=(210, 205, 190), width=1)
    # 13 candles along the bottom: one flame per life mourned
    for i in range(13):
        cx = x + 18 + i * 26
        cy = y + h - 26
        draw.rectangle([cx - 2, cy, cx + 2, cy + 12], fill=(230, 225, 210))
        draw.ellipse([cx - 4, cy - 9, cx + 4, cy + 1], fill=(255, 196, 0))
    draw.rectangle([x, y + h - 46, x + w, y + h - 44], fill=(90, 80, 60))


def draw_rails_panel(draw, x, y, w, h):
    """Italy: railway tracks running into the distance, stopped."""
    draw.rectangle([x, y, x + w, y + h], fill=(238, 232, 216))
    cx = x + w // 2
    # converging rails
    draw.line([x + 18, y + h - 8, cx - 14, y + 10], fill=INK, width=4)
    draw.line([x + w - 18, y + h - 8, cx + 14, y + 10], fill=INK, width=4)
    # sleepers
    for i, t in enumerate([0.12, 0.30, 0.50, 0.70, 0.88]):
        yy = y + 10 + int((h - 18) * t)
        half = int(6 + 52 * t)
        draw.line([cx - half, yy, cx + half, yy], fill=(120, 110, 95), width=5)
    # red stop signal
    draw.ellipse([cx + 26, y + 14, cx + 44, y + 32], fill=RED)
    draw.rectangle([cx + 32, y + 32, cx + 38, y + 52], fill=INK)
    draw.text((x + 8, y + 6), "STOP", font=font(SANS_B, 15), fill=RED)


def draw_chart_panel(draw, x, y, w, h):
    """Bitcoin: Thursday's plunge, Friday's level. Prices in USD."""
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    draw.rectangle([x, y, x + w, y + h], outline=GREY, width=1)
    # gridlines for 55k / 50k
    top, bot = 59507, 50000
    def py(price):
        return y + 14 + int((top - price) / (top - bot) * (h - 34))
    for price, lab in [(55000, "$55k"), (50000, "$50k")]:
        yy = py(price)
        draw.line([x + 34, yy, x + w - 8, yy], fill=(220, 218, 210), width=1)
        draw.text((x + 4, yy - 7), lab, font=font(SANS, 10), fill=GREY)
    pts = [(59507, 0.00), (58900, 0.18), (57800, 0.36), (56100, 0.52),
           (52400, 0.68), (50855, 0.82), (52893, 1.00)]
    coords = []
    for price, t in pts:
        coords.append((x + 34 + int(t * (w - 44)), py(price)))
    draw.line(coords, fill=RED, width=3, joint="curve")
    for cx, cy in coords:
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    draw.text((x + 34, y + 4), "THU -14%", font=font(SANS_B, 11), fill=RED)
    draw.text((x + w - 62, py(52893) - 16), "$52,893", font=font(SANS_B, 12),
              fill=INK)


def draw_spiral_panel(draw, x, y, w, h):
    """Xavier: a cyclone spiral over the Pacific."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 230, 240))
    cx, cy = x + w // 2, y + h // 2 + 4
    for r, col in [(30, BLUE), (24, (70, 130, 190)), (18, (110, 165, 215)),
                   (12, (150, 195, 230))]:
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=20, end=300,
                 fill=col, width=4)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 255, 255))
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=BLUE, width=2)
    draw.text((x + 8, y + 6), "CAT 1", font=font(SANS_B, 15), fill=NAVY)


def draw_sun_panel(draw, x, y, w, h):
    """Sydney: sun and thermometer at 39C."""
    draw.rectangle([x, y, x + w, y + h], fill=(253, 238, 214))
    cx, cy = x + 46, y + h // 2
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        x1 = cx + int(24 * math.cos(a))
        y1 = cy + int(24 * math.sin(a))
        x2 = cx + int(32 * math.cos(a))
        y2 = cy + int(32 * math.sin(a))
        draw.line([x1, y1, x2, y2], fill=ORANGE, width=3)
    draw.ellipse([cx - 19, cy - 19, cx + 19, cy + 19], fill=(255, 176, 32))
    # thermometer
    tx = x + w - 52
    draw.rounded_rectangle([tx, y + 8, tx + 20, y + h - 12], radius=10,
                           fill=(255, 255, 255), outline=INK, width=2)
    draw.ellipse([tx - 5, y + h - 24, tx + 25, y + h - 2], fill=RED,
                 outline=INK, width=2)
    draw.rectangle([tx + 6, y + 20, tx + 14, y + h - 14], fill=RED)


def draw_tag_panel(draw, x, y, w, h):
    """Woolworths: a price tag with a red cross through it."""
    draw.rectangle([x, y, x + w, y + h], fill=(238, 232, 216))
    # tag shape
    tag = [(x + 30, y + 18), (x + w - 24, y + 18), (x + w - 24, y + h - 18),
           (x + 30, y + h - 18), (x + 12, y + h // 2)]
    draw.polygon(tag, fill=(255, 255, 255), outline=INK, width=2)
    draw.ellipse([x + 26, y + h // 2 - 6, x + 38, y + h // 2 + 6],
                 outline=INK, width=2)
    draw.text((x + 52, y + h // 2 - 14), "SALE", font=font(SANS_B, 20),
              fill=INK)
    # red cross over the tag
    draw.line([x + 16, y + 14, x + w - 12, y + h - 12], fill=RED, width=4)
    draw.line([x + w - 12, y + 14, x + 16, y + h - 12], fill=RED, width=4)


def draw_shield_panel(draw, x, y, w, h):
    """Monash IVF: a shield with a broken lock."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    cx = x + w // 2
    shield = [(cx - 52, y + 10), (cx + 52, y + 10), (cx + 52, y + 44),
              (cx, y + h - 8), (cx - 52, y + 44)]
    draw.polygon(shield, fill=NAVY)
    # padlock
    lx, ly = cx - 16, y + 34
    draw.arc([lx, ly - 12, lx + 32, ly + 12], start=180, end=330,
             fill=(255, 255, 255), width=4)
    draw.rectangle([lx, ly, lx + 32, ly + 26], fill=(255, 255, 255))
    draw.ellipse([lx + 12, ly + 8, lx + 20, ly + 16], fill=RED)
    draw.line([lx + 16, ly + 16, lx + 16, ly + 22], fill=RED, width=3)
    draw.text((x + 8, y + h - 22), "BREACH", font=font(SANS_B, 14), fill=RED)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = MARGIN

    # top strip
    d.text((x0, 22), "ONE DAY  •  ONE PAGE  •  THE WORLD IN FULL",
           font=font(SANS_B, 14), fill=GREY)
    right = "EST. 2026 — INDEPENDENT"
    d.text((x0 + CONTENT - d.textlength(right, font=font(SANS_B, 14)), 22),
           right, font=font(SANS_B, 14), fill=GREY)

    # masthead
    title = "THE WORLD TODAY"
    tf = font(SERIF_B, 84)
    d.text(((W - d.textlength(title, font=tf)) / 2, 44), title, font=tf,
           fill=INK)
    rule(d, x0, 140, CONTENT, INK, 4)
    rule(d, x0, 148, CONTENT, INK, 1)

    # dateline
    d.text((x0, 158), "FRIDAY, 4 DECEMBER 2026",
           font=font(SANS_B, 20), fill=INK)
    r2 = "7 STORIES  •  VERIFIED TODAY"
    d.text((x0 + CONTENT - d.textlength(r2, font=font(SANS_B, 20)), 158),
           r2, font=font(SANS_B, 20), fill=RED)
    rule(d, x0, 190, CONTENT, INK, 1)

    # ---- LEAD: Kyiv
    ly = 204
    gx, gw = 620, 368
    gh = 268
    kicker(d, x0, ly, "UKRAINE  —  DAY OF MOURNING")
    d.text((x0, ly + 26), "KYIV FALLS", font=font(SERIF_B, 56), fill=INK)
    d.text((x0, ly + 88), "SILENT", font=font(SERIF_B, 56), fill=INK)
    y = para(d, x0, ly + 152,
             "Flags at half-mast and entertainment banned as the capital "
             "mourns 13 civilians killed in Russian strikes on 2-3 December.",
             font(SERIF, 20), 540, 26)
    para(d, x0, y + 6,
         "A missile hit the Oazis shopping centre in Obolon on Thursday, "
         "killing five. Mayor Vitali Klitschko declared Friday a day of "
         "mourning.",
         font(SANS, 15), 540, 20)
    draw_flag_panel(d, gx, ly, gw, gh)
    d.text((gx, ly + gh + 8), "13 LIVES MOURNED  •  FLAGS AT HALF-MAST",
           font=font(SANS_B, 13), fill=GREY)

    rule(d, x0, 512, CONTENT, INK, 1)

    # ---- ROW 2: Italy + Bitcoin
    ry = 526
    col_w = (CONTENT - 24) // 2  # 464
    # Italy
    kicker(d, x0, ry, "ITALY  —  GENERAL STRIKE")
    d.text((x0, ry + 28), "ITALY STOPS", font=font(SERIF_B, 32), fill=INK)
    d.text((x0, ry + 64), "FOR A DAY", font=font(SERIF_B, 32), fill=INK)
    para(d, x0, ry + 104,
         "Trains halt 21:00 Thu-21:00 Fri; flights stop all day. Unions "
         "demand higher pay and an end to rearmament.",
         font(SANS, 15), 296, 20)
    draw_rails_panel(d, x0 + 312, ry + 28, 152, 148)
    # Bitcoin
    bx = x0 + col_w + 24
    kicker(d, bx, ry, "MARKETS  —  CRYPTO", color=NAVY)
    d.text((bx, ry + 28), "BITCOIN REELS", font=font(SERIF_B, 32), fill=INK)
    d.text((bx, ry + 64), "AFTER ROUT", font=font(SERIF_B, 32), fill=INK)
    para(d, bx, ry + 104,
         "Bitcoin trades near $53,000 on Friday after Thursday's 14% "
         "plunge below $51,000, its lowest since August 2024.",
         font(SANS, 15), 296, 20)
    draw_chart_panel(d, bx + 312, ry + 28, 152, 148)

    rule(d, x0, 712, CONTENT, INK, 1)

    # ---- ROW 3: four quarter stories
    qy = 726
    qw = 226
    gap = 16
    quarters = [
        ("PACIFIC  —  WEATHER", "XAVIER", "RETURNS", TEAL,
         "The cyclone re-forms as Category 1 off Fiji, tracking to "
         "Vanuatu; 100-200mm of rain forecast.",
         draw_spiral_panel),
        ("AUSTRALIA  —  HEAT", "SYDNEY", "SWELTERS", ORANGE,
         "39C in the city, past 40C in the west, as the first big "
         "heatwave brings total fire bans.",
         draw_sun_panel),
        ("AUSTRALIA  —  COURTS", "WOOLWORTHS", "MISLED", RED,
         "The Federal Court rules the supermarket misled shoppers with "
         "discounts off inflated prices.",
         draw_tag_panel),
        ("AUSTRALIA  —  CYBER", "IVF DATA", "STOLEN", NAVY,
         "Monash IVF says a breach exposed patients' health records, IDs "
         "and bank details.",
         draw_shield_panel),
    ]
    for i, (kick, h1, h2, color, body, draw_fn) in enumerate(quarters):
        qx = x0 + i * (qw + gap)
        draw_fn(d, qx, qy, qw, 70)
        kicker(d, qx, qy + 78, kick, color=color, size=13)
        d.text((qx, qy + 104), h1, font=font(SERIF_B, 23), fill=INK)
        d.text((qx, qy + 128), h2, font=font(SERIF_B, 23), fill=INK)
        para(d, qx, qy + 156, body, font(SANS, 13), qw, 16)

    rule(d, x0, 928, CONTENT, INK, 1)

    # ---- footer ticker + sources
    d.text((x0, 940),
           "ALSO TODAY:  US jobs report due  •  Chess: Gukesh–Sindarov, "
           "Game 9 in Geneva  •  Wilson ministry sworn in",
           font=font(SANS_B, 14), fill=INK)
    src = ("SOURCES: REUTERS  •  AP  •  UN NEWS  •  FIJI MET SERVICE  •  "
           "KYIV CITY ADMINISTRATION  —  EVERY STORY VERIFIED 4 DECEMBER 2026")
    d.text(((W - d.textlength(src, font=font(SANS, 12))) / 2, 966), src,
           font=font(SANS, 12), fill=GREY)
    rule(d, x0, 992, CONTENT, INK, 1)
    foot = "THE WORLD TODAY  •  FRIDAY 4 DECEMBER 2026  •  PAGE 1 OF 1"
    d.text(((W - d.textlength(foot, font=font(SANS_B, 12))) / 2, 1000), foot,
           font=font(SANS_B, 12), fill=GREY)

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {W}x{H}")


if __name__ == "__main__":
    main()
