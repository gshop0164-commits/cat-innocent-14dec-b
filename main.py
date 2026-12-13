"""The Gardener Did It.

A white cat sits with its paws neatly together beside a toppled
terracotta plant pot. Soil pawprints lead away from the wreck, and
the cat is wearing one green leaf on its head like a tiny hat.
"""
import math
import os
import struct
import zlib

SIZE = 1024
INK = (43, 46, 52)
WHITE = (252, 250, 246)
GREY = (205, 210, 218)
PINK = (244, 160, 178)
TERRA = (196, 92, 52)
TERRA_DARK = (158, 68, 38)
SOIL = (92, 62, 40)
SOIL_DARK = (66, 44, 28)
LEAF = (62, 160, 84)
LEAF_DARK = (40, 122, 60)
WALL = (196, 226, 214)
FLOOR = (238, 214, 178)
RUG = (214, 96, 96)
RUG_RING = (246, 206, 150)


class Painter:
    """Tiny raster painter: rows of RGB bytes, flat shapes only."""

    def __init__(self, background):
        self.rows = [bytearray(bytes(background) * SIZE) for _ in range(SIZE)]

    def span(self, y, x0, x1, colour):
        if not 0 <= y < SIZE:
            return
        x0, x1 = max(0, int(x0)), min(SIZE, int(x1))
        if x1 > x0:
            self.rows[y][x0 * 3:x1 * 3] = bytes(colour) * (x1 - x0)

    def box(self, x0, y0, x1, y1, colour):
        for y in range(int(y0), int(y1)):
            self.span(y, x0, x1, colour)

    def oval(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            f = 1 - ((y - cy) / ry) ** 2
            if f >= 0:
                half = rx * math.sqrt(f)
                self.span(y, cx - half, cx + half, colour)

    def disc(self, cx, cy, r, colour):
        self.oval(cx, cy, r, r, colour)

    def shape(self, points, colour):
        top = int(min(p[1] for p in points))
        bottom = int(max(p[1] for p in points))
        edges = list(zip(points, points[1:] + points[:1]))
        for y in range(top, bottom + 1):
            hits = []
            for (ax, ay), (bx, by) in edges:
                if ay != by and min(ay, by) <= y < max(ay, by):
                    hits.append(ax + (bx - ax) * (y - ay) / (by - ay))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self.span(y, hits[i], hits[i + 1], colour)

    def stroke(self, points, width, colour):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            steps = int(max(abs(bx - ax), abs(by - ay))) + 1
            for i in range(steps + 1):
                t = i / steps
                self.disc(ax + (bx - ax) * t, ay + (by - ay) * t, width / 2, colour)

    def write_png(self, path):
        raw = b"".join(b"\x00" + bytes(row) for row in self.rows)

        def part(tag, payload):
            return (struct.pack(">I", len(payload)) + tag + payload
                    + struct.pack(">I", zlib.crc32(tag + payload)))

        data = (b"\x89PNG\r\n\x1a\n"
                + part(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
                + part(b"IDAT", zlib.compress(raw, 9))
                + part(b"IEND", b""))
        with open(path, "wb") as handle:
            handle.write(data)


def soil_print(p, cx, cy, scale, tilt):
    ca, sa = math.cos(tilt), math.sin(tilt)
    for dx, dy, rx, ry in ((0, 10, 26, 20), (-30, -12, 10, 13),
                           (-10, -22, 10, 14), (10, -22, 10, 14), (30, -12, 10, 13)):
        p.oval(cx + (dx * ca - dy * sa) * scale, cy + (dx * sa + dy * ca) * scale,
               rx * scale, ry * scale, SOIL_DARK)


def leaf(p, cx, cy, length, angle, colour=LEAF):
    ca, sa = math.cos(angle), math.sin(angle)
    tip = (cx + length * ca, cy + length * sa)
    side = length * 0.34
    left = (cx + length * 0.45 * ca - side * sa, cy + length * 0.45 * sa + side * ca)
    right = (cx + length * 0.45 * ca + side * sa, cy + length * 0.45 * sa - side * ca)
    p.shape([(cx, cy), left, tip, right], colour)
    p.stroke([(cx, cy), tip], 7, LEAF_DARK)


def scene():
    p = Painter(WALL)
    p.box(0, 720, SIZE, SIZE, FLOOR)
    p.box(0, 712, SIZE, 726, (210, 182, 140))
    # window with daylight, top left
    p.box(84, 84, 384, 444, WHITE)
    p.box(108, 108, 360, 420, (168, 216, 240))
    p.disc(296, 176, 42, (255, 214, 64))
    p.oval(190, 196, 66, 30, WHITE)
    p.oval(240, 178, 52, 34, WHITE)
    p.box(226, 108, 242, 420, WHITE)
    p.box(108, 256, 360, 272, WHITE)
    # round rug under the whole crime scene
    p.oval(512, 880, 470, 128, RUG)
    p.oval(512, 880, 400, 102, RUG_RING)
    p.oval(512, 880, 330, 80, RUG)

    # ---- toppled pot on the left, plant sprawled out of it ----
    p.oval(300, 858, 230, 58, SOIL)                       # spilled soil
    p.oval(420, 892, 150, 40, SOIL)
    for x, y, r in ((180, 830, 16), (250, 884, 13), (360, 838, 12),
                    (470, 862, 15), (140, 884, 11), (520, 900, 10)):
        p.disc(x, y, r, SOIL_DARK)
    # pot lying on its side, mouth facing right
    p.shape([(128, 700), (330, 748), (330, 858), (128, 884)], TERRA)
    p.shape([(128, 700), (196, 714), (196, 872), (128, 884)], TERRA_DARK)
    p.oval(336, 803, 30, 62, TERRA_DARK)                  # rim
    p.oval(336, 803, 20, 48, SOIL_DARK)                   # soil at the mouth
    p.shape([(150, 884), (210, 884), (180, 928)], TERRA)  # a broken shard
    # the plant, dragged out across the rug
    p.stroke([(340, 800), (440, 780), (540, 806)], 13, LEAF_DARK)
    leaf(p, 430, 782, 130, -0.7)
    leaf(p, 480, 792, 140, 0.25)
    leaf(p, 520, 808, 120, -0.25)
    leaf(p, 390, 790, 105, 0.75)
    leaf(p, 560, 812, 95, 0.55, LEAF_DARK)

    # soil pawprints from the wreck to the suspect
    soil_print(p, 512, 918, 1.0, -0.3)
    soil_print(p, 612, 872, 1.0, 0.3)
    soil_print(p, 700, 922, 1.05, -0.25)

    # ---- the suspect: white cat, paws together, chin high ----
    cx, ground = 800, 912
    p.stroke([(cx + 96, ground - 30), (cx + 176, ground - 44),
              (cx + 196, ground - 140), (cx + 150, ground - 208)], 46, WHITE)
    p.disc(cx + 150, ground - 208, 24, GREY)              # grey tail tip
    p.oval(cx - 82, ground - 48, 70, 54, GREY)            # haunches
    p.oval(cx + 82, ground - 48, 70, 54, GREY)
    p.oval(cx, ground - 172, 116, 162, WHITE)             # body
    p.oval(cx - 88, ground - 250, 30, 44, GREY)           # one grey shoulder patch
    # front legs pressed together, both front paws muddy
    p.box(cx - 46, ground - 176, cx - 4, ground - 16, WHITE)
    p.box(cx + 4, ground - 176, cx + 46, ground - 16, WHITE)
    p.oval(cx - 25, ground - 14, 36, 19, SOIL)
    p.oval(cx + 25, ground - 14, 36, 19, SOIL)
    for dx in (-38, -25, -12, 12, 25, 38):                # toe lines in the mud
        p.stroke([(cx + dx, ground - 30), (cx + dx, ground - 8)], 5, SOIL_DARK)
    # head held high
    hy = ground - 428
    p.shape([(cx - 104, hy - 48), (cx - 84, hy - 162), (cx - 24, hy - 92)], WHITE)
    p.shape([(cx + 104, hy - 48), (cx + 84, hy - 162), (cx + 24, hy - 92)], WHITE)
    p.shape([(cx - 88, hy - 68), (cx - 79, hy - 130), (cx - 44, hy - 90)], PINK)
    p.shape([(cx + 88, hy - 68), (cx + 79, hy - 130), (cx + 44, hy - 90)], PINK)
    p.disc(cx, hy, 116, WHITE)
    p.disc(cx + 66, hy - 62, 40, GREY)                    # grey cap patch
    # wide innocent eyes looking up and away
    for side in (-1, 1):
        p.oval(cx + side * 46, hy - 18, 21, 27, WHITE)
        p.oval(cx + side * 46, hy - 18, 21, 27, (120, 200, 120))
        p.oval(cx + side * 38, hy - 30, 9, 15, INK)       # pupils up-left
        p.disc(cx + side * 34, hy - 38, 4, WHITE)
        p.stroke([(cx + side * 70, hy - 58), (cx + side * 26, hy - 66)], 8, GREY)
    p.shape([(cx - 13, hy + 30), (cx + 13, hy + 30), (cx, hy + 48)], PINK)
    p.disc(cx, hy + 40, 11, SOIL)                         # muddy nose
    p.stroke([(cx, hy + 50), (cx - 6, hy + 66), (cx - 28, hy + 68)], 7, INK)
    p.stroke([(cx, hy + 50), (cx + 6, hy + 66), (cx + 28, hy + 68)], 7, INK)
    for side in (-1, 1):
        for dy in (26, 46, 66):
            p.stroke([(cx + side * 48, hy + dy), (cx + side * 152, hy + dy - 12)], 5, GREY)
    # the leaf hat it definitely did not earn in the pot
    leaf(p, cx - 34, hy - 112, 118, -0.95)
    leaf(p, cx - 6, hy - 118, 92, -0.15, LEAF_DARK)
    return p


def main():
    os.makedirs("/output", exist_ok=True)
    scene().write_png("/output/entry.png")


if __name__ == "__main__":
    main()
