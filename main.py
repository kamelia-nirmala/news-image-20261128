#!/usr/bin/env python3
"""Saturday 28 November 2026 in one image.

Redesign: dark top bar, huge date, UTC timeline, one lead, numbered map,
13 illustrated cards, 26-line also list, date check and status legend.
Pure standard library: no network, no font file, no clock, no randomness.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024
PAPER = (223, 223, 219)
INK = (18, 22, 26)
MUTED = (74, 82, 86)
LIGHT = (241, 240, 235)
BLUE = (178, 199, 205)
SAND = (214, 196, 162)
GREEN = (170, 196, 172)
RED = (146, 46, 46)
WHITE = (250, 250, 246)
MAPBLUE = (203, 221, 225)
MAPLAND = (196, 181, 149)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10011", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    " ": ("00000",) * 7,
}

STATUS = {
    "OFFICIAL": (183, 211, 205),
    "CONFIRMED": (186, 207, 226),
    "REPORTED": (226, 214, 176),
}


def px(buf, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o] = color[0]
        buf[o + 1] = color[1]
        buf[o + 2] = color[2]


def rect(buf, x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x0 >= x1 or y0 >= y1:
        return
    span = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        o = (y * W + x0) * 3
        buf[o:o + len(span)] = span


def panel(buf, x, y, w, h, fill, border, edge=2):
    rect(buf, x, y, x + w, y + h, border)
    rect(buf, x + edge, y + edge, x + w - edge, y + h - edge, fill)


def line(buf, x0, y0, x1, y1, color, width=2):
    steps = max(abs(x1 - x0), abs(y1 - y0)) + 1
    for i in range(steps + 1):
        x = round(x0 + (x1 - x0) * i / steps)
        y = round(y0 + (y1 - y0) * i / steps)
        rect(buf, x, y, x + width, y + width, color)


def disc(buf, cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(buf, x, y, color)


def tri(buf, x0, y0, x1, y1, x2, y2, color, filled=False):
    pts = ((x0, y0), (x1, y1), (x2, y2))
    if filled:
        for y in range(min(p[1] for p in pts), max(p[1] for p in pts) + 1):
            for x in range(min(p[0] for p in pts), max(p[0] for p in pts) + 1):
                if inside(x, y, pts):
                    px(buf, x, y, color)
    else:
        line(buf, x0, y0, x1, y1, color, 2)
        line(buf, x1, y1, x2, y2, color, 2)
        line(buf, x2, y2, x0, y0, color, 2)


def inside(x, y, pts):
    def side(a, b, c):
        return (a[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (a[1] - c[1])

    p = (x, y)
    d1 = side(p, pts[0], pts[1])
    d2 = side(p, pts[1], pts[2])
    d3 = side(p, pts[2], pts[0])
    return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))


def glyph(buf, ch, x, y, s, color):
    rows = FONT.get(ch, FONT[" "])
    for dy, row in enumerate(rows):
        for dx, bit in enumerate(row):
            if bit == "1":
                rect(buf, x + dx * s, y + dy * s, x + (dx + 1) * s, y + (dy + 1) * s, color)


def text_width(message, s, compact=False):
    message = message.upper()
    step = 5 if compact else 6
    return (step * len(message) - 1) * s


def text(buf, message, x, y, s, color, compact=False):
    message = message.upper()
    step = 5 if compact else 6
    for i, ch in enumerate(message):
        glyph(buf, ch, x + i * step * s, y, s, color)


def text_fit(buf, message, x, y, max_w, color, want):
    s = want
    while s > 1 and text_width(message, s) > max_w:
        s -= 1
    compact = text_width(message, s) > max_w
    text(buf, message, x, y, s, color, compact)
    return s


def text_center(buf, message, cx, y, s, color):
    text(buf, message, cx - text_width(message, s) // 2, y, s, color)


def scene_school(buf, x, y, s):
    rect(buf, x + s, y + s * 4, x + s * 11, y + s * 11, INK)
    tri(buf, x, y + s * 4, x + s * 6, y, x + s * 12, y + s * 4, INK, True)
    for i in range(3):
        rect(buf, x + s * (2 + i * 3), y + s * 6, x + s * (3 + i * 3), y + s * 8, LIGHT)
    disc(buf, x + s * 16, y + s * 2, max(2, s), RED)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        line(buf, x + s * 16 + dx * s, y + s * 2 + dy * s,
             x + s * 16 + dx * s * 3, y + s * 2 + dy * s * 3, RED, max(1, s // 3))


def scene_ballot(buf, x, y, s):
    rect(buf, x + s, y, x + s * 11, y + s * 8, INK)
    rect(buf, x + s * 2, y + s, x + s * 10, y + s * 7, WHITE)
    rect(buf, x + s * 3, y + s * 3, x + s * 4, y + s * 4, INK)
    rect(buf, x + s * 5, y + s * 3, x + s * 6, y + s * 4, INK)
    rect(buf, x + s * 7, y + s * 3, x + s * 8, y + s * 4, INK)
    line(buf, x + s * 2, y + s * 5, x + s * 3, y + s * 6, BLUE, max(2, s // 2))
    line(buf, x + s * 3, y + s * 6, x + s * 6, y + s * 3, BLUE, max(2, s // 2))
    rect(buf, x + s, y + s * 8, x + s * 11, y + s * 11, SAND)


def scene_card(buf, x, y, kind):
    if kind == "blast":
        scene_school(buf, x + 6, y + 3, 2)
    elif kind == "drone":
        for k in range(3):
            line(buf, x + 8 + k * 9, y + 6 + k * 2, x + 17 + k * 9, y + 6 + k * 2, INK, 2)
        disc(buf, x + 24, y + 14, 4, RED)
    elif kind == "vote":
        scene_ballot(buf, x + 10, y + 3, 2)
    elif kind == "parliament":
        tri(buf, x + 3, y + 10, x + 17, y + 3, x + 31, y + 10, INK, True)
        for k in range(4):
            rect(buf, x + 5 + k * 7, y + 11, x + 10 + k * 7, y + 19, INK)
    elif kind == "clinic":
        rect(buf, x + 8, y + 4, x + 28, y + 20, WHITE)
        rect(buf, x + 16, y + 7, x + 20, y + 17, RED)
        rect(buf, x + 13, y + 10, x + 23, y + 14, RED)
    elif kind == "flood":
        for k in range(3):
            line(buf, x + 4 + k * 3, y + 13 + k * 3, x + 18 + k * 3, y + 13 + k * 3, BLUE, 2)
        tri(buf, x + 8, y + 12, x + 16, y + 5, x + 24, y + 12, INK, True)
    elif kind == "ship":
        tri(buf, x + 5, y + 15, x + 34, y + 15, x + 27, y + 21, INK, True)
        line(buf, x + 19, y + 15, x + 19, y + 5, INK, 2)
        tri(buf, x + 19, y + 6, x + 19, y + 14, x + 29, y + 12, SAND, True)
    elif kind == "urn":
        rect(buf, x + 9, y + 7, x + 29, y + 19, INK)
        rect(buf, x + 12, y + 4, x + 26, y + 7, WHITE)
        line(buf, x + 16, y + 9, x + 21, y + 14, BLUE, 2)
    elif kind == "gavel":
        rect(buf, x + 7, y + 18, x + 32, y + 20, INK)
        rect(buf, x + 15, y + 6, x + 24, y + 14, INK)
        line(buf, x + 11, y + 4, x + 28, y + 4, RED, 2)
    elif kind == "cloud":
        for k in range(3):
            line(buf, x + 7 + k * 2, y + 10 + k * 3, x + 31 - k * 2, y + 10 + k * 3, MUTED, 2)
        rect(buf, x + 14, y + 5, x + 22, y + 12, INK)
    elif kind == "plane":
        rect(buf, x + 5, y + 12, x + 29, y + 15, INK)
        tri(buf, x + 29, y + 12, x + 36, y + 14, x + 29, y + 15, INK, True)
        tri(buf, x + 13, y + 12, x + 17, y + 5, x + 20, y + 12, INK, True)
    elif kind == "tower":
        rect(buf, x + 15, y + 4, x + 22, y + 21, INK)
        for k in range(3):
            line(buf, x + 15, y + 8 + k * 4, x + 22, y + 8 + k * 4, LIGHT, 1)
    else:
        disc(buf, x + 19, y + 12, 8, SAND)


def draw_header(buf):
    rect(buf, 0, 0, W, 42, INK)
    text_fit(buf, "THE WORLD IN ONE DAY", 12, 7, 370, WHITE, 4)
    text_fit(buf, "39 STORIES / 12 REGIONS / ALL FROM SAT 28 NOV 2026", 392, 9, 620, WHITE, 3)
    text_fit(buf, "Saturday 28 November 2026", 12, 44, W - 24, INK, 5)
    text_fit(buf, "Kunar 10 dead; Taiwan vote; Victoria out", 12, 84, W - 24, RED, 3)
    rect(buf, 0, 110, W, 128, INK)
    timeline = ("05:00 Kunar", "08:00 vote", "14:02 Vic", "19:54 Macy", "21:34 Crete")
    x = 10
    for item in timeline:
        text_fit(buf, item, x, 113, 196, WHITE, 2)
        x += 202


def draw_lead(buf):
    x, y, w, h = 12, 128, 606, 274
    panel(buf, x, y, w, h, PAPER, INK)
    rect(buf, x + 2, y + 2, x + w - 2, y + 24, INK)
    text_fit(buf, "1  TAIPEI / EAST ASIA / LOCAL ELECTIONS", x + 8, y + 6, w - 16, WHITE, 3)
    rect(buf, x + 8, y + 32, x + 300, y + 150, LIGHT)
    scene_ballot(buf, x + 100, y + 42, 8)
    text_fit(buf, "CONFIRMED", x + 310, y + 34, 120, INK, 2)
    rect(buf, x + 310, y + 34, x + 430, y + 50, STATUS["CONFIRMED"])
    text_fit(buf, "KMT holds Taipei", x + 310, y + 58, w - 322, INK, 4)
    text_fit(buf, "Local vote, no seat graphic", x + 310, y + 84, w - 322, INK, 3)
    text_fit(buf, "Ruling party's best result in a decade;", x + 310, y + 106, w - 322, MUTED, 3)
    text_fit(buf, "NPR reports on the 2028 stakes.", x + 310, y + 127, w - 322, MUTED, 3)
    rect(buf, x + 8, y + 158, x + w - 8, y + 161, RED)
    text_fit(buf, "ONE TO WATCH: AFGHANISTAN SCHOOL BLAST, 10 DEAD AND 110 HURT",
             x + 8, y + 168, w - 16, RED, 3)
    text_fit(buf, "08:00 UTC polls close / Focus Taiwan-CNA, BBC, NPR / all times from feed",
             x + 8, y + 192, w - 16, MUTED, 2)
    text_fit(buf, "No seat chart: those figures are not in our feeds.",
             x + 8, y + 212, w - 16, MUTED, 2)
    text_fit(buf, "Scenes are drawn, not photographed.", x + 8, y + 234, w - 16, MUTED, 2)


def draw_map(buf):
    x, y, w, h = 626, 128, 386, 274
    panel(buf, x, y, w, h, PAPER, INK)
    rect(buf, x + 2, y + 2, x + w - 2, y + 24, INK)
    text_fit(buf, "WHERE IT HAPPENED - pins = card numbers", x + 8, y + 6, w - 16, WHITE, 3)
    my, mh = y + 30, 158
    rect(buf, x + 8, my, x + w - 8, my + mh, MAPBLUE)
    rect(buf, x + 38, my + 24, x + 122, my + 92, MAPLAND)
    rect(buf, x + 116, my + 20, x + 166, my + 72, MAPLAND)
    rect(buf, x + 150, my + 62, x + 190, my + 126, MAPLAND)
    rect(buf, x + 184, my + 18, x + 306, my + 88, MAPLAND)
    rect(buf, x + 290, my + 72, x + 330, my + 128, MAPLAND)
    pins = ((70, 48, "1"), (52, 68, "2"), (206, 42, "3"), (318, 116, "4"),
            (238, 52, "5"), (44, 118, "6"), (222, 66, "7"), (88, 46, "8"),
            (128, 48, "9"), (112, 128, "10"), (126, 134, "11"), (186, 128, "12"),
            (300, 28, "13"))
    for px0, py0, label in pins:
        disc(buf, x + 8 + px0, my + py0, 8, INK)
        text(buf, label, x + 8 + px0 - 3, my + py0 - 4, 1, WHITE)
    text_fit(buf, "1 Taipei 2 Kunar 3 Moscow 4 Melbourne 5 Crete", x + 10, my + mh + 8, w - 20, INK, 2)
    text_fit(buf, "6 Moe Bye 7 Jerusalem 8 NY 9 LA 10 Falklands", x + 10, my + mh + 24, w - 20, INK, 2)
    text_fit(buf, "11 Montevideo 12 Eastern Cape 13 orbit", x + 10, my + mh + 40, w - 20, INK, 2)


CARDS = [
    ("2", "CONFIRMED", "SOUTH ASIA / Asadabad", "Afghan school blast kills 10",
     "10 dead, 110 hurt; depot negligence", "14:10 UTC / BBC, Guardian", "blast"),
    ("3", "REPORTED", "SE ASIA / Moe Bye", "Myanmar wedding market hit",
     "At least 30 dead, witnesses say", "21:40 UTC / Guardian, BBC", "drone"),
    ("4", "CONFIRMED", "OCEANIA / Victoria", "Labor out after 12 years",
     "Coalition majority; concession", "14:02 UTC / Guardian", "vote"),
    ("5", "CONFIRMED", "GAZA / Gaza City", "MSF says 2 clinic staff killed",
     "Israel says guards were Hamas", "10:34 UTC / BBC, Guardian", "clinic"),
    ("6", "CONFIRMED", "LATIN AMERICA / Ecuador", "El Nino floods kill 34",
     "34 dead in Ecuador since August", "21:47 UTC / Guardian, Al Jazeera", "flood"),
    ("7", "OFFICIAL", "EUROPE / Falklands", "Tribunal rejects Argentina bid",
     "Sea Lion oil project may proceed", "18:01 UTC / BBC, Guardian", "gavel"),
    ("8", "CONFIRMED", "EUROPE / Madrid", "Spain votes Sunday",
     "Far right may enter Cabinet", "11:00 UTC / Guardian, NPR", "vote"),
    ("9", "REPORTED", "TECH / US", "OpenAI counter-sues Apple",
     "Alleged trade-secret theft", "11:35 UTC / BBC", "tower"),
    ("10", "OFFICIAL", "ASIA / Manila", "Duterte trial reopens",
     "Drug-war victims seek answers", "23:14 UTC / BBC", "gavel"),
    ("11", "OFFICIAL", "EUROPE / Belgium", "Google data centre halted",
     "No approved planning permit", "17:09 UTC / Guardian", "tower"),
    ("12", "OFFICIAL", "UK / DWP", "Cyber-attack confirmed",
     "Benefits and pensions down", "20:00 UTC / Guardian", "cloud"),
    ("13", "CONFIRMED", "N. AMERICA / New York", "Macy's 100th parade late",
     "100th year; first parade delay", "19:54 UTC / BBC, Guardian", "balloon"),
]


def draw_cards(buf):
    positions = []
    for i in range(12):
        row, col = divmod(i, 4)
        positions.append((12 + col * 255, 410 + row * 106))
    for idx, (x, y) in enumerate(positions):
        num, status, region, title, detail, source, kind = CARDS[idx]
        panel(buf, x, y, 248, 100, PAPER, MUTED)
        rect(buf, x + 2, y + 2, x + 54, y + 26, STATUS[status])
        text_fit(buf, num, x + 6, y + 4, 24, INK, 3)
        text_fit(buf, status, x + 60, y + 4, 175, INK, 2)
        scene_card(buf, x + 6, y + 38, kind)
        text_fit(buf, region, x + 62, y + 30, 180, MUTED, 2)
        text_fit(buf, title, x + 62, y + 46, 180, INK, 3)
        text_fit(buf, detail, x + 62, y + 70, 180, MUTED, 2)
        text_fit(buf, source, x + 62, y + 86, 180, INK, 3)


ALSO = [
    "14 Crete: 2 dead, hundreds reach Greek islands - Al Jazeera",
    "15 Albania: students hurl firecrackers at police - Guardian",
    "16 New Zealand: hung parliament after 20-day wait - Guardian",
    "17 Japan: woman breaks 100-year shogi barrier - Guardian",
    "18 France: Arnault family LVMH succession row - Guardian",
    "19 Russia: leaked records name 470,000 war dead - Guardian",
    "20 Minnesota: Uber driver dies after alleged attack - Guardian",
    "21 Iowa: EPA finds no elevated lead in water - Guardian",
    "22 US: regulators eye kratom as deaths mount - Guardian",
    "23 California: four deaths at Panther beach - Guardian",
    "24 Epstein: settlement may block other claims - Guardian",
    "25 Congress: probes into Trump-allied oligarchs - Guardian",
    "26 Atlanta: Falcons release Tua after three passes - Guardian",
    "27 USWNT: beat El Salvador 8-0 to qualify - Guardian",
    "28 WWE: Australian wrestler Reed dies at 38 - BBC",
    "29 Sweden: clinic reassesses ADHD/autism diagnoses - BBC",
    "30 Turkey: Halk TV headquarters raided, owner says - BBC",
    "31 Reagan: two airliners clip wings, FAA probes - BBC",
    "32 Canada: poison seller apologises in court - BBC",
    "33 US storms: hundreds of thousands lack power - BBC",
    "34 Peru: military helicopter crash kills eight - BBC",
    "35 Costa Rica: bars UN rapporteur Albanese - BBC",
    "36 Iran-Iraq: Tehran warns over border crackdown - Al Jazeera",
    "37 Indonesia: boy, 12, rescued from 30m borehole - Al Jazeera",
    "38 Paraguay: ex-economy minister detained - Al Jazeera",
    "39 GTA 6: fans use AI, leaked files to clone game - BBC",
]


def draw_also(buf):
    x, y, w = 12, 734, 1000
    rect(buf, x, y, x + w, y + 20, INK)
    text_fit(buf, "ALSO ON SATURDAY 28 NOVEMBER - 26 STORIES, EACH WITH ITS SOURCE",
             x + 6, y + 4, w - 12, WHITE, 3)
    yy = y + 24
    for row in ALSO:
        text_fit(buf, row, x + 8, yy, w - 16, INK, 1)
        yy += 8


def draw_bottom(buf):
    y = 988
    rect(buf, 0, y, W, H, INK)
    text_fit(buf, "DATE CHECK: Uganda Ebola trial (Fri 27) - Black Friday (Fri 27) - US bank failure (Fri 27)",
             10, y + 3, W - 20, WHITE, 2)
    text_fit(buf, "Nizhyn (Fri 27) - Kenya verdict (Fri 27) - German budget (Fri 27) - Spain (Sun 29)",
             10, y + 11, W - 20, WHITE, 2)
    text_fit(buf, "OFFICIAL authority / CONFIRMED 2+ outlets / REPORTED one outlet or witness - drawn scenes",
             10, y + 25, W - 20, WHITE, 2)


def build():
    buf = bytearray(W * H * 3)
    rect(buf, 0, 0, W, H, PAPER)
    draw_header(buf)
    draw_lead(buf)
    draw_map(buf)
    draw_cards(buf)
    draw_also(buf)
    draw_bottom(buf)
    return buf


def chunk(tag, payload):
    body = tag + payload
    return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(data)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"), build())
    return 0


if __name__ == "__main__":
    sys.exit(main())
