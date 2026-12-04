#!/usr/bin/env python3
"""news-image-20261204: "The World in One Day" -- Friday 4 December 2026.

Draws a 1024x1024 newspaper-style poster summing up six world news stories
of 4 December 2026, using only the Python standard library (no PIL, no
network). The PNG encoder, the 5x7 bitmap font and every icon are written
from scratch in this file. Output is deterministic: two runs produce
byte-identical files.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, '#' = ink, '.' = empty. Uppercase, digits and punctuation.
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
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
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.###", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
}

CHAR_W, CHAR_H = 5, 7


def text_width(text, scale):
    """Advance width in pixels of text drawn at the given scale."""
    return len(text) * 6 * scale - scale


# ------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            for oy in range(-half, half + 1):
                for ox in range(-half, half + 1):
                    self.set(x0 + ox, y0 + oy, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def polyline(self, points, color, t=1):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            self.line(ax, ay, bx, by, color, t)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2)))
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, cy + dy, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, r, color, t=3):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = math.sqrt(dx * dx + dy * dy)
                if r - t <= d <= r:
                    self.set(cx + dx, cy + dy, color)

    def text(self, x, y, scale, color, s):
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + ci * 6 * scale
            for row in range(CHAR_H):
                for col in range(CHAR_W):
                    if glyph[row][col] == "#":
                        self.rect(ox + col * scale, y + row * scale,
                                  scale, scale, color)

    def text_center(self, y, scale, color, s):
        self.text((self.w - text_width(s, scale)) // 2, y, scale, color, s)

    def wrapped(self, x, y, scale, color, s, max_w, line_h):
        """Word-wrap s into lines of at most max_w px; returns lines used."""
        words, lines, cur = s.split(" "), [], ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for i, ln in enumerate(lines):
            self.text(x, y + i * line_h, scale, color, ln)
        return len(lines)


# -------------------------------------------------------------- icons -----
def icon_train(c, bx, by, col, dark):
    c.rect(bx + 14, by + 26, 56, 8, col)            # roof
    c.rect(bx + 10, by + 34, 68, 34, col)           # body
    for i in range(3):                              # windows
        c.rect(bx + 18 + i * 22, by + 42, 14, 14, PAPER)
    c.circle(bx + 26, by + 74, 7, dark)             # wheels
    c.circle(bx + 62, by + 74, 7, dark)
    c.line(bx + 6, by + 86, bx + 90, by + 86, dark, 3)
    c.line(bx + 6, by + 91, bx + 90, by + 91, dark, 2)


def icon_quake(c, bx, by, col, dark):
    pts = [(bx + 6, by + 46), (bx + 20, by + 46), (bx + 28, by + 26),
           (bx + 38, by + 64), (bx + 50, by + 34), (bx + 60, by + 58),
           (bx + 72, by + 46), (bx + 90, by + 46)]
    c.polyline(pts, col, 4)
    c.polyline([(bx + 44, by + 66), (bx + 40, by + 76),
                (bx + 48, by + 84), (bx + 44, by + 92)], dark, 3)
    c.text(bx + 58, by + 72, 2, col, "7.5")


def icon_shield(c, bx, by, col, dark):
    pts = [(bx + 28, by + 14), (bx + 68, by + 14), (bx + 68, by + 50),
           (bx + 48, by + 84), (bx + 28, by + 50), (bx + 28, by + 14)]
    c.polyline(pts, col, 4)
    c.polyline([(bx + 38, by + 46), (bx + 46, by + 56),
                (bx + 62, by + 34)], col, 4)


def icon_chip(c, bx, by, col, dark):
    for i in range(3):                              # pins
        c.line(bx + 32 + i * 12, by + 18, bx + 32 + i * 12, by + 26, dark, 3)
        c.line(bx + 32 + i * 12, by + 70, bx + 32 + i * 12, by + 78, dark, 3)
        c.line(bx + 18, by + 32 + i * 12, bx + 26, by + 32 + i * 12, dark, 3)
        c.line(bx + 70, by + 32 + i * 12, bx + 78, by + 32 + i * 12, dark, 3)
    c.rect(bx + 26, by + 26, 44, 44, col)
    c.rect(bx + 38, by + 38, 20, 20, PAPER)
    c.rect(bx + 44, by + 44, 8, 8, col)


def icon_dunes(c, bx, by, col, dark):
    c.circle(bx + 68, by + 26, 11, GOLD)            # sun
    c.polyline([(bx + 6, by + 62), (bx + 26, by + 52), (bx + 48, by + 62),
                (bx + 70, by + 54), (bx + 90, by + 62)], col, 4)
    c.polyline([(bx + 6, by + 78), (bx + 30, by + 68), (bx + 54, by + 78),
                (bx + 76, by + 70), (bx + 90, by + 78)], dark, 4)


def icon_wheat(c, bx, by, col, dark):
    c.line(bx + 48, by + 18, bx + 48, by + 88, dark, 3)
    for yy in (by + 28, by + 44, by + 60):
        c.ellipse(bx + 35, yy, 10, 5, col)
        c.ellipse(bx + 61, yy, 10, 5, col)
    c.ellipse(bx + 48, by + 14, 5, 8, col)


ICONS = {
    "train": icon_train,
    "quake": icon_quake,
    "shield": icon_shield,
    "chip": icon_chip,
    "dunes": icon_dunes,
    "wheat": icon_wheat,
}

# ------------------------------------------------------------- palette ----
PAPER = bytes((247, 243, 232))
INK = bytes((16, 35, 63))
NAVY = bytes((16, 35, 63))
GOLD = bytes((201, 162, 39))
WHITE = bytes((255, 255, 255))
CARD = bytes((255, 255, 255))
MUTED = bytes((90, 100, 115))

STORIES = [
    dict(tag="DIPLOMACY", icon="train", accent=bytes((180, 35, 24)),
         tint=bytes((253, 236, 234)), headline="KIM IN BEIJING",
         body="KIM JONG UN ARRIVES IN BEIJING BY ARMOURED TRAIN FOR HIS "
              "FIRST STATE VISIT TO CHINA, FOR TALKS WITH XI JINPING."),
    dict(tag="DISASTER", icon="quake", accent=bytes((194, 65, 12)),
         tint=bytes((255, 237, 213)), headline="ALASKA 7.5 QUAKE",
         body="A MAGNITUDE 7.5 QUAKE STRIKES OFF THE ALEUTIAN ISLANDS. "
              "A TSUNAMI WARNING IS ISSUED FOR ALASKA'S COAST."),
    dict(tag="SECURITY", icon="shield", accent=bytes((29, 78, 216)),
         tint=bytes((219, 234, 254)), headline="RUBIO WARNS NATO",
         body="AT NATO, US SECRETARY OF STATE MARCO RUBIO WARNS THE "
              "RUSSIA-UKRAINE WAR COULD SPILL INTO A WIDER CONFLICT."),
    dict(tag="TECH", icon="chip", accent=bytes((15, 118, 110)),
         tint=bytes((204, 251, 241)), headline="HUANG GRILLED",
         body="NVIDIA CHIEF JENSEN HUANG FACES BIPARTISAN SENATE "
              "QUESTIONS OVER AI CHIP EXPORTS TO CHINA."),
    dict(tag="MIDDLE EAST", icon="dunes", accent=bytes((124, 58, 237)),
         tint=bytes((237, 233, 254)), headline="UAE QUITS QUAD",
         body="THE UAE LEAVES THE FOUR-PARTY SUDAN GROUP, CITING "
              "DISAGREEMENT OVER THE PATH TO PEACE."),
    dict(tag="AID", icon="wheat", accent=bytes((21, 128, 61)),
         tint=bytes((220, 252, 231)), headline="UN: $2.8BN APPEAL",
         body="UN CHIEF GUTERRES APPEALS FOR $2.8 BILLION AS FAMINE "
              "RISK GROWS ACROSS THE HORN OF AFRICA."),
]


def draw_card(c, cx, cy, st):
    accent, tint = st["accent"], st["tint"]
    c.rect(cx, cy, 496, 244, CARD)
    c.rect(cx, cy, 496, 10, accent)
    c.rect(cx + 16, cy + 26, 96, 96, tint)
    ICONS[st["icon"]](c, cx + 16, cy + 26, accent, INK)
    c.text(cx + 128, cy + 30, 2, accent, st["tag"])
    c.text(cx + 128, cy + 56, 3, INK, st["headline"])
    c.line(cx + 128, cy + 88, cx + 480, cy + 88, tint, 3)
    c.wrapped(cx + 16, cy + 136, 2, INK, st["body"], 464, 19)


def draw():
    c = Canvas(W, H, PAPER)
    # Header band
    c.rect(0, 0, W, 150, NAVY)
    c.text_center(28, 4, GOLD, "THE WORLD IN ONE DAY")
    c.text_center(88, 3, WHITE, "FRIDAY 4 DECEMBER 2026")
    c.rect(0, 150, W, 38, GOLD)
    c.text_center(161, 2, NAVY, "SIX STORIES THAT DEFINED THE DAY")
    # Story grid: 2 columns x 3 rows
    for i, st in enumerate(STORIES):
        cx = 8 + (i % 2) * 512
        cy = 196 + (i // 2) * 260
        draw_card(c, cx, cy, st)
    # Footer band
    c.rect(0, 968, W, 56, NAVY)
    c.text_center(992, 2, GOLD, "REPORTED 3-4 DECEMBER 2026 - WORLD NEWS WIRES")
    return c


# --------------------------------------------------------------- png ------
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(path, c):
    raw = b"".join(b"\x00" + bytes(c.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    n = write_png(OUT, draw())
    print("wrote %s (%d bytes)" % (OUT, n))


if __name__ == "__main__":
    main()
