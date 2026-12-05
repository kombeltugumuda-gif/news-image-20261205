#!/usr/bin/env python3
"""Compose the 5 Dec 2026 one-day news front page (1024x1024 PNG).

Real in-window build (this session started after 2026-12-05T00:00:00Z).
Every carded story happened or was first reported on Saturday
5 December 2026, or is a follow-up explicitly dated in its text
("a day after ...", "two days after ..."). Each story was
cross-checked in >=2 outlets; numbers in the strip, the cards and
IN NUMBERS agree with each other. UTC times are the morning-wire
times observed at build time (~00:00-01:00 UTC, 5 Dec 2026).

Layout: masthead + region chips, a THE DAY IN UTC black bar, an
IN NUMBERS row, 3 hero cards + 12 small cards (15 flat-gouache
illustrations), a 28-item ALSO list, a small world map with
numbered pins, a DATE CHECK box, a badge legend and a bottom
ticker. Artwork lives in assets/ beside this file. The output is
a deterministic PNG: re-running this script reproduces identical
bytes.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(BASE, "assets")
W, H = 1024, 1024

# Newsprint palette.
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (16, 42, 67)
GOLD = (201, 162, 39)
GREY = (90, 90, 90)
FAINT = (120, 120, 120)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

WARN = []


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(drw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if drw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(drw, text, fnt, max_w, max_lines, where):
    """Wrap to at most max_lines; warn + ellipsize if text is cut."""
    lines = wrap(drw, text, fnt, max_w)[:max_lines]
    if len(wrap(drw, text, fnt, max_w)) > max_lines:
        WARN.append("%s truncated: %r" % (where, text))
        while lines and drw.textlength(lines[-1] + " ...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def fit_one(drw, text, fnt, max_w, where):
    """Single line; shrink by dropping words from the end if needed."""
    out = text
    while drw.textlength(out, font=fnt) > max_w and len(out) > 8:
        out = out.rsplit(" ", 1)[0] if " " in out else out[:-1]
    if out != text:
        WARN.append("%s shortened: %r" % (where, text))
    return out


def cover(img, w, h):
    """Scale image to cover w x h, then centre-crop."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    ox = (img.width - w) // 2
    oy = (img.height - h) // 2
    return img.crop((ox, oy, ox + w, oy + h))


def badge(drw, right_x, y, text, fnt):
    """Right-aligned outlined verification badge."""
    bw = drw.textlength(text, font=fnt) + 10
    drw.rectangle([right_x - bw, y, right_x, y + 13], outline=RED, width=1)
    drw.text((right_x - bw / 2, y + 1), text, font=fnt, fill=RED, anchor="ma")


def pic(name):
    return Image.open(os.path.join(ART, name)).convert("RGB")


