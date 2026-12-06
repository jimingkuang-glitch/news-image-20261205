#!/usr/bin/env python3
"""One page, twelve stories: the world news of 5 December 2026.

A pure-stdlib Python 3 program. It paints a 1024x1024 newspaper front
page - masthead, date bar, and a 3-by-4 grid of story cards - with a
hand-made 5x7 pixel font, then writes the page out as a PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png by default).

Nothing here touches the network, reads the clock, or rolls dice, so
running it twice produces the same bytes twice.
"""

import binascii
import os
import struct
import zlib

# ------------------------------------------------------------------ font
# Glyphs for a 5-wide, 7-tall pixel font. Each glyph is one 35-character
# string: seven rows of five cells, top row first, '#' for ink.

FONT = {
    "A": ".###.#...##...#######...##...##...#",
    "B": "####.#...##...#####.#...##...#####.",
    "C": ".#####....#....#....#....#.....####",
    "D": "####.#...##...##...##...##...#####.",
    "E": "######....#....####.#....#....#####",
    "F": "######....#....####.#....#....#....",
    "G": ".#####....#....#.####...##...#.###.",
    "H": "#...##...##...#######...##...##...#",
    "I": "#####..#....#....#....#....#..#####",
    "J": "..###...#....#....#....#.#..#..##..",
    "K": "#...##..#.#.#..##...#.#..#..#.#...#",
    "L": "#....#....#....#....#....#....#####",
    "M": "#...###.###.#.##.#.##...##...##...#",
    "N": "#...###..##.#.##..###...##...##...#",
    "O": ".###.#...##...##...##...##...#.###.",
    "P": "####.#...##...#####.#....#....#....",
    "Q": ".###.#...##...##...##.#.##..#..##.#",
    "R": "####.#...##...#####.#.#..#..#.#...#",
    "S": ".#####....#.....###.....#....#####.",
    "T": "#####..#....#....#....#....#....#..",
    "U": "#...##...##...##...##...##...#.###.",
    "V": "#...##...##...##...##...#.#.#...#..",
    "W": "#...##...##...##.#.##.#.###.###...#",
    "X": "#...#.#.#...#....#....#...#.#.#...#",
    "Y": "#...##...#.#.#...#....#....#....#..",
    "Z": "#####....#...#...#...#...#....#####",
    "0": ".###.#..###.#.###..##...##...#.###.",
    "1": "..#...##....#....#....#....#..#####",
    "2": ".###.#...#....#...#...#...#...#####",
    "3": "#####...#...#.....#.....##...#.###.",
    "4": "...#...##..#.#.#..#.#####...#....#.",
    "5": "######....####.....#....##...#.###.",
    "6": ".###.#....#....####.#...##...#.###.",
    "7": "#####....#...#...#...#....#....#...",
    "8": ".###.#...##...#.###.#...##...#.###.",
    "9": ".###.#...##...#.####....#....#.###.",
    " ": "...................................",
    ".": "..........................##...##..",
    ",": ".....................##...##...#...",
    "'": ".##...##...#.......................",
    ":": "......##...##........##...##.......",
    ";": "......##...##........##...##...#...",
    "!": "..#....#....#....#....#.........#..",
    "?": ".###.#...#....#..##...#.........#..",
    "-": "...............#####...............",
    "&": ".##..#..#.#.#...#...#.#.##..#..##.#",
    "%": "##..###.#.....#...#...#...#...#..##",
    "(": "...##..#...#....#....#.....#.....##",
    ")": "##.....#.....#....#....#...#..##...",
    "/": "....#....#...#...#...#...#....#....",
    "+": ".......#....#..#####..#....#.......",
    "$": "..#...#####.#...###...#.#####...#..",
}

COL_INK = (26, 26, 32)
COL_PAPER = (247, 243, 232)
COL_GREY = (96, 94, 88)
COL_WHITE = (255, 255, 255)
COL_BODY = (52, 52, 58)

PAGE_SIZE = 1024


class Canvas:
    """A small RGB raster: paint glyphs and rectangles onto it."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def plot(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.plot(xx, yy, colour)

    def glyph(self, x, y, s, scale, colour):
        cursor = x
        for ch in s.upper():
            cells = FONT.get(ch, FONT[" "])
            for row in range(7):
                segment = cells[row * 5:(row + 1) * 5]
                for col in range(5):
                    if segment[col] == "#":
                        self.fill(cursor + col * scale, y + row * scale,
                                  scale, scale, colour)
            cursor += 6 * scale
        return cursor

    def measure(self, s, scale):
        return len(s) * 6 * scale - scale

    def center(self, y, s, scale, colour):
        x = (self.w - self.measure(s, scale)) // 2
        return self.glyph(x, y, s, scale, colour)


def wrap_text(text, scale, max_w):
    """Greedy word wrap against the pixel font's fixed advance."""
    out = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if len(trial) * 6 * scale - scale <= max_w:
            current = trial
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def encode_png(sheet):
    raw = bytearray()
    stride = sheet.w * 3
    for y in range(sheet.h):
        raw.append(0)
        raw.extend(sheet.px[y * stride:(y + 1) * stride])

    def block(tag, data):
        packed = struct.pack(">I", len(data)) + tag + data
        return packed + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", sheet.w, sheet.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + block(b"IHDR", ihdr)
            + block(b"IDAT", zlib.compress(bytes(raw), 9))
            + block(b"IEND", b""))


# ------------------------------------------------------------------ news
# The twelve stories, each as reported on 5 December 2026; the sources
# for every one are listed in SESSION.md.

