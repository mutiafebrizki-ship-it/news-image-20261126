#!/usr/bin/env python3
"""news-image-20261126 -- THE WORLD TODAY, Thursday 26 November 2026.

Draws a one-page newspaper front page that sums up the world news of
Thursday 26 November 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png.

Everything is drawn from scratch with the Python 3 standard library only:
a small raster canvas, a 5x7 bitmap font, six hand-drawn pictograms and a
tiny PNG encoder. No network, no clock, no randomness -- the same run
always produces the same bytes.
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (248, 244, 236)   # warm newsprint
INK = (20, 20, 20)        # headline black
RED = (178, 44, 30)       # accent red
BLUE = (30, 80, 140)      # accent blue
ORANGE = (214, 116, 28)   # flame / sun
GREY = (112, 107, 96)     # secondary text
PANEL = (233, 227, 214)   # lead-story panel
RULE = (140, 134, 122)    # hairlines between stories


class Canvas:
    """A plain RGB raster, row-major, one byte per channel."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        for i in range(w * h):
            self.buf[i * 3] = bg[0]
            self.buf[i * 3 + 1] = bg[1]
            self.buf[i * 3 + 2] = bg[2]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def box(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            base = yy * self.w * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + xx * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def hrule(self, x, y, w, c, t=1):
        self.box(x, y, w, t, c)

    def vrule(self, x, y, h, c, t=1):
        self.box(x, y, t, h, c)

    def seg(self, x0, y0, x1, y1, c):
        """Bresenham line segment."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        """Filled circle."""
        for yy in range(-r, r + 1):
            half = int(math.sqrt(max(0, r * r - yy * yy)))
            self.box(cx - half, cy + yy, half * 2 + 1, 1, c)

    def ring(self, cx, cy, r, c):
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                self.put(cx + sx, cy + sy, c)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def poly(self, points, c):
        for a, b in zip(points, points[1:] + points[:1]):
            self.seg(a[0], a[1], b[0], b[1], c)

    def fill_poly(self, points, c):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.box(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)


# ------------------------------------------------------------------ 5x7 font
# Seven rows of five bits each, top row first. Letters are drawn in upper
# case; lower-case input is upper-cased before rendering.
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ':': ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ';': ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = GLYPHS.get(ch, GLYPHS['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.box(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_centred(cv, y, s, scale, c):
    draw_text(cv, (W - text_width(s, scale)) // 2, y, s, scale, c)


def wrap_text(s, max_w, scale):
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def paragraph(cv, x, y, s, max_w, scale, c, leading):
    for ln in wrap_text(s, max_w, scale):
        draw_text(cv, x, y, ln, scale, c)
        y += leading
    return y


# ---------------------------------------------------------------- pictograms
def pic_bars(cv, cx, cy):
    """Rising tariff bars with a red arrow climbing over them."""
    base = cy + 34
    heights = (16, 28, 40, 52, 64)
    bw, gap = 20, 12
    x0 = cx - (5 * bw + 4 * gap) // 2
    for i, h in enumerate(heights):
        col = RED if i == len(heights) - 1 else BLUE
        cv.box(x0 + i * (bw + gap), base - h, bw, h, col)
    cv.hrule(cx - 84, base, 168, INK, 2)
    cv.vrule(cx - 84, base - 78, 80, INK, 2)
    ax0, ay0 = x0 + 4, base - heights[0] - 8
    ax1, ay1 = x0 + 4 * (bw + gap) + bw - 4, base - heights[-1] - 12
    cv.seg(ax0, ay0, ax1, ay1, RED)
    cv.seg(ax0, ay0 + 1, ax1, ay1 + 1, RED)
    cv.fill_poly([(ax1, ay1 - 8), (ax1 + 12, ay1 + 2), (ax1 - 2, ay1 + 8)], RED)


def pic_missile(cv, cx, cy):
    """A tower block under a missile burst, cut by a short laser beam."""
    wx = cx - 46
    cv.box(wx, cy + 4, 60, 36, INK)
    cv.box(wx + 60, cy + 14, 32, 26, GREY)
    for k in range(2):
        cv.box(wx + 8, cy + 12 + k * 13, 44, 5, PAPER)
    cv.box(wx + 68, cy + 20, 16, 5, PAPER)
    # burst above the roof
    bx, by = cx - 8, cy - 20
    for dx, dy in ((-14, -8), (-4, -16), (8, -12), (16, -4),
                   (-16, 4), (14, 8), (0, 16)):
        cv.seg(bx, by, bx + dx, by + dy, RED)
        cv.seg(bx, by + 1, bx + dx, by + dy + 1, RED)
    cv.disc(bx, by, 5, ORANGE)
    # short laser beam from an emitter at upper right down to the burst
    cv.seg(cx + 56, cy - 34, bx + 2, by - 2, RED)
    cv.seg(cx + 56, cy - 33, bx + 2, by - 1, RED)
    cv.disc(cx + 56, cy - 34, 4, RED)


def pic_tanker(cv, cx, cy):
    """An oil tanker on waves under a small drone."""
    cv.fill_poly([(cx - 78, cy + 2), (cx + 78, cy + 2), (cx + 66, cy + 18),
                  (cx - 66, cy + 18)], INK)
    cv.box(cx - 34, cy - 14, 14, 16, INK)
    cv.box(cx + 8, cy - 10, 10, 12, INK)
    for k in range(3):
        cv.disc(cx - 62 + k * 10, cy - 20 - k * 5, 5, GREY)
    for dx in (-84, -52, -20, 12, 44, 72):
        cv.seg(cx + dx, cy + 28, cx + dx + 14, cy + 28, BLUE)
    # drone overhead, kept low so it clears the headline
    dx, dy = cx + 40, cy - 28
    cv.seg(dx - 12, dy - 6, dx + 12, dy + 6, INK)
    cv.seg(dx - 12, dy + 6, dx + 12, dy - 6, INK)
    cv.disc(dx, dy, 4, RED)


def pic_truck(cv, cx, cy):
    """A fuel tanker truck with flame and smoke above its tank."""
    cv.box(cx - 74, cy - 2, 96, 22, INK)          # tank
    cv.box(cx + 26, cy - 16, 30, 36, INK)        # cab
    cv.box(cx + 32, cy - 10, 14, 8, PAPER)       # cab window
    cv.disc(cx - 52, cy + 22, 8, INK)
    cv.disc(cx - 8, cy + 22, 8, INK)
    cv.disc(cx + 40, cy + 22, 8, INK)
    # flame licking out of the tank, kept short so it clears the headline
    cv.fill_poly([(cx - 30, cy - 2), (cx - 42, cy - 26), (cx - 26, cy - 18),
                  (cx - 14, cy - 32), (cx - 2, cy - 16), (cx + 6, cy - 22),
                  (cx + 2, cy - 2)], ORANGE)
    cv.fill_poly([(cx - 24, cy - 2), (cx - 28, cy - 16), (cx - 14, cy - 10),
                  (cx - 8, cy - 18), (cx - 4, cy - 2)], RED)
    for k in range(3):
        cv.disc(cx - 56 + k * 12, cy - 34 - k * 4, 4, GREY)


def pic_thermo(cv, cx, cy):
    """A thermometer in the red, with a small sun beside it."""
    cv.box(cx - 8, cy - 46, 16, 66, INK)
    cv.box(cx - 5, cy - 43, 10, 60, PAPER)
    cv.box(cx - 5, cy - 14, 10, 31, RED)
    cv.disc(cx, cy + 26, 16, INK)
    cv.disc(cx, cy + 26, 12, RED)
    for k in range(4):
        cv.hrule(cx + 8, cy - 34 + k * 12, 10, INK, 2)
    # sun
    sx, sy = cx + 52, cy - 34
    cv.disc(sx, sy, 12, ORANGE)
    for k in range(8):
        a = k * math.pi / 4
        cv.seg(sx + int(16 * math.cos(a)), sy + int(16 * math.sin(a)),
               sx + int(24 * math.cos(a)), sy + int(24 * math.sin(a)), ORANGE)


def pic_mine(cv, cx, cy):
    """A mine mouth in a hillside, water rising at its foot."""
    cv.fill_poly([(cx - 80, cy + 34), (cx - 40, cy - 34), (cx + 40, cy - 34),
                  (cx + 80, cy + 34)], GREY)
    cv.fill_poly([(cx - 26, cy + 34), (cx - 26, cy - 6), (cx, cy - 22),
                  (cx + 26, cy - 6), (cx + 26, cy + 34)], INK)
    cv.box(cx - 18, cy - 2, 36, 4, PAPER)
    cv.box(cx - 18, cy + 12, 36, 4, PAPER)
    for dx in (-76, -44, -12, 20, 52):
        cv.seg(cx + dx, cy + 36, cx + dx + 16, cy + 36, BLUE)
        cv.seg(cx + dx + 4, cy + 42, cx + dx + 12, cy + 42, BLUE)


# ---------------------------------------------------------------- PNG encoder
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    prev = bytes(cv.w * 3)
    for y in range(cv.h):
        row = bytes(cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3])
        if y == 0:
            raw.append(0)
            raw += row
        else:
            raw.append(2)  # Up filter
            for i in range(cv.w * 3):
                raw.append((row[i] - prev[i]) & 0xFF)
        prev = row
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- the page
MARGIN = 28


def story(cv, x, y, w, kicker, head, body, icon, head_scale):
    """Kicker + headline + pictogram + body; returns the bottom y used."""
    draw_text(cv, x, y, kicker, 2, RED)
    hy = y + 18
    for ln in wrap_text(head, w, head_scale):
        draw_text(cv, x, hy, ln, head_scale, INK)
        hy += 9 * head_scale + 2
    icon(cx=x + w // 2, cy=hy + 36)
    by = hy + 80
    return paragraph(cv, x, by, body, w, 2, INK, 16)


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    draw_centred(cv, 26, "THE WORLD TODAY", 8, INK)
    cv.hrule(MARGIN, 94, W - 2 * MARGIN, INK, 3)
    draw_centred(cv, 106, "THURSDAY, 26 NOVEMBER 2026", 3, RED)
    draw_text(cv, MARGIN, 106, "VOL. I", 2, GREY)
    r = "NO. 330"
    draw_text(cv, W - MARGIN - text_width(r, 2), 106, r, 2, GREY)
    cv.hrule(MARGIN, 130, W - 2 * MARGIN, INK, 1)
    cv.hrule(MARGIN, 134, W - 2 * MARGIN, INK, 3)

    # ---- lead story: US tariffs (full-width band)
    y = 152
    cv.box(MARGIN, y, W - 2 * MARGIN, 236, PANEL)
    cv.hrule(MARGIN, y, W - 2 * MARGIN, INK, 2)
    cv.hrule(MARGIN, y + 234, W - 2 * MARGIN, INK, 2)
    cv.vrule(MARGIN, y, 236, INK, 2)
    cv.vrule(W - MARGIN - 2, y, 236, INK, 2)
    pic_bars(cv, MARGIN + 126, y + 118)
    tx = MARGIN + 252
    tw = W - MARGIN - 24 - tx
    draw_text(cv, tx, y + 18, "TRADE - WASHINGTON", 2, RED)
    draw_text(cv, tx, y + 42, "TARIFF SHOCK", 6, INK)
    draw_text(cv, tx, y + 96, "US PROPOSES DUTIES ON 14 ECONOMIES", 3, RED)
    paragraph(cv, tx, y + 128,
              "USTR Jamieson Greer announced Section 301 duties after an "
              "eight-month probe into excess manufacturing capacity: China "
              "up to 20%, Vietnam 35%, India 25%, and the EU, Japan and "
              "South Korea 15%. Not yet in force - comments due 5 Jan 2027.",
              tw, 2, INK, 17)

    # ---- row of two: Kyiv + Gulf
    y = 404
    cv.hrule(MARGIN, y, W - 2 * MARGIN, RULE, 1)
    half = (W - 2 * MARGIN - 24) // 2
    cv.vrule(MARGIN + half + 12, y + 12, 240, RULE, 1)
    story(cv, MARGIN, y + 12, half, "UKRAINE - KYIV",
          "MISSILES HIT KYIV MALL; LASER DOWNS DRONE",
          "Russia fired missiles and 113 drones at Ukraine overnight; a "
          "Kyiv shopping centre was hit, 7 wounded. Ukraine says its "
          "Blysk laser downed a jet-powered Shahed drone - a first.",
          lambda cx, cy: pic_missile(cv, cx, cy), 3)
    story(cv, MARGIN + half + 24, y + 12, half, "GULF - KUWAIT & HORMUZ",
          "GULF WAR WIDENS: DRONES KILL TWO IN KUWAIT",
          "Iranian drones hit a vital facility in Kuwait, killing two "
          "Italian technicians. Tehran claims a tanker hit a mine in "
          "Hormuz; Houthis struck Jizan port in Saudi Arabia.",
          lambda cx, cy: pic_tanker(cv, cx, cy), 3)
    cv.hrule(MARGIN, y + 252, W - 2 * MARGIN, RULE, 1)

    # ---- row of three: Cairo + heat + Bogor
    y = 680
    third = (W - 2 * MARGIN - 48) // 3
    for k in (1, 2):
        cv.vrule(MARGIN + third * k + 24 * k - 12, y + 12, 232, RULE, 1)
    story(cv, MARGIN, y + 12, third, "EGYPT - CAIRO",
          "FUEL TANKER BLAST KILLS 31 IN CAIRO",
          "A tanker overturned and exploded on the Ring Road in Giza, "
          "killing 31 and injuring 26. The driver was arrested for "
          "speeding.",
          lambda cx, cy: pic_truck(cv, cx, cy), 2)
    story(cv, MARGIN + third + 24, y + 12, third, "CLIMATE - WORLDWIDE",
          "SIX DAYS PAST 2 DEGREES - A FIRST",
          "Global temperature stayed over 2 degrees above pre-industrial "
          "levels for six days in a row, peaking at 2.24 degrees.",
          lambda cx, cy: pic_thermo(cv, cx, cy), 2)
    story(cv, MARGIN + 2 * third + 48, y + 12, third, "INDONESIA - BOGOR",
          "GOLD MINE FLOOD KILLS AT LEAST 13",
          "An illegal gold mine in Bogor flooded about 100 m underground "
          "after heavy rain; at least 13 miners dead, a dozen missing.",
          lambda cx, cy: pic_mine(cv, cx, cy), 2)
    cv.hrule(MARGIN, y + 244, W - 2 * MARGIN, RULE, 1)

    # ---- footer strip
    y = 940
    cv.hrule(MARGIN, y, W - 2 * MARGIN, INK, 2)
    draw_text(cv, MARGIN, y + 12, "ALSO TODAY:", 2, RED)
    paragraph(cv, MARGIN, y + 30,
              "Macy's Thanksgiving parade postponed for the first time in "
              "100 years as a storm cuts power to 900,000. Israeli strikes "
              "kill at least eight in Gaza. Ebola passes 12,000 cases in "
              "DR Congo. Nvidia falls 3.9%.",
              W - 2 * MARGIN, 2, INK, 16)
    return cv


def main():
    cv = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(encode_png(cv))


if __name__ == "__main__":
    main()
