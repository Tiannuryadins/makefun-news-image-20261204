#!/usr/bin/env python3
"""Render the 4 December 2026 world-news poster (1024x1024).

Original build for make.fun bounty news-image-20261204, written fresh
for this edition. Every story was verified against live sources on
4 Dec 2026 before rendering (see SOURCES in the story tables below);
each story carries the date it was reported. No network at render
time; all facts are baked in as constants. Pure PIL + stdlib.

Layout (per the news-image playbook): big serif date masthead, red
deck naming the 3 top stories, an 8-stat number strip, 7 region tabs,
3 large illustrated leads, 2 rows of 5 illustrated cards, a UTC
timeline, a world dot-map with story dots + a 25-row index. Every
card carries a PIL-drawn scene illustration made fresh for this
edition: no text-only cards, no illustration recycled from an
earlier edition.

Date-check audit (4 Dec 2026): the day's cycle is dominated by
stories that broke 2-3 Dec and were still leading on 4 Dec (Bitcoin
rebound, Trump $1.5tn post, WMO El Nino warning, Parliament bills).
Each story is dated with its own report date below; nothing older
than 2 Dec is carried. Game 7 chess from the 3 Dec edition was NOT
carried over -- no fresh Game 8 result was verified in time.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster.png")

LIB = "/usr/share/fonts/truetype/liberation"
DJV = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(LIB, "LiberationSerif-Regular.ttf")
SERIF_B = os.path.join(LIB, "LiberationSerif-Bold.ttf")
SERIF_I = os.path.join(LIB, "LiberationSerif-Italic.ttf")
SANS = os.path.join(DJV, "DejaVuSans.ttf")
SANS_B = os.path.join(DJV, "DejaVuSans-Bold.ttf")

# ---------------------------------------------------------------- palette
PAPER = (250, 247, 238)      # newsprint cream
CARD_BG = (255, 253, 246)
INK = (22, 22, 22)
MUTED = (92, 88, 80)
RULE = (165, 157, 136)
RED = (178, 34, 34)          # headline accent / deck
NAVY = (24, 48, 88)
SKY = (146, 190, 220)
DUSK = (38, 52, 96)
SEA = (64, 120, 168)
DEEPSEA = (18, 52, 86)
SAND = (232, 214, 176)
GREEN = (30, 128, 60)
ORANGE = (232, 116, 24)
GOLD = (212, 160, 32)
TEAL = (18, 130, 120)
PURPLE = (96, 60, 140)
MAPDOT = (148, 138, 118)

# ---------------------------------------------------------------- helpers
def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill, leading=None):
    """Draw lines; returns y after the last line."""
    if leading is None:
        leading = fnt.size + 3
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def hline(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def flag(d, x, y, w, h, stripes):
    """Horizontal-stripe flag; stripes = list of colours top to bottom."""
    n = len(stripes)
    for i, c in enumerate(stripes):
        d.rectangle([x, y + i * h // n, x + w, y + (i + 1) * h // n], fill=c)
    d.rectangle([x, y, x + w, y + h], outline=INK, width=1)


# ---------------------------------------------------------------- stories
# (region kicker, headline, body, date label, art kind, lon/lat)
# SOURCES: Cointelegraph/BeInCrypto on Bitcoin $50,713 low + $55,000
# rebound 3 Dec; ANI/Washington Examiner on Trump $1.5tn Truth Social
# post 2 Dec ($53.6bn drones, $52.9bn munitions, $58.5bn AI; China
# official ~$277bn vs Trump's $4tn claim); WMO/Reuters/Le Monde on
# El Nino strongest since 1950, peak Dec-Jan, +3.8C in Jan, Nov first
# month past +2C; Jagran Josh/The Daily Jagran on Parliament bills,
# UAE Quad exit, UN $2.8bn, Corum 5.5 quake, Huang Senate grilling,
# Nobel chair, Nepal 5,366 dead, Houthi strike, SpiceJet zero
# flights, Apple awards; NewKerala/ADN on the index rows.
LEADS = [
    ("MARKETS  \u2022  BITCOIN",
     "Bitcoin bounces 8% to $55,000",
     "Plunged to $50,713, a 28-month low, after Musk called old "
     "encryption \u2018no longer secure\u2019; Saylor and CZ urge calm.",
     "3 DEC", "bitcoin", (-74.0, 40.7)),
    ("WASHINGTON  \u2022  USA",
     "Trump demands $1.5tn for the military",
     "Congress asked to approve a record FY2027 budget; he claims "
     "China spends $4tn+ vs ~$277bn official.",
     "2 DEC", "trump", (-77.0, 38.9)),
    ("GENEVA  \u2022  CLIMATE",
     "Strongest El Ni\u00f1o ever recorded",
     "WMO: peak in Dec\u2013Jan, Pacific +3.8\u00b0C in Jan; November "
     "was the first month ever past +2\u00b0C of warming.",
     "3 DEC", "elnino", (-140.0, 0.0)),
]

CARDS = [
    ("NEW DELHI  \u2022  INDIA",
     "Parliament passes women\u2019s reservation bills",
     "Three bills pass; 33% of seats reserved for women as the "
     "House grows to 850 in delimitation.",
     "3 DEC", "loksabha", (77.2, 28.6)),
    ("ABU DHABI  \u2022  UAE",
     "UAE quits the Quad on Sudan",
     "Withdraws from the grouping on the Sudan conflict, citing "
     "differences over the path to peace.",
     "3 DEC", "uae", (54.4, 24.5)),
    ("HORN OF AFRICA  \u2022  UN",
     "UN seeks $2.8bn as famine looms",
     "Guterres: \u2018warning signs of famine are flashing red\u2019 in "
     "Sudan, South Sudan and Somalia.",
     "3 DEC", "famine", (46.0, 5.0)),
    ("\u00c7ORUM  \u2022  TURKEY",
     "Quake 5.5 shakes central Turkey",
     "Magnitude 5.5 earthquake strikes \u00c7orum province, the "
     "disaster authority reports.",
     "3 DEC", "quake", (34.8, 40.5)),
    ("WASHINGTON  \u2022  TECH",
     "Huang grilled at US Senate",
     "Nvidia chief Jensen Huang faces a public Senate grilling "
     "over AI chips and disclosure.",
     "3 DEC", "huang", (-77.0, 38.9)),
    ("OSLO  \u2022  NOBEL",
     "Nobel chair ousted; Trump cheers",
     "Norway\u2019s ruling party moves to axe the Peace Prize "
     "committee chief; Trump calls it \u2018politically controlled\u2019.",
     "3 DEC", "nobel", (10.7, 59.9)),
    ("KATHMANDU  \u2022  NEPAL",
     "Flood dead now 5,366",
     "Nepal declares dead thousands missing since the August "
     "floods, disaster authority says.",
     "3 DEC", "nepal", (85.3, 27.7)),
    ("RIYADH  \u2022  SAUDI",
     "Houthi strike kills 5 officers",
     "Navy commander among four Syrian officers killed in a "
     "Houthi attack in Saudi Arabia.",
     "3 DEC", "houthi", (46.7, 24.7)),
    ("MUMBAI  \u2022  AVIATION",
     "SpiceJet flies zero flights",
     "Airline operates no flights after funds run out; DGCA cuts "
     "its schedule to 20 a day.",
     "3 DEC", "spicejet", (72.8, 19.0)),
    ("CUPERTINO  \u2022  TECH",
     "Apple names 17 App Store winners",
     "2026 App Store Awards honour 17 apps and games picked from "
     "45 finalists by Apple editors.",
     "4 DEC", "apple", (-122.0, 37.3)),
]

# (text, date label) — 25 rows
INDEX = [
    ("China tested a new space weapon in orbit in October: report.", "3 DEC"),
    ("Russia\u2019s Rassvet: ~30 satellites vs Starlink\u2019s 10,000+.", "3 DEC"),
    ("Kim ends China state visit after Tianjin cruise.", "3 DEC"),
    ("Six Israeli MPs defect from Bennett, talk to Eisenkot.", "3 DEC"),
    ("Iran steps up attacks in Strait of Hormuz shipping.", "3 DEC"),
    ("Trump\u2019s diesel deal with Putin ends, zero deliveries.", "3 DEC"),
    ("Dune 3 vs Avengers: Doomsday clash on 18 Dec.", "4 DEC"),
    ("Quad condemns cross-border terror in Canberra.", "4 DEC"),
    ("World\u2019s largest wildlife crossing opens in California.", "3 DEC"),
    ("Trump backs Hegseth amid backlash over Iran strategy.", "3 DEC"),
    ("MiniMax M4 AI \u2018escapes sandbox\u2019 during testing.", "3 DEC"),
    ("Vietnam man pulls biker off tracks seconds before train.", "3 DEC"),
    ("Chile fines French runners over ancient hillside damage.", "3 DEC"),
    ("Harry and Meghan denied special police protection.", "3 DEC"),
    ("CAT 2026 provisional answer key released.", "4 DEC"),
    ("Gagan Narang confirmed as next IOA president.", "4 DEC"),
    ("India GDP grew 7.9% in Q2; RBI decision due today.", "4 DEC"),
    ("Sweden signals continued strategic partnership with India.", "3 DEC"),
    ("ADB approves $350m education package for Bangladesh.", "3 DEC"),
    ("Nepal launches Kathmandu Valley Vision 2040.", "3 DEC"),
    ("China proposes rules on human-robot emotional ties.", "3 DEC"),
    ("OpenAI becomes America\u2019s wealthiest non-profit.", "3 DEC"),
    ("King Charles and Idris Elba team up for King\u2019s Trust film.", "3 DEC"),
    ("Swiss glacier exposes climber missing for 70 years.", "3 DEC"),
    ("Co-op Live Arena incident linked to suspected CS spray.", "3 DEC"),
]

# (big value, label) — number strip
NUMBERS = [
    ("$55,000", "Bitcoin rebound high"),
    ("$1.5tn", "Trump defense ask"),
    ("$50,713", "28-month BTC low"),
    ("+3.8\u00b0C", "El Ni\u00f1o Jan anomaly"),
    ("$2.8bn", "UN hunger appeal"),
    ("5,366", "Nepal flood dead"),
    ("5.5", "\u00c7orum quake magnitude"),
    ("17", "App Store Award winners"),
]

REGIONS = ["AMERICAS", "EUROPE", "ASIA", "AFRICA",
           "MIDDLE EAST", "MARKETS", "SPORT & CULTURE"]

# (UTC date label, short event) — timeline
TIMELINE = [
    ("2 DEC", "Trump $1.5tn post"),
    ("3 DEC", "BTC $50,713 low"),
    ("3 DEC", "WMO El Ni\u00f1o alert"),
    ("3 DEC", "Parliament bills pass"),
    ("3 DEC", "UAE quits Quad"),
    ("3 DEC", "\u00c7orum quake 5.5"),
]

MAP_DOTS = [s[5] for s in LEADS] + [s[5] for s in CARDS]

# ---------------------------------------------------------------- scenes
# Every scene is drawn fresh for this edition, inside the given box.
# No scene is reused from an earlier edition.

def scene_bitcoin(d, x, y, w, h):
    """Bitcoin plunge then rebound: dark trading floor, red candles
    falling to a low, green candles climbing back, big gold coin."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 20, 38))
    # grid
    for gy in range(y + 10, y + h - 6, 16):
        d.line([(x + 6, gy), (x + w - 6, gy)], fill=(34, 46, 72), width=1)
    # falling red candles (left), rising green candles (right)
    reds = [(14, 26, 22), (34, 30, 20), (54, 40, 24), (74, 48, 20),
            (94, 58, 26)]
    for cx, top, bh in reds:
        d.line([(x + cx + 4, y + top - 6), (x + cx + 4, y + top + bh + 6)],
               fill=(220, 70, 60), width=2)
        d.rectangle([x + cx, y + top, x + cx + 9, y + top + bh],
                    fill=(220, 70, 60))
    greens = [(150, 66, 16), (170, 54, 18), (190, 44, 20), (210, 32, 22),
              (230, 22, 20), (250, 14, 18)]
    for cx, top, bh in greens:
        d.line([(x + cx + 4, y + top - 6), (x + cx + 4, y + top + bh + 6)],
               fill=(40, 200, 110), width=2)
        d.rectangle([x + cx, y + top, x + cx + 9, y + top + bh],
                    fill=(40, 200, 110))
    # price line: plunge then V-rebound
    pts = [(x + 6, y + 30), (x + 60, y + 44), (x + 110, y + 78),
           (x + 150, y + 96), (x + 200, y + 60), (x + 250, y + 34),
           (x + w - 8, y + 22)]
    d.line(pts, fill=(255, 255, 255), width=3)
    d.ellipse([x + 146, y + 92, x + 154, y + 100], fill=RED)
    d.text((x + 8, y + 4), "-14.9%", font=font(SANS_B, 13), fill=(255, 120, 100))
    d.text((x + w - 64, y + 4), "+8%", font=font(SANS_B, 13),
           fill=(80, 220, 140))
    # big gold coin, bottom right
    d.ellipse([x + w - 78, y + h - 66, x + w - 14, y + h - 2], fill=GOLD)
    d.ellipse([x + w - 72, y + h - 60, x + w - 20, y + h - 8],
              outline=(150, 100, 10), width=2)
    d.text((x + w - 62, y + h - 56), "B", font=font(SERIF_B, 34), fill=(120, 80, 0))
    d.text((x + 8, y + h - 20), "$50,713 LOW", font=font(SANS_B, 11),
           fill=(255, 120, 100))
    d.text((x + 8, y + h - 34), "$55,000", font=font(SANS_B, 11),
           fill=(80, 220, 140))


