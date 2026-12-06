#!/usr/bin/env python3
"""THE DAILY WORLD — Sunday 6 December 2026, in one image.

A program that draws a newspaper front page summing up the day's world
news and writes it to entry.png. Standard library only, no network, no
clock, no randomness: every run writes the same bytes.

Layout (1024 x 1024):
  masthead, lead headline, lead picture panel (jet over the Strait of
  Hormuz) with the lead story beside it, a by-the-numbers strip, two
  middle stories, three short stories, and an IN BRIEF band.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (163, 22, 33)
NAVY = (27, 42, 74)
SKY = (191, 217, 232)
SEA = (30, 74, 107)
SUN = (242, 193, 78)
JET = (20, 33, 61)
WHITE = (255, 255, 255)
GREY = (120, 116, 108)


# ---------------------------------------------------------------- font
# A hand-drawn 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '1'
# paints a pixel, '0' leaves the paper showing.

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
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
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("10001", "10010", "00100", "01000", "01001", "10001", "10001"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

CHAR_W = 6  # 5 glyph columns plus 1 column of spacing
CHAR_H = 7


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines = []
    for piece in text.split("\n"):
        words = piece.split(" ")
        line = ""
        for word in words:
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, colour)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = colour[0]
                self.px[i + 1] = colour[1]
                self.px[i + 2] = colour[2]

    def hline(self, x, y, length, colour, thick=1):
        self.fill_rect(x, y, length, thick, colour)

    def vline(self, x, y, length, colour, thick=1):
        self.fill_rect(x, y, thick, length, colour)

    def line(self, x0, y0, x1, y1, colour):
        """Bresenham line, 1 pixel wide."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_triangle(self, ax, ay, bx, by, cx, cy, colour):
        """Scanline fill of a triangle."""
        top = min(ay, by, cy)
        bottom = max(ay, by, cy)
        for y in range(top, bottom + 1):
            xs = []
            for (x1, y1, x2, y2) in ((ax, ay, bx, by), (bx, by, cx, cy),
                                     (cx, cy, ax, ay)):
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            if len(xs) >= 2:
                lo = int(min(xs))
                hi = int(max(xs))
                for x in range(lo, hi + 1):
                    self.set(x, y, colour)

    def disc(self, cx, cy, r, colour):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                    self.set(x, y, colour)

    def text(self, x, y, s, scale, colour):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(CHAR_H):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, colour)
            cx += CHAR_W * scale
        return cx

    def text_centred(self, cx, y, s, scale, colour):
        x = cx - text_width(s, scale) // 2
        self.text(x, y, s, scale, colour)
        return x

    def paragraph(self, x, y, width, s, scale, colour, gap=4):
        """Wrapped paragraph; returns the y just below the last line."""
        max_chars = width // (CHAR_W * scale)
        line_h = CHAR_H * scale + gap
        for line in wrap(s, max_chars):
            self.text(x, y, line, scale, colour)
            y += line_h
        return y


# ---------------------------------------------------------------- picture