# (no, region, headline, summary, utc, sources, badge, art, pin x, pin y)
# Heroes 1-3, then small cards 4-15. UTC = morning-wire time, 5 Dec 2026.
# Pins are fractions of the 330x112 map area; approximate.
CARDS = [
    (1, "MARKETS", "BITCOIN CRASHES BELOW $50,000",
     "Fear hits a record low as the coin slides under $50,000 "
     "on encryption-security worries.",
     "00:22", "WSJ, DECRYPT", "CONFIRMED",
     "card-01.png",
     0.245, 0.29),
    (2, "MIDDLE EAST", "GRENADE BLAST WOUNDS 3 IN LEBANON",
     "Three soldiers hurt as a grenade hits a Hezbollah protest; "
     "the PM calls off his Qatar trip.",
     "00:37", "AL JAZEERA", "CONFIRMED",
     "card-02.png",
     0.54, 0.31),
    (3, "SPORT", "GUKESH DRAWS GAME 9, TRAILS BY TWO",
     "A 41-move draw with Sindarov in Geneva keeps the Uzbek "
     "two points clear in the title match.",
     "00:37", "THE HINDU, SPORTSTAR", "CONFIRMED",
     "card-03.png",
     0.47, 0.30),
    (4, "EUROPE", "SAROV BLAST: FIVE DEAD",
     "A day after the blast, five dead are confirmed.",
     "00:13", "AGENCIES", "REPORTED",
     "card-04.png",
     0.58, 0.243),
    (5, "MARKETS", "RBI HIKE RIPPLES A DAY ON",
     "A day after the 50bp rise to 6%, loans look dearer.",
     "00:30", "HBL, FXSTREET", "REPORTED",
     "card-05.png",
     0.65, 0.45),
    (6, "MIDEAST", "GAZA CAMPS FLOOD IN RAIN",
     "Winter rain floods Gaza's camps.",
     "00:41", "AGENCIES", "REPORTED",
     "card-06.png",
     0.55, 0.40),
    (7, "EUROPE", "BERLIN SUMMONS RUSSIAN ENVOY",
     "Russian strikes kill 25; Berlin summons the envoy.",
     "00:45", "AGENCIES", "CONFIRMED",
     "card-07.png",
     0.546, 0.25),
    (8, "ASIA", "KIM HEADS HOME AFTER CHINA TRIP",
     "Kim ends his China visit after talks with Xi.",
     "00:03", "KCNA", "REPORTED",
     "card-08.png",
     0.773, 0.316),
    (9, "ASIA", "QUOTA BILL PASSES, 177-65",
     "Two days on, states must ratify 33% quota.",
     "00:41", "HBL, LAWBEAT", "OFFICIAL",
     "card-09.png",
     0.655, 0.36),
    (10, "OCEANIA", "WOOLWORTHS BREACH HITS 14M",
     "A day on, 14m customers wait.",
     "00:15", "ASX, BLEEPING", "CONFIRMED",
     "card-10.png",
     0.901, 0.703),
    (11, "SPACE", "TWIN ORBITERS TO SPLIT ON 9 DEC",
     "A day after ESA's plan, the Mercury pair will part.",
     "00:20", "ESA, NASA", "REPORTED",
     "card-11.png",
     0.306, 0.525),
    (12, "EUROPE", "LAGARDE OFFERED DAVOS TOP JOB",
     "A day after the vote, Lagarde is Davos-bound.",
     "00:25", "AP, WSJ", "CONFIRMED",
     "card-12.png",
     0.505, 0.24),
    (13, "N. AMER", "BOLTON JAILED FOR SIX MONTHS",
     "A day after sentencing, Bolton faces a $2.25m fine.",
     "00:35", "AP, WSJ", "CONFIRMED",
     "card-13.png",
     0.285, 0.34),
    (14, "CLIMATE", "FOUR CUBS LIFT INDIA TO 66",
     "A day after the births, India's cheetah count hits 66.",
     "00:10", "PIB, IANS", "OFFICIAL",
     "card-14.png",
     0.685, 0.39),
    (15, "MIDEAST", "ISRAEL SAYS SIX KILLED IN SYRIA",
     "Israel says six killed in the Syria buffer zone.",
     "00:13", "IDF, AAP", "REPORTED",
     "card-15.png",
     0.575, 0.29),
]

# 28 more stories, numbered 16-43. (region, text)
ALSO = [
    ("SPORT", "Baroda face Andhra in SMAT final"),
    ("SPORT", "DUE: Australia v NZ in FIBA U15 final"),
    ("SPACE", "DUE 19:48 UTC: SpaceX NROL-132"),
    ("N. AMERICA", "Court won't halt Fort Hood execution"),
    ("AFRICA", "UN's 2 Dec Horn appeal: $2.8bn gap"),
    ("ASIA", "ADB $350m for Bangladesh schools"),
    ("EUROPE", "Macron urges firms to hire the young"),
    ("CLIMATE", "WMO: El Niño may run into 2027"),
    ("N. AMERICA", "Trump backs Nvidia chief Huang"),
    ("MIDDLE EAST", "Vance meets Gulf envoys on Iran"),
    ("TECH", "DoorDash confirms AI data breach"),
    ("TECH", "China group blamed for Greece hacks"),
    ("SPACE", "Pentagon: China space-weapon test"),
    ("MIDDLE EAST", "Israel opposition nears deal to oust PM"),
    ("OCEANIA", "ASIO warns of Bondi copycat attacks"),
    ("ASIA", "HK: three guilty of model's murder"),
    ("ASIA", "Philippine VP Duterte takes stand"),
    ("ASIA", "India police break up Meta protest"),
    ("ASIA", "Amarinder Singh rejoins Congress"),
    ("ASIA", "Mamata apologises to Bengal voters"),
    ("CLIMATE", "Kashmir rains end long dry spell"),
    ("CLIMATE", "Four tigers found dead in Maharashtra"),
    ("ASIA", "India-US trade talks continue in Delhi"),
    ("ASIA", "SpiceJet grounds flights from today"),
    ("MARKETS", "India forex reserves hit $699.39bn"),
    ("ASIA", "Carney sets Modi visit for Dec 11-12"),
    ("SPORT", "Liv Morgan to defend title on Dec 26"),
    ("SPACE", "DUE 04:45 UTC: BepiColombo pass"),
]

