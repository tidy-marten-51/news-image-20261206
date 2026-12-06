"""The Daily World -- Sunday 6 December 2026 in one image.

A newspaper front page drawn entirely in code: a masthead, a lead story
with a jet-over-the-strait illustration, two mid-page stories with emblems,
three short stories below, and a strip of briefs. Every pixel comes from
the drawing routines in this file; the picture is produced with the Python
standard library only, no network, no clock, no randomness, so two runs
write byte-identical PNG files.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
RED = (178, 34, 34)
BLUE = (31, 90, 140)
GOLD = (196, 150, 40)
TEAL = (18, 104, 98)
GREY = (112, 108, 100)
SKY = (168, 205, 226)
CREAM = (252, 249, 242)

# ---------------------------------------------------------------------------
# Letterforms. A small block face drawn for this page: each glyph is a
# 5-wide by 7-tall grid, "#" a filled cell, "." an empty one. The page sets
# everything in capitals, so only capitals, digits and marks are needed.
# ---------------------------------------------------------------------------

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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}

CELL = 6  # 5 cells plus one cell of side bearing, times the scale


def text_width(text, scale):
    """Width in pixels of text drawn at the given scale."""
    return len(text) * CELL * scale


def wrap_text(text, scale, max_width):
    """Split text into lines that fit max_width, breaking on spaces."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Canvas:
    """A plain RGB canvas held as one bytearray."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)
        self.fill(colour)

    def fill(self, colour):
        row = bytes(colour) * self.width
        for y in range(self.height):
            start = y * self.width * 3
            self.pixels[start:start + self.width * 3] = row

    def set_px(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        span = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            start = (yy * self.width + x0) * 3
            self.pixels[start:start + len(span)] = span

    def rect(self, x, y, w, h, colour, thickness=1):
        self.fill_rect(x, y, w, thickness, colour)
        self.fill_rect(x, y + h - thickness, w, thickness, colour)
        self.fill_rect(x, y, thickness, h, colour)
        self.fill_rect(x + w - thickness, y, thickness, h, colour)

    def hline(self, x, y, length, colour, thickness=1):
        self.fill_rect(x, y, length, thickness, colour)

    def vline(self, x, y, length, colour, thickness=1):
        self.fill_rect(x, y, thickness, length, colour)

    def line(self, x0, y0, x1, y1, colour, thickness=1):
        """Bresenham line with a square brush of the given thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thickness // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, thickness, thickness, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, colour):
        """Filled circle, scanline by scanline."""
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            span = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - span, yy, span * 2 + 1, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        """Filled triangle by horizontal scanlines."""
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay) if cy != ay else 0.0
            xb = ax + (cx - ax) * t2
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.hline(lo, y, hi - lo + 1, colour)

    def draw_char(self, x, y, ch, scale, colour):
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "1":
                    self.fill_rect(
                        x + col_i * scale, y + row_i * scale, scale, scale, colour
                    )

    def draw_text(self, x, y, text, scale, colour):
        for ch in text:
            self.draw_char(x, y, ch, scale, colour)
            x += CELL * scale

    def draw_text_centred(self, cx, y, text, scale, colour):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, colour)

    def draw_paragraph(self, x, y, text, scale, max_width, colour, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        gap = leading if leading is not None else int(7 * scale * 1.45)
        for line in wrap_text(text, scale, max_width):
            self.draw_text(x, y, line, scale, colour)
            y += gap
        return y


# ---------------------------------------------------------------------------
# Illustrations. Small pictograms drawn with the canvas primitives above:
# a fighter jet over waves for the lead story, a flame and a mine for the
# mid-page stories.
# ---------------------------------------------------------------------------


def draw_jet_panel(cv, x, y, w, h):
    """A framed sky panel: sun, cloud, a jet flying right over waves,
    and a small rescue boat below it."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.rect(x, y, w, h, NAVY, 3)
    # Sun and a small cloud.
    cv.disc(x + 46, y + 38, 15, GOLD)
    cv.disc(x + 268, y + 34, 12, CREAM)
    cv.disc(x + 288, y + 42, 10, CREAM)
    cv.disc(x + 252, y + 42, 9, CREAM)
    # The jet, nose to the right: a tapered fuselage, swept wing, tail fin.
    cv.triangle(x + 85, y + 100, x + 85, y + 124, x + 240, y + 112, NAVY)
    cv.triangle(x + 150, y + 114, x + 182, y + 146, x + 212, y + 114, NAVY)
    cv.triangle(x + 98, y + 102, x + 110, y + 72, x + 126, y + 102, NAVY)
    cv.disc(x + 208, y + 110, 4, CREAM)
    # Exhaust flame behind the tail.
    cv.triangle(x + 85, y + 104, x + 85, y + 120, x + 64, y + 112, GOLD)
    # Waves: three rows of dashes riding a sine curve.
    for k, wy in enumerate((y + 200, y + 216, y + 232)):
        for i in range(8, w - 8, 8):
            py = wy + int(4 * math.sin(i / 12.0 + k))
            cv.fill_rect(x + i, py, 5, 3, BLUE)
    # A small rescue boat on the waves.
    cv.fill_rect(x + 112, y + 220, 28, 7, INK)
    cv.vline(x + 126, y + 206, 14, INK, 2)
    cv.triangle(x + 126, y + 206, x + 138, y + 209, x + 126, y + 212, RED)


def draw_flame(cv, x, y):
    """A flame in three stacked triangles over a dark base."""
    cv.fill_rect(x + 8, y + 88, 80, 6, INK)
    cv.triangle(x + 48, y + 8, x + 12, y + 86, x + 84, y + 86, RED)
    cv.triangle(x + 48, y + 30, x + 26, y + 86, x + 70, y + 86, GOLD)
    cv.triangle(x + 48, y + 52, x + 38, y + 86, x + 58, y + 86, CREAM)


def draw_mine(cv, x, y):
    """Two peaks with snow caps and a dark mine mouth at their foot."""
    cv.disc(x + 78, y + 16, 9, GOLD)
    cv.triangle(x + 4, y + 88, x + 38, y + 30, x + 72, y + 88, TEAL)
    cv.triangle(x + 40, y + 88, x + 68, y + 22, x + 96, y + 88, NAVY)
    cv.triangle(x + 32, y + 46, x + 38, y + 30, x + 44, y + 46, CREAM)
    cv.triangle(x + 62, y + 38, x + 68, y + 22, x + 74, y + 38, CREAM)
    cv.disc(x + 50, y + 70, 10, CREAM)
    cv.fill_rect(x + 40, y + 70, 20, 18, CREAM)
    cv.disc(x + 50, y + 72, 6, INK)
    cv.fill_rect(x + 44, y + 72, 12, 16, INK)
    cv.disc(x + 20, y + 80, 3, GOLD)
    cv.disc(x + 82, y + 80, 3, GOLD)
    cv.fill_rect(x + 4, y + 88, 92, 4, INK)


# ---------------------------------------------------------------------------
# PNG output. Hand-rolled encoder: IHDR, one IDAT with zlib level 9 and no
# filtering, IEND. No ancillary chunks, so nothing time-dependent is stored.
# ---------------------------------------------------------------------------


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    row_bytes = cv.width * 3
    for y in range(cv.height):
        raw.append(0)  # filter type 0: none
        start = y * row_bytes
        raw += cv.pixels[start:start + row_bytes]
    ihdr = struct.pack(">IIBBBBB", cv.width, cv.height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------------------
# The front page. Stories are the events reported on Sunday 6 December
# 2026, worded from the wire reports of that morning.
# ---------------------------------------------------------------------------

LEAD_BODY = (
    "A US F-16 FIGHTER JET WENT DOWN OVER THE STRAIT OF HORMUZ. THE "
    "PILOT WAS RESCUED BY A DRONE BOAT. EXPLOSIONS AND FIRES BROKE OUT "
    "ABOARD FIVE OIL TANKERS IN THE STRAIT. THE SAUDI-LED COALITION SHOT "
    "DOWN A MISSILE BOUND FOR RIYADH AS HOUTHIS THREATENED THE CAPITAL."
)

TUNNEL_BODY = (
    "A BLAZE IN AN EXPRESSWAY TUNNEL IN EASTERN CHINA KILLED 26 PEOPLE, "
    "THE DEADLIEST ROAD TUNNEL FIRE ON RECORD."
)

MINE_BODY = (
    "GUNMEN ATTACKED THE BARRICK MINE CAMP AT REKO DIQ. EIGHT HOSTAGES "
    "WERE KILLED, AMONG THEM AUSTRALIANS AND SOUTH AFRICANS. PAKISTAN "
    "SAYS THE GUNMEN WERE KILLED."
)

TRUMP_BODY = (
    "THE PRESIDENT DEFENDED HIS FOREIGN POLICY IN AN ADDRESS AT THE "
    "REAGAN LIBRARY."
)

SPY_BODY = (
    "THE CHIEF OF MI6 SAID 600,000 RUSSIAN TROOPS HAVE BEEN KILLED IN "
    "UKRAINE."
)

HASAN_BODY = (
    "NIDAL HASAN, THE 2009 FORT HOOD GUNMAN, WAS EXECUTED BY FIRING "
    "SQUAD IN TEXAS. TRUMP CALLED IT AN ACT OF JUSTICE."
)

BRIEFS = (
    "CHINA TESTS SATELLITE INTERCEPT",
    "FLOODS KILL 1,500 ACROSS ASIA",
    "JAPAN EYES $18.8B HOUSEHOLD AID",
    "AFGHAN-PAK BORDER CLASH KILLS 4",
)


def build_page():
    cv = Canvas(W, H, PAPER)
    mx = 24  # page margin
    right = W - mx

    # Masthead: navy bar with the paper's name in cream.
    cv.fill_rect(mx, 20, right - mx, 92, NAVY)
    cv.draw_text_centred(W // 2, 44, "THE DAILY WORLD", 7, CREAM)
    cv.fill_rect(mx, 116, right - mx, 4, RED)

    # Dateline row under the masthead.
    cv.draw_text(mx, 130, "SUNDAY 6 DECEMBER 2026", 3, INK)
    cv.draw_text(right - text_width("WORLD NEWS IN ONE IMAGE", 2), 134,
                 "WORLD NEWS IN ONE IMAGE", 2, GREY)
    cv.hline(mx, 158, right - mx, INK, 2)

    # ---- Lead story: the F-16 down over the Strait of Hormuz. ----
    cv.draw_text(mx, 178, "STRAIT OF HORMUZ", 2, RED)
    lead_y = 206
    for line in ("F-16 DOWN OVER", "HORMUZ"):
        cv.draw_text(mx, lead_y, line, 5, INK)
        lead_y += 42
    cv.draw_paragraph(mx, 312, LEAD_BODY, 2, 600, INK)

    # By the numbers: three figures from the day, filling the lead column.
    for i, (figure, label) in enumerate((
        ("5", "TANKERS ABLAZE"),
        ("26", "KILLED IN TUNNEL FIRE"),
        ("600,000", "RUSSIAN TROOPS KILLED"),
    )):
        nx = mx + i * 200
        if i:
            cv.vline(nx - 10, 428, 54, GREY, 1)
        cv.draw_text(nx, 428, figure, 4, RED)
        ly = 460
        for line in wrap_text(label, 2, 184):
            cv.draw_text(nx, ly, line, 2, INK)
            ly += 13

    # Jet illustration on the right of the lead, with its caption.
    draw_jet_panel(cv, 660, 178, 340, 252)
    cv.draw_text_centred(830, 442, "F-16 OVER THE STRAIT", 2, NAVY)
    cv.draw_text_centred(830, 462, "PILOT RESCUED BY DRONE BOAT", 2, NAVY)

    cv.hline(mx, 496, right - mx, INK, 2)

    # ---- Mid-page: two stories with emblems. ----
    mid_y = 510
    box_w = 476
    for bx, kicker, head, body, emblem in (
        (mx, "CHINA", "26 KILLED IN CHINA TUNNEL FIRE",
         TUNNEL_BODY, draw_flame),
        (mx + 500, "PAKISTAN", "8 DEAD AT PAKISTAN GOLD MINE",
         MINE_BODY, draw_mine),
    ):
        cv.rect(bx, mid_y, box_w, 204, INK, 2)
        cv.fill_rect(bx, mid_y, box_w, 4, RED)
        emblem(cv, bx + 16, mid_y + 52)
        tx = bx + 132
        cv.draw_text(tx, mid_y + 16, kicker, 2, RED)
        hy = mid_y + 40
        for line in wrap_text(head, 3, box_w - 148):
            cv.draw_text(tx, hy, line, 3, INK)
            hy += 24
        cv.draw_paragraph(tx, hy + 6, body, 2, box_w - 148, INK, leading=17)

    cv.hline(mx, 726, right - mx, INK, 2)

    # ---- Lower row: three short stories. ----
    low_y = 738
    low_w = 312
    for i, (kicker, head, body) in enumerate((
        ("UNITED STATES", "TRUMP DEFENDS FOREIGN POLICY AT REAGAN LIBRARY",
         TRUMP_BODY),
        ("UNITED KINGDOM", "UK SPY CHIEF: 600,000 RUSSIAN TROOPS KILLED IN UKRAINE",
         SPY_BODY),
        ("UNITED STATES", "HASAN EXECUTED AT FORT HOOD",
         HASAN_BODY),
    )):
        bx = mx + i * (low_w + 20)
        cv.rect(bx, low_y, low_w, 180, INK, 2)
        cv.fill_rect(bx, low_y, low_w, 4, RED)
        cv.draw_text(bx + 14, low_y + 14, kicker, 2, RED)
        hy = low_y + 36
        for line in wrap_text(head, 2, low_w - 28):
            cv.draw_text(bx + 14, hy, line, 2, INK)
            hy += 19
        cv.draw_paragraph(bx + 14, hy + 6, body, 2, low_w - 28, INK, leading=17)

    # ---- Briefs strip at the foot of the page. ----
    cv.fill_rect(mx, 924, right - mx, 78, NAVY)
    cv.draw_text(mx + 14, 936, "ALSO TODAY", 2, GOLD)
    half = (right - mx) // 2
    for i, brief in enumerate(BRIEFS):
        bx = mx + 14 + (i % 2) * half
        by = 958 if i < 2 else 978
        cv.disc(bx + 4, by + 5, 3, GOLD)
        cv.draw_text(bx + 14, by, brief, 2, CREAM)

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    page = build_page()
    write_png(page, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