def draw_jet_panel(cv, x, y, w, h):
    """Jet over the waves: sky, sun, clouds, jet, sea, tanker."""
    cv.fill_rect(x, y, w, h, SKY)
    sea_y = y + int(h * 0.64)
    cv.fill_rect(x, sea_y, w, h - (sea_y - y), SEA)

    # Sun with short rays.
    sun_x, sun_y = x + 64, y + 42
    cv.disc(sun_x, sun_y, 24, SUN)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        cv.line(int(sun_x + 30 * math.cos(rad)), int(sun_y + 30 * math.sin(rad)),
                int(sun_x + 42 * math.cos(rad)), int(sun_y + 42 * math.sin(rad)),
                SUN)

    # Clouds: clusters of white discs.
    for (cx, cy, r) in ((x + 250, y + 34, 16), (x + 272, y + 28, 20),
                        (x + 296, y + 36, 14), (x + 380, y + 62, 13),
                        (x + 398, y + 56, 17), (x + 416, y + 64, 12)):
        cv.disc(cx, cy, r, WHITE)

    # Jet, flying right, nose at the right edge of the panel.
    nose_x, nose_y = x + w - 26, y + 96
    tail_x = x + w - 178
    cv.fill_triangle(nose_x, nose_y, tail_x, nose_y - 9,
                     tail_x, nose_y + 9, JET)
    # Main wing sweeping down and back.
    cv.fill_triangle(x + w - 118, nose_y + 4, x + w - 158, nose_y + 46,
                     x + w - 92, nose_y + 6, JET)
    # Tail fin sweeping up and back.
    cv.fill_triangle(tail_x + 4, nose_y - 6, tail_x - 12, nose_y - 42,
                     tail_x + 26, nose_y - 8, JET)
    # Cockpit window.
    cv.fill_rect(nose_x - 52, nose_y - 6, 22, 5, SKY)
    # Speed lines behind the jet.
    for dy in (-14, 0, 14):
        cv.hline(tail_x - 96, nose_y + dy, 84, WHITE, 3)

    # Waves: three white sine lines across the sea.
    for base, amp in ((sea_y + 20, 5), (sea_y + 44, 6), (sea_y + 64, 5)):
        prev = None
        for wx in range(x + 8, x + w - 8, 4):
            wy = base + int(amp * math.sin((wx - x) / 34.0))
            if prev is not None:
                cv.line(prev[0], prev[1], wx, wy, WHITE)
            prev = (wx, wy)

    # A small tanker on the shipping lane.
    ship_x, ship_y = x + 96, sea_y + 40
    cv.fill_rect(ship_x, ship_y, 74, 12, INK)
    cv.fill_rect(ship_x + 12, ship_y - 12, 10, 12, INK)
    cv.fill_rect(ship_x + 52, ship_y - 18, 8, 18, RED)
    cv.hline(ship_x - 6, ship_y + 12, 86, INK, 2)

    # Caption in white across the bottom of the sea.
    cv.text_centred(x + w // 2, y + h - 18, "A U.S. F-16 OVER THE STRAIT OF HORMUZ",
                    1, WHITE)


# ---------------------------------------------------------------- page