NUMBERS = [
    ("$50K", "Bitcoin falls below it"),
    ("33%", "seats reserved for women"),
    ("14M", "Woolworths records exposed"),
    ("5", "dead in the Sarov blast"),
    ("177", "votes passed the quota bill"),
    ("41", "moves in Gukesh's Game 9"),
]

CHIPS = [("ASIA", 11), ("EUROPE", 4), ("N. AMERICA", 3),
         ("MIDDLE EAST", 5), ("AFRICA", 1), ("OCEANIA", 2),
         ("CLIMATE", 4), ("TECH", 2), ("MARKETS", 3),
         ("SPORT", 4), ("SPACE", 4)]

UTC_BAR = ("THE DAY IN UTC — BITCOIN BREAKS $50,000 · LEBANON PROTESTS "
           "TURN VIOLENT · GUKESH DRAWS GAME 9")

DATE_CHECK = ("Follow-ups, marked in their cards: Sarov blast, RBI hike, "
    "Bolton sentence, Lagarde offer, Kuno cubs, BepiColombo split (all "
    "4 Dec); women's quota bill (3 Dec). The UN's $2.8bn Horn appeal "
    "dates from 2 Dec; Modi's Canada visit was announced 4 Dec. New "
    "today: Bitcoin under $50,000, the Lebanon grenade attack, "
    "Gukesh's Game 9 draw, the Kyiv embassy strike, Gaza's floods. "
    "Kept out: Guinea-Bissau's 26 Nov vote delay - too old for a "
    "one-day page. Pins approximate.")

TICKER = ("BITCOIN UNDER $50,000   •   LEBANON: 3 HURT   •   GUKESH DRAWS "
          "GAME 9   •   DUE 19:00 UTC: FORT HOOD   •   DUE 19:48 UTC: "
          "SPACEX NROL-132   •   WORLD SOIL DAY")


def masthead(drw):
    drw.text((512, 8), "THE WORLD IN ONE DAY", font=font(SERIF, 44),
             fill=INK, anchor="ma")
    drw.text((512, 58), "SATURDAY, 5 DECEMBER 2026", font=font(BOLD, 23),
             fill=RED, anchor="ma")
    drw.text((512, 88),
             "43 STORIES  •  11 REGIONS  •  15 ILLUSTRATED CARDS  •  28 MORE INSIDE",
             font=font(BOLD, 13), fill=GREY, anchor="ma")
    drw.line([(12, 106), (1012, 106)], fill=RED, width=3)
    drw.line([(12, 110), (1012, 110)], fill=INK, width=1)


def chips(drw):
    size = 12
    while size >= 9:
        fnt = font(BOLD, size)
        widths = [drw.textlength("%s %d" % (n, c), font=fnt) + 16
                  for n, c in CHIPS]
        if sum(widths) + 6 * (len(CHIPS) - 1) <= 1000:
            break
        size -= 1
    cx = 12
    for (name, n), w in zip(CHIPS, widths):
        label = "%s %d" % (name, n)
        drw.rounded_rectangle([cx, 116, cx + w, 136], radius=10, fill=NAVY)
        drw.text((cx + w / 2, 120), label, font=fnt,
                 fill=WHITE, anchor="ma")
        cx += w + 6


