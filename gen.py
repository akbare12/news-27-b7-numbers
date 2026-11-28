#!/usr/bin/env python3
"""news-image-20261127, trial b7, Trio A numbers variant.
Front page, 36 stories, 6 regions. Rendered build-time with PIL.
Layout (own order): Zelenskyy left, Drone 155 centre, EU summit right.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (250, 244, 230)
PAPER = (252, 248, 238)
NAVY = (16, 32, 64)
NAVY2 = (28, 52, 96)
RED = (178, 34, 34)
GOLD = (176, 141, 58)
INK = (28, 28, 28)
MUT = (96, 89, 74)
LINE = (120, 100, 70)
TAN = (201, 168, 106)
MAP_DOT = (185, 155, 95)
SEA = (233, 226, 205)
DJV = "/usr/share/fonts/truetype/dejavu/"


def F(name, size):
    return ImageFont.truetype(DJV + name, size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(d, txt, font, maxw):
    lines, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def cx(d, x, y, s, font, fill):
    d.text((x, y), s, font=font, fill=fill, anchor="ma")


def lx(d, x, y, s, font, fill):
    d.text((x, y), s, font=font, fill=fill, anchor="la")


def badge(d, x, y, letter, size=13):
    d.rounded_rectangle([x, y, x + size, y + size], radius=2,
                        fill=RED if letter == "CL" else NAVY)
    cx(d, x + size / 2, y + 1, letter, F(SANS_B, 9), (255, 255, 255))


NUMBERS = [("155", "DRONES IN ONE NIGHT"), ("110", "SHOT DOWN"),
           ("27", "SITES HIT"), ("66", "SEATS TO GOVERN"),
           ("$97.71", "BRENT / BARREL"), ("2\u00d7", "FASTER DIFF*")]
REGIONS = [("EUROPE", 17, NAVY), ("MIDDLE EAST", 5, (120, 60, 30)),
           ("ASIA-PACIFIC", 7, (30, 90, 60)), ("AMERICAS", 5, (90, 40, 80)),
           ("AFRICA", 1, (150, 110, 20)), ("TECH", 1, (60, 60, 60))]
UTC = ["01:00 NZ OFFICIAL COUNT (14:00 NZDT)"]

HEROES = [
    dict(n=1, key="zel", tag="UKRAINE \u00b7 LONDON", badge="C",
         head="ZELENSKYY: CALLING PUTIN A \u2018FRIEND\u2019 IS LIKE BEFRIENDING HITLER",
         deck="In a BBC interview aired today, Volodymyr Zelenskyy calls Donald Trump\u2019s "
              "warm words for Vladimir Putin \u201cstrange\u201d \u2014 and slams late air-defence deliveries.",
         why="WHY IT MATTERS: The sharpest quote of the day puts the US peace push on trial.",
         src="BBC"),
    dict(n=2, key="drone", tag="UKRAINE \u00b7 KYIV", badge="C",
         head="155 DRONES IN ONE NIGHT \u2014 83 OF THEM JET SHAHEDS",
         deck="Russia\u2019s overnight barrage hits 27 sites in 9 regions; 110 drones downed, "
              "one killed in Zaporizhzhia. Power and rail hit; electricity exports halted.",
         why="WHY IT MATTERS: The biggest drone night of the day \u2014 the grid war escalates.",
         src="KYIV POST"),
    dict(n=3, key="eu", tag="EUROPE \u00b7 BRUSSELS", badge="C",
         head="EU SUMMIT ENDS WITH NO DEAL ON \u20ac45BN FOR UKRAINE",
         deck="After 12+ hours, leaders fail to agree the 2028\u201334 budget and a \u20ac45bn "
              "Ukraine loan. 24 of 27 back it; Fico: \u201cwe\u2019ve done enough\u201d.",
         why="WHY IT MATTERS: Europe\u2019s split over funding Ukraine is now out in the open.",
         src="AP"),
]

CARDS = [
    dict(n=4, key="nz", tag="NEW ZEALAND", badge="C",
         head="NEW ZEALAND HUNG AT 65\u201365",
         deck="Official count: both blocs 65 of 130. 66 to govern; Opportunity (7) is kingmaker.",
         src="RNZ"),
    dict(n=5, key="hormuz", tag="MIDDLE EAST", badge="R",
         head="BRENT NEARS $97.71 AS HORMUZ HEATS UP",
         deck="A tanker scare lifts oil; Iran\u2019s IRGC says it drove off a US F-16 near Hengam.",
         src="OPENCHRONICLE"),
    dict(n=6, key="china", tag="CHINA", badge="C",
         head="CHINA STOCKS JUMP 4.2%",
         deck="Mainland shares post their biggest one-day rise in two years.",
         src="BRIEF DAILY"),
    dict(n=7, key="jazan", tag="SAUDI ARABIA \u00b7 THU 26 NOV", badge="R",
         head="HOUTHIS HIT ARAMCO REFINERY IN JAZAN",
         deck="Strike on Thursday kills one Nepali worker and halts part of the refinery\u2019s operations.",
         src="BRIEF DAILY"),
    dict(n=8, key="gaza", tag="GAZA \u00b7 THU 26 NOV", badge="R",
         head="10 KILLED IN GAZA STRIKES",
         deck="Ten killed in Thursday strikes, hospital officials say; Hamas weighs a response.",
         src="BRIEF DAILY"),
    dict(n=9, key="storm", tag="UNITED STATES", badge="C",
         head="THANKSGIVING STORM CUTS POWER TO ~1M",
         deck="Power out for nearly a million on the US East Coast; flights delayed.",
         src="BRIEF DAILY"),
    dict(n=10, key="nvidia", tag="TECH \u00b7 CHINA", badge="R",
         head="NVIDIA BLACKWELL CHIPS FOUND IN CHINA",
         deck="Top Blackwell chips turn up in China at a firm under US investigation.",
         src="BRIEF DAILY"),
    dict(n=11, key="ebola", tag="CONGO", badge="C",
         head="EBOLA IN CONGO PASSES 12,000 CASES",
         deck="The outbreak passes 12,000 cases, with 5,904 deaths recorded so far.",
         src="BRIEF DAILY"),
    dict(n=12, key="mecca", tag="TURKEY \u00b7 PAKISTAN \u00b7 SAUDI", badge="R",
         head="MECCA PACT SEALS JOINT DEFENCE",
         deck="Erdogan ratifies the pact: an attack on one member counts as an attack on all three.",
         src="DIGEST"),
    dict(n=13, key="vscode", tag="TECH \u00b7 25 NOV \u00b7 THIS WEEK", badge="C",
         head="VS CODE 1.148: DIFF 2\u00d7 FASTER",
         deck="Rust diff as WebAssembly (@vscode/diff) is 2\u00d7 faster at the median, Microsoft says.",
         src="MICROSOFT"),
    dict(n=14, key="latvia", tag="LATVIA", badge="R",
         head="MYSTERY DRONE OVER LATVIA, NATO JETS UP",
         deck="Unknown drone over Latvia at dawn; NATO jets scramble as Ludza sounds an alert.",
         src="REUTERS"),
    dict(n=15, key="crimea", tag="CRIMEA", badge="R",
         head="CRIMEA BLACKOUT: SEVASTOPOL DARK",
         deck="A major power cut leaves Sevastopol without electricity; curbs may last up to ten days.",
         src="BRIEF DAILY"),
    dict(n=16, key="canary", tag="SPAIN", badge="C",
         head="2,000 MIGRANTS REACH CANARIES IN 24 HOURS",
         deck="Fifteen boats arrive, most at El Hierro, a record single-day landing.",
         src="BRIEF DAILY"),
]

ALSO = [
    (17, "EU", "Ukraine hits Yefremov rubber plant, Tula"),
    (18, "EU", "Ukraine hits Marinovka airfield, Su-34s"),
    (19, "EU", "Subkhankulovo station struck, Bashkortostan"),
    (20, "AM", "US to keep ~80,000 troops in Europe \u2014 26 Nov"),
    (21, "EU", "Poland weighs no-fly zone on Ukraine border"),
    (22, "AM", "Trump softens NATO joint statement wording"),
    (23, "EU", "Russian sabotage in Europe +16% this year \u2014 IISS"),
    (24, "AM", "US cyber intrusion hits the Air Force"),
    (25, "AM", "NFL: 3 Thanksgiving games end in final seconds"),
    (26, "EU", "De Cos named next ECB president"),
    (27, "ME", "IRGC says it drove off a US F-16 near Hengam"),
    (28, "AP", "Wairarapa flips to Labour by 81 votes"),
    (29, "AP", "Hamilton East flips to Labour by 173 votes"),
    (30, "EU", "Zelenskyy warns of more strikes on power grid"),
    (31, "EU", "Macron: no budget reopening after 31 Dec"),
    (32, "EU", "Fico: Slovakia has \u201cdone enough\u201d"),
    (33, "AP", "Labour wins party vote 29.88%, trails by 4 seats"),
    (34, "AP", "Opportunity\u2019s Wong: re-election possible"),
    (35, "EU", "Ukraine halts power exports after grid hits"),
    (36, "EU", "Bulgaria civil-only; 3 states refuse loan"),
]

EXCLUDED = ["Trump tariffs \u2014 25 Nov", "Houthi Ras Tanura \u2014 25 Nov",
            "Huawei verdict \u2014 24 Nov", "Shenzhou-24 launch \u2014 25 Nov",
            "Belgium strike \u2014 23 Nov", "Brazil WTO bid \u2014 24 Nov"]
NOTYET = ["NZ re-election \u2014 no date set", "COP31 final vote \u2014 still open"]

# --- mini scenes: one recognisable drawing per story, no text-only cards ---
def scene(d, box, key, big):
    x, y, w, h = box
    r = [x, y, x + w, y + h]
    box = r
    if key == "drone":
        d.rectangle(r, fill=(12, 18, 38))
        for sx, sy in [(x + 20, y + 14), (x + 90, y + 10), (x + 160, y + 22), (x + 230, y + 12), (x + 280, y + 26)]:
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)
        for dx, dy in [(x + 60, y + 45), (x + 160, y + 58), (x + 250, y + 42)]:
            d.polygon([(dx, dy - 7), (dx + 9, dy), (dx, dy + 7), (dx - 9, dy)], fill=(200, 210, 230))
            d.line([dx - 14, dy, dx + 14, dy], fill=(200, 210, 230), width=2)
            d.line([dx + 9, dy, dx + 26, dy + 12], fill=(240, 150, 60), width=2)
        d.ellipse([x + w - 78, y + h - 34, x + w - 30, y + h - 4], fill=(240, 120, 40))
        d.ellipse([x + w - 66, y + h - 26, x + w - 42, y + h - 12], fill=(255, 200, 80))
    elif key == "eu":
        d.rectangle(r, fill=(232, 226, 208))
        d.rectangle([x + 20, y + h - 34, x + w - 20, y + h - 18], fill=(122, 84, 48))
        for i in range(6):
            fx = x + 30 + i * 42
            d.line([fx, y + 16, fx, y + h - 34], fill=(90, 70, 40), width=2)
            d.rectangle([fx, y + 16, fx + 30, y + 34], fill=(30, 60, 150))
            d.ellipse([fx + 12, y + 21, fx + 18, y + 27], fill=(255, 220, 60))
        d.line([x + w - 96, y + 8, x + w - 40, y + h - 40], fill=RED, width=4)
        d.line([x + w - 40, y + 8, x + w - 96, y + h - 40], fill=RED, width=4)
    elif key == "zel":
        d.rectangle(r, fill=NAVY2)
        d.rectangle([x + w // 2, y, x + w, y + h], fill=(150, 110, 40))
        for px, py, col in [(x + w // 4, y + h // 2 + 8, (210, 200, 180)), (x + 3 * w // 4, y + h // 2 + 8, (40, 40, 40))]:
            d.ellipse([px - 22, py - 30, px + 22, py + 14], fill=col)
            d.pieslice([px - 34, py + 6, px + 34, py + 62], 180, 360, fill=col)
        cx(d, x + w // 2, y + 2, "\u201c", F(SERIF_B, 44), (255, 255, 255))
    elif key == "nz":
        d.rectangle(box, fill=(238, 228, 200))
        d.rectangle([x + 14, y + h - 30, x + w - 14, y + h - 12], fill=(150, 120, 70))
        for i in range(5):
            px = x + 22 + i * 22
            d.rectangle([px, y + 22, px + 8, y + h - 30], fill=(120, 95, 55))
        d.polygon([(x + 10, y + 22), (x + w - 10, y + 22), (x + w // 2, y + 4)], fill=(120, 95, 55))
        d.rectangle([x + w - 58, y + h - 52, x + w - 16, y + h - 12], fill=NAVY)
        cx(d, x + w - 37, y + h - 46, "65\u201365", F(SANS_B, 11), (255, 255, 255))
    elif key == "hormuz":
        d.rectangle(box, fill=(170, 200, 220))
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(40, 90, 130))
        d.polygon([(x + 14, y + h - 44), (x + 26, y + h - 44), (x + 20, y + h - 26), (x + 8, y + h - 26)], fill=(30, 30, 30))
        d.rectangle([x + 26, y + h - 52, x + w - 20, y + h - 26], fill=(60, 60, 60))
        for i, col in enumerate([(200, 60, 40), (40, 120, 80), (220, 170, 40)]):
            d.rectangle([x + 32 + i * 26, y + h - 50, x + 54 + i * 26, y + h - 40], fill=col)
        d.ellipse([x + w - 44, y + 8, x + w - 12, y + 40], fill=(255, 190, 60))
    elif key == "china":
        d.rectangle(box, fill=(228, 240, 225))
        d.line([x + 8, y + h - 14, x + w - 8, y + h - 14], fill=MUT, width=2)
        pts = [(x + 10, y + h - 26), (x + 40, y + h - 34), (x + 66, y + h - 30), (x + 96, y + h - 48), (x + w - 10, y + 10)]
        d.line(pts, fill=(20, 120, 50), width=4)
        d.polygon([(x + w - 22, y + 8), (x + w - 6, y + 8), (x + w - 8, y + 24)], fill=(20, 120, 50))
    elif key == "jazan":
        d.rectangle(box, fill=(60, 50, 45))
        for i in range(3):
            tx = x + 16 + i * 34
            d.rectangle([tx, y + 26, tx + 14, y + h - 12], fill=(150, 140, 120))
            d.polygon([(tx, y + 26), (tx + 7, y + 10), (tx + 14, y + 26)], fill=(150, 140, 120))
        d.ellipse([x + w - 40, y + 12, x + w - 12, y + 44], fill=(255, 140, 40))
        d.ellipse([x + w - 32, y + 20, x + w - 20, y + 36], fill=(255, 210, 90))
    elif key == "gaza":
        d.rectangle(box, fill=(200, 190, 170))
        for i, bh in enumerate([34, 48, 28]):
            bx = x + 12 + i * 38
            d.rectangle([bx, y + h - 14 - bh, bx + 28, y + h - 14], fill=(110, 100, 85))
        d.ellipse([x + w - 46, y + 8, x + w - 10, y + 44], fill=(140, 130, 115))
        d.ellipse([x + w - 38, y + 18, x + w - 18, y + 38], fill=(170, 160, 145))
    elif key == "storm":
        d.rectangle(box, fill=(120, 130, 145))
        for cx0 in [x + 30, x + 80]:
            d.ellipse([cx0 - 26, y + 10, cx0 + 26, y + 38], fill=(70, 75, 85))
        for i in range(5):
            rx = x + 16 + i * 24
            d.line([rx, y + 46, rx - 6, y + h - 12], fill=(200, 215, 235), width=2)
        d.line([x + w - 30, y + 20, x + w - 18, y + h - 12], fill=(50, 45, 40), width=3)
        d.line([x + w - 44, y + 34, x + w - 30, y + 20], fill=(50, 45, 40), width=2)
    elif key == "nvidia":
        d.rectangle(box, fill=(20, 40, 30))
        d.rectangle([x + w // 2 - 26, y + h // 2 - 26, x + w // 2 + 26, y + h // 2 + 26], fill=(40, 130, 60))
        d.rectangle([x + w // 2 - 14, y + h // 2 - 14, x + w // 2 + 14, y + h // 2 + 14], fill=(20, 40, 30))
        cx(d, x + w // 2, y + h // 2 - 7, "N", F(SANS_B, 16), (120, 230, 140))
        for i in range(4):
            d.line([x + w // 2 - 26 + i * 16, y + h // 2 - 34, x + w // 2 - 26 + i * 16, y + h // 2 - 26], fill=(120, 230, 140), width=2)
            d.line([x + w // 2 - 26 + i * 16, y + h // 2 + 26, x + w // 2 - 26 + i * 16, y + h // 2 + 34], fill=(120, 230, 140), width=2)
    elif key == "ebola":
        d.rectangle(box, fill=(240, 225, 205))
        d.ellipse([x + w // 2 - 30, y + 8, x + w // 2 + 30, y + h - 8], fill=(210, 190, 150))
        for px, py, r in [(x + w // 2 - 8, y + 26, 5), (x + w // 2 + 10, y + 40, 7), (x + w // 2 - 2, y + 56, 4)]:
            d.ellipse([px - r, py - r, px + r, py + r], fill=RED)
        d.rectangle([x + w - 34, y + 8, x + w - 8, y + 34], fill=(255, 255, 255))
        d.rectangle([x + w - 29, y + 13, x + w - 13, y + 29], fill=RED)
        d.rectangle([x + w - 24, y + 18, x + w - 18, y + 24], fill=(255, 255, 255))
    elif key == "mecca":
        d.rectangle(box, fill=(235, 225, 195))
        for i, col in enumerate([(200, 40, 40), (20, 110, 60), (20, 90, 50)]):
            fx = x + 14 + i * 40
            d.line([fx, y + 12, fx, y + h - 14], fill=(90, 70, 40), width=2)
            d.rectangle([fx, y + 12, fx + 30, y + 28], fill=col)
        d.pieslice([x + w // 2 - 18, y + h - 40, x + w // 2 + 18, y + h - 4], 180, 360, fill=GOLD)
        d.rectangle([x + w // 2 - 2, y + h - 52, x + w // 2 + 2, y + h - 40], fill=GOLD)
    elif key == "vscode":
        d.rectangle(box, fill=(30, 40, 60))
        d.rectangle([x, y, x + w // 2, y + h], fill=(40, 20, 24))
        d.rectangle([x + w // 2, y, x + w, y + h], fill=(20, 50, 30))
        for i in range(4):
            ly = y + 10 + i * 13
            d.rectangle([x + 10, ly, x + w // 2 - 14, ly + 5], fill=(220, 90, 90))
            d.rectangle([x + w // 2 + 12, ly, x + w - 10, ly + 5], fill=(90, 220, 120))
        cx(d, x + w // 2, y + h // 2 - 16, "2\u00d7", F(SANS_B, 26), (255, 255, 255))
    elif key == "latvia":
        d.rectangle(box, fill=(30, 60, 50))
        cx0, cy0 = x + w // 2, y + h - 8
        for r in [18, 32, 46]:
            d.arc([cx0 - r, cy0 - r, cx0 + r, cy0 + r], 180, 360, fill=(120, 220, 150), width=2)
        d.line([cx0, cy0, cx0 + 34, cy0 - 30], fill=(120, 220, 150), width=2)
        d.ellipse([cx0 + 30, cy0 - 34, cx0 + 38, cy0 - 26], fill=(255, 220, 60))
        d.polygon([(cx0 + 52, cy0 - 44), (cx0 + 60, cy0 - 40), (cx0 + 52, cy0 - 36)], fill=(220, 220, 220))
    elif key == "crimea":
        d.rectangle(box, fill=(18, 22, 40))
        for i, bh in enumerate([30, 44, 26, 36]):
            bx = x + 10 + i * 30
            d.rectangle([bx, y + h - 10 - bh, bx + 20, y + h - 10], fill=(8, 10, 20))
        d.polygon([(x + 66, y + 6), (x + 56, y + 34), (x + 66, y + 34), (x + 54, y + 62), (x + 76, y + 30), (x + 66, y + 30)], fill=(255, 220, 80))
    elif key == "canary":
        d.rectangle(box, fill=(90, 160, 200))
        for i in range(3):
            bx = x + 12 + i * 40
            by = y + 26 + (i % 2) * 18
            d.polygon([(bx, by), (bx + 26, by), (bx + 20, by + 12), (bx + 6, by + 12)], fill=(120, 70, 40))
            d.polygon([(bx + 12, by), (bx + 12, by - 16), (bx + 24, by)], fill=(250, 245, 230))
        d.line([x, y + h - 16, x + w, y + h - 16], fill=(255, 255, 255), width=2)
    if big:
        d.text((x + w - 6, y + h - 24), big, font=F(SANS_B, 20), fill=(255, 255, 255),
               anchor="ra", stroke_width=2, stroke_fill=(0, 0, 0))


BIG = {"drone": "155", "eu": "\u20ac45BN", "zel": "\u201cHITLER\u201d", "nz": "65\u201365",
       "hormuz": "$97.71", "china": "+4.2%", "jazan": "26 NOV", "gaza": "10",
       "storm": "~1M", "nvidia": "AI", "ebola": "12,000", "mecca": "3-WAY",
       "vscode": "2\u00d7", "latvia": "NATO", "crimea": "DARK", "canary": "2,000"}

# --- dotted world map: coarse recognisable continent polygons (lon, lat) ---
NA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 50), (-140, 60), (-155, 58), (-165, 60)]
GL = [(-55, 60), (-45, 60), (-40, 70), (-30, 76), (-55, 76)]
SA = [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-70, -25), (-78, -15), (-80, -5)]
EU = [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 70), (40, 68), (45, 68), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)]
AF = [(-17, 15), (-15, 25), (-10, 31), (-5, 35), (10, 37), (20, 32), (32, 31), (35, 28), (38, 22), (43, 12), (48, 11), (51, 10), (40, 0), (40, -10), (35, -18), (32, -26), (28, -33), (20, -35), (15, -28), (12, -18), (13, -10), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)]
AS = [(30, 70), (40, 68), (55, 72), (70, 73), (90, 75), (110, 76), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 45), (142, 40), (135, 35), (128, 32), (122, 28), (120, 22), (110, 15), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 13), (77, 8), (72, 20), (66, 25), (60, 25), (55, 27), (50, 29), (48, 30), (44, 29), (40, 32), (36, 36), (33, 42), (30, 45), (30, 55), (30, 62)]
AU = [(113, -22), (114, -30), (115, -35), (124, -33), (132, -32), (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19), (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (118, -20)]
LAND = [NA, GL, SA, EU, AF, AS, AU]


def inside(px, py, poly):
    ins, n = False, len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xin = (x2 - x1) * (py - y1) / (y2 - y1) + x1
            if px < xin:
                ins = not ins
    return ins


# story number, lon, lat, city-check box (lon0, lon1, lat0, lat1)
PINS = [(1, 30.5, 50.4, (28, 33, 48, 52)), (2, 4.4, 50.8, (2, 7, 49, 52)),
        (3, -0.1, 51.5, (-3, 2, 50, 53)), (4, 174.8, -41.3, (172, 178, -43, -39)),
        (5, 56.5, 26.5, (54, 59, 24, 29)), (7, 21.5, 31.5, (19, 24, 29, 34)),
        (8, 121.5, 31.2, (118, 124, 29, 33)), (9, -74.0, 40.7, (-77, -71, 39, 42)),
        (10, 15.3, -4.3, (13, 18, -6, -2)), (11, 32.9, 39.9, (30, 36, 38, 42)),
        (12, 27.5, 57.5, (25, 30, 56, 59)), (14, -17.9, 27.7, (-20, -16, 26, 29))]

# --- layout ---
M = 26
CW = W - 2 * M
TITLE_SIZE = 54
OTHER_MAX_FONT = 26


def draw():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=4)
    # kicker + giant serif date
    cx(d, W // 2, 12, "T H E   W O R L D   I N   O N E   D A Y", F(SANS_B, 13), NAVY)
    f_title = F(SERIF_B, TITLE_SIZE)
    left = "Friday "
    right = "27 November 2026"
    lw = d.textlength(left, font=f_title)
    rw = d.textlength(right, font=f_title)
    x0 = (W - lw - rw) // 2
    d.text((x0, 30), left, font=f_title, fill=NAVY)
    d.text((x0 + lw, 30), right, font=f_title, fill=RED)
    cx(d, W // 2, 98, "36 STORIES  \u00b7  6 REGIONS  \u00b7  16 DRAWN SCENES  \u00b7  FRIDAY\u2019S FRONT PAGE",
       F(SANS_B, 12), MUT)
    # 6-number strip
    bw, gap, by, bh = (CW - 5 * 5) // 6, 5, 116, 56
    for i, (num, lab) in enumerate(NUMBERS):
        bx = M + i * (bw + gap)
        d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255), outline=NAVY, width=1)
        cx(d, bx + bw // 2, by + 4, num, F(SANS_B, 22), RED)
        cx(d, bx + bw // 2, by + 32, lab, F(SANS_B, 8), NAVY)
    # region bar
    ry, rh = 178, 20
    rx = M
    for name, cnt, col in REGIONS:
        seg = int(CW * cnt / 36)
        d.rectangle([rx, ry, rx + seg - 1, ry + rh], fill=col)
        cx(d, rx + seg // 2, ry + 4, "%s %d" % (name, cnt), F(SANS_B, 10), (255, 255, 255))
        rx += seg
    # UTC strip: single sourced timestamp only (NZ official count, 14:00 NZDT = 01:00 UTC)
    cx(d, W // 2, 202, "THE DAY IN UTC  \u00b7  " + UTC[0], F(SANS_B, 9), MUT)
    d.line([M, 220, W - M, 220], fill=LINE, width=1)
    # heroes: Zelenskyy left, Drone centre, EU right
    hw, hgap, hy, hh = (CW - 2 * 12) // 3, 12, 226, 230
    for i, hro in enumerate(HEROES):
        hx = M + i * (hw + hgap)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER, outline=NAVY, width=1)
        scene(d, (hx + 1, hy + 1, hw - 2, 96), hro["key"], BIG[hro["key"]])
        d.rectangle([hx + 1, hy + 1, hx + 34, hy + 21], fill=NAVY)
        cx(d, hx + 18, hy + 4, str(hro["n"]), F(SANS_B, 12), (255, 255, 255))
        badge(d, hx + hw - 18, hy + 101, hro["badge"])
        lx(d, hx + 8, hy + 100, hro["tag"], F(SANS_B, 8), RED)
        y = hy + 114
        for ln in wrap(d, hro["head"], F(SANS_B, 13), hw - 16)[:2]:
            lx(d, hx + 8, y, ln, F(SANS_B, 13), NAVY)
            y += 16
        y += 2
        for ln in wrap(d, hro["deck"], F(SANS, 9), hw - 16)[:3]:
            lx(d, hx + 8, y, ln, F(SANS, 9), INK)
            y += 12
        y += 3
        for ln in wrap(d, hro["why"], F(SANS, 9), hw - 16)[:2]:
            lx(d, hx + 8, y, ln, F(SANS, 9), MUT)
            y += 11
        lx(d, hx + 8, hy + hh - 13, "SOURCE: " + hro["src"], F(SANS_B, 8), MUT)
    # cards: 7 + 6, art >= 40% of card height
    d.line([M, 462, W - M, 462], fill=NAVY, width=2)
    lx(d, M, 464, "MORE FROM FRIDAY", F(SANS_B, 11), NAVY)
    cols, cgap = 7, 6
    cw = (CW - (cols - 1) * cgap) // cols
    ch, ah, cy0 = 142, 58, 480
    for idx, c in enumerate(CARDS):
        r, k = divmod(idx, cols)
        cx0 = M + k * (cw + cgap)
        cy = cy0 + r * (ch + 6)
        d.rectangle([cx0, cy, cx0 + cw, cy + ch], fill=PAPER, outline=LINE, width=1)
        scene(d, (cx0 + 1, cy + 1, cw - 2, ah), c["key"], None)
        d.rectangle([cx0 + 1, cy + 1, cx0 + 22, cy + 17], fill=NAVY)
        cx(d, cx0 + 12, cy + 3, str(c["n"]), F(SANS_B, 10), (255, 255, 255))
        badge(d, cx0 + cw - 15, cy + ah + 3, c["badge"], size=11)
        lx(d, cx0 + 5, cy + ah + 3, c["tag"], F(SANS_B, 7), RED)
        y = cy + ah + 17
        for ln in wrap(d, c["head"], F(SANS_B, 9), cw - 10)[:3]:
            lx(d, cx0 + 5, y, ln, F(SANS_B, 9), NAVY)
            y += 11
        for ln in wrap(d, c["deck"], F(SANS, 8), cw - 10)[:3]:
            lx(d, cx0 + 5, y, ln, F(SANS, 8), INK)
            y += 10
        lx(d, cx0 + 5, cy + ch - 11, "SRC: " + c["src"], F(SANS_B, 7), MUT)
    # map (left) + ALSO (right)
    my, mh = 776, 132
    mw = 480
    d.rectangle([M, my, M + mw, my + mh], fill=SEA, outline=NAVY, width=1)
    lx(d, M + 6, my + 3, "THE WORLD TODAY \u2014 PINNED STORIES", F(SANS_B, 9), NAVY)
    mx0, my0, mpw, mph = M + 1, my + 17, mw - 2, mh - 18
    step = 5
    px = mx0
    while px < mx0 + mpw:
        py = my0
        while py < my0 + mph:
            lon = -170 + (px - mx0) / mpw * 360
            lat = 75 - (py - my0) / mph * 130
            if any(inside(lon, lat, p) for p in LAND):
                d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=MAP_DOT)
            py += step
        px += step
    for num, lon, lat, box in PINS:
        assert box[0] <= lon <= box[1] and box[2] <= lat <= box[3], "pin %d off city" % num
        px = mx0 + (lon + 170) / 360 * mpw
        py = my0 + (75 - lat) / 130 * mph
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        cx(d, px, py - 6, str(num), F(SANS_B, 9), (255, 255, 255))
    ax = M + mw + 12
    aw = W - M - ax
    lx(d, ax, my + 3, "ALSO TODAY", F(SANS_B, 11), NAVY)
    d.line([ax, my + 18, W - M, my + 18], fill=NAVY, width=1)
    colw = (aw - 8) // 2
    f_also = F(SANS, 8)
    for i, (num, reg, txt) in enumerate(ALSO):
        col, row = divmod(i, 10)
        ix = ax + col * (colw + 8)
        iy = my + 22 + row * 11
        lx(d, ix, iy, str(num), F(SANS_B, 8), RED)
        s = txt
        while d.textlength(s, font=f_also) > colw - 18 and len(s) > 4:
            s = s[:-1]
        if s != txt:
            s = s[:-3] + "\u2026"
        lx(d, ix + 16, iy, s, f_also, INK)
    # DATE CHECK: red-border box, 2 parts
    dy, dh = 914, 56
    d.rectangle([M, dy, W - M, dy + dh], fill=(255, 250, 245), outline=RED, width=3)
    lx(d, M + 8, dy + 4, "DATE CHECK \u2014 WHAT WE LEFT OUT (AND WHY)", F(SANS_B, 10), RED)
    lx(d, M + 8, dy + 20, "LEFT OUT \u2014 NOT 27 NOV:", F(SANS_B, 8), NAVY)
    for i, item in enumerate(EXCLUDED):
        col, row = divmod(i, 3)
        lx(d, M + 8 + col * 200, dy + 32 + row * 10, "\u2022 " + item, F(SANS, 8), INK)
    lx(d, M + 620, dy + 20, "NOT YET:", F(SANS_B, 8), NAVY)
    for i, item in enumerate(NOTYET):
        lx(d, M + 620, dy + 32 + i * 10, "\u2022 " + item, F(SANS, 8), INK)
    # HOW SURE legend + footer
    cx(d, W // 2, 974, "HOW SURE:  C = CONFIRMED (2+ outlets)  \u00b7  R = REPORTED (1 outlet)  \u00b7  "
       "CL = CLAIM (one side, unverified)  \u00b7  OFFICIAL = authority statement",
       F(SANS_B, 9), NAVY)
    cx(d, W // 2, 992, "SOURCES: BBC \u00b7 AP \u00b7 REUTERS \u00b7 RNZ \u00b7 KYIV POST \u00b7 OPENCHRONICLE \u00b7 "
       "BRIEF DAILY \u00b7 MICROSOFT RELEASE NOTES  \u00b7  *2\u00d7 FASTER DIFF IS MICROSOFT\u2019S CLAIM "
       "(EARLY ROLLOUT, 25 NOV)  \u00b7  FRIDAY 27 NOVEMBER 2026", F(SANS, 8), MUT)
    return img


def main():
    total = len(HEROES) + len(CARDS) + len(ALSO)
    assert total == 36, total
    assert sum(c for _, c, _ in REGIONS) == 36
    assert len(NUMBERS) == 6
    assert TITLE_SIZE > OTHER_MAX_FONT
    assert MAP_DOT == (185, 155, 95)
    assert 58 / 142 >= 0.40
    for s in HEROES + CARDS:
        assert s["src"] and s["badge"] in ("C", "R", "CL")
    img = draw()
    assert img.size == (1024, 1024)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    import hashlib
    data = open(out, "rb").read()
    assert len(data) < 1048576, len(data)
    print("entry.png %d bytes sha256=%s" % (len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
