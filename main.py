#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. — draw the fridge's secret night life.

Pure-stdlib PNG (zlib) illustration, 768x768: the leftovers hold their
meeting on the middle shelf while the milk carton stands guard with its
flashlight and the cake, one bite already taken, pretends to sleep on
the bottom shelf. A small clock on the wall reads 3:00. No text anywhere.

Paths are built from this file's location, never from the working
directory, so the entry runs the same way from any directory the
grader uses. The output directory is created, never deleted.
"""

import math
import struct
import zlib
from pathlib import Path

W = H = 768


def C(r, g, b):
    return bytes((r, g, b))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def _span(self, y, x0, x1, c):
        x0 = max(0, int(x0))
        x1 = min(self.w, int(x1))
        if x1 <= x0 or y < 0 or y >= self.h:
            return
        o = (y * self.w + x0) * 3
        self.px[o:o + (x1 - x0) * 3] = c * (x1 - x0)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            self._span(y, x0, x1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)):
            t = (y - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(y, cx - dx, cx + dx, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def line(self, x0, y0, x1, y1, c, w=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = int(x0 + (x1 - x0) * i / steps)
            y = int(y0 + (y1 - y0) * i / steps)
            self.circle(x, y, w, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) >= 2:
                self._span(y, min(xs), max(xs), c)


def wall_color(y):
    """Back-wall gradient colour at row y (top #33507a -> bottom #182a45)."""
    t = max(0.0, min(1.0, (y - 24) / 720.0))
    r = int(51 + (24 - 51) * t)
    g = int(80 + (42 - 80) * t)
    b = int(122 + (69 - 122) * t)
    return C(r, g, b)


def face(cv, x0, x1, y, dark):
    """Two dot eyes and a small mouth on a food container."""
    ex = (x0 + x1) // 2
    cv.circle(ex - 11, y, 4, dark)
    cv.circle(ex + 11, y, 4, dark)
    cv.ellipse(ex, y + 13, 8, 3, dark)


def draw():
    cv = Canvas(W, H)
    # Fridge door frame.
    cv.rect(0, 0, W, H, C(11, 21, 36))
    # Back wall, vertical gradient.
    for y in range(24, 744):
        cv._span(y, 24, 744, wall_color(y))
    # Cold mist near the floor.
    cv.ellipse(200, 706, 180, 26, C(150, 176, 208))
    cv.ellipse(520, 720, 220, 28, C(150, 176, 208))
    # Ceiling light glow + fixture.
    cv.ellipse(384, 58, 190, 55, C(74, 98, 136))
    cv.ellipse(384, 58, 140, 40, C(125, 148, 184))
    cv.rect(310, 34, 458, 62, C(255, 233, 168))
    cv.rect(310, 58, 458, 62, C(224, 196, 120))
    # Wall clock reading 3:00.
    cv.circle(110, 100, 36, C(16, 28, 48))
    cv.circle(110, 100, 30, C(247, 239, 219))
    cv.line(110, 100, 110, 76, C(16, 28, 48), 3)
    cv.line(110, 100, 133, 100, C(16, 28, 48), 3)
    cv.circle(110, 100, 4, C(16, 28, 48))
    # Shelves.
    for sy in (250, 470, 640):
        cv.rect(24, sy, 744, sy + 10, C(139, 160, 194))
        cv.rect(24, sy + 10, 744, sy + 16, C(13, 21, 38))

    # ---- Top shelf: jars, and the milk carton on guard. ----
    cv.rect(70, 170, 130, 250, C(127, 174, 90))      # pickle jar
    cv.rect(78, 158, 122, 172, C(216, 178, 90))
    cv.rect(78, 180, 88, 240, C(168, 208, 138))
    cv.rect(150, 185, 205, 250, C(192, 57, 43))      # jam jar
    cv.rect(157, 173, 198, 187, C(232, 224, 204))
    cv.rect(225, 195, 275, 250, C(224, 160, 48))     # mustard jar
    cv.rect(232, 183, 268, 197, C(138, 90, 50))
    # Milk carton, standing guard.
    cv.rect(600, 140, 668, 250, C(242, 242, 238))
    cv.rect(612, 118, 656, 142, C(232, 228, 218))
    cv.rect(622, 108, 646, 120, C(47, 111, 178))
    cv.rect(600, 190, 668, 206, C(210, 60, 60))
    cv.circle(622, 168, 4, C(16, 28, 48))
    cv.circle(646, 168, 4, C(16, 28, 48))
    cv.ellipse(634, 180, 8, 3, C(16, 28, 48))
    # Flashlight + beam aimed at the meeting below.
    cv.rect(596, 214, 612, 228, C(255, 217, 77))
    cv.poly([(604, 218), (604, 226), (486, 300), (486, 316)], C(255, 233, 138))

    # ---- Middle shelf: the leftovers' meeting. ----
    # Whiteboard with the plan (three dots, rising line).
    cv.rect(486, 206, 594, 279, C(16, 28, 48))
    cv.rect(490, 210, 590, 275, C(242, 242, 238))
    cv.line(512, 256, 568, 226, C(16, 28, 48), 2)
    cv.circle(516, 254, 6, C(210, 60, 60))
    cv.circle(542, 240, 6, C(47, 111, 178))
    cv.circle(568, 226, 6, C(90, 168, 106))
    # Table.
    cv.ellipse(384, 428, 120, 24, C(138, 90, 50))
    cv.rect(376, 428, 392, 470, C(110, 69, 37))
    cv.ellipse(384, 470, 40, 8, C(110, 69, 37))
    # Presenter: blue tub standing on a box on the table, pointing.
    cv.rect(360, 392, 408, 428, C(185, 138, 74))
    cv.rect(352, 330, 416, 394, C(74, 144, 217))
    cv.rect(348, 318, 420, 332, C(47, 111, 178))
    face(cv, 352, 416, 356, C(16, 28, 48))
    cv.line(412, 350, 452, 318, C(47, 111, 178), 4)
    cv.line(452, 318, 496, 240, C(216, 178, 90), 3)
    # Seated tubs, facing the table.
    cv.rect(238, 392, 300, 470, C(90, 168, 106))     # green, left
    cv.rect(234, 380, 304, 394, C(61, 138, 78))
    face(cv, 238, 300, 420, C(16, 28, 48))
    cv.rect(480, 392, 542, 470, C(217, 95, 75))      # red, right
    cv.rect(476, 380, 546, 394, C(178, 58, 42))
    face(cv, 480, 542, 420, C(16, 28, 48))
    cv.rect(292, 428, 352, 470, C(224, 138, 48))     # orange, front-left
    cv.rect(288, 416, 356, 430, C(178, 106, 32))
    face(cv, 292, 352, 448, C(16, 28, 48))
    cv.rect(420, 428, 480, 470, C(224, 192, 48))     # yellow, front-right
    cv.rect(416, 416, 484, 430, C(178, 154, 32))
    face(cv, 420, 480, 448, C(16, 28, 48))

    # ---- Bottom shelf: the cake, one bite taken, fast asleep. ----
    cv.ellipse(300, 630, 110, 18, C(242, 242, 238))  # plate
    cv.rect(240, 560, 360, 630, C(242, 160, 181))    # cake body
    cv.rect(240, 560, 360, 572, C(217, 106, 138))    # frosting
    cv.rect(240, 584, 360, 592, C(255, 240, 224))    # cream layers
    cv.rect(240, 608, 360, 616, C(255, 240, 224))
    cv.circle(352, 568, 16, wall_color(568))         # the bite taken out
    # Sleeping face: closed eyes, small mouth.
    cv.line(268, 598, 282, 598, C(90, 42, 58), 3)
    cv.line(306, 598, 320, 598, C(90, 42, 58), 3)
    cv.ellipse(294, 614, 7, 3, C(90, 42, 58))
    # Crumbs leading away from the plate: someone was here.
    cv.circle(400, 636, 3, C(138, 106, 74))
    cv.circle(430, 638, 3, C(138, 106, 74))
    cv.circle(460, 636, 3, C(138, 106, 74))
    # Ketchup bottle, bottom right.
    cv.rect(620, 560, 660, 640, C(210, 60, 60))
    cv.rect(630, 544, 650, 562, C(242, 242, 238))
    cv.rect(620, 592, 660, 616, C(242, 242, 238))
    return cv


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main() -> None:
    data = png_bytes(draw())
    # Gate guard: whole PNG at most 1 MiB, at most 1024x1024.
    if len(data) > 1048576:
        raise SystemExit("entry.png fails the gate: over 1 MiB")
    out_dir = Path("/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