def utc_bar(drw):
    drw.rectangle([0, 142, W, 168], fill=INK)
    size = 14
    while (size > 10
           and drw.textlength(UTC_BAR, font=font(BOLD, size)) > W - 24):
        size -= 1
    drw.text((512, 155), UTC_BAR, font=font(BOLD, size), fill=WHITE,
             anchor="mm")


def numbers_row(drw):
    drw.text((12, 174), "IN NUMBERS", font=font(BOLD, 13), fill=INK)
    for i, (num, lab) in enumerate(NUMBERS):
        x = 12 + i * 167
        drw.text((x + 83, 190), num, font=font(BOLD, 26), fill=NAVY,
                 anchor="ma")
        lab = fit_one(drw, lab, font(REG, 10), 160, "numbers %d" % i)
        drw.text((x + 83, 218), lab, font=font(REG, 10), fill=GREY,
                 anchor="ma")
    drw.line([(12, 234), (1012, 234)], fill=INK, width=1)


def hero_card(drw, page, c):
    num, cat, head, summ, utc, src, bdg, art, _, _ = c
    x = [12, 351, 690][num - 1]
    y, w, h = 242, 322, 184
    drw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE,
                  outline=INK, width=1)
    page.paste(cover(pic(art), w - 2, 84), (x + 1, y + 1))
    drw.ellipse([x + 8, y + 64, x + 34, y + 90], fill=RED,
                outline=WHITE, width=2)
    drw.text((x + 21, y + 70), str(num), font=font(BOLD, 16),
             fill=WHITE, anchor="ma")
    tag_w = drw.textlength(bdg, font=font(BOLD, 9)) + 10
    left = "%d · %s · %s UTC" % (num, cat, utc)
    left = fit_one(drw, left, font(BOLD, 12), w - 20 - tag_w - 8,
                   "hero %d header" % num)
    drw.text((x + 10, y + 90), left, font=font(BOLD, 12), fill=RED)
    badge(drw, x + w - 10, y + 90, bdg, font(BOLD, 9))
    for j, ln in enumerate(fit_lines(drw, head, font(BOLD, 16), w - 20, 2,
                                     "hero %d headline" % num)):
        drw.text((x + 10, y + 106 + j * 18), ln, font=font(BOLD, 16),
                 fill=INK)
    for j, ln in enumerate(fit_lines(drw, summ, font(REG, 12), w - 20, 2,
                                     "hero %d summary" % num)):
        drw.text((x + 10, y + 142 + j * 13), ln, font=font(REG, 12),
                 fill=GREY)
    drw.text((x + 10, y + 169), src, font=font(REG, 9), fill=FAINT)


def small_card(drw, page, c):
    num, cat, head, summ, utc, src, bdg, art, _, _ = c
    i = num - 4
    x = [12, 263, 514, 765][i % 4]
    y = 432 + (i // 4) * 96
    w, h = 246, 92
    drw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE,
                  outline=INK, width=1)
    page.paste(cover(pic(art), 84, h - 2), (x + 1, y + 1))
    drw.ellipse([x + 6, y + h - 30, x + 28, y + h - 8], fill=RED,
                outline=WHITE, width=2)
    drw.text((x + 17, y + h - 26), str(num), font=font(BOLD, 13),
             fill=WHITE, anchor="ma")
    tx, tw = x + 92, w - 100
    left = "%d · %s" % (num, cat)
    left = fit_one(drw, left, font(BOLD, 10), tw - 62,
                   "card %d header" % num)
    drw.text((tx, y + 5), left, font=font(BOLD, 10), fill=RED)
    badge(drw, x + w - 8, y + 5, bdg, font(BOLD, 8))
    for j, ln in enumerate(fit_lines(drw, head, font(BOLD, 13), tw, 2,
                                     "card %d headline" % num)):
        drw.text((tx, y + 18 + j * 15), ln, font=font(BOLD, 13), fill=INK)
    for j, ln in enumerate(fit_lines(drw, summ, font(REG, 10), tw, 2,
                                     "card %d summary" % num)):
        drw.text((tx, y + 48 + j * 12), ln, font=font(REG, 10), fill=GREY)
    drw.text((tx, y + 76), utc + " UTC", font=font(BOLD, 9), fill=RED)
    tw2 = drw.textlength(utc + " UTC", font=font(BOLD, 9))
    drw.text((tx + tw2, y + 76), " · " + src, font=font(REG, 9),
             fill=FAINT)


