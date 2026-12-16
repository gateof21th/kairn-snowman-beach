#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

A pure-stdlib rasterizer draws the whole picture in code: a snowman in a
paper soda-jerk cap and striped apron, working his ice-cream cart on a
blazing beach, bravely pretending he is not melting -- drips, sweat drops
and a growing puddle tell the truth his smile won't.

Rendered at 2x and box-downsampled to 1024x1024 for clean edges.
Writes /output/entry.png (falls back to ./entry.png outside the sandbox).
"""
import math
import os
import struct
import zlib

S = 2                # supersample factor
W = H = 1024
PW, PH = W * S, H * S
buf = bytearray(PW * PH * 3)


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


def put(x, y, col):
    if 0 <= x < PW and 0 <= y < PH:
        i = (y * PW + x) * 3
        buf[i:i + 3] = bytes(col)


def span(x0, x1, y, col):
    if y < 0 or y >= PH:
        return
    x0 = max(0, int(x0)); x1 = min(PW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * PW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def blend_span(x0, x1, y, col, a):
    """Alpha-blend a horizontal span (a in 0..1)."""
    if y < 0 or y >= PH:
        return
    x0 = max(0, int(x0)); x1 = min(PW - 1, int(x1))
    for x in range(x0, x1 + 1):
        i = (y * PW + x) * 3
        buf[i] = int(buf[i] * (1 - a) + col[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + col[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + col[2] * a)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        span(x * S, (x + w) * S - 1, yy, col)


def ellipse(cx, cy, rx, ry, col, alpha=1.0):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = (yy / S - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        if alpha >= 1.0:
            span((cx - dx) * S, (cx + dx) * S, yy, col)
        else:
            blend_span((cx - dx) * S, (cx + dx) * S, yy, col, alpha)


def circle(cx, cy, r, col, alpha=1.0):
    ellipse(cx, cy, r, r, col, alpha)


def poly(pts, col, alpha=1.0):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            if alpha >= 1.0:
                span(xs[i] * S, xs[i + 1] * S, yy, col)
            else:
                blend_span(xs[i] * S, xs[i + 1] * S, yy, col, alpha)


def line(x1, y1, x2, y2, w, col):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def arc(cx, cy, r, a0, a1, w, col):
    steps = max(8, int(abs(a1 - a0) * r * S / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, col)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(y0, y1, top, bot):
    for yy in range(int(y0 * S), int(y1 * S)):
        span(0, PW - 1, yy, lerp(top, bot, (yy / S - y0) / (y1 - y0)))


def drop(cx, cy, r, col):
    """A teardrop: circle with a point on top."""
    circle(cx, cy + r * 0.35, r * 0.72, col)
    poly([(cx - r * 0.62, cy + r * 0.3), (cx + r * 0.62, cy + r * 0.3),
          (cx, cy - r * 1.15)], col)


# ---------------------------------------------------------------- palette
SKY_T, SKY_B = C("#5ec8ee"), C("#cdeffd")
SEA_T, SEA_B = C("#1fa8c9"), C("#57d3d8")
SAND_T, SAND_B = C("#ffe7ae"), C("#f6c66e")
SUN, SUN_CORE = C("#ffb703"), C("#ffd60a")
SNOW, SNOW_SH = C("#ffffff"), C("#d7ecf7")
INK = C("#264653")
RED, RED_D = C("#ef476f"), C("#d90452")
TEAL = C("#06d6a0")
WOOD, WOOD_D = C("#b08968"), C("#7f5539")
CARROT = C("#fb8500")
PINK = C("#ffafcc")
WATER = C("#90e0ef")


def background():
    vgrad(0, 452, SKY_T, SKY_B)
    # sun, top right, with chunky rays
    sx, sy = 862, 148
    for k in range(12):
        a = k * math.pi / 6 + 0.26
        line(sx + 92 * math.cos(a), sy + 92 * math.sin(a),
             sx + 138 * math.cos(a), sy + 138 * math.sin(a), 17, SUN)
    circle(sx, sy, 88, SUN)
    circle(sx, sy, 70, SUN_CORE)
    # the sun is enjoying this far too much
    arc(sx - 26, sy - 14, 13, math.pi * 1.1, math.pi * 1.9, 7, C("#e36414"))
    arc(sx + 26, sy - 14, 13, math.pi * 1.1, math.pi * 1.9, 7, C("#e36414"))
    arc(sx, sy + 8, 26, math.pi * 0.15, math.pi * 0.85, 8, C("#e36414"))
    ellipse(sx - 42, sy + 16, 13, 8, C("#ffb703"))
    # clouds
    for cx, cy, sc in [(170, 120, 1.0), (470, 84, 0.7), (660, 205, 0.55)]:
        for dx, dy, r in [(-58, 8, 34), (0, -12, 46), (56, 6, 36), (8, 14, 40)]:
            circle(cx + dx * sc, cy + dy * sc, r * sc, C("#ffffff"))
    # sea
    vgrad(452, 588, SEA_T, SEA_B)
    for i, (wx, wy) in enumerate([(90, 492), (300, 522), (560, 488),
                                   (800, 528), (180, 556), (700, 560)]):
        arc(wx, wy, 34, math.pi * 1.08, math.pi * 1.92, 7, C("#e0fbff"))
    # wet-sand shine then dry sand
    vgrad(588, 1024, SAND_T, SAND_B)
    ellipse(512, 600, 640, 26, C("#fff3cf"))
    for i in range(90):  # deterministic sand speckles
        x = (i * 173) % 1000 + 12
        y = 640 + (i * 97) % 360
        ellipse(x, y, 5, 2.4, C("#eab464"))


def cone(cx, cy, scoop, drip=True):
    """Ice-cream cone with its tip at (cx, cy+52), scoop centred cy."""
    poly([(cx - 21, cy + 8), (cx + 21, cy + 8), (cx, cy + 54)], C("#e0a458"))
    line(cx - 15, cy + 18, cx + 9, cy + 34, 4, C("#c07f3e"))
    line(cx + 15, cy + 18, cx - 9, cy + 34, 4, C("#c07f3e"))
    circle(cx, cy - 8, 27, scoop)
    circle(cx - 15, cy + 4, 15, scoop)
    circle(cx + 15, cy + 4, 15, scoop)
    circle(cx - 9, cy - 22, 9, lerp(scoop, C("#ffffff"), 0.45))
    if drip:
        drop(cx + 17, cy + 26, 8, scoop)


def cart():
    # shadow
    ellipse(238, 872, 215, 30, C("#d99a4e"), alpha=0.55)
    # body
    rect(88, 598, 300, 196, C("#ffffff"))
    rect(88, 598, 300, 196, C("#ffffff"))
    for i in range(5):  # mint stripes on the body
        rect(88 + i * 60, 598, 30, 196, C("#b8f1e4"))
    rect(88, 598, 300, 22, RED)
    rect(88, 772, 300, 22, RED)
    # serving window with tubs
    rect(116, 640, 244, 96, C("#eafcff"))
    for i, col in enumerate([PINK, C("#fefae0"), C("#95d5b2"), C("#cdb4db")]):
        x = 132 + i * 58
        rect(x, 682, 46, 44, C("#ced4da"))
        ellipse(x + 23, 682, 23, 11, col)
    # big cone sign on the side
    cone(238, 700, PINK, drip=False)
    # wheels + handle
    circle(150, 828, 40, INK); circle(150, 828, 17, C("#e9ecef"))
    circle(330, 828, 40, INK); circle(330, 828, 17, C("#e9ecef"))
    line(388, 652, 428, 652, 12, WOOD_D)   # push bar, attached to the body
    line(428, 622, 428, 682, 12, WOOD_D)
    # awning poles
    line(104, 600, 104, 428, 11, WOOD_D)
    line(372, 600, 372, 428, 11, WOOD_D)
    # striped awning with scalloped edge
    for i in range(8):
        x = 66 + i * 43
        col = RED if i % 2 == 0 else C("#ffffff")
        poly([(x, 470), (x + 43, 470), (x + 34, 402), (x + 9, 402)], col)
        circle(x + 21, 470, 21, col)
    rect(66, 392, 344, 16, RED_D)
    # seagull supervisor on the awning
    gx, gy = 128, 352
    ellipse(gx, gy, 34, 22, C("#ffffff"))
    circle(gx + 30, gy - 18, 16, C("#ffffff"))
    poly([(gx + 43, gy - 20), (gx + 66, gy - 13), (gx + 43, gy - 8)], CARROT)
    circle(gx + 34, gy - 21, 3.4, INK)
    arc(gx - 2, gy - 2, 20, math.pi * 0.15, math.pi * 0.95, 6, C("#ced4da"))
    line(gx - 4, gy + 20, gx - 4, gy + 36, 4, CARROT)
    line(gx + 10, gy + 20, gx + 10, gy + 36, 4, CARROT)


def snowman():
    cx = 640
    # the puddle he is pretending not to notice
    ellipse(cx + 6, 918, 272, 50, WATER)
    ellipse(cx - 60, 906, 170, 30, C("#caf0f8"))
    ellipse(cx + 140, 930, 84, 16, C("#caf0f8"))
    ellipse(cx - 196, 934, 52, 12, WATER)
    # shadow inside the puddle
    ellipse(cx, 896, 168, 30, C("#48cae4"), alpha=0.6)
    # base ball, slumping as it melts
    ellipse(cx, 806, 168, 118, SNOW)
    ellipse(cx + 96, 856, 96, 52, SNOW)          # melt slump to one side
    ellipse(cx - 30, 852, 130, 58, SNOW_SH, alpha=0.55)  # cool shading low
    ellipse(cx, 792, 160, 104, SNOW)
    # middle ball
    ellipse(cx, 618, 126, 112, SNOW)
    ellipse(cx - 24, 656, 96, 66, SNOW_SH, alpha=0.5)
    ellipse(cx, 606, 118, 100, SNOW)
    # striped apron over the middle ball, tapered, snow showing at the sides
    line(cx - 44, 516, cx - 66, 566, 10, RED_D)   # neck straps
    line(cx + 44, 516, cx + 66, 566, 10, RED_D)
    poly([(cx - 70, 560), (cx + 70, 560), (cx + 92, 712), (cx - 92, 712)],
         C("#ffffff"))
    for i in range(5):
        x = cx - 78 + i * 33
        poly([(x, 564), (x + 16, 564), (x + 21, 710), (x + 3, 710)], RED)
    rect(cx - 74, 552, 148, 20, RED_D)           # apron waistband
    # pocket with a spare spoon
    poly([(cx + 18, 648), (cx + 66, 648), (cx + 62, 694), (cx + 22, 694)],
         C("#ffe5ec"))
    line(cx + 52, 650, cx + 66, 612, 7, C("#adb5bd"))
    ellipse(cx + 68, 606, 9, 13, C("#ced4da"))
    # bow tie at the neck
    poly([(cx - 8, 522), (cx - 52, 500), (cx - 52, 546)], TEAL)
    poly([(cx + 8, 522), (cx + 52, 500), (cx + 52, 546)], TEAL)
    circle(cx, 523, 13, C("#04b58a"))
    # head
    circle(cx, 420, 104, SNOW)
    # paper soda-jerk cap, wilting in the heat
    poly([(cx - 78, 348), (cx + 84, 332), (cx + 66, 282), (cx - 58, 296)],
         C("#ffffff"))
    poly([(cx - 78, 348), (cx + 84, 332), (cx + 80, 356), (cx - 72, 372)],
         RED)
    poly([(cx + 66, 282), (cx + 104, 306), (cx + 84, 332)], C("#e9ecef"))
    # face: brave smile, eyes squinting up at the sun
    circle(cx - 38, 404, 9, INK)
    circle(cx + 40, 400, 9, INK)
    circle(cx - 35, 401, 3, C("#ffffff"))
    circle(cx + 43, 397, 3, C("#ffffff"))
    arc(cx - 40, 382, 20, math.pi * 1.15, math.pi * 1.75, 7, INK)  # brows up
    arc(cx + 42, 378, 20, math.pi * 1.25, math.pi * 1.85, 7, INK)
    # carrot nose, drooping from the heat
    poly([(cx - 8, 408), (cx + 18, 448), (cx + 88, 478)], CARROT)
    line(cx + 30, 432, cx + 38, 452, 6, C("#e36414"))
    line(cx + 54, 448, cx + 60, 462, 5, C("#e36414"))
    # big determined grin
    arc(cx - 6, 452, 42, math.pi * 0.12, math.pi * 0.82, 9, INK)
    # rosy, overheated cheeks
    ellipse(cx - 68, 452, 22, 14, PINK, alpha=0.85)
    ellipse(cx + 74, 446, 22, 14, PINK, alpha=0.85)
    # arms: left holds the tray high, right fans with a menu card
    line(cx - 104, 596, cx - 196, 506, 17, WOOD_D)
    line(cx - 196, 506, cx - 228, 452, 13, WOOD_D)
    for dx, dy in [(-16, -34), (4, -40), (22, -26)]:   # twig fingers
        line(cx - 228, 452, cx - 228 + dx, 452 + dy, 8, WOOD_D)
    line(cx + 106, 592, cx + 196, 540, 17, WOOD_D)
    line(cx + 196, 540, cx + 238, 470, 13, WOOD_D)
    # tray with three cones, held proudly aloft
    ellipse(cx - 232, 430, 104, 17, C("#adb5bd"))
    ellipse(cx - 232, 424, 104, 16, C("#dee2e6"))
    cone(cx - 296, 372, PINK)
    cone(cx - 232, 356, C("#fefae0"))
    cone(cx - 168, 372, C("#95d5b2"))
    for dx, dy in [(-30, 16), (-6, 24), (18, 18)]:  # fingers under the tray
        line(cx - 228, 448, cx - 228 + dx, 448 + dy, 8, WOOD_D)
    drop(cx - 318, 452, 9, PINK)   # the pink scoop is losing too
    # menu card used as a fan
    poly([(cx + 238, 470), (cx + 316, 396), (cx + 362, 448), (cx + 284, 522)],
         C("#ffffff"))
    cone(cx + 300, 438, PINK, drip=False)
    # fanning motion arcs -- he is working that menu card hard
    arc(cx + 300, 460, 86, math.pi * 1.62, math.pi * 1.98, 7, C("#ffffff"))
    arc(cx + 300, 460, 112, math.pi * 1.66, math.pi * 1.94, 7, C("#ffffff"))
    # first-day name badge, pinned on straight
    circle(cx - 52, 606, 17, C("#ffd60a"))
    circle(cx - 52, 606, 11, C("#ffb703"))
    # melting: drips off the chin, arm and apron hem; sweat flying
    drop(cx - 58, 512, 13, WATER)
    drop(cx + 66, 540, 11, WATER)
    drop(cx - 196, 548, 10, WATER)
    drop(cx + 30, 748, 12, WATER)
    for dx, dy, r in [(-128, 372, 12), (132, 356, 13), (-104, 452, 10),
                      (118, 448, 10)]:
        drop(cx + dx, dy, r, C("#48cae4"))
    # a drip sliding down his forehead
    drop(cx + 58, 368, 10, WATER)


def crab_customer():
    x, y = 872, 908
    ellipse(x, y + 34, 74, 14, C("#d99a4e"), alpha=0.5)
    ellipse(x, y, 56, 38, C("#ff6b35"))
    ellipse(x, y - 8, 44, 28, C("#ff8c42"))
    for sgn in (-1, 1):  # eye stalks, looking up hopefully
        line(x + sgn * 18, y - 30, x + sgn * 24, y - 62, 7, C("#ff6b35"))
        circle(x + sgn * 24, y - 68, 11, C("#ffffff"))
        circle(x + sgn * 20, y - 70, 5, INK)
    # raised claw holding a coin
    line(x - 48, y - 6, x - 86, y - 52, 13, C("#ff6b35"))
    circle(x - 92, y - 62, 24, C("#ff6b35"))
    poly([(x - 112, y - 78), (x - 92, y - 62), (x - 74, y - 84)], SAND_T)
    circle(x - 92, y - 96, 17, C("#ffd60a"))
    circle(x - 92, y - 96, 11, C("#ffb703"))
    circle(x + 84, y - 26, 22, C("#ff6b35"))     # other claw down
    for i in range(3):                            # legs
        line(x - 40 + i * 8, y + 28, x - 72 + i * 6, y + 52, 8, C("#e4572e"))
        line(x + 40 - i * 8, y + 28, x + 72 - i * 6, y + 52, 8, C("#e4572e"))
    arc(x, y + 2, 18, math.pi * 0.15, math.pi * 0.85, 6, C("#9d3b12"))


def foreground():
    # starfish + shells for beach craft
    sx, sy = 150, 946
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        line(sx, sy, sx + 44 * math.cos(a), sy + 44 * math.sin(a), 26,
             C("#ff9f1c"))
    circle(sx, sy, 17, C("#ffbf69"))
    for x, y, col in [(330, 962, PINK), (452, 930, C("#cdb4db")),
                      (958, 806, PINK)]:
        ellipse(x, y, 24, 15, col)
        arc(x, y + 4, 15, math.pi, math.pi * 2, 4, lerp(col, INK, 0.25))
    # bucket left behind by a customer
    poly([(452, 852), (516, 852), (504, 922), (464, 922)], TEAL)
    rect(446, 838, 76, 18, C("#04b58a"))
    arc(484, 842, 34, math.pi, math.pi * 2, 7, C("#ffd60a"))


def render():
    background()
    cart()
    snowman()
    crab_customer()
    foreground()
    # box downsample 2x -> 1024
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * PW * 3
        r1 = (2 * y + 1) * PW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    path = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    except OSError:
        path = "entry.png"
        with open(path, "wb") as f:
            f.write(data)
    print(path, len(data))


if __name__ == "__main__":
    main()