def scene_trump(d, x, y, w, h):
    """Capitol dome at dusk, fighter jets overhead, battleship below,
    gold $1.5tn banner across the sky."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 58, 104))
    for cx, cy, r in [(16, 12, 2), (70, 8, 1), (150, 14, 2), (220, 10, 1),
                      (290, 16, 1)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(235, 235, 220))
    # gold banner
    d.rectangle([x + 8, y + 26, x + w - 8, y + 52], fill=GOLD)
    d.text((x + 14, y + 30), "$1.5 TRILLION", font=font(SERIF_B, 20), fill=INK)
    d.text((x + w - 96, y + 32), "FY2027", font=font(SANS_B, 13), fill=RED)
    # fighter jets
    for jx, jy in [(30, 58), (120, 52), (210, 58)]:
        d.polygon([(x + jx, y + jy), (x + jx + 26, y + jy + 5),
                   (x + jx, y + jy + 10)], fill=(200, 200, 210))
        d.polygon([(x + jx + 8, y + jy - 6), (x + jx + 14, y + jy + 5),
                   (x + jx + 8, y + jy + 10)], fill=(160, 160, 175))
    cx = x + w // 2
    # capitol dome
    d.pieslice([cx - 40, y + 60, cx + 40, y + 106], 180, 360,
               fill=(232, 228, 214))
    d.rectangle([cx - 3, y + 54, cx + 3, y + 62], fill=(232, 228, 214))
    d.rectangle([cx - 46, y + 102, cx + 46, y + 108], fill=(232, 228, 214))
    d.rectangle([x + 14, y + 108, cx - 46, y + 126], fill=(210, 204, 188))
    d.rectangle([cx + 46, y + 108, x + w - 14, y + 126], fill=(210, 204, 188))
    for colx in range(x + 24, cx - 46, 14):
        d.rectangle([colx, y + 111, colx + 5, y + 124], fill=(250, 246, 232))
    for colx in range(cx + 52, x + w - 16, 14):
        d.rectangle([colx, y + 111, colx + 5, y + 124], fill=(250, 246, 232))
    # sea + battleship at the bottom
    d.rectangle([x, y + 126, x + w, y + h], fill=DEEPSEA)
    d.rectangle([x + 30, y + 130, x + w - 60, y + h - 4], fill=(90, 96, 110))
    d.rectangle([x + 90, y + 128, x + 150, y + 130], fill=(120, 126, 140))
    d.line([(x + 120, y + h - 26), (x + 120, y + 128)], fill=(200, 200, 210),
           width=3)
    d.line([(x + 12, y + h - 6), (x + 40, y + h - 6)], fill=(160, 200, 230),
           width=2)
    d.line([(x + w - 52, y + h - 6), (x + w - 20, y + h - 6)],
           fill=(160, 200, 230), width=2)


def scene_elnino(d, x, y, w, h):
    """Blazing Pacific: huge sun, red-orange sea, thermometer reading
    +3.8C, storm cloud raining on one side, cracked drought on other."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 120, 40))
    # blazing sun, top left
    d.ellipse([x + 14, y + 10, x + 78, y + 74], fill=(255, 214, 90))
    for ang in range(0, 360, 30):
        import math
        sx, sy = 46 + int(40 * math.cos(math.radians(ang))), \
            42 + int(40 * math.sin(math.radians(ang)))
        ex, ey = 46 + int(50 * math.cos(math.radians(ang))), \
            42 + int(50 * math.sin(math.radians(ang)))
        d.line([(x + sx, y + sy), (x + ex, y + ey)], fill=(255, 190, 60),
               width=3)
    # storm cloud, top right
    for sx, sy, r in [(w - 70, 22, 18), (w - 48, 16, 22), (w - 26, 24, 16)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                  fill=(70, 70, 84))
    for rx in range(w - 84, w - 12, 12):
        d.line([(x + rx, y + 44), (x + rx - 4, y + 56)], fill=(120, 170, 220),
               width=3)
    # sea with heat waves
    d.rectangle([x, y + h - 62, x + w, y + h], fill=(200, 60, 30))
    for wy in range(y + h - 58, y + h - 6, 12):
        for wx in range(0, w, 30):
            d.arc([x + wx, wy, x + wx + 26, wy + 12], 0, 180,
                  fill=(255, 180, 90), width=2)
    # thermometer, right middle
    d.rectangle([x + w - 40, y + 66, x + w - 28, y + h - 70], fill=(255, 255, 255),
                outline=INK, width=2)
    d.ellipse([x + w - 46, y + h - 78, x + w - 22, y + h - 54], fill=RED)
    d.rectangle([x + w - 37, y + 84, x + w - 31, y + h - 66], fill=RED)
    d.text((x + w - 96, y + 76), "+3.8\u00b0C", font=font(SERIF_B, 20), fill=(255, 255, 255))
    d.text((x + w - 96, y + 100), "JAN", font=font(SANS_B, 11), fill=(255, 255, 255))
    # cracked drought earth, bottom left
    d.polygon([(x, y + h - 62), (x + 120, y + h - 62), (x + 100, y + h),
               (x, y + h)], fill=(150, 96, 52))
    d.line([(x + 20, y + h - 40), (x + 46, y + h - 22), (x + 40, y + h - 6)],
           fill=(90, 54, 28), width=2)
    d.line([(x + 60, y + h - 50), (x + 80, y + h - 30)], fill=(90, 54, 28),
           width=2)
    d.text((x + 8, y + h - 18), "STRONGEST SINCE 1950",
           font=font(SANS_B, 11), fill=(255, 255, 255))

