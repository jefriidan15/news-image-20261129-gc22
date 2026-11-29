#!/usr/bin/env python3
"""news-image-20261129: sum up 29 November 2026 world news in one image.

Magazine-cover style 1024x1024 PNG. Pure Python 3 stdlib, no network,
no randomness, no timestamps: two runs produce byte-identical output.
Writes /output/entry.png (<= 1 MiB).
"""

import os
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (16, 24, 38)
NAVY = (14, 27, 46)
NAVY2 = (20, 66, 92)
TEAL = (23, 96, 107)
GOLD = (217, 164, 65)
RED = (193, 18, 31)
WHITE = (255, 255, 255)
CREAM = (238, 230, 214)
GREY = (90, 98, 110)
LIGHT = (225, 232, 238)
GREEN = (78, 122, 81)
SKY = (46, 134, 171)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost pixel).
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def wrap(text, scale, max_w):
    """Greedy word wrap; returns list of lines (already upper-cased)."""
    words = text.upper().split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, lw=1):
        self.fill(x, y, w, lw, c)
        self.fill(x, y + h - lw, w, lw, c)
        self.fill(x, y, lw, h, c)
        self.fill(x + w - lw, y, lw, h, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - half, cy + dy, half * 2 + 1, 1, c)

    def ring(self, cx, cy, r, c, lw=3):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            inner = int(((r - lw) ** 2 - dy * dy) ** 0.5) if abs(dy) < r - lw else 0
            self.fill(cx - half, cy + dy, half - inner, 1, c)
            self.fill(cx + inner + 1, cy + dy, half - inner, 1, c)

    def vgrad(self, x, y, w, h, top, bot):
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
            self.fill(x, y + yy, w, 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + ci * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill(ox + col * scale, y + row * scale,
                                  scale, scale, c)

    def text_lines(self, x, y, lines, scale, c, leading=None):
        lh = leading if leading is not None else 9 * scale
        for i, line in enumerate(lines):
            self.text(x, y + i * lh, line, scale, c)


# ------------------------------------------------------------- hero globe
def draw_globe(cv, cx, cy, r):
    cv.disc(cx, cy, r, NAVY2)
    # landmasses: clusters of overlapping discs, clipped to the globe
    land = [
        (cx - 52, cy - 48, 34), (cx - 22, cy - 62, 26), (cx - 70, cy - 12, 24),
        (cx + 18, cy - 52, 22), (cx + 52, cy - 28, 30), (cx + 74, cy + 8, 20),
        (cx - 40, cy + 42, 28), (cx + 6, cy + 52, 24), (cx + 58, cy + 52, 18),
        (cx - 78, cy + 34, 14), (cx + 30, cy + 6, 16),
    ]
    for lx, ly, lr in land:
        for dy in range(-lr, lr + 1):
            half = int((lr * lr - dy * dy) ** 0.5)
            for xx in range(lx - half, lx + half + 1):
                if (xx - cx) ** 2 + (ly + dy - cy) ** 2 <= r * r:
                    cv.set(xx, ly + dy, GOLD)
    # latitude lines
    for dy in (-72, -36, 0, 36, 72):
        half = int((r * r - dy * dy) ** 0.5)
        cv.hline(cx - half, cy + dy, half * 2, SKY)
    # meridian ellipses (parametric dots)
    for rx in (36, 72, 104):
        for deg in range(0, 360, 3):
            import math
            t = math.radians(deg)
            px = int(cx + rx * math.cos(t))
            py = int(cy + r * math.sin(t))
            cv.fill(px, py, 2, 2, SKY)
    cv.ring(cx, cy, r, GOLD, 4)
    cv.ring(cx, cy, r + 7, GOLD, 2)


# ------------------------------------------------------------------ layout
LEAD = ("NETANYAHU PROPOSES UNITY GOVERNMENT - "
        "RIVAL EISENKOT TO BE PM FIRST")

TILES = [
    ("02", "SPAIN VOTES", RED,
     "SPAIN VOTES IN SNAP GENERAL ELECTION AS LIVE RESULTS ROLL IN"),
    ("03", "AFGHANISTAN", RED,
     "SCHOOL BLAST IN KUNAR KILLS 7-10 STUDENTS; ABOUT 100 INJURED"),
    ("04", "MIDDLE EAST", RED,
     "SAUDI AIR DEFENCES INTERCEPT HOUTHI MISSILES AIMED AT RIYADH"),
    ("05", "CALIFORNIA", RED,
     "MAGNITUDE 5.0 QUAKE OFF CALIFORNIA; TREMORS FELT IN LOS ANGELES"),
    ("06", "CYBER", RED,
     "HACKERS BREACH US AIR FORCE CLOUD ONE PLATFORM"),
    ("07", "NEW ZEALAND", RED,
     "NEW ZEALAND VOTE ENDS IN DEADLOCK; OUTSIDER BECOMES KINGMAKER"),
    ("08", "DAVIS CUP", GREEN,
     "ALCARAZ POWERS SPAIN INTO DAVIS CUP FINAL WITH 2-0 WIN OVER BRITAIN"),
    ("09", "WORLD CHESS", GREEN,
     "GUKESH VS SINDAROV GAME 4 ENDS IN DRAW; SCORES LEVEL AT 2-2"),
    ("10", "UNITED KINGDOM", RED,
     "UK NET MIGRATION FALLS TO LOWEST SINCE 1997"),
    ("11", "BLACK FRIDAY", GOLD,
     "BLACK FRIDAY SHOPPERS SPEND BIG ON TECH DESPITE TIGHT BUDGETS"),
]


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead band -------------------------------------------------
    cv.fill(0, 0, W, 100, NAVY)
    cv.text(32, 24, "THE WORLD TODAY", 5, WHITE)
    cv.text(32, 70, "ONE DAY  -  TWELVE STORIES  -  ONE IMAGE", 2, GOLD)
    right = "29 NOVEMBER 2026"
    cv.text(W - 32 - text_w(right, 2), 26, right, 2, GOLD)
    sub = "SATURDAY"
    cv.text(W - 32 - text_w(sub, 2), 52, sub, 2, WHITE)
    cv.fill(0, 100, W, 6, RED)

    # ---- hero panel ----------------------------------------------------
    cv.vgrad(32, 118, 960, 330, NAVY, TEAL)
    cv.rect(32, 118, 960, 330, GOLD, 2)
    # stars
    for sx, sy in [(90, 150), (150, 190), (420, 140), (470, 175),
                   (620, 140), (560, 420), (300, 420), (940, 400)]:
        cv.fill(sx, sy, 3, 3, GOLD)
    draw_globe(cv, 800, 283, 118)

    # lead story, left of the globe
    cv.fill(64, 150, 148, 30, RED)
    cv.text(76, 157, "LEAD STORY", 2, WHITE)
    cv.text(228, 157, "ISRAEL", 2, GOLD)
    lead_lines = wrap(LEAD, 3, 540)
    cv.text_lines(64, 196, lead_lines, 3, WHITE, leading=30)
    ly = 196 + len(lead_lines) * 30 + 14
    cv.fill(64, ly, 540, 2, GOLD)
    cv.text(64, ly + 14, "NETANYAHU'S OFFER SHIFTS THE RACE", 2, CREAM)
    cv.text(64, ly + 38, "FOR ISRAEL'S NEXT GOVERNMENT.", 2, CREAM)
    cv.text(64, ly + 70, "BBC  -  NEW YORK TIMES", 1, GOLD)
    cv.text(64, 414, "THE WORLD IN ONE FRAME", 2, GOLD)

    # ---- section header ------------------------------------------------
    cv.text(32, 466, "THE REST OF THE DAY", 2, NAVY)
    cv.fill(32 + text_w("THE REST OF THE DAY", 2) + 16, 474, 960 - 32 -
            text_w("THE REST OF THE DAY", 2) - 16, 2, RED)

    # ---- story tiles: 2 columns x 5 rows ------------------------------
    for i, (num, tag, tagc, head) in enumerate(TILES):
        col, row = i % 2, i // 2
        tx = 32 + col * 492
        ty = 496 + row * 90
        cv.fill(tx, ty, 468, 84, WHITE)
        cv.rect(tx, ty, 468, 84, LIGHT, 1)
        cv.fill(tx, ty, 468, 3, tagc)
        # number chip
        cv.fill(tx + 12, ty + 14, 46, 46, NAVY)
        cv.text(tx + 12 + (46 - text_w(num, 2)) // 2, ty + 28, num, 2, GOLD)
        # tag + headline
        cv.text(tx + 70, ty + 16, tag, 1, tagc)
        lines = wrap(head, 2, 468 - 70 - 14)
        cv.text_lines(tx + 70, ty + 34, lines[:3], 2, INK, leading=15)

    # ---- bottom strip: story 12 ---------------------------------------
    cv.fill(32, 952, 960, 56, NAVY)
    cv.fill(44, 966, 46, 28, RED)
    cv.text(44 + (46 - text_w("12", 2)) // 2, 973, "12", 2, WHITE)
    cv.text(104, 972, "MACY'S PARADE MARKS 100TH EDITION AFTER STORM DELAY",
            2, WHITE)
    cv.text(104, 992, "THANKSGIVING  -  NEW YORK", 1, GOLD)
    cv.text(W - 48 - text_w("29 NOV 2026", 1), 976, "29 NOV 2026", 1, GOLD)
    return cv


# ------------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(ctype, data):
        body = ctype + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    cv = build()
    data = png_bytes(cv)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (OUT, len(data)))


if __name__ == "__main__":
    main()