def draw_page():
    cv = Canvas(W, H, PAPER)
    mx = 24                      # side margin
    right = W - mx               # right edge of the text block
    cx = W // 2

    # ---- masthead ----
    cv.text_centred(cx, 20, "THE DAILY WORLD", 7, INK)
    cv.hline(mx, 82, W - 2 * mx, INK, 4)
    cv.text_centred(cx, 94, "SUNDAY 6 DECEMBER 2026", 2, RED)
    cv.hline(mx, 116, W - 2 * mx, INK, 2)

    # ---- lead headline ----
    cv.text_centred(cx, 130, "F-16 JET DOWN OVER", 4, INK)
    cv.text_centred(cx, 164, "THE STRAIT OF HORMUZ", 4, INK)

    # ---- lead panel + lead story ----
    panel_x, panel_y = mx, 206
    panel_w, panel_h = 472, 258
    draw_jet_panel(cv, panel_x, panel_y, panel_w, panel_h)

    tx = panel_x + panel_w + 16
    tw = right - tx
    cv.text(tx, 206, "LEAD STORY", 2, RED)
    cv.hline(tx, 224, tw, RED, 2)
    y = 236
    y = cv.paragraph(tx, y, tw,
                     "A U.S. F-16 fighter jet went down over the Strait "
                     "of Hormuz on Friday, and its pilot was rescued by "
                     "an American drone boat. The cause is still unclear, "
                     "with early signs pointing to a possible shootdown.",
                     2, INK)
    y += 6
    y = cv.paragraph(tx, y, tw,
                     "Iran claimed the jet was hit by friendly fire; the "
                     "U.S. military is investigating. The crash rattled "
                     "shipping through the world's busiest oil lane.",
                     2, INK)

    # ---- by-the-numbers strip ----
    strip_y = 476
    strip_h = 74
    cv.fill_rect(mx, strip_y, W - 2 * mx, strip_h, NAVY)
    cells = [
        ("1", "F-16 JET DOWN", "OVER HORMUZ"),
        ("26", "KILLED IN CHINA", "TUNNEL FIRE"),
        ("8", "DEAD IN PAKISTAN", "REKO DIQ ATTACK"),
        ("600,000", "RUSSIAN TROOPS", "KILLED IN UKRAINE"),
    ]
    cell_w = (W - 2 * mx) // 4
    for i, (num, lab1, lab2) in enumerate(cells):
        ccx = mx + i * cell_w + cell_w // 2
        if i:
            cv.vline(mx + i * cell_w, strip_y + 8, strip_h - 16, WHITE, 2)
        cv.text_centred(ccx, strip_y + 8, num, 3, WHITE)
        cv.text_centred(ccx, strip_y + 36, lab1, 2, WHITE)
        cv.text_centred(ccx, strip_y + 52, lab2, 1, (200, 205, 220))

    # ---- middle stories: China and Pakistan ----
    mid_y = 566
    col_w = (W - 2 * mx - 24) // 2
    left_x = mx
    right_x = mx + col_w + 24

    cv.text(left_x, mid_y, "CHINA TUNNEL FIRE", 2, INK)
    cv.text(left_x, mid_y + 18, "KILLS 26", 2, RED)
    cv.hline(left_x, mid_y + 38, col_w, INK, 2)
    cv.paragraph(left_x, mid_y + 48, col_w,
                 "A truck caught fire in a tunnel in Fujian province, "
                 "trapping vehicles in thick smoke. Twenty-two people "
                 "died at the scene and four more died in hospital.",
                 2, INK)

    cv.text(right_x, mid_y, "REKO DIQ ATTACK", 2, INK)
    cv.text(right_x, mid_y + 18, "KILLS 8", 2, RED)
    cv.hline(right_x, mid_y + 38, col_w, INK, 2)
    cv.paragraph(right_x, mid_y + 48, col_w,
                 "Gunmen stormed Barrick Mining's Reko Diq copper-gold "
                 "camp in Balochistan and took hostages. Eight hostages "
                 "died, including one Australian and two South Africans, "
                 "before troops killed all seven gunmen.",
                 2, INK)

    # ---- three short stories ----
    three_y = 744
    three_w = (W - 2 * mx - 48) // 3
    stories = [
        ("TRUMP SPEAKS AT", "REAGAN LIBRARY",
         "Donald Trump spoke at the Ronald Reagan Presidential Library "
         "in California on Sunday."),
        ("UK SPY CHIEF:", "600,000 RUSSIAN", "TROOPS KILLED",
         "Britain's spy chief put Russia's dead in Ukraine at 600,000, "
         "a stark count of Moscow's losses."),
        ("HASAN EXECUTED", "AT FORT HOOD",
         "The U.S. Army executed Nidal Hasan by firing squad at Fort "
         "Hood, Texas, the shooter in the 2009 attack."),
    ]
    for i, story in enumerate(stories):
        sx = mx + i * (three_w + 24)
        if i:
            cv.vline(sx - 12, three_y, 168, GREY, 1)
        if len(story) == 4:
            head1, head2, head3, body = story
            cv.text(sx, three_y, head1, 2, INK)
            cv.text(sx, three_y + 18, head2, 2, INK)
            cv.text(sx, three_y + 36, head3, 2, RED)
            by = three_y + 58
        else:
            head1, head2, body = story
            cv.text(sx, three_y, head1, 2, INK)
            cv.text(sx, three_y + 18, head2, 2, RED)
            by = three_y + 40
        cv.hline(sx, by - 6, three_w, INK, 2)
        cv.paragraph(sx, by, three_w, body, 2, INK)

    # ---- in brief ----
    brief_y = 924
    cv.hline(mx, brief_y, W - 2 * mx, INK, 2)
    cv.text(mx, brief_y + 10, "IN BRIEF", 2, RED)
    briefs = [
        "GAMBIA: Voters cast ballots in a presidential election.",
        "HORMUZ: U.S. forces destroy an Iranian sea drone laying mines.",
        "KYIV: Russian strikes hit the capital and the Kaniv dam.",
        "CLIMATE: U.N. warns of the strongest El Nino on record.",
    ]
    by = brief_y + 30
    for b in briefs:
        cv.text(mx, by, b, 2, INK)
        by += 16
    cv.hline(mx, 1020, W - 2 * mx, INK, 2)
    return cv


# ---------------------------------------------------------------- png

def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "out"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png(draw_page()))
    print("wrote", path)


if __name__ == "__main__":
    main()