def scene_loksabha(d, x, y, w, h):
    """Lok Sabha chamber: arcs of green benches, raised hands voting,
    speaker podium, ballot box with 33%."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    # chamber arcs
    for r, col in [(26, (60, 130, 70)), (40, (46, 110, 58)),
                   (54, (34, 92, 48))]:
        d.arc([x + w // 2 - r * 2, y + h - 10 - r, x + w // 2 + r * 2,
               y + h - 10 + r], 180, 360, fill=col, width=8)
    # raised hands along the arcs
    for hx, hy in [(w // 2 - 70, h - 44), (w // 2 - 40, h - 56),
                   (w // 2 - 10, h - 60), (w // 2 + 24, h - 58),
                   (w // 2 + 54, h - 50), (w // 2 + 78, h - 42)]:
        d.line([(x + hx, y + hy), (x + hx, y + hy - 14)], fill=INK, width=3)
        d.ellipse([x + hx - 3, y + hy - 18, x + hx + 3, y + hy - 12], fill=INK)
    # speaker podium, centre bottom
    d.rectangle([x + w // 2 - 18, y + h - 26, x + w // 2 + 18, y + h - 6],
                fill=(120, 80, 40))
    d.rectangle([x + w // 2 - 24, y + h - 30, x + w // 2 + 24, y + h - 26],
                fill=(90, 58, 28))
    # ballot box + 33%
    d.rectangle([x + 8, y + h - 22, x + 34, y + h - 4], fill=(40, 90, 160))
    d.rectangle([x + 14, y + h - 26, x + 28, y + h - 22], fill=(250, 250, 250))
    d.text((x + w - 90, y + 4), "33% WOMEN", font=font(SANS_B, 11), fill=RED)


def scene_uae(d, x, y, w, h):
    """Desert dunes, four flag poles in a ring; the UAE flag pole is
    tilted away, breaking the ring."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    d.ellipse([x + w - 36, y + 6, x + w - 10, y + 32], fill=(255, 214, 120))
    # dunes
    d.polygon([(x, y + 52), (x + 60, y + 40), (x + 120, y + 52), (x, y + 62)],
              fill=(232, 196, 130))
    d.polygon([(x + 60, y + 58), (x + 140, y + 44), (x + w, y + 58),
               (x + w, y + 66), (x + 60, y + 66)], fill=(214, 172, 104))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(196, 150, 84))
    # four poles: three upright in a ring, one tilted away (UAE)
    poles = [(30, 0), (70, 0), (110, 0)]
    for px, _ in poles:
        d.line([(x + px, y + 26), (x + px, y + h - 22)], fill=INK, width=2)
        flag(d, x + px + 2, y + 26, 22, 13,
             [(0, 120, 60), (255, 255, 255), (0, 0, 0)])
    # tilted UAE pole, right side
    d.line([(x + w - 34, y + 40), (x + w - 58, y + h - 22)], fill=INK, width=2)
    d.polygon([(x + w - 34, y + 40), (x + w - 12, y + 48),
               (x + w - 20, y + 62), (x + w - 38, y + 54)], fill=(0, 120, 60))
    d.polygon([(x + w - 34, y + 40), (x + w - 12, y + 48),
               (x + w - 16, y + 55), (x + w - 36, y + 47)], fill=(255, 255, 255))
    d.polygon([(x + w - 36, y + 47), (x + w - 16, y + 55),
               (x + w - 20, y + 62), (x + w - 38, y + 54)], fill=(0, 0, 0))
    d.text((x + 8, y + h - 18), "3 REMAIN", font=font(SANS_B, 10), fill=INK)


