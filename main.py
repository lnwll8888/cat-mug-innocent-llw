"""Clearly Innocent: a calm cat beside a freshly knocked-over mug.

Pure standard library. Draws a flat-colour cartoon on an RGB canvas with
span-based primitives, then encodes a 1024x1024 PNG by hand (zlib + CRC).
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import binascii
import math
import os
import struct
import zlib

W = H = 1024
canvas = bytearray(W * H * 3)


def span(y, x1, x2, color):
    if y < 0 or y >= H:
        return
    x1 = max(0, int(x1))
    x2 = min(W - 1, int(x2))
    if x2 < x1:
        return
    start = (y * W + x1) * 3
    canvas[start:start + (x2 - x1 + 1) * 3] = bytes(color) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, color):
    for y in range(max(0, y1), min(H, y2 + 1)):
        span(y, x1, x2, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if -1.0 <= t <= 1.0:
            dx = rx * math.sqrt(1.0 - t * t)
            span(y, cx - dx, cx + dx, color)


def ellipse_ring(cx, cy, rx, ry, thickness, color):
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx, cy, rx - thickness, ry - thickness, _hole_color)


_hole_color = (0, 0, 0)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color)


def thick_line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    r = width / 2.0
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# Colours
WALL_TOP = (250, 231, 199)
WALL_BOT = (243, 205, 158)
FLOOR = (176, 118, 74)
FLOOR_DARK = (150, 96, 58)
RUG = (196, 84, 74)
RUG_IN = (222, 128, 104)
CAT = (240, 156, 62)
CAT_DARK = (205, 112, 38)
CAT_CREAM = (255, 240, 214)
PINK = (244, 150, 160)
INK = (52, 38, 32)
WHITE = (255, 255, 255)
MUG = (38, 140, 150)
MUG_DARK = (24, 102, 112)
COFFEE = (92, 52, 30)
COFFEE_LT = (128, 78, 44)
GOLD = (250, 196, 60)
SHADOW = (140, 88, 52)


def draw():
    global _hole_color
    # Wall with a soft vertical gradient, then the floor.
    for y in range(0, 712, 4):
        rect(0, y, W - 1, y + 3, lerp(WALL_TOP, WALL_BOT, y / 712))
    rect(0, 712, W - 1, H - 1, FLOOR)
    for x in range(0, W, 128):  # floor boards
        rect(x, 712, x + 4, H - 1, FLOOR_DARK)
    rect(0, 700, W - 1, 714, (210, 160, 110))  # skirting board

    # Crooked picture frame, top right: a fish, naturally.
    polygon([(742, 92), (946, 66), (962, 238), (758, 264)], (120, 78, 48))
    polygon([(766, 114), (924, 92), (936, 222), (778, 242)], (214, 236, 240))
    ellipse(848, 168, 58, 26, (240, 156, 62))
    polygon([(898, 168), (928, 142), (928, 194)], (240, 156, 62))
    ellipse(822, 160, 6, 6, INK)

    # Window light, top left.
    rect(64, 64, 300, 330, (252, 246, 220))
    rect(64, 64, 300, 82, (170, 120, 80))
    rect(64, 312, 300, 330, (170, 120, 80))
    rect(64, 64, 82, 330, (170, 120, 80))
    rect(282, 64, 300, 330, (170, 120, 80))
    rect(174, 64, 190, 330, (170, 120, 80))
    ellipse(128, 132, 34, 34, GOLD)

    # Rug and soft shadows.
    ellipse(512, 884, 448, 104, RUG)
    ellipse(512, 884, 392, 82, RUG_IN)
    ellipse(386, 910, 210, 30, (206, 116, 92))
    ellipse(800, 892, 190, 34, (206, 116, 92))

    # ---- Coffee spill: a blob reaching from the mug toward the cat,
    # stopping well short of those spotless paws.
    ellipse(742, 862, 150, 40, COFFEE)
    ellipse(640, 850, 72, 26, COFFEE)
    ellipse(820, 842, 88, 28, COFFEE)
    ellipse(706, 852, 96, 24, COFFEE_LT)
    for (x, y, r) in [(556, 834, 11), (530, 862, 8), (872, 896, 12),
                      (908, 856, 8), (606, 896, 9), (676, 908, 8)]:
        ellipse(x, y, r, r * 0.55, COFFEE)

    # ---- The mug, on its side, mouth toward the cat.
    # Handle first (behind the body), sticking up-right.
    _hole_color = WALL_BOT
    ellipse_ring(902, 742, 62, 78, 24, MUG_DARK)
    # Body: a tapered quad lying down.
    polygon([(688, 742), (884, 706), (898, 842), (700, 866)], MUG)
    polygon([(688, 742), (884, 706), (888, 756), (692, 788)], (66, 168, 176))
    # A stripe and a little heart that did not survive the fall.
    polygon([(760, 728), (800, 720), (806, 852), (766, 858)], (250, 240, 214))
    ellipse(724, 800, 17, 15, RUG)
    ellipse(752, 800, 17, 15, RUG)
    polygon([(709, 806), (767, 806), (738, 842)], RUG)
    # Mouth of the mug: dark ellipse, coffee still clinging inside.
    ellipse(694, 804, 34, 64, MUG_DARK)
    ellipse(690, 804, 24, 52, COFFEE)
    ellipse(684, 782, 10, 20, COFFEE_LT)
    # Steam curls rising from the spill, not from the mug. Fresh.
    for (x, y) in [(648, 762), (632, 722), (648, 684), (632, 648)]:
        ellipse(x, y, 7, 16, (255, 252, 244))
    for (x, y) in [(722, 744), (708, 706), (722, 670)]:
        ellipse(x, y, 6, 14, (255, 252, 244))

    # ---- The cat. Sitting bolt upright, paws together, nowhere near it.
    # Tail curled neatly around the far side, away from the scene.
    thick_line(238, 856, 150, 884, 52, CAT)
    thick_line(150, 884, 168, 816, 48, CAT)
    thick_line(168, 816, 206, 788, 42, CAT_DARK)
    # Body.
    ellipse(386, 700, 196, 216, CAT)
    ellipse(386, 756, 118, 148, CAT_CREAM)  # chest
    # Body stripes.
    for (x1, y1, x2, y2) in [(226, 640, 282, 664), (220, 712, 278, 726),
                              (546, 640, 492, 664), (552, 712, 496, 726)]:
        thick_line(x1, y1, x2, y2, 17, CAT_DARK)
    # Front legs and spotless paws, placed together like a choirboy.
    rect(316, 756, 366, 884, CAT)
    rect(406, 756, 456, 884, CAT)
    ellipse(341, 892, 44, 26, CAT_CREAM)
    ellipse(431, 892, 44, 26, CAT_CREAM)
    for x in (326, 341, 356, 416, 431, 446):  # toe lines
        thick_line(x, 876, x, 896, 5, CAT_DARK)

    # Ears.
    polygon([(252, 330), (238, 168), (386, 252)], CAT)
    polygon([(520, 330), (534, 168), (386, 252)], CAT)
    polygon([(274, 302), (266, 206), (352, 258)], PINK)
    polygon([(498, 302), (506, 206), (420, 258)], PINK)
    # Head.
    ellipse(386, 392, 188, 168, CAT)
    # Forehead stripes.
    for (x1, x2) in [(330, 338), (386, 386), (442, 434)]:
        thick_line(x1, 238, x2, 300, 16, CAT_DARK)
    # Cheek stripes.
    thick_line(214, 420, 276, 434, 15, CAT_DARK)
    thick_line(558, 420, 496, 434, 15, CAT_DARK)
    # Muzzle.
    ellipse(386, 486, 96, 62, CAT_CREAM)

    # Eyes: huge, round, and looking up and away from the mug.
    for cx in (308, 464):
        ellipse(cx, 392, 46, 54, WHITE)
        ellipse(cx - 16, 372, 25, 32, (64, 120, 72))
        ellipse(cx - 18, 368, 13, 20, INK)
        ellipse(cx - 24, 354, 7, 9, WHITE)
    # Raised eyebrows: who, me?
    thick_line(262, 316, 348, 298, 13, CAT_DARK)
    thick_line(424, 298, 510, 316, 13, CAT_DARK)
    # Nose and a small, flat, blameless mouth.
    polygon([(366, 462), (406, 462), (386, 486)], PINK)
    thick_line(386, 486, 386, 502, 6, INK)
    thick_line(356, 510, 386, 502, 6, INK)
    thick_line(386, 502, 416, 510, 6, INK)
    # Whiskers, all present and correct.
    for (x1, y1, x2, y2) in [(300, 478, 176, 452), (300, 498, 180, 500),
                              (472, 478, 596, 452), (472, 498, 592, 500)]:
        thick_line(x1, y1, x2, y2, 5, (120, 96, 80))
    # Blush, for the full performance.
    ellipse(262, 470, 30, 16, (248, 178, 160))
    ellipse(510, 470, 30, 16, (248, 178, 160))

    # A halo, slightly tilted. It has clearly just been put on.
    _hole_color = WALL_TOP
    ellipse_ring(404, 164, 106, 31, 20, (232, 168, 32))
    ellipse_ring(404, 164, 106, 31, 9, GOLD)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))


def encode_png():
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas[y * row:(y + 1) * row]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "entry.png"), "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