NEWS = [
    {"tag": "CHINA", "tint": (178, 34, 34),
     "head": "Tunnel fire kills 26 in Fujian",
     "body": ("A truck tyre fire in the Jikeng Tunnel trapped "
              "a bus behind it. 22 people died at the scene and 4 more in hospital.")},
    {"tag": "MIDEAST", "tint": (162, 103, 44),
     "head": "F-16 down in Strait of Hormuz",
     "body": ("A US F-16 crashed in the strait; its pilot was rescued "
              "by an unmanned US vessel. The Pentagon believes an Iranian "
              "missile downed it.")},
    {"tag": "USA", "tint": (39, 76, 119),
     "head": "Fort Hood shooter executed",
     "body": ("Former Army Major Nidal Hasan was executed by firing squad "
              "at Fort Hood for the 2009 attack that killed 13 people.")},
    {"tag": "PAKISTAN", "tint": (47, 110, 84),
     "head": "Gunmen hit Balochistan mine camp",
     "body": ("Gunmen attacked a mining camp in Balochistan, killing 5 "
              "people and taking about two dozen hostage, officials said.")},
    {"tag": "USA", "tint": (60, 60, 120),
     "head": "Waltz named press secretary",
     "body": ("Trump named UN Ambassador Mike Waltz, his former national security "
              "adviser, as the next White House press secretary.")},
    {"tag": "AFRICA", "tint": (0, 128, 128),
     "head": "Gambia votes for president",
     "body": ("Gambians voted on Saturday, dropping marbles into metal "
              "drums to choose their next president.")},
    {"tag": "MIDEAST", "tint": (142, 47, 50),
     "head": "Iran war: no exit strategy",
     "body": ("Regional leaders warned of no clear exit strategy for the US-Iran "
              "war as Tehran said things could spiral out of control.")},
    {"tag": "USA", "tint": (110, 62, 128),
     "head": "Trump pardons Billie Holiday",
     "body": ("Trump granted a posthumous pardon to jazz singer Billie "
              "Holiday for a 1947 drug conviction, and one to boxer Joe Louis.")},
    {"tag": "TECH", "tint": (70, 70, 90),
     "head": "China hackers hit CIA, FBI",
     "body": ("Suspected Chinese hackers breached US networks, including the CIA "
              "and FBI, using an AI hacking tool, the NYT reported.")},
    {"tag": "USA", "tint": (90, 90, 110),
     "head": "Democrats press to curb Iran war",
     "body": ("Democrats see new leverage to restrict Trump's war in Iran "
              "as a possible government shutdown looms, AP reported.")},
    {"tag": "AMERICAS", "tint": (120, 80, 40),
     "head": "US warns of gang attacks in Guatemala",
     "body": ("The US Embassy warned of specific and credible information "
              "that a violent gang is planning attacks in Guatemala City.")},
    {"tag": "USA", "tint": (40, 40, 40),
     "head": "March for chef killed on subway",
     "body": ("New Yorkers marched across the Brooklyn Bridge to honour "
              "a Chinese chef killed on the subway.")},
]


def draw_card(sheet, x, y, w, h, item):
    """One story card in the grid; the layout asserts it fits."""
    tag = item["tag"]
    tint = item["tint"]
    head = item["head"]
    body = item["body"]
    sheet.fill(x, y, 5, h, tint)
    tx = x + 15
    tw = w - 15
    chip = sheet.measure(tag, 2) + 14
    sheet.fill(tx, y, chip, 22, tint)
    sheet.glyph(tx + 7, y + 4, tag, 2, COL_WHITE)
    cursor = y + 30
    for line in wrap_text(head, 2, tw)[:3]:
        sheet.glyph(tx, cursor, line, 2, COL_INK)
        cursor += 16
    sheet.fill(tx, cursor + 2, tw - 8, 2, tint)
    cursor += 10
    for line in wrap_text(body, 2, tw):
        assert cursor + 14 <= y + h, "story overflows card: %s" % head
        sheet.glyph(tx, cursor, line, 2, COL_BODY)
        cursor += 15


def build_page():
    sheet = Canvas(PAGE_SIZE, PAGE_SIZE, COL_PAPER)
    margin = 48

    sheet.center(30, "GLOBAL EDITION - EST. 2026", 2, COL_GREY)
    sheet.center(58, "THE DAILY WIRE", 10, COL_INK)
    sheet.fill(margin, 148, PAGE_SIZE - 2 * margin, 4, COL_INK)
    sheet.fill(margin, 156, PAGE_SIZE - 2 * margin, 1, COL_INK)
    sheet.fill(margin, 166, PAGE_SIZE - 2 * margin, 30, COL_INK)
    sheet.center(173, "SATURDAY, 5 DECEMBER 2026", 3, COL_WHITE)
    sheet.fill(margin, 202, PAGE_SIZE - 2 * margin, 1, COL_INK)

    top = 214
    bottom = 950
    col_gap = 20
    row_gap = 10
    cols, rows = 3, 4
    col_w = (PAGE_SIZE - 2 * margin - (cols - 1) * col_gap) // cols
    row_h = (bottom - top - (rows - 1) * row_gap) // rows
    for i, item in enumerate(NEWS):
        col = i % cols
        row = i // cols
        x = margin + col * (col_w + col_gap)
        y = top + row * (row_h + row_gap)
        draw_card(sheet, x, y, col_w, row_h, item)

    sheet.fill(margin, 960, PAGE_SIZE - 2 * margin, 1, COL_INK)
    sheet.center(970, "SOURCES: AP - BBC - NYT - CCTV - XINHUA", 2, COL_GREY)
    sheet.center(990, "TWELVE STORIES - ONE PAGE - THE WHOLE DAY", 2, COL_GREY)
    return sheet


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png(build_page()))
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