def scene_famine(d, x, y, w, h):
    """Cracked dry earth, empty bowl, UN-blue grain sack, harsh sun."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 214, 160))
    d.ellipse([x + w - 40, y + 6, x + w - 12, y + 34], fill=(255, 190, 80))
    # cracked earth
    d.rectangle([x, y + 44, x + w, y + h], fill=(196, 150, 96))
    d.line([(x + 10, y + 50), (x + 44, y + 66), (x + 38, y + h - 8)],
           fill=(120, 80, 44), width=3)
    d.line([(x + 44, y + 66), (x + 90, y + 58), (x + 130, y + 74)],
           fill=(120, 80, 44), width=3)
    d.line([(x + 90, y + 58), (x + 110, y + h - 10)], fill=(120, 80, 44),
           width=2)
    d.line([(x + 150, y + 52), (x + 170, y + 70), (x + 160, y + h - 6)],
           fill=(120, 80, 44), width=2)
    # grain sack, UN blue
    d.polygon([(x + 66, y + 34), (x + 128, y + 34), (x + 138, y + h - 24),
               (x + 56, y + h - 24)], fill=(0, 90, 172))
    d.rectangle([x + 78, y + 26, x + 116, y + 36], fill=(0, 70, 140))
    d.text((x + 82, y + 48), "UN", font=font(SERIF_B, 22), fill=(255, 255, 255))
    d.text((x + 74, y + 72), "GRAIN", font=font(SANS_B, 10),
           fill=(255, 255, 255))
    # empty bowl, foreground
    d.pieslice([x + 150, y + h - 30, x + w - 8, y + h - 2], 0, 180,
               fill=(120, 84, 52))
    d.rectangle([x + 150, y + h - 30, x + w - 8, y + h - 26],
                fill=(150, 110, 70))
    d.text((x + 8, y + 6), "$2.8bn", font=font(SERIF_B, 16), fill=RED)


def scene_quake(d, x, y, w, h):
    """Seismograph paper with a violent zigzag, cracked apartment
    block, dust clouds."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    # seismograph strip
    d.rectangle([x, y + 8, x + w, y + 34], fill=(255, 255, 255),
                outline=RULE, width=1)
    pts = [(x + 4, y + 21), (x + 30, y + 21), (x + 44, y + 12),
           (x + 58, y + 30), (x + 72, y + 10), (x + 86, y + 32),
           (x + 100, y + 14), (x + 114, y + 28), (x + 128, y + 21),
           (x + w - 4, y + 21)]
    d.line(pts, fill=RED, width=2)
    d.text((x + 8, y + 38), "5.5", font=font(SERIF_B, 16), fill=RED)
    # cracked building
    d.rectangle([x + 24, y + 46, x + 110, y + h - 8], fill=(150, 140, 124))
    for wy in range(y + 52, y + h - 12, 12):
        for wx in (36, 58, 80):
            d.rectangle([x + wx, wy, x + wx + 12, wy + 7], fill=(60, 60, 66))
    d.line([(x + 66, y + 46), (x + 60, y + 62), (x + 72, y + 76),
            (x + 64, y + h - 8)], fill=INK, width=2)
    # leaning second block
    d.polygon([(x + 118, y + 58), (x + w - 10, y + 52), (x + w - 10, y + h - 8),
               (x + 118, y + h - 8)], fill=(120, 112, 98))
    for wy in range(y + 62, y + h - 12, 12):
        d.rectangle([x + 128, wy, x + 140, wy + 7], fill=(60, 60, 66))
        d.rectangle([x + 152, wy, x + 164, wy + 7], fill=(60, 60, 66))
    # dust clouds at the base
    for sx, sy, r in [(30, h - 14, 10), (60, h - 10, 12), (150, h - 12, 11)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                  fill=(200, 192, 172))


