"""Clearly Innocent: a cat beside a knocked-over mug, drawn with stdlib only.

Renders a 1024x1024 PNG pixel by pixel: an orange tabby sitting bolt
upright with a halo and its eyes innocently averted, next to a tipped
mug, a spreading coffee puddle, and one suspicious coffee paw print.
"""

import math
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    row = bytes(rgb) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx), y + 1, rgb)


def ring(cx, cy, rx, ry, thick, rgb):
    for a in range(720):
        th = a * math.pi / 360
        for r in range(thick):
            put(int(cx + (rx - r) * math.cos(th)),
                int(cy + (ry - r) * math.sin(th)), rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]), y + 1, rgb)


def line(x0, y0, x1, y1, thick, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        ellipse(x, y, thick, thick, rgb)


def draw():
    cream = (247, 232, 205)
    wall2 = (240, 217, 178)
    floor = (84, 138, 138)
    floor2 = (70, 120, 122)
    rect(0, 0, W, 640, cream)
    rect(0, 640, W, H, floor)
    for i in range(6):  # floor boards
        rect(0, 640 + i * 64, W, 644 + i * 64, floor2)
    rect(0, 624, W, 642, wall2)
    # window with daylight, top right
    rect(716, 70, 956, 330, (168, 205, 222))
    rect(716, 70, 956, 88, (120, 84, 52))
    rect(716, 312, 956, 330, (120, 84, 52))
    rect(716, 70, 734, 330, (120, 84, 52))
    rect(938, 70, 956, 330, (120, 84, 52))
    rect(827, 70, 845, 330, (120, 84, 52))
    ellipse(884, 140, 42, 42, (250, 214, 110))
    ellipse(778, 250, 58, 24, (255, 255, 255))
    ellipse(820, 232, 44, 20, (255, 255, 255))
    # rug
    ellipse(512, 872, 440, 118, (196, 84, 74))
    ellipse(512, 872, 392, 96, (222, 120, 96))
    ellipse(512, 872, 330, 74, (240, 178, 128))

    orange = (238, 146, 58)
    orange_d = (205, 106, 34)
    cream_cat = (255, 240, 214)
    pink = (244, 160, 160)
    dark = (52, 38, 30)

    # tail curled around the side, striped
    for a in range(200):
        th = math.radians(150 - a * 0.85)
        x = 400 + 215 * math.cos(th)
        y = 800 + 105 * math.sin(th)
        ellipse(x, y, 34, 30, orange if (a // 18) % 2 else orange_d)
    # body sitting upright
    ellipse(400, 690, 175, 215, orange)
    ellipse(400, 730, 112, 160, cream_cat)
    # haunches and front legs, paws neatly together
    ellipse(268, 820, 92, 78, orange)
    ellipse(532, 820, 92, 78, orange)
    rect(348, 700, 392, 880, orange)
    rect(408, 700, 452, 880, orange)
    ellipse(370, 884, 40, 26, cream_cat)
    ellipse(430, 884, 40, 26, cream_cat)
    for x in (356, 370, 384, 416, 430, 444):
        line(x, 868, x, 892, 2, orange_d)
    # body stripes
    for i, y in enumerate((560, 610, 660)):
        line(262, y, 322, y + 26, 9, orange_d)
        line(538, y, 478, y + 26, 9, orange_d)
    # ears
    polygon([(282, 330), (306, 168), (398, 268)], orange)
    polygon([(518, 330), (494, 168), (402, 268)], orange)
    polygon([(306, 306), (320, 210), (372, 272)], pink)
    polygon([(494, 306), (480, 210), (428, 272)], pink)
    # head
    ellipse(400, 400, 168, 148, orange)
    ellipse(400, 452, 104, 78, cream_cat)
    for x in (356, 400, 444):  # forehead stripes
        line(x, 268, x, 322, 8, orange_d)
    # wide innocent eyes, gaze averted up and away from the mug
    for cx in (330, 470):
        ellipse(cx, 392, 42, 48, (255, 255, 255))
        ellipse(cx - 16, 372, 21, 27, (64, 140, 90))
        ellipse(cx - 18, 368, 10, 16, dark)
        ellipse(cx - 24, 356, 6, 8, (255, 255, 255))
    # raised brows: who, me?
    line(292, 322, 366, 306, 6, orange_d)
    line(508, 322, 434, 306, 6, orange_d)
    # nose and small o mouth
    polygon([(384, 452), (416, 452), (400, 472)], pink)
    ring(400, 496, 15, 13, 5, dark)
    ellipse(308, 470, 30, 16, (250, 190, 150))
    ellipse(492, 470, 30, 16, (250, 190, 150))
    # whiskers
    for dy in (-18, 0, 18):
        line(318, 462 + dy, 196, 448 + dy * 2, 3, (255, 255, 255))
        line(482, 462 + dy, 604, 448 + dy * 2, 3, (255, 255, 255))
    # halo, tilted just a little
    ring(400, 176, 104, 30, 13, (250, 204, 72))
    ring(400, 176, 104, 30, 5, (255, 230, 140))

    # coffee puddle spreading from the mug toward the cat
    coffee = (92, 52, 28)
    coffee_l = (128, 78, 42)
    ellipse(742, 884, 196, 52, coffee)
    ellipse(640, 902, 120, 34, coffee)
    ellipse(826, 856, 110, 34, coffee_l)
    ellipse(560, 918, 54, 16, coffee)
    ellipse(700, 878, 70, 16, coffee_l)
    for x, y, r in ((520, 888, 12), (902, 916, 14), (946, 868, 9), (604, 852, 8)):
        ellipse(x, y, r, r // 2 + 3, coffee)
    # one guilty coffee paw print between puddle and cat
    ellipse(548, 848, 20, 16, coffee)
    for dx, dy in ((-24, -20), (-8, -28), (10, -28), (26, -18)):
        ellipse(548 + dx, 848 + dy, 8, 11, coffee)

    # mug on its side, mouth toward the cat, handle up
    mug = (62, 110, 168)
    mug_d = (42, 80, 132)
    ring(838, 724, 58, 62, 20, mug_d)          # handle
    polygon([(668, 742), (852, 700), (872, 836), (688, 878)], mug)
    polygon([(668, 742), (852, 700), (858, 742), (676, 784)], mug_d)
    ellipse(676, 810, 26, 68, (240, 246, 252))  # open mouth rim
    ellipse(676, 810, 16, 52, coffee)           # last of the coffee
    line(716, 760, 862, 726, 10, (140, 185, 230))
    ellipse(782, 792, 30, 30, (250, 204, 72))   # sun emblem on the mug
    # steam curls still rising from the spill
    for cx in (700, 770):
        for s in range(60):
            y = 800 - s * 2
            x = cx + 22 * math.sin(s / 9)
            ellipse(x, y, 5, 5, (255, 255, 255))


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    try:
        with open("/output/entry.png", "wb") as f:
            f.write(data)
    except OSError:
        with open("entry.png", "wb") as f:
            f.write(data)


if __name__ == "__main__":
    main()
