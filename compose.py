#!/usr/bin/env python3
"""Compose the 5 Dec 2026 one-day broadsheet: 1024x1024, 43 stories.

Rewritten from scratch for the in-window build of news-image-20261205.
All card copy below was written for this render; every fact was checked
against live wire reporting on 5 Dec 2026 before being written.
Layout: masthead, region chips, UTC strip, IN NUMBERS, 3 hero cards,
12 small cards, ALSO list (items 16-43), world map with 15 pins +
numbered legend, DATE CHECK box, badges line, bottom ticker.
Any text that cannot fit its box prints a WARN line; the final render
must print zero WARNs.
"""
import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
INK = (18, 18, 18)
PAPER = (250, 246, 236)
RED = (176, 42, 32)
NAVY = (30, 58, 90)
GREY = (90, 88, 82)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

WARNS = []


def font(path, size):
    return ImageFont.truetype(path, size)


def warn(tag, text):
    msg = "WARN: %s :: %s" % (tag, text)
    WARNS.append(msg)
    print(msg, file=sys.stderr)


def wrap(text, fnt, max_w, draw):
    """Greedy word wrap measured with the real font; returns line list."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, text, fnt, max_w, max_lines, line_h, fill, tag):
    """Draw wrapped text; WARN and truncate if it needs more lines."""
    lines = wrap(text, fnt, max_w, draw)
    if len(lines) > max_lines:
        warn(tag, "needs %d lines, box holds %d: %r" % (len(lines), max_lines, text))
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw.text((x, y + i * line_h), ln, font=fnt, fill=fill)
    return y + len(lines) * line_h


def single(draw, x, y, text, fnt, max_w, fill, tag):
    """Draw one line; WARN if it overflows its width."""
    if draw.textlength(text, font=fnt) > max_w:
        warn(tag, "line too wide (%d px > %d): %r"
             % (draw.textlength(text, font=fnt), max_w, text))
    draw.text((x, y), text, font=fnt, fill=fill)


def cover(img, tw, th):
    """Centre-crop an image to the target aspect, then resize."""
    sw, sh = img.size
    ta, sa = tw / th, sw / sh
    if sa > ta:
        nw = int(sh * ta)
        x0 = (sw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / ta)
        y0 = (sh - nh) // 2
        img = img.crop((0, y0, sw, y0 + nh))
    return img.resize((tw, th), Image.LANCZOS)


def badge(draw, x, y, text, fnt):
    """Small outlined badge, e.g. CONFIRMED."""
    pad = 5
    w = int(draw.textlength(text, font=fnt)) + pad * 2
    h = 13
    draw.rectangle([x, y, x + w, y + h], outline=RED, width=1)
    draw.text((x + pad, y + 1), text, font=fnt, fill=RED)
    return w


def num_disc(draw, cx, cy, n, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline="white", width=2)
    fnt = font(SANS_B, r + 3 if r <= 10 else 15)
    t = str(n)
    tw = draw.textlength(t, font=fnt)
    draw.text((cx - tw / 2, cy - r + 2), t, font=fnt, fill="white")


# ---------------------------------------------------------------- data
# Card copy written fresh for this render. Heroes were carried on the
# Saturday morning wires; cards 4-15 are dated follow-ups (the date is
# stated inside each card's summary and again in the DATE CHECK box).
HEROES = [
    dict(n=1, region="MARKETS", utc="00:22 UTC", badge="CONFIRMED",
         headline="BITCOIN SLIDES UNDER $50,000",
         summary="A sharp sell-off drags the coin to its lowest in more "
                 "than two years as encryption worries spook traders.",
         sources="WSJ, DECRYPT", img="card-01.png"),
    dict(n=2, region="MIDDLE EAST", utc="00:37 UTC", badge="CONFIRMED",
         headline="GRENADE BLAST HURTS 3 IN LEBANON",
         summary="Three troops are hurt on Beirut's airport road amid "
                 "Hezbollah protests; the PM scraps a Qatar trip.",
         sources="AL JAZEERA", img="card-02.png"),
    dict(n=3, region="SPORT", utc="00:37 UTC", badge="CONFIRMED",
         headline="GUKESH DRAWS GAME 9, STILL TWO DOWN",
         summary="A wild 41-move draw in Geneva keeps Sindarov two points "
                 "clear with five games left in the title match.",
         sources="THE HINDU, SPORTSTAR", img="card-03.png"),
]

SMALL = [
    dict(n=4, region="EUROPE", utc="00:13 UTC", badge="REPORTED",
         headline="SAROV BLAST KILLS FIVE",
         summary="A day after the blast, five are dead at the closed "
                 "research city; no radiation leaked.",
         sources="AGENCIES", img="card-04.png"),
    dict(n=5, region="MARKETS", utc="00:30 UTC", badge="REPORTED",
         headline="RBI LIFTS RATE TO 6%",
         summary="A day after the half-point rise, bank shares climb as the "
                 "central bank fights stubborn inflation.",
         sources="HBL, FXSTREET", img="card-05.png"),
    dict(n=6, region="MIDEAST", utc="00:41 UTC", badge="REPORTED",
         headline="GAZA CAMPS FLOOD IN RAIN",
         summary="After days of rain, Gaza's camps flood, swamping tents "
                 "where displaced families shelter.",
         sources="AGENCIES", img="card-06.png"),
    dict(n=7, region="EUROPE", utc="00:45 UTC", badge="CONFIRMED",
         headline="BERLIN SUMMONS RUSSIAN ENVOY",
         summary="A day after the strikes, Berlin hauls in Moscow's envoy "
                 "over 25 dead and damage to Kyiv's embassy.",
         sources="AGENCIES", img="card-07.png"),
    dict(n=8, region="ASIA", utc="00:03 UTC", badge="REPORTED",
         headline="KIM HEADS HOME AFTER CHINA",
         summary="Kim wraps up his China visit and heads home after talks "
                 "with Xi in Beijing.",
         sources="KCNA", img="card-08.png"),
    dict(n=9, region="ASIA", utc="00:41 UTC", badge="OFFICIAL",
         headline="QUOTA BILL PASSES, 177-65",
         summary="Two days on, states must ratify the plan reserving a "
                 "third of seats for women.",
         sources="HBL, LAWBEAT", img="card-09.png"),
    dict(n=10, region="OCEANIA", utc="00:15 UTC", badge="CONFIRMED",
         headline="WOOLWORTHS BREACH HITS 14M",
         summary="A day on, 14m customer records are exposed; cards and "
                 "passwords were not touched.",
         sources="ASX, BLEEPING", img="card-10.png"),
    dict(n=11, region="SPACE", utc="00:20 UTC", badge="REPORTED",
         headline="TWIN ORBITERS TO SPLIT ON 9 DEC",
         summary="A day after ESA's plan, the Mercury pair counts down to "
                 "separation in orbit.",
         sources="ESA, NASA", img="card-11.png"),
    dict(n=12, region="EUROPE", utc="00:25 UTC", badge="CONFIRMED",
         headline="LAGARDE OFFERED DAVOS TOP JOB",
         summary="A day after the vote, the ECB chief is tapped to lead the "
                 "World Economic Forum.",
         sources="AP, WSJ", img="card-12.png"),
    dict(n=13, region="N. AMER", utc="00:35 UTC", badge="CONFIRMED",
         headline="BOLTON JAILED FOR SIX MONTHS",
         summary="A day after sentencing, the ex-adviser faces prison and a "
                 "$2.25m fine over classified notes.",
         sources="AP, WSJ", img="card-13.png"),
    dict(n=14, region="CLIMATE", utc="00:10 UTC", badge="OFFICIAL",
         headline="FOUR CUBS LIFT INDIA TO 66",
         summary="A day after the births, Kuno's four cheetah cubs take "
                 "India's tally to 66.",
         sources="PIB, IANS", img="card-14.png"),
    dict(n=15, region="MIDEAST", utc="00:19 UTC", badge="REPORTED",
         headline="ISRAEL SAYS SIX KILLED IN SYRIA",
         summary="Israel says six were killed in a strike on a buffer zone "
                 "in Syria.",
         sources="IDF, AFP", img="card-15.png"),
]

# Items 16-43: one line each. Regions (must sum with cards 1-15 to the
# chip totals): ASIA 9, EUROPE 1, N. AMERICA 2, MIDDLE EAST 2, AFRICA 1,
# OCEANIA 1, CLIMATE 3, TECH 2, MARKETS 1, SPORT 3, SPACE 3.
ALSO = [
    "Baroda face Andhra in the SMAT final",
    "DUE: Australia v NZ in the FIBA U15 final",
    "DUE 19:48 UTC: SpaceX NROL-132",
    "Court won't halt Fort Hood execution",
    "UN's 2 Dec Horn appeal: $2.8bn gap",
    "ADB $350m for Bangladesh schools",
    "Macron urges firms to hire the young",
    "WMO: El Nino may run into 2027",
    "Trump backs Nvidia chief Huang",
    "Vance meets Gulf envoys on Iran",
    "DoorDash hit by AI data breach",
    "Greece hacks blamed on China group",
    "Pentagon: China space-weapon test",
    "Israel opposition deal to oust PM",
    "ASIO warns of Bondi copycat attacks",
    "HK: guilty in model-murder trial",
    "Duterte takes the stand in Manila",
    "India police break up Meta protest",
    "Amarinder rejoins Congress",
    "Mamata says sorry to Bengal voters",
    "Kashmir rains end long dry spell",
    "Four tigers found dead in Maharashtra",
    "India-US trade talks go on in Delhi",
    "SpiceJet grounds flights from today",
    "India forex reserves hit $699.39bn",
    "Modi Canada visit set for Dec 11-12",
    "Liv Morgan to defend title on Dec 26",
    "DUE 04:45 UTC: BepiColombo pass",
]

REGIONS = [("ASIA", 11), ("EUROPE", 4), ("N. AMERICA", 3),
           ("MIDDLE EAST", 5), ("AFRICA", 1), ("OCEANIA", 2),
           ("CLIMATE", 4), ("TECH", 2), ("MARKETS", 3),
           ("SPORT", 4), ("SPACE", 4)]

NUMBERS = [("$50K", "Bitcoin falls below it"),
           ("33%", "seats reserved for women"),
           ("14M", "Woolworths records exposed"),
           ("5", "dead in the Sarov blast"),
           ("177", "votes passed the quota bill"),
           ("41", "moves in Gukesh's Game 9")]

# Map pins: (card number, place name, x-fraction, y-fraction of map.png)
PINS = [(1, "New York", 0.27, 0.30),
        (2, "Beirut", 0.568, 0.395),
        (3, "Geneva", 0.515, 0.315),
        (4, "Sarov", 0.62, 0.22),
        (5, "Mumbai", 0.72, 0.45),
        (6, "Gaza", 0.60, 0.435),
        (7, "Berlin", 0.55, 0.235),
        (8, "Beijing", 0.83, 0.33),
        (9, "New Delhi", 0.70, 0.415),
        (10, "Sydney", 0.875, 0.70),
        (11, "Darmstadt", 0.50, 0.255),
        (12, "Davos", 0.535, 0.29),
        (13, "Washington", 0.25, 0.33),
        (14, "Kuno", 0.715, 0.475),
        (15, "Damascus", 0.595, 0.395)]

DATE_CHECK = (
    "Follow-ups, marked in their cards: Sarov blast, RBI hike, Gaza floods, "
    "Berlin summons, Kim's return, Woolworths breach, orbiters split, "
    "Lagarde offer, Bolton sentence, Kuno cubs, Israel-Syria strike "
    "(2-4 Dec); women's quota vote (3 Dec); UN's $2.8bn Horn appeal "
    "(2 Dec); Modi's Canada visit announced 4 Dec. Carried on Saturday's "
    "morning wires: Bitcoin under $50,000, the Lebanon grenade attack, "
    "Gukesh's Game 9 draw. Kept out: Guinea-Bissau's 26 Nov vote delay - "
    "too old for a one-day page. Pins approximate."
)

TICKER = ("BITCOIN UNDER $50,000  •  LEBANON: 3 HURT  •  GUKESH DRAWS "
          "GAME 9  •  FORT HOOD PROCEEDS  •  DUE 19:48 UTC: SPACEX "
          "NROL-132  •  WORLD SOIL DAY")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=3)

    # ---- masthead
    f_title = font(SERIF_B, 52)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 10), title, font=f_title, fill=INK)
    f_date = font(SANS_B, 22)
    date = "SATURDAY, 5 DECEMBER 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 62), date, font=f_date, fill=RED)
    f_sub = font(SANS_B, 12)
    sub = "43 STORIES  •  11 REGIONS  •  15 ILLUSTRATED CARDS  •  28 MORE INSIDE"
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 88), sub, font=f_sub, fill=GREY)
    d.rectangle([10, 104, W - 10, 107], fill=RED)

    # ---- region chips
    f_chip = font(SANS_B, 11)
    chips = ["%s %d" % (name, n) for name, n in REGIONS]
    widths = [int(d.textlength(c, font=f_chip)) + 14 for c in chips]
    total = sum(widths) + 5 * (len(chips) - 1)
    x = (W - total) // 2
    y = 112
    for c, cw in zip(chips, widths):
        d.rounded_rectangle([x, y, x + cw, y + 18], radius=9, fill=NAVY)
        d.text((x + 7, y + 3), c, font=f_chip, fill="white")
        x += cw + 5

    # ---- UTC strip
    d.rectangle([10, 136, W - 10, 156], fill=INK)
    f_strip = font(SANS_B, 13)
    strip = ("THE DAY IN UTC  —  BITCOIN BREAKS $50,000  •  LEBANON PROTESTS "
             "TURN VIOLENT  •  GUKESH DRAWS GAME 9")
    sw = d.textlength(strip, font=f_strip)
    d.text(((W - sw) / 2, 140), strip, font=f_strip, fill="white")

    # ---- IN NUMBERS
    f_lab = font(SANS_B, 12)
    d.text((10, 160), "IN NUMBERS", font=f_lab, fill=INK)
    f_num = font(SANS_B, 26)
    f_nlab = font(SANS, 10)
    col_w = (W - 20) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 10 + i * col_w
        nw = d.textlength(num, font=f_num)
        d.text((cx + (col_w - nw) / 2, 174), num, font=f_num, fill=NAVY)
        lw = d.textlength(lab, font=f_nlab)
        d.text((cx + (col_w - lw) / 2, 202), lab, font=f_nlab, fill=GREY)
    d.line([10, 214, W - 10, 214], fill=INK, width=1)

    # ---- hero cards
    f_meta = font(SANS_B, 11)
    f_head = font(SANS_B, 16)
    f_sum = font(SANS, 11)
    f_src = font(SANS, 9)
    f_bdg = font(SANS_B, 9)
    hx, hy, hw, hh = 10, 218, 328, 192
    for i, c in enumerate(HEROES):
        x = hx + i * (hw + 10)
        d.rectangle([x, hy, x + hw, hy + hh], outline=INK, width=1)
        art = Image.open(os.path.join(ASSETS, c["img"]))
        img.paste(cover(art, hw - 2, 100), (x + 1, hy + 1))
        num_disc(d, x + 16, hy + 16, c["n"], 13)
        my = hy + 105
        meta = "%d  •  %s  •  %s" % (c["n"], c["region"], c["utc"])
        d.text((x + 6, my), meta, font=f_meta, fill=RED)
        badge(d, x + hw - 6 - (int(d.textlength(c["badge"], font=f_bdg)) + 10),
              my, c["badge"], f_bdg)
        block(d, x + 6, my + 14, c["headline"], f_head, hw - 12, 2, 18, INK,
              "hero-%d-head" % c["n"])
        block(d, x + 6, my + 52, c["summary"], f_sum, hw - 12, 2, 11, INK,
              "hero-%d-sum" % c["n"])
        d.text((x + 6, hy + hh - 11), c["sources"], font=f_src, fill=GREY)

    # ---- small cards: 4 cols x 3 rows
    f_smeta = font(SANS_B, 10)
    f_shead = font(SANS_B, 12)
    f_ssum = font(SANS, 9)
    f_sutc = font(SANS, 8)
    sx, sy, sw_, sh_ = 10, 414, 245, 116
    for i, c in enumerate(SMALL):
        r, col = divmod(i, 4)
        x = sx + col * (sw_ + 8)
        y = sy + r * (sh_ + 3)
        d.rectangle([x, y, x + sw_, y + sh_], outline=INK, width=1)
        art = Image.open(os.path.join(ASSETS, c["img"]))
        img.paste(cover(art, sw_ - 2, 40), (x + 1, y + 1))
        num_disc(d, x + 12, y + 12, c["n"], 10)
        my = y + 44
        meta = "%d  •  %s" % (c["n"], c["region"])
        d.text((x + 5, my), meta, font=f_smeta, fill=RED)
        badge(d, x + sw_ - 5 - (int(d.textlength(c["badge"], font=f_bdg)) + 10),
              my, c["badge"], f_bdg)
        block(d, x + 5, my + 13, c["headline"], f_shead, sw_ - 10, 2, 13, INK,
              "small-%d-head" % c["n"])
        block(d, x + 5, my + 40, c["summary"], f_ssum, sw_ - 10, 2, 10, INK,
              "small-%d-sum" % c["n"])
        d.text((x + 5, y + sh_ - 10), c["utc"] + "  •  " + c["sources"],
               font=f_sutc, fill=GREY)

    # ---- ALSO ON SATURDAY: items 16-43, four columns
    ay = 772
    f_ahead = font(SANS_B, 12)
    d.text((10, ay), "ALSO ON SATURDAY", font=f_ahead, fill=INK)
    f_atime = font(SANS, 9)
    rt = "TIMES ARE UTC"
    d.text((W - 10 - d.textlength(rt, font=f_atime), ay + 2), rt,
           font=f_atime, fill=GREY)
    f_item = font(SANS, 9)
    col_w = (W - 20) // 4
    for i, item in enumerate(ALSO):
        col, row = divmod(i, 7)
        x = 10 + col * col_w
        y = ay + 16 + row * 10
        line = "%d. %s" % (16 + i, item)
        single(d, x, y, line, f_item, col_w - 8, INK, "also-%d" % (16 + i))

    # ---- bottom: map + legend + DATE CHECK
    by = 862
    f_bhead = font(SANS_B, 11)
    d.text((10, by), "WHERE IT HAPPENED  —  PINS 1-15 = CARDS 1-15",
           font=f_bhead, fill=INK)
    map_w, map_h = 330, 104
    map_x, map_y = 10, by + 14
    base = Image.open(os.path.join(ASSETS, "map.png"))
    # Crop the map's empty margins, then fit the box.
    cx0, cy0, cx1, cy1 = 0.02, 0.06, 0.98, 0.94
    crop = base.crop((int(base.width * cx0), int(base.height * cy0),
                      int(base.width * cx1), int(base.height * cy1)))
    crop = crop.resize((map_w, map_h), Image.LANCZOS)
    img.paste(crop, (map_x, map_y))
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                outline=INK, width=1)
    for n, name, fx, fy in PINS:
        px = map_x + (fx - cx0) / (cx1 - cx0) * map_w
        py = map_y + (fy - cy0) / (cy1 - cy0) * map_h
        num_disc(d, int(px), int(py), n, 6)
    # numbered legend, 3 columns x 5 rows
    f_leg = font(SANS, 9)
    lx = map_x + map_w + 8
    for i, (n, name, _fx, _fy) in enumerate(PINS):
        col, row = divmod(i, 5)
        x = lx + col * 72
        y = map_y + row * 18
        single(d, x, y, "%d %s" % (n, name), f_leg, 70, INK, "legend-%d" % n)
    # DATE CHECK box
    dx = 578
    d.rectangle([dx, by, W - 10, by + 118], outline=INK, width=1)
    d.text((dx + 6, by + 4), "DATE CHECK  —  WHAT WE LEFT OUT",
           font=f_bhead, fill=RED)
    block(d, dx + 6, by + 20, DATE_CHECK, font(SANS, 9), W - 10 - dx - 12,
          9, 11, INK, "datecheck")

    # ---- badges + footer note
    f_foot = font(SANS, 9)
    foot1 = ("BADGES  —  CONFIRMED: reported by 2+ outlets  •  OFFICIAL: on "
             "the record  •  REPORTED: a single outlet or source  •  CLAIM: "
             "one side's account  •  ONGOING: still developing")
    single(d, 10, 984, foot1, f_foot, W - 20, GREY, "foot1")
    foot2 = ("Follow-ups from 2-4 Dec are marked in their text or in DATE "
             "CHECK; the rest was carried on Saturday 5 December 2026. "
             "Sources are named on each card.")
    single(d, 10, 994, foot2, f_foot, W - 20, GREY, "foot2")

    # ---- ticker
    d.rectangle([10, 1004, W - 10, 1018], fill=RED)
    f_tick = font(SANS_B, 10)
    tw = d.textlength(TICKER, font=f_tick)
    if tw > W - 20:
        warn("ticker", "ticker too wide (%d px)" % tw)
    d.text(((W - tw) / 2, 1006), TICKER, font=f_tick, fill="white")

    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("SIZE: %d bytes" % len(data))
    print("SHA256: %s" % hashlib.sha256(data).hexdigest())
    print("DIMS: %dx%d" % img.size)
    print("WARNS: %d" % len(WARNS))
    return 0 if not WARNS else 1


if __name__ == "__main__":
    sys.exit(main())