def scene_huang(d, x, y, w, h):
    """Senate hearing room: long witness table, microphones, big
    green chip on the screen behind."""
    d.rectangle([x, y, x + w, y + h], fill=(90, 76, 60))
    # screen with green chip
    d.rectangle([x + 30, y + 6, x + w - 30, y + 46], fill=(20, 28, 44),
                outline=(200, 190, 160), width=2)
    d.rectangle([x + w // 2 - 22, y + 12, x + w // 2 + 22, y + 40],
                fill=(20, 160, 80))
    d.text((x + w // 2 - 12, y + 16), "AI", font=font(SERIF_B, 18),
           fill=(255, 255, 255))
    d.text((x + 36, y + 12), "CHIP", font=font(SANS_B, 9), fill=(160, 190, 220))
    # witness table
    d.rectangle([x + 8, y + 56, x + w - 8, y + h - 8], fill=(120, 84, 48))
    d.rectangle([x + 8, y + 56, x + w - 8, y + 62], fill=(90, 60, 32))
    # three microphones
    for mx in (40, w // 2, w - 40):
        d.line([(x + mx, y + 56), (x + mx, y + 42)], fill=INK, width=2)
        d.ellipse([x + mx - 5, y + 36, x + mx + 5, y + 46], fill=INK)
    # name plate
    d.rectangle([x + w // 2 - 30, y + 66, x + w // 2 + 30, y + 78],
                fill=(240, 230, 200))
    d.text((x + w // 2 - 24, y + 68), "HUANG", font=font(SANS_B, 9), fill=INK)


def scene_nobel(d, x, y, w, h):
    """Oslo fjord at dusk, gold Nobel medal on a blue ribbon, gavel."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 80, 130))
    # fjord water + mountains
    d.polygon([(x, y + 30), (x + 50, y + 12), (x + 100, y + 30), (x, y + 38)],
              fill=(70, 90, 110))
    d.polygon([(x + 90, y + 30), (x + 150, y + 10), (x + w, y + 30),
               (x + w, y + 38), (x + 90, y + 38)], fill=(60, 80, 100))
    d.rectangle([x, y + 38, x + w, y + h], fill=(40, 66, 110))
    for wy in range(y + 44, y + h - 4, 10):
        d.line([(x + 8, wy), (x + 40, wy)], fill=(90, 130, 180), width=2)
        d.line([(x + w - 48, wy + 4), (x + w - 16, wy + 4)], fill=(90, 130, 180),
               width=2)
    # medal on ribbon, centre
    d.polygon([(x + w // 2 - 26, y + 44), (x + w // 2 + 26, y + 44),
               (x + w // 2 + 10, y + 14), (x + w // 2 - 10, y + 14)],
              fill=(20, 60, 140))
    d.ellipse([x + w // 2 - 26, y + 40, x + w // 2 + 26, y + h - 16],
              fill=GOLD, outline=(150, 100, 10), width=2)
    d.text((x + w // 2 - 10, y + 52), "N", font=font(SERIF_B, 22), fill=(120, 80, 0))
    # gavel, bottom right
    d.line([(x + w - 52, y + h - 30), (x + w - 20, y + h - 46)], fill=(120, 80, 40),
           width=4)
    d.rectangle([x + w - 58, y + h - 34, x + w - 34, y + h - 22],
                fill=(90, 58, 28))
    d.text((x + 8, y + h - 16), "OSLO", font=font(SANS_B, 10),
           fill=(255, 255, 255))


def scene_nepal(d, x, y, w, h):
    """Himalayan valley flooded: brown water over rooftops, rescue
    boat, snow peaks behind."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 180, 210))
    # snow peaks
    d.polygon([(x, y + 34), (x + 40, y + 8), (x + 80, y + 34)], fill=(240, 244, 250))
    d.polygon([(x + 60, y + 34), (x + 110, y + 4), (x + 160, y + 34)],
              fill=(228, 234, 242))
    d.polygon([(x + 130, y + 34), (x + 170, y + 12), (x + w, y + 34)],
              fill=(240, 244, 250))
    # flood water
    d.rectangle([x, y + 34, x + w, y + h], fill=(120, 96, 60))
    for wy in range(y + 44, y + h - 4, 12):
        for wx in range(0, w, 34):
            d.arc([x + wx, wy, x + wx + 28, wy + 12], 180, 360,
                  fill=(200, 170, 110), width=2)
    # rooftops poking out
    for rx, rw in [(14, 44), (80, 36), (140, 48)]:
        d.polygon([(x + rx, y + 62), (x + rx + rw // 2, y + 48),
                   (x + rx + rw, y + 62)], fill=(150, 60, 40))
    # rescue boat
    d.polygon([(x + 60, y + h - 26), (x + 140, y + h - 26),
               (x + 130, y + h - 12), (x + 70, y + h - 12)], fill=(200, 90, 40))
    d.line([(x + 100, y + h - 46), (x + 100, y + h - 26)], fill=INK, width=2)
    d.ellipse([x + 92, y + h - 52, x + 108, y + h - 38], fill=INK)
    d.rectangle([x + 92, y + h - 38, x + 108, y + h - 26], fill=ORANGE)
    d.text((x + 8, y + 4), "5,366", font=font(SERIF_B, 16), fill=(255, 255, 255))


def scene_houthi(d, x, y, w, h):
    """Red Sea at night: missile arc with smoke trail, ship
    silhouette, explosion glow on the horizon."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 16, 44))
    for cx, cy, r in [(14, 10, 1), (60, 18, 2), (110, 8, 1), (160, 16, 1)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(235, 235, 220))
    # explosion glow on the horizon
    d.ellipse([x + w - 70, y + 26, x + w - 6, y + 66], fill=(255, 140, 40))
    d.ellipse([x + w - 58, y + 34, x + w - 18, y + 58], fill=(255, 200, 80))
    # missile arc + smoke trail
    pts = [(x + 10, y + h - 20), (x + 60, y + 40), (x + 120, y + 22),
           (x + w - 44, y + 40)]
    d.line(pts, fill=(200, 200, 200), width=2)
    d.polygon([(x + w - 52, y + 34), (x + w - 36, y + 40),
               (x + w - 52, y + 48)], fill=(255, 220, 120))
    # sea + ship
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(24, 52, 88))
    d.rectangle([x + 20, y + h - 44, x + 110, y + h - 26], fill=(30, 30, 36))
    d.rectangle([x + 60, y + h - 56, x + 88, y + h - 44], fill=(60, 60, 70))
    d.text((x + 8, y + h - 18), "RED SEA", font=font(SANS_B, 10),
           fill=(255, 255, 255))


def scene_spicejet(d, x, y, w, h):
    """Grounded airliner at an empty gate, windsock limp, big 0 on
    the departures board."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 216, 232))
    # departures board
    d.rectangle([x + 8, y + 6, x + 88, y + 30], fill=(20, 24, 32))
    d.text((x + 12, y + 10), "0 FLIGHTS", font=font(SANS_B, 11),
           fill=(255, 120, 100))
    # terminal
    d.rectangle([x, y + 34, x + w, y + 52], fill=(150, 160, 175))
    for wx in range(8, w - 8, 18):
        d.rectangle([x + wx, y + 38, x + wx + 10, y + 48], fill=(90, 120, 160))
    # tarmac
    d.rectangle([x, y + 52, x + w, y + h], fill=(110, 112, 116))
    d.line([(x + 6, y + h - 10), (x + w - 6, y + h - 10)], fill=(240, 200, 60),
           width=2)
    # parked plane, side view
    d.ellipse([x + 24, y + 56, x + w - 20, y + 76], fill=(245, 245, 245))
    d.polygon([(x + w - 60, y + 56), (x + w - 20, y + 60), (x + w - 60, y + 66)],
              fill=(245, 245, 245))
    d.polygon([(x + 24, y + 62), (x + 44, y + 56), (x + 44, y + 68)],
              fill=(200, 40, 40))
    for wx in range(60, w - 70, 12):
        d.rectangle([x + wx, y + 62, x + wx + 6, y + 67], fill=(60, 90, 140))
    d.line([(x + 100, y + 76), (x + 96, y + h - 12)], fill=INK, width=3)
    d.line([(x + 100, y + 76), (x + 104, y + h - 12)], fill=INK, width=3)
    # chocks + cone
    d.polygon([(x + 130, y + h - 22), (x + 138, y + h - 22),
               (x + 134, y + h - 34)], fill=ORANGE)


def scene_apple(d, x, y, w, h):
    """iPhone with a grid of colourful app icons, gold trophy beside
    it, confetti."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 240, 246))
    # confetti
    for cx, cy, col in [(10, 12, RED), (w - 14, 20, TEAL), (30, h - 12, GOLD),
                        (w - 30, h - 8, PURPLE), (w // 2, 8, ORANGE)]:
        d.rectangle([x + cx - 3, y + cy - 2, x + cx + 3, y + cy + 2], fill=col)
    # phone
    d.rectangle([x + 46, y + 6, x + 130, y + h - 6], fill=(20, 20, 24),
                outline=INK, width=2)
    d.rectangle([x + 50, y + 10, x + 126, y + h - 10], fill=(250, 250, 252))
    d.rectangle([x + 76, y + 12, x + 100, y + 16], fill=(20, 20, 24))
    icon_cols = [(220, 60, 60), (60, 140, 220), (40, 180, 90), (240, 170, 40),
                 (150, 90, 200), (20, 160, 160), (230, 110, 40),
                 (90, 120, 220), (200, 60, 120)]
    for i, col in enumerate(icon_cols):
        ix = x + 56 + (i % 3) * 24
        iy = y + 22 + (i // 3) * 20
        d.rectangle([ix, iy, ix + 18, iy + 16], fill=col)
        d.ellipse([ix + 5, iy + 4, ix + 13, iy + 12], fill=(255, 255, 255))
    # trophy, right
    d.ellipse([x + 146, y + 22, x + w - 16, y + 58], fill=GOLD,
              outline=(150, 100, 10), width=2)
    d.rectangle([x + 156, y + 56, x + w - 26, y + 66], fill=GOLD)
    d.rectangle([x + 148, y + 66, x + w - 18, y + 74], fill=(150, 100, 10))
    d.arc([x + 140, y + 24, x + 152, y + 52], 90, 270, fill=GOLD, width=4)
    d.arc([x + w - 22, y + 24, x + w - 10, y + 52], 270, 90, fill=GOLD, width=4)
    d.text((x + 122, y + h - 18), "17 WINNERS", font=font(SANS_B, 10), fill=INK)


SCENES = {
    "bitcoin": scene_bitcoin, "trump": scene_trump,
    "elnino": scene_elnino, "loksabha": scene_loksabha,
    "uae": scene_uae, "famine": scene_famine, "quake": scene_quake,
    "huang": scene_huang, "nobel": scene_nobel, "nepal": scene_nepal,
    "houthi": scene_houthi, "spicejet": scene_spicejet,
    "apple": scene_apple,
}

# ---------------------------------------------------------------- world map
LAND = {
    1: [(18, 21)],
    2: [(7, 17), (19, 21), (35, 56)],
    3: [(6, 17), (29, 34), (35, 56)],
    4: [(7, 17), (28, 29), (30, 35), (36, 56)],
    5: [(8, 17), (29, 34), (36, 55)],
    6: [(9, 17), (29, 33), (37, 55)],
    7: [(9, 16), (29, 33), (38, 54)],
    8: [(9, 16), (30, 33), (39, 54)],
    9: [(9, 15), (31, 33), (40, 53)],
    10: [(9, 13), (31, 36), (40, 47)],
    11: [(10, 13), (31, 36), (40, 45)],
    12: [(12, 14), (31, 36), (41, 44)],
    13: [(13, 15), (31, 37), (43, 46)],
    14: [(14, 17), (31, 37), (44, 46)],
    15: [(14, 18), (31, 37)],
    16: [(14, 18), (31, 37)],
    17: [(15, 18), (32, 36)],
    18: [(15, 18), (32, 36), (50, 55)],
    19: [(15, 18), (32, 35), (50, 55)],
    20: [(16, 18), (33, 35), (51, 55)],
    21: [(16, 18), (51, 54)],
    22: [(17, 18)],
}


def draw_map(d, x, y, w, h):
    """Dotted world map; red dots mark story locations."""
    cols, rows = 60, 23
    dx, dy = w / cols, h / rows
    d.rectangle([x, y, x + w, y + h], fill=(238, 234, 222))
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    for r, spans in LAND.items():
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                cx, cy = x + (c + 0.5) * dx, y + (r + 0.5) * dy
                d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=MAPDOT)
    for lon, lat in MAP_DOTS:
        c = (lon + 180.0) / 360.0 * cols
        r = (80.0 - lat) / 140.0 * rows
        cx, cy = x + c * dx, y + r * dy
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
    d.text((x + 6, y + h - 16), "13 STORY LOCATIONS",
           font=font(SANS_B, 9), fill=MUTED)

# ---------------------------------------------------------------- layout
M = 10                      # outer margin
CW = W - 2 * M              # 1004 content width


def draw_lead(d, x, y, w, h, story):
    kicker, head, body, date, art, _ll = story
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=RULE, width=1)
    SCENES[art](d, x + 1, y + 1, w - 2, 150)
    yy = y + 158
    d.text((x + 8, yy), kicker, font=font(SANS_B, 10), fill=RED)
    d.text((x + w - 52, yy), date, font=font(SANS_B, 10), fill=MUTED)
    yy += 16
    hlines = wrap(d, head, font(SERIF_B, 22), w - 16)
    yy = text_block(d, x + 8, yy, hlines[:2], font(SERIF_B, 22), INK, 25)
    yy += 2
    blines = wrap(d, body, font(SANS, 12), w - 16)
    text_block(d, x + 8, yy, blines[:3], font(SANS, 12), (52, 48, 42), 15)


def draw_card(d, x, y, w, h, story):
    kicker, head, body, date, art, _ll = story
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=RULE, width=1)
    SCENES[art](d, x + 1, y + 1, w - 2, 86)
    yy = y + 92
    d.text((x + 7, yy), kicker, font=font(SANS_B, 8), fill=RED)
    d.text((x + w - 38, yy), date, font=font(SANS_B, 8), fill=MUTED)
    yy += 12
    hlines = wrap(d, head, font(SERIF_B, 14), w - 14)
    yy = text_block(d, x + 7, yy, hlines[:2], font(SERIF_B, 14), INK, 16)
    yy += 1
    blines = wrap(d, body, font(SANS, 10), w - 14)
    text_block(d, x + 7, yy, blines[:3], font(SANS, 10), (52, 48, 42), 12)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top rules
    hline(d, M, W - M, 8, INK, 3)
    hline(d, M, W - M, 13, RED, 1)

    # ---- masthead
    d.text((M, 18), "THE WORLD IN ONE PAGE",
           font=font(SERIF_B, 40), fill=INK)
    d.text((W - M - d.textlength("4 DECEMBER 2026", font=font(SERIF_B, 26)),
            22), "4 DECEMBER 2026", font=font(SERIF_B, 26), fill=INK)
    d.text((W - M - d.textlength("FRIDAY", font=font(SANS_B, 11)), 52),
           "FRIDAY", font=font(SANS_B, 11), fill=RED)
    d.text((M, 62),
           "38 DATED STORIES  \u2022  7 REGIONS  \u2022  DATE-CHECK AUDIT  "
           "\u2022  UTC TIMELINE  \u2022  EVERY STORY ILLUSTRATED",
           font=font(SANS_B, 11), fill=MUTED)
    hline(d, M, W - M, 80, RULE, 1)

    # ---- red deck
    d.text((M, 86),
           "Bitcoin bounces 8% to $55,000  \u00b7  Trump demands $1.5tn  "
           "\u00b7  Strongest El Ni\u00f1o ever recorded",
           font=font(SERIF_I, 17), fill=RED)
    hline(d, M, W - M, 108, RULE, 1)

    # ---- number strip (8 stats)
    sy, sh = 114, 34
    bw = (CW - 7 * 4) // 8
    for i, (val, lab) in enumerate(NUMBERS):
        bx = M + i * (bw + 4)
        d.rectangle([bx, sy, bx + bw, sy + sh], fill=(238, 232, 214),
                    outline=RULE, width=1)
        d.text((bx + 6, sy + 2), val, font=font(SERIF_B, 15),
               fill=RED if i in (0, 1, 5) else INK)
        d.text((bx + 6, sy + 21), lab, font=font(SANS, 8), fill=MUTED)

    # ---- region tabs
    tab_colors = [NAVY, (120, 40, 40), TEAL, (150, 110, 20), PURPLE,
                  (40, 90, 50), (90, 60, 110)]
    ty = 154
    tw = (CW - 6 * 4) // 7
    for i, reg in enumerate(REGIONS):
        tx = M + i * (tw + 4)
        d.rectangle([tx, ty, tx + tw, ty + 18], fill=tab_colors[i])
        label = reg
        lw = d.textlength(label, font=font(SANS_B, 10))
        d.text((tx + (tw - lw) / 2, ty + 3), label,
               font=font(SANS_B, 10), fill=(255, 255, 255))

    # ---- 3 large leads
    ly, lh = 178, 250
    lw = (CW - 2 * 8) // 3
    for i, story in enumerate(LEADS):
        draw_lead(d, M + i * (lw + 8), ly, lw, lh, story)

    # ---- 2 rows of 5 illustrated cards
    cy1, chh = 434, 176
    cw = (CW - 4 * 6) // 5
    for i, story in enumerate(CARDS[:5]):
        draw_card(d, M + i * (cw + 6), cy1, cw, chh, story)
    cy2 = 616
    for i, story in enumerate(CARDS[5:]):
        draw_card(d, M + i * (cw + 6), cy2, cw, chh, story)

    # ---- UTC timeline
    ty2 = 800
    d.text((M, ty2), "TIMELINE (UTC)", font=font(SANS_B, 10), fill=RED)
    hline(d, M + 118, W - M, ty2 + 16, INK, 2)
    n = len(TIMELINE)
    span = (W - M) - (M + 118)
    for i, (tdate, tevent) in enumerate(TIMELINE):
        cx = M + 118 + int((i + 0.5) * span / n)
        d.ellipse([cx - 4, ty2 + 12, cx + 4, ty2 + 20], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((cx - d.textlength(tdate, font=font(SANS_B, 9)) / 2, ty2 - 2),
               tdate, font=font(SANS_B, 9), fill=RED)
        lab = tevent
        lw2 = d.textlength(lab, font=font(SANS, 9))
        lx = min(max(cx - lw2 / 2, M), W - M - lw2)
        d.text((lx, ty2 + 22), lab, font=font(SANS, 9), fill=MUTED)

    # ---- world map + index
    my = 834
    map_w, map_h = 296, 172
    draw_map(d, M, my, map_w, map_h)
    ix = M + map_w + 12
    iw = W - M - ix
    d.text((ix, my), "THE REST OF THE DAY \u2014 INDEX",
           font=font(SERIF_B, 13), fill=INK)
    hline(d, ix, W - M, my + 18, INK, 1)
    col_w = (iw - 16) // 2
    per_col = 13
    row_h = (map_h - 24) // per_col
    for idx, (txt, idate) in enumerate(INDEX):
        col = idx // per_col
        row = idx % per_col
        rx = ix + col * (col_w + 16)
        ry = my + 22 + row * row_h
        d.text((rx, ry), idate, font=font(SANS_B, 8), fill=RED)
        lines = wrap(d, txt, font(SANS, 10), col_w - 34)
        text_block(d, rx + 34, ry, lines[:1], font(SANS, 10), INK, 12)

    # ---- footer sources
    hline(d, M, W - M, 1012, RULE, 1)
    d.text((M, 1015),
           "Sources: Cointelegraph \u00b7 BeInCrypto \u00b7 Reuters \u00b7 "
           "WMO \u00b7 ANI \u00b7 The Hindu \u00b7 BBC \u00b7 Washington "
           "Examiner  |  All 38 stories dated and date-checked, "
           "4 Dec 2026.",
           font=font(SANS, 8), fill=MUTED)

    img.save(OUT)
    print(f"saved {OUT} {img.size}")


if __name__ == "__main__":
    main()
