#!/usr/bin/env python3
"""nenkmaulana98-news-image-20261206: draw a one-page newspaper front page
summing up the world's news of Sunday 6 December 2026, using only the
Python 3.13 standard library. No network, no files read, no randomness:
the output is byte-identical on every run.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png), 1024x1024.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (253, 246, 227)
INK = (26, 26, 46)
NAVY = (18, 38, 76)
RED = (178, 34, 34)
GREY = (120, 116, 108)
WHITE = (255, 255, 255)
SKY = (168, 205, 232)
SEA = (32, 84, 140)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits; bit 4 is the leftmost pixel.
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
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, color)

    def hline(self, x0, x1, y, color, thick=1):
        for yy in range(y, y + thick):
            for xx in range(x0, x1 + 1):
                self.put(xx, yy, color)

    def vline(self, x, y0, y1, color, thick=1):
        for xx in range(x, x + thick):
            for yy in range(y0, y1 + 1):
                self.put(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.put(x + a, y + b, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            for xx in range(cx - dx, cx + dx + 1):
                self.put(xx, cy + dy, color)

    def poly(self, pts, color):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for xx in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.put(xx, y, color)

    def text(self, x, y, s, scale, color):
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + ci * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        for dy in range(scale):
                            for dx in range(scale):
                                self.put(ox + col * scale + dx,
                                         y + row * scale + dy, color)
        return x + text_width(s, scale)

    def text_center(self, y, s, scale, color):
        self.text((self.w - text_width(s, scale)) // 2, y, s, scale, color)

    def block(self, x, y, lines, scale, color, pitch=None):
        if pitch is None:
            pitch = 7 * scale + 6
        for i, ln in enumerate(lines):
            self.text(x, y + i * pitch, ln, scale, color)
        return y + len(lines) * pitch


# ------------------------------------------------------------------ drawing
def source_line(cv, x, y, text):
    """Small grey source-and-date line under a story."""
    cv.text(x, y, text, 1, GREY)


def draw_jet_over_sea(cv, x0, x1, y0, y1):
    """F-16 over the Strait of Hormuz, drone boat below, right of lead."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, SKY)
    # sun
    cv.disc(x0 + 300, y0 + 34, 22, (244, 196, 90))
    # jet (side view, flying left to right)
    jx, jy = x0 + 40, y0 + 70
    cv.rect(jx, jy + 10, 170, 12, NAVY)                    # fuselage
    cv.poly([(jx + 170, jy + 10), (jx + 205, jy + 16),
             (jx + 170, jy + 22)], NAVY)                   # nose
    cv.poly([(jx + 12, jy + 10), (jx + 26, jy - 12),
             (jx + 38, jy + 10)], NAVY)                    # tail fin
    cv.poly([(jx + 90, jy + 22), (jx + 130, jy + 22),
             (jx + 112, jy + 52)], NAVY)                   # main wing
    cv.poly([(jx + 16, jy + 22), (jx + 40, jy + 22),
             (jx + 30, jy + 40)], NAVY)                    # rear wing
    cv.rect(jx + 176, jy + 13, 8, 6, (244, 196, 90))       # cockpit glint
    for wx in range(jx + 34, jx + 150, 18):
        cv.rect(wx, jy + 14, 7, 4, WHITE)                  # windows
    # parachute of the rescued pilot, small, drifting down
    px, py = x0 + 250, y0 + 96
    cv.poly([(px, py), (px + 34, py), (px + 17, py - 16)], RED)
    cv.line(px + 4, py, px + 14, py + 18, INK, 1)
    cv.line(px + 30, py, px + 20, py + 18, INK, 1)
    cv.disc(px + 17, py + 22, 4, INK)
    # sea
    sea_y = y0 + 196
    cv.rect(x0, sea_y, x1 - x0, y1 - sea_y, SEA)
    for wy in range(sea_y + 10, y1 - 6, 14):
        for wx in range(x0 + 6, x1 - 30, 46):
            cv.hline(wx, wx + 22, wy, WHITE, 2)
    # drone boat
    bx, by = x0 + 60, sea_y + 18
    cv.poly([(bx, by), (bx + 74, by), (bx + 62, by + 16),
             (bx + 12, by + 16)], WHITE)
    cv.vline(bx + 38, by - 18, by, INK, 2)
    cv.disc(bx + 38, by - 20, 3, RED)
    label = "F-16 OVER THE STRAIT"
    cv.text(x0 + (x1 - x0 - text_width(label, 2)) // 2, y0 + 156, label, 2, INK)


def draw_flame(cv, x, y, color):
    """Small flame, ~36 px wide."""
    cv.poly([(x + 18, y + 2), (x + 30, y + 16), (x + 26, y + 26),
             (x + 30, y + 32), (x + 18, y + 36), (x + 6, y + 32),
             (x + 10, y + 26), (x + 6, y + 16)], color)
    cv.poly([(x + 18, y + 16), (x + 24, y + 24), (x + 18, y + 32),
             (x + 12, y + 24)], (244, 164, 96))


def draw_mine(cv, x, y, color):
    """Small mountain with a mine entrance, ~36 px wide."""
    cv.poly([(x + 18, y + 2), (x + 34, y + 34), (x + 2, y + 34)], color)
    cv.poly([(x + 18, y + 18), (x + 26, y + 18), (x + 26, y + 34),
             (x + 10, y + 34), (x + 10, y + 18)], INK)
    cv.rect(x + 14, y + 24, 8, 10, PAPER)


def draw_rocket(cv, x, y, color):
    """Small rocket climbing with a burst, ~36 px wide."""
    cv.poly([(x + 18, y + 2), (x + 24, y + 12), (x + 24, y + 26),
             (x + 12, y + 26), (x + 12, y + 12)], color)
    cv.poly([(x + 12, y + 26), (x + 6, y + 34), (x + 12, y + 30)], color)
    cv.poly([(x + 24, y + 26), (x + 30, y + 34), (x + 24, y + 30)], color)
    cv.poly([(x + 18, y + 28), (x + 22, y + 36), (x + 18, y + 34),
             (x + 14, y + 36)], (244, 164, 96))
    cv.disc(x + 18, y + 16, 3, PAPER)


def draw_columns(cv, x, y, color):
    """Small classical building front, ~36 px wide."""
    cv.poly([(x + 2, y + 10), (x + 34, y + 10), (x + 18, y + 2)], color)
    cv.rect(x + 4, y + 12, 28, 4, color)
    for cx in (x + 7, x + 16, x + 25):
        cv.rect(cx, y + 16, 4, 16, color)
    cv.rect(x + 4, y + 32, 28, 4, color)


def draw_page(cv):
    # --- masthead
    cv.hline(24, 1000, 16, INK, 3)
    cv.text_center(28, "THE WORLD IN ONE DAY", 5, INK)
    cv.text_center(72, "ONE DAY - ONE PAGE - EVERY STORY THAT MATTERED", 2, GREY)
    cv.hline(24, 1000, 94, INK, 2)
    # --- date band
    cv.rect(24, 104, 976, 52, NAVY)
    cv.text_center(112, "SUNDAY, 6 DECEMBER 2026", 5, WHITE)

    # --- lead story: F-16 down over Hormuz
    cv.text(24, 172, "MIDDLE EAST - LEAD STORY", 2, RED)
    cv.text(24, 196, "JET DOWN OVER", 4, INK)
    cv.text(24, 232, "THE HORMUZ", 4, INK)
    lead = ("A U.S. AIR FORCE F-16 FIGHTER JET WENT DOWN NEAR THE "
            "STRAIT OF HORMUZ. AN UNMANNED BOAT RESCUED THE PILOT, "
            "WHO IS IN GOOD CONDITION, THE AIR FORCE SAID. THE CAUSE "
            "IS UNDER INVESTIGATION, AND IRAN HAS GIVEN CONFLICTING "
            "ACCOUNTS OF WHAT HAPPENED.")
    cv.block(24, 284, wrap(lead, 2, 600), 2, INK)
    source_line(cv, 24, 420, "SOURCE: ASSOCIATED PRESS - 6 DECEMBER 2026")
    draw_jet_over_sea(cv, 660, 1000, 172, 440)

    cv.hline(24, 1000, 448, INK, 2)

    # --- middle row: Fujian tunnel fire / Reko Diq attack
    cv.vline(512, 462, 700, GREY, 1)
    cv.text(24, 462, "CHINA", 2, RED)
    draw_flame(cv, 464, 460, NAVY)
    cv.text(24, 486, "26 KILLED IN", 3, INK)
    cv.text(24, 513, "TUNNEL FIRE", 3, INK)
    fujian = ("TWENTY-SIX PEOPLE WERE KILLED WHEN A TRUCK CAUGHT "
              "FIRE INSIDE A HIGHWAY TUNNEL IN FUJIAN PROVINCE. "
              "THICK SMOKE FILLED THE TUNNEL AND TRAPPED VEHICLES "
              "AND PEOPLE INSIDE, STATE MEDIA SAID.")
    cv.block(24, 548, wrap(fujian, 2, 468), 2, INK)
    source_line(cv, 24, 668, "SOURCE: XINHUA - 6 DECEMBER 2026")

    cv.text(532, 462, "PAKISTAN", 2, RED)
    draw_mine(cv, 964, 460, NAVY)
    cv.text(532, 486, "GUNMEN STORM", 3, INK)
    cv.text(532, 513, "COPPER MINE", 3, INK)
    reko = ("GUNMEN ATTACKED THE REKO DIQ COPPER-GOLD MINING CAMP "
            "IN BALOCHISTAN, KILLING FIVE PEOPLE AND TAKING "
            "HOSTAGES. SECURITY FORCES RESCUED MORE THAN 950 "
            "WORKERS AND KILLED THREE ATTACKERS, OFFICIALS SAID.")
    cv.block(532, 548, wrap(reko, 2, 468), 2, INK)
    source_line(cv, 532, 668, "SOURCE: REUTERS - 6 DECEMBER 2026")

    cv.hline(24, 1000, 712, INK, 2)

    # --- third row: Riyadh missile / Waltz press secretary
    cv.vline(512, 726, 906, GREY, 1)
    cv.text(24, 726, "SAUDI ARABIA", 2, RED)
    draw_rocket(cv, 464, 724, NAVY)
    cv.text(24, 750, "MISSILE AIMED", 3, INK)
    cv.text(24, 777, "AT RIYADH DOWNED", 3, INK)
    riyadh = ("THE SAUDI-LED COALITION SAID ITS AIR DEFENCES "
              "DESTROYED A HOUTHI BALLISTIC MISSILE HEADED FOR "
              "THE RIYADH REGION, AND DOWNED A DRONE TOO.")
    cv.block(24, 812, wrap(riyadh, 2, 468), 2, INK)
    source_line(cv, 24, 892, "SOURCE: AP - 6 DECEMBER 2026")

    cv.text(532, 726, "UNITED STATES", 2, RED)
    draw_columns(cv, 964, 724, NAVY)
    cv.text(532, 750, "TRUMP PICKS", 3, INK)
    cv.text(532, 777, "WALTZ FOR PRESS", 3, INK)
    waltz = ("PRESIDENT DONALD TRUMP HAS PICKED U.N. AMBASSADOR "
             "MIKE WALTZ AS HIS NEXT WHITE HOUSE PRESS SECRETARY, "
             "STARTING ON 1 JANUARY 2027.")
    cv.block(532, 812, wrap(waltz, 2, 468), 2, INK)
    source_line(cv, 532, 892, "SOURCE: AP - 6 DECEMBER 2026")

    # --- ticker band
    cv.rect(24, 918, 976, 66, NAVY)
    cv.text(36, 926, "GAZA FLOODING RAISES HEALTH RISKS FOR FAMILIES IN TENTS - AP",
            2, WHITE)
    cv.text(36, 946, "GAMBIA VOTES AS PRESIDENT BARROW SEEKS A THIRD TERM - FRANCE 24",
            2, WHITE)
    cv.text(36, 966, "US IMMIGRATION AGENT CRITICALLY INJURES MAN IN TEXAS - AP",
            2, WHITE)

    # --- footer
    cv.text_center(994, "THE WORLD'S NEWS OF SUNDAY 6 DECEMBER 2026 - SOURCES: AP, XINHUA, REUTERS, AFP, FRANCE 24",
                   1, GREY)


# --------------------------------------------------------------------- PNG
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(cv):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png(cv))


if __name__ == "__main__":
    main()
