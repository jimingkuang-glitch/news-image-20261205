#!/usr/bin/env python3
"""THE DAILY WIRE - one-page summary of 5 December 2026 world news.

Pure Python 3 standard library. Draws a 1024x1024 newspaper front page
with a hand-built 5x7 pixel font and writes it as a PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Layout: masthead + date bar, then a 3-column x 4-row grid holding 12
stories, each with a coloured spine, a kicker chip, a headline and a
short body. No network, no clock, no randomness: two runs are
byte-identical.
"""

import binascii
import os
import struct
import zlib

# ---------------------------------------------------------------- font
# 5x7 glyphs: seven rows of five cells each ('#' = ink).

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
}

INK = (26, 26, 32)
PAPER = (247, 243, 232)
GREY = (96, 94, 88)
WHITE = (255, 255, 255)
BODY_INK = (52, 52, 58)

SIZE = 1024


class Page:
    """A tiny RGB raster we paint glyphs and rectangles onto."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def text(self, x, y, s, scale, colour):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, colour)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def centred(self, y, s, scale, colour):
        x = (self.w - self.text_width(s, scale)) // 2
        return self.text(x, y, s, scale, colour)


def wrap(s, scale, max_width):
    """Greedy word wrap against the pixel font's fixed advance."""
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) * 6 * scale - scale <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def png_bytes(page):
    raw = bytearray()
    stride = page.w * 3
    for y in range(page.h):
        raw.append(0)
        raw += page.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- news
# Every story below was reported on 5 December 2026 (see SESSION.md).

STORIES = [
    ("CHINA", (178, 34, 34),
     "Tunnel fire kills 26 in Fujian",
     "A truck tyre fire in the Jikeng Tunnel trapped a bus behind it. "
     "22 people died at the scene and 4 more in hospital."),
    ("MIDEAST", (162, 103, 44),
     "F-16 down in Strait of Hormuz",
     "A US F-16 crashed in the strait; its pilot was rescued by an "
     "unmanned US vessel. The Pentagon believes an Iranian missile "
     "downed it."),
    ("USA", (39, 76, 119),
     "Fort Hood shooter executed",
     "Former Army Major Nidal Hasan was executed by firing squad at "
     "Fort Hood for the 2009 attack that killed 13 people."),
    ("PAKISTAN", (47, 110, 84),
     "Gunmen hit Balochistan mine camp",
     "Gunmen attacked a mining camp in Balochistan, killing 5 people "
     "and taking about two dozen hostage, officials said."),
    ("USA", (60, 60, 120),
     "Waltz named press secretary",
     "Trump named UN Ambassador Mike Waltz, his former national "
     "security adviser, as the next White House press secretary."),
    ("AFRICA", (0, 128, 128),
     "Gambia votes for president",
     "Gambians voted on Saturday, dropping marbles into metal drums "
     "to choose their next president."),
    ("MIDEAST", (142, 47, 50),
     "Iran war: no exit strategy",
     "Regional leaders warned of no clear exit strategy for the "
     "US-Iran war as Tehran said things could spiral out of "
     "control."),
    ("USA", (110, 62, 128),
     "Trump pardons Billie Holiday",
     "Trump granted a posthumous pardon to jazz singer Billie Holiday "
     "for a 1947 drug conviction, and one to boxer Joe Louis."),
    ("TECH", (70, 70, 90),
     "China hackers hit CIA, FBI",
     "Suspected Chinese hackers breached US networks, including the "
     "CIA and FBI, using an AI hacking tool, the NYT reported."),
    ("USA", (90, 90, 110),
     "Democrats press to curb Iran war",
     "Democrats see new leverage to restrict Trump's war in Iran as "
     "a possible government shutdown looms, AP reported."),
    ("AMERICAS", (120, 80, 40),
     "US warns of gang attacks in Guatemala",
     "The US Embassy warned of specific and credible information that "
     "a violent gang is planning attacks in Guatemala City."),
    ("USA", (40, 40, 40),
     "March for chef killed on subway",
     "New Yorkers marched across the Brooklyn Bridge to honour a "
     "Chinese chef killed on the subway."),
]


def draw_story(page, x, y, w, h, story):
    """One card inside the 3x4 grid; returns nothing, asserts fit."""
    kicker, colour, headline, body = story
    # coloured spine down the left edge of the card
    page.rect(x, y, 5, h, colour)
    tx = x + 15
    tw = w - 15
    # kicker tag: filled chip with reversed-out text
    chip_w = page.text_width(kicker, 2) + 14
    page.rect(tx, y, chip_w, 22, colour)
    page.text(tx + 7, y + 4, kicker, 2, WHITE)
    cy = y + 30
    # headline at scale 2, at most 3 lines
    head_lines = wrap(headline, 2, tw)[:3]
    for line in head_lines:
        page.text(tx, cy, line, 2, INK)
        cy += 16
    # rule in the section colour between headline and body copy
    page.rect(tx, cy + 2, tw - 8, 2, colour)
    cy += 10
    # body at scale 2, 15 px leading; must fit inside the card
    body_lines = wrap(body, 2, tw)
    for line in body_lines:
        assert cy + 14 <= y + h, "story overflows card: %s" % headline
        page.text(tx, cy, line, 2, BODY_INK)
        cy += 15


def build():
    page = Page(SIZE, SIZE, PAPER)
    margin = 48

    # masthead
    page.centred(30, "GLOBAL EDITION - EST. 2026", 2, GREY)
    page.centred(58, "THE DAILY WIRE", 10, INK)
    page.rect(margin, 148, SIZE - 2 * margin, 4, INK)
    page.rect(margin, 156, SIZE - 2 * margin, 1, INK)
    page.rect(margin, 166, SIZE - 2 * margin, 30, INK)
    page.centred(173, "SATURDAY, 5 DECEMBER 2026", 3, WHITE)
    page.rect(margin, 202, SIZE - 2 * margin, 1, INK)

    # story grid: three columns, four rows
    grid_top = 214
    grid_bottom = 950
    col_gap = 20
    row_gap = 10
    cols, rows = 3, 4
    col_w = (SIZE - 2 * margin - (cols - 1) * col_gap) // cols
    row_h = (grid_bottom - grid_top - (rows - 1) * row_gap) // rows
    for i, story in enumerate(STORIES):
        col = i % cols
        row = i // cols
        x = margin + col * (col_w + col_gap)
        y = grid_top + row * (row_h + row_gap)
        draw_story(page, x, y, col_w, row_h, story)

    # footer
    page.rect(margin, 960, SIZE - 2 * margin, 1, INK)
    page.centred(970, "SOURCES: AP - BBC - NYT - CCTV - XINHUA", 2, GREY)
    page.centred(990, "TWELVE STORIES - ONE PAGE - THE WHOLE DAY", 2, GREY)
    return page


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes(build()))
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