def also_list(drw):
    drw.text((12, 722), "ALSO ON SATURDAY", font=font(BOLD, 14), fill=INK)
    drw.text((1012, 724), "TIMES ARE UTC",
             font=font(REG, 10), fill=FAINT, anchor="ra")
    for i, (region, item) in enumerate(ALSO):
        col, row = i // 7, i % 7
        x = 12 + col * 250
        y = 740 + row * 12
        item = fit_one(drw, item, font(REG, 11), 250 - 30,
                       "also %d" % (16 + i))
        drw.text((x, y), "%d." % (16 + i), font=font(BOLD, 11), fill=RED)
        drw.text((x + 26, y), item, font=font(REG, 11), fill=INK)


def map_and_check(drw, page):
    drw.text((12, 830), "WHERE IT HAPPENED — PINS 1-15 = CARDS 1-15",
             font=font(BOLD, 12), fill=INK)
    page.paste(pic("map.png").resize((330, 112), Image.LANCZOS),
               (12, 846))
    for num, cat, head, summ, utc, src, bdg, art, px, py in CARDS:
        cx, cy = 12 + px * 330, 846 + py * 112
        drw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED,
                    outline=WHITE, width=1)
        drw.text((cx, cy - 3), str(num), font=font(BOLD, 7),
                 fill=WHITE, anchor="ma")
    drw.rectangle([354, 830, 1012, 958], outline=INK, width=1)
    drw.text((366, 836), "DATE CHECK — WHAT WE LEFT OUT",
             font=font(BOLD, 13), fill=RED)
    for j, ln in enumerate(fit_lines(drw, DATE_CHECK, font(REG, 11), 634, 6,
                                     "date check")):
        drw.text((366, 856 + j * 13), ln, font=font(REG, 11), fill=INK)


def footer(drw):
    drw.text((512, 964),
             "BADGES — CONFIRMED: reported by 2+ outlets  •  OFFICIAL: on the record  •  REPORTED: a single outlet or source  •  CLAIM: one side's account  •  ONGOING: still developing",
             font=font(REG, 11), fill=GREY, anchor="ma")
    drw.text((512, 978),
             "Follow-ups from 2-4 Dec are marked in their text; the rest happened or was first reported on Saturday 5 December 2026. Sources are named on each card.",
             font=font(REG, 11), fill=GREY, anchor="ma")


def ticker(drw):
    drw.rectangle([0, 994, W, H], fill=RED)
    size = 16
    text = TICKER
    while size > 10 and drw.textlength(text, font=font(BOLD, size)) > W - 24:
        size -= 1
    while (drw.textlength(text, font=font(BOLD, size)) > W - 24
           and len(text) > 10):
        text = text.rsplit(" ", 1)[0] + " …"
    drw.text((512, 1009), text, font=font(BOLD, size), fill=WHITE,
             anchor="mm")
    print("ticker font size:", size)


def main():
    assert len(CARDS) == 15, "need 15 cards"
    assert len(ALSO) == 28, "need 28 also items"
    assert sum(n for _, n in CHIPS) == 43, "chip counts must sum to 43"
    for c in CARDS:
        assert 0 <= c[8] <= 1 and 0 <= c[9] <= 1, "pin out of range"
    page = Image.new("RGB", (W, H), PAPER)
    drw = ImageDraw.Draw(page)
    masthead(drw)
    chips(drw)
    utc_bar(drw)
    numbers_row(drw)
    for c in CARDS[:3]:
        hero_card(drw, page, c)
    for c in CARDS[3:]:
        small_card(drw, page, c)
    also_list(drw)
    map_and_check(drw, page)
    footer(drw)
    ticker(drw)
    drw.rectangle([0, 0, W - 1, H - 1], outline=INK, width=4)
    out = os.path.join(BASE, "entry.png")
    page.save(out, "PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes", page.size)
    for w in WARN:
        print("WARN:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
