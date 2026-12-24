#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

One square picture, drawn entirely with the Python standard library:
a house cat sits calmly beside a freshly toppled coffee mug, one paw
raised in a solemn oath, a crooked halo overhead -- while a trail of
wet coffee paw prints leads straight from the spill to its other paw,
and its tail tip is still dripping. Innocence: obvious. Evidence:
also obvious.

Writes /output/entry.png (1024x1024). When /output is not writable
(local test), falls back to ./output/entry.png next to this file.
"""

import math
import os
import struct
import zlib

W = H = 1024


def hx(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)

    def span(self, y, x0, x1, color, alpha=1.0):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(round(x0)))
        x1 = min(self.w - 1, int(round(x1)))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 0.999:
            self.buf[i:i + n * 3] = bytes(color) * n
        else:
            a = alpha
            ia = 1.0 - a
            r, g, b = color
            buf = self.buf
            for j in range(i, i + n * 3, 3):
                buf[j] = int(buf[j] * ia + r * a)
                buf[j + 1] = int(buf[j + 1] * ia + g * a)
                buf[j + 2] = int(buf[j + 2] * ia + b * a)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        if rx <= 0 or ry <= 0:
            return
        y0 = max(0, int(cy - ry))
        y1 = min(self.h - 1, int(cy + ry))
        for y in range(y0, y1 + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(self.h - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, yy1 = pts[i]
                x2, yy2 = pts[(i + 1) % n]
                if yy1 == yy2:
                    continue
                if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                    xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.span(y, xs[k], xs[k + 1], color, alpha)

    def thick_line(self, x1, y1, x2, y2, width, color, alpha=1.0):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(2, int(dist / max(1.0, width * 0.35)))
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color, alpha)

    def bezier(self, p0, p1, p2, p3, width, color, alpha=1.0):
        steps = 90
        prev = None
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                 + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
            y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                 + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
            if prev is not None:
                self.thick_line(prev[0], prev[1], x, y, width, color, alpha)
            prev = (x, y)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, alpha=1.0, tilt=0.0):
        steps = max(24, int(abs(a1 - a0) * 60))
        ct, st = math.cos(tilt), math.sin(tilt)
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            x = cx + ex * ct - ey * st
            y = cy + ex * st + ey * ct
            if prev is not None:
                self.thick_line(prev[0], prev[1], x, y, width, color, alpha)
            prev = (x, y)

    def ellipse_outline(self, cx, cy, rx, ry, width, color, alpha=1.0):
        self.arc(cx, cy, rx, ry, 0, 2 * math.pi, width, color, alpha)


def paw_print(cv, cx, cy, scale, color, alpha):
    """One wet paw print: main pad plus four toes."""
    cv.ellipse(cx, cy, 26 * scale, 20 * scale, color, alpha)
    for dx, dy, r in ((-30, -20, 10), (-11, -30, 11), (11, -30, 11), (30, -20, 10)):
        cv.ellipse(cx + dx * scale, cy + dy * scale,
                   r * scale, r * 1.25 * scale, color, alpha)


def draw():
    cv = Canvas(W, H)

    # ---- warm kitchen wall, gradient by row ----
    top, bot = hx("#f9e7c8"), hx("#eec493")
    for y in range(0, 712):
        t = y / 712
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        cv.span(y, 0, W - 1, c)
    # window light, upper left
    cv.ellipse(150, 170, 330, 260, hx("#fff6de"), 0.32)
    cv.ellipse(120, 140, 210, 170, hx("#fffbe9"), 0.28)
    # framed fish picture, upper right (quiet set dressing)
    cv.rect(806, 84, 952, 232, hx("#8a5a34"))
    cv.rect(822, 100, 936, 216, hx("#fdf3dd"))
    cv.ellipse(872, 158, 40, 20, hx("#5b9aa6"))
    cv.polygon([(906, 158), (934, 136), (934, 180)], hx("#5b9aa6"))
    cv.circle(856, 152, 4, hx("#fdf3dd"))
    cv.arc(848, 196, 26, 9, 0.15 * math.pi, 0.85 * math.pi, 4, hx("#a8c8ce"), 0.9)
    # baseboard
    cv.rect(0, 684, W - 1, 712, hx("#d9a86f"))
    cv.rect(0, 684, W - 1, 692, hx("#c28f52"))

    # ---- wooden table / floor ----
    ttop, tbot = hx("#b06c3a"), hx("#7e4522")
    for y in range(712, H):
        t = (y - 712) / (H - 712)
        c = tuple(int(ttop[i] + (tbot[i] - ttop[i]) * t) for i in range(3))
        cv.span(y, 0, W - 1, c)
    for i, y in enumerate((770, 838, 916)):
        cv.rect(0, y, W - 1, y + 4, hx("#6b3a1c"), 0.55)
    for x in (90, 330, 580, 830):
        cv.thick_line(x + 60, 712, x - 40, H, 4, hx("#6b3a1c"), 0.35)
    # sun patch on the table
    cv.polygon([(40, 730), (430, 730), (560, 1000), (0, 1000)],
               hx("#ffd9a0"), 0.20)

    # ---- soft shadows ----
    for i in range(6):
        cv.ellipse(405, 905, 265 - i * 16, 62 - i * 6, hx("#4a2a12"), 0.10)
        cv.ellipse(800, 905, 215 - i * 14, 52 - i * 5, hx("#4a2a12"), 0.10)

    orange = hx("#e8873a")
    orange_dark = hx("#c96a24")
    orange_deep = hx("#a85418")
    cream = hx("#fdf0d8")
    pink = hx("#f2a0a8")
    coffee = hx("#4a2410")
    coffee_hi = hx("#8a4d22")

    # ---- cat body: sitting, calm, pear-shaped ----
    cv.ellipse(405, 770, 238, 175, orange)         # haunches
    cv.ellipse(405, 605, 192, 238, orange)         # torso
    cv.ellipse(405, 655, 104, 185, cream)          # chest
    cv.ellipse(255, 800, 82, 105, orange)          # left haunch
    cv.ellipse(555, 800, 82, 105, orange)          # right haunch
    # side stripes, kept inside the silhouette
    for (x, y, dx) in ((268, 600, -1), (262, 665, -1), (542, 600, 1), (548, 665, 1)):
        cv.thick_line(x, y, x + dx * 34, y + 12, 15, orange_dark, 0.65)
    # hind paws peeking out
    cv.ellipse(262, 918, 72, 34, orange)
    cv.ellipse(548, 918, 72, 34, orange)
    for x in (238, 264, 524, 550):
        cv.thick_line(x, 900, x, 928, 6, orange_deep, 0.7)

    # ---- left front leg: paw planted at the edge of the spill ----
    cv.ellipse(312, 782, 44, 108, orange)
    cv.ellipse(312, 884, 56, 36, orange)
    cv.ellipse(312, 902, 56, 22, coffee, 0.88)     # wet underside
    for x in (286, 312, 338):
        cv.thick_line(x, 862, x, 892, 6, orange_deep, 0.65)

    # ---- right front leg: raised in a solemn oath ----
    cv.thick_line(520, 640, 628, 452, 72, orange)
    cv.thick_line(560, 560, 610, 486, 16, orange_dark, 0.7)   # arm stripe
    cv.ellipse(648, 408, 58, 74, orange)           # oath paw
    cv.ellipse(648, 430, 30, 34, pink)             # main pad
    for (x, y) in ((612, 372), (640, 356), (670, 356), (694, 376)):
        cv.ellipse(x, y, 13, 17, pink)             # toe beans

    # ---- head ----
    # ears
    cv.polygon([(262, 268), (238, 108), (392, 196)], orange)
    cv.polygon([(548, 268), (572, 108), (418, 196)], orange)
    cv.polygon([(282, 240), (268, 142), (364, 202)], pink)
    cv.polygon([(528, 240), (542, 142), (446, 202)], pink)
    cv.ellipse(405, 345, 190, 166, orange)         # skull
    cv.ellipse(405, 428, 128, 84, cream)           # muzzle / chin
    # forehead stripes
    for (x, y) in ((348, 206), (405, 196), (462, 206)):
        cv.thick_line(x, y, x, y + 44, 16, orange_dark, 0.8)
    cv.thick_line(246, 330, 292, 344, 14, orange_dark, 0.7)
    cv.thick_line(564, 330, 518, 344, 14, orange_dark, 0.7)

    # wide innocent eyes, glancing up and away from the mug: the denial
    # must read before the spill does, so the eyes carry the joke
    for cx in (330, 480):
        cv.ellipse(cx, 338, 58, 68, hx("#ffffff"))
        cv.circle(cx + 26, 312, 33, hx("#3f9e57"))     # iris, looking away
        cv.circle(cx + 30, 309, 17, hx("#1c1c1c"))     # pupil
        cv.circle(cx + 38, 299, 7, hx("#ffffff"))      # sparkle
        cv.circle(cx + 20, 322, 3.5, hx("#ffffff"))
    # raised brows: who, me?
    cv.arc(330, 284, 54, 30, 1.15 * math.pi, 1.85 * math.pi, 9, orange_deep, 0.85)
    cv.arc(480, 284, 54, 30, 1.15 * math.pi, 1.85 * math.pi, 9, orange_deep, 0.85)
    # nose + tiny flat mouth
    cv.polygon([(386, 402), (424, 402), (405, 424)], hx("#e56b7c"))
    cv.thick_line(405, 424, 405, 438, 6, hx("#9c4a34"))
    cv.arc(388, 438, 17, 12, 0.1 * math.pi, 0.9 * math.pi, 6, hx("#9c4a34"))
    cv.arc(422, 438, 17, 12, 0.1 * math.pi, 0.9 * math.pi, 6, hx("#9c4a34"))
    # blush + whiskers
    cv.ellipse(282, 420, 34, 18, pink, 0.45)
    cv.ellipse(528, 420, 34, 18, pink, 0.45)
    for (x1, y1, x2, y2) in ((300, 408, 168, 388), (300, 428, 172, 434),
                             (302, 448, 190, 478), (510, 408, 642, 388),
                             (510, 428, 638, 434), (508, 448, 620, 478)):
        cv.thick_line(x1, y1, x2, y2, 5, hx("#fffaf0"), 0.9)

    # ---- crooked halo: innocence, slightly askew ----
    cv.arc(405, 128, 118, 30, 0, 2 * math.pi, 26, hx("#ffd76a"), 0.35,
           tilt=-0.20)
    cv.arc(405, 128, 118, 30, 0, 2 * math.pi, 13, hx("#f5b921"), 1.0,
           tilt=-0.20)
    cv.arc(405, 128, 118, 30, 0.9 * math.pi, 1.45 * math.pi, 6,
           hx("#fff0b0"), 0.95, tilt=-0.20)

    # ---- the toppled mug, foreground right, still rocking ----
    teal = hx("#1f7a7d")
    teal_dark = hx("#155a5e")
    # handle, arcing up behind the body
    cv.bezier((888, 692), (992, 668), (1002, 812), (892, 848), 38, teal_dark)
    cv.bezier((888, 692), (992, 668), (1002, 812), (892, 848), 22, teal)
    # body lying on its side, mouth facing the cat
    cv.polygon([(700, 656), (902, 688), (902, 848), (700, 884)], teal)
    cv.polygon([(700, 656), (902, 688), (902, 742), (700, 716)],
               hx("#2b969a"), 0.8)                       # top light
    cv.polygon([(700, 838), (902, 808), (902, 848), (700, 884)],
               teal_dark, 0.85)                          # underside shade
    cv.polygon([(846, 682), (902, 688), (902, 848), (846, 852)],
               cream, 0.92)                              # cream band
    paw_print(cv, 778, 776, 1.0, cream, 0.95)            # paw logo on mug
    # mouth rim + dark coffee inside
    cv.ellipse(700, 770, 48, 116, cream)
    cv.ellipse(700, 770, 36, 102, coffee)
    cv.ellipse(692, 722, 18, 44, coffee_hi, 0.8)
    # rocking motion arcs, small, above the mug
    cv.arc(806, 760, 132, 128, 1.28 * math.pi, 1.58 * math.pi, 8,
           hx("#8a6a4a"), 0.7)
    cv.arc(806, 760, 164, 160, 1.32 * math.pi, 1.54 * math.pi, 8,
           hx("#8a6a4a"), 0.45)

    # ---- the spill: one glossy pool reaching the cat's paw ----
    cv.ellipse(605, 898, 205, 50, coffee)
    cv.ellipse(488, 920, 128, 36, coffee)
    cv.ellipse(695, 866, 105, 36, coffee)
    cv.thick_line(698, 828, 652, 882, 32, coffee)        # pour stream
    cv.ellipse(565, 892, 95, 18, coffee_hi, 0.38)        # sheen
    cv.ellipse(452, 912, 60, 12, coffee_hi, 0.32)
    cv.arc(605, 898, 140, 34, 0.15 * math.pi, 0.7 * math.pi, 6,
           hx("#c98a52"), 0.65)
    for (x, y, r) in ((380, 876, 9), (348, 904, 6), (866, 906, 8),
                      (916, 884, 6), (300, 946, 6)):
        cv.circle(x, y, r, coffee, 0.9)                  # droplets

    # ---- tail curling in front, cream tip dipped and dripping ----
    cv.bezier((530, 872), (620, 946), (728, 946), (744, 866), 48, orange)
    cv.thick_line(612, 906, 636, 942, 13, orange_dark, 0.75)
    cv.thick_line(690, 908, 714, 938, 13, orange_dark, 0.75)
    cv.circle(746, 856, 24, cream)                       # cream tail tip
    cv.circle(750, 870, 15, coffee, 0.88)                # ...dipped in coffee
    cv.ellipse(754, 908, 8, 15, coffee, 0.95)            # falling drip

    # ---- the evidence: wet paw prints, mug -> cat, on bare table ----
    # sized to read at thumbnail scale: innocence obvious, evidence too
    paw_print(cv, 592, 976, 1.08, coffee, 0.97)
    paw_print(cv, 474, 988, 1.0, coffee, 0.95)
    paw_print(cv, 362, 978, 0.94, coffee, 0.93)

    # steam curls over the fresh spill
    for (x, y) in ((612, 648), (668, 618)):
        cv.bezier((x, y + 90), (x - 34, y + 52), (x + 34, y + 30),
                  (x - 6, y - 16), 11, hx("#ffffff"), 0.5)

    # gentle vignette
    for i in range(5):
        a = 0.05
        cv.rect(0, i * 7, W - 1, i * 7 + 6, hx("#5a3418"), a)
        cv.rect(0, H - 1 - i * 7 - 6, W - 1, H - 1 - i * 7, hx("#5a3418"), a)
        cv.rect(i * 7, 0, i * 7 + 6, H - 1, hx("#5a3418"), a)
        cv.rect(W - 1 - i * 7 - 6, 0, W - 1 - i * 7, H - 1, hx("#5a3418"), a)

    return cv


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(cv, out)
    except OSError:
        here = os.path.dirname(os.path.abspath(__file__))
        local = os.path.join(here, "output")
        os.makedirs(local, exist_ok=True)
        out = os.path.join(local, "entry.png")
        size = write_png(cv, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))


if __name__ == "__main__":
    main()
