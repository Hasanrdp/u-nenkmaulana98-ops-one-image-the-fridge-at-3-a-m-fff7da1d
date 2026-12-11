#!/usr/bin/env python3
"""The Fridge at 3 A.M. — the cake is being interrogated.

One frame, one joke: detective milk has cornered the cake slice under
the fridge bulb. A bite is missing, crumbs trail across the table, the
cake is sweating and hiding a fork, and the rest of the shelf watches.
Pure stdlib: a tiny scanline rasteriser at 2x, box-downscaled, written
as a deterministic PNG. No Pillow, no network, no randomness.
"""
import hashlib
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
px = bytearray(W * S * H * S * 3)


def put(x, y, c):
    x, y = int(x) * S, int(y) * S
    if 0 <= x < W * S and 0 <= y < H * S:
        i = (y * W * S + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c, a=255):
    y = int(y) * S
    x0, x1 = max(0, int(x0) * S), min(W * S, int(x1) * S)
    if x1 <= x0 or not 0 <= y < H * S:
        return
    row = y * W * S * 3
    if a == 255:
        seg = bytes(c) * (x1 - x0)
        for dy in range(S):
            i = row + dy * W * S * 3 + x0 * 3
            px[i:i + len(seg)] = seg
    else:
        for dy in range(S):
            i = row + dy * W * S * 3 + x0 * 3
            for _ in range(x1 - x0):
                px[i] += (c[0] - px[i]) * a // 255
                px[i + 1] += (c[1] - px[i + 1]) * a // 255
                px[i + 2] += (c[2] - px[i + 2]) * a // 255
                i += 3


def rect(x, y, w, h, c, r=0, a=255):
    for yy in range(int(y), int(y + h)):
        inset = 0
        if r:
            d = min(yy - y, y + h - 1 - yy)
            if d < r:
                inset = r - math.sqrt(max(0, r * r - (r - d) ** 2))
        span(yy, x + inset, x + w - inset, c, a)


def ell(cx, cy, rx, ry, c, a=255):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(yy, cx - dx, cx + dx, c, a)


def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i], xs[i + 1], c, a)


def line(x1, y1, x2, y2, w, c, a=255):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(n + 1):
        ell(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, w / 2, w / 2, c, a)


def ring(cx, cy, r, w, c):
    for yy in range(int(cy - r), int(cy + r) + 1):
        t = (yy - cy) / r
        if abs(t) > 1:
            continue
        dx = r * math.sqrt(1 - t * t)
        inner = max(0.0, (r - w)) * math.sqrt(max(0, 1 - ((yy - cy) / max(1, r - w)) ** 2)) if abs(yy - cy) < r - w else 0
        span(yy, cx - dx, cx - inner, c)
        span(yy, cx + inner, cx + dx, c)


INK = (24, 28, 52)
NAVY = (10, 14, 38)
ICE_TOP = (196, 232, 246)
ICE_BOT = (96, 156, 205)
CREAM = (255, 248, 230)
YELLOW = (255, 205, 66)
PINK = (244, 114, 158)
PINK_D = (214, 72, 122)
CHOCO = (92, 52, 38)
BLUE = (52, 110, 200)
GREEN = (74, 168, 92)
RED = (226, 62, 62)
ORANGE = (245, 140, 44)
BROWN = (122, 78, 46)
WHITE = (255, 255, 255)


def eyes(cx, cy, gap, look_x, look_y, r=17, worried=False):
    for s in (-1, 1):
        ell(cx + s * gap, cy, r + 3, r + 7, INK)
        ell(cx + s * gap, cy, r, r + 4, WHITE)
        ell(cx + s * gap + look_x, cy + look_y, r * 0.55, r * 0.55, INK)
        ell(cx + s * gap + look_x + 3, cy + look_y - 3, 3, 3, WHITE)
        brow_y = cy - r - 14
        inner, outer = cx + s * gap - s * r, cx + s * gap + s * r
        if worried:   # inner ends raised
            line(inner, brow_y - 7, outer, brow_y + 7, 7, INK)
        else:         # stern: inner ends down
            line(inner, brow_y + 10, outer, brow_y - 6, 8, INK)


def jar(x, y, w, h, body, lid, face=True):
    rect(x, y, w, h, INK, 16)
    rect(x + 5, y + 5, w - 10, h - 10, body, 12)
    rect(x - 4, y - 18, w + 8, 24, INK, 8)
    rect(x + 1, y - 13, w - 2, 14, lid, 6)
    if face:
        eyes(x + w / 2, y + h * 0.42, w * 0.2, 4, 5, 11, worried=True)
        ell(x + w / 2, y + h * 0.68, 9, 12, INK)


def draw():
    rect(0, 0, W, H, NAVY)
    for i in range(46):                      # kitchen stars / dust in the dark
        put((i * 173) % W, (i * 291) % H, (70, 84, 140))
    # fridge shell and icy interior, brighter near the bulb
    rect(58, 30, 908, 964, INK, 42)
    rect(66, 38, 892, 948, (226, 238, 246), 38)
    for yy in range(78, 950):
        t = (yy - 78) / 872
        c = tuple(int(ICE_TOP[i] + (ICE_BOT[i] - ICE_TOP[i]) * t) for i in range(3))
        span(yy, 104, 920, c)
    poly([(104, 78), (168, 78), (168, 950), (104, 950)], (140, 190, 220))   # side wall
    poly([(856, 78), (920, 78), (920, 950), (856, 950)], (140, 190, 220))
    rect(104, 78, 816, 872, INK, 0, a=0)     # no-op keeps geometry honest
    # bulb + interrogation light cone
    line(512, 78, 512, 128, 8, INK)
    ell(512, 152, 34, 40, INK)
    ell(512, 152, 27, 33, (255, 236, 160))
    poly([(486, 176), (538, 176), (806, 712), (218, 712)], YELLOW, a=52)
    ell(512, 706, 300, 34, YELLOW, a=70)
    # clock: exactly three
    ell(812, 176, 62, 62, INK)
    ell(812, 176, 54, 54, CREAM)
    for k in range(12):
        ang = k * math.pi / 6
        line(812 + 44 * math.sin(ang), 176 - 44 * math.cos(ang),
             812 + 50 * math.sin(ang), 176 - 50 * math.cos(ang), 5, INK)
    line(812, 176, 812, 134, 8, INK)         # minute hand up
    line(812, 176, 848, 176, 10, RED)        # hour hand on three
    ell(812, 176, 7, 7, INK)
    # top shelf: the audience arrives early
    rect(120, 300, 784, 14, (210, 235, 248))
    rect(120, 314, 784, 6, (110, 165, 200))
    jar(150, 196, 86, 104, (168, 220, 170), GREEN)
    for dx in (-18, 14):                     # pickles inside the jar
        ell(193 + dx, 258, 13, 34, GREEN)
    poly([(286, 300), (286, 214), (372, 300)], INK)          # cheese wedge
    poly([(293, 293), (293, 228), (360, 293)], YELLOW)
    for hx, hy, hr in ((316, 272, 11), (334, 252, 8)):
        ell(hx, hy, hr, hr, (226, 168, 40))
    eyes(322, 244, 13, 5, 5, 10, worried=True)
    rect(596, 252, 150, 48, INK, 10)         # egg carton
    rect(602, 258, 138, 36, (196, 160, 118), 8)
    for ex in (628, 671, 714):
        ell(ex, 240, 21, 27, INK)
        ell(ex, 240, 16, 22, CREAM)
        ell(ex - 5, 238, 3, 4, INK)
        ell(ex + 6, 238, 3, 4, INK)
    rect(762, 226, 44, 74, INK, 12)                          # ketchup, watching
    rect(768, 232, 32, 62, RED, 9)
    rect(776, 206, 16, 24, INK, 5)
    rect(779, 210, 10, 16, CREAM, 4)
    eyes(784, 258, 10, -4, 5, 8, worried=True)
    ell(784, 282, 6, 8, INK)

    # ---- detective milk, left of the table ----
    mx, my, mw, mh = 216, 398, 196, 306
    poly([(mx, my + 64), (mx + mw / 2, my), (mx + mw, my + 64)], INK)       # gable
    poly([(mx + 8, my + 60), (mx + mw / 2, my + 10), (mx + mw - 8, my + 60)], (168, 205, 240))
    rect(mx, my + 58, mw, mh - 58, INK, 14)
    rect(mx + 7, my + 65, mw - 14, mh - 72, WHITE, 10)
    rect(mx + 7, my + 150, mw - 14, 66, BLUE)                                # label band
    ell(mx + mw / 2, my + 183, 30, 24, WHITE)                                # badge disc
    poly([(mx + mw / 2, my + 166), (mx + mw / 2 + 7, my + 180), (mx + mw / 2 + 22, my + 180),
          (mx + mw / 2 + 10, my + 189), (mx + mw / 2 + 14, my + 204), (mx + mw / 2, my + 195),
          (mx + mw / 2 - 14, my + 204), (mx + mw / 2 - 10, my + 189), (mx + mw / 2 - 22, my + 180),
          (mx + mw / 2 - 7, my + 180)], YELLOW)                              # sheriff star
    eyes(mx + mw / 2, my + 112, 38, 9, 3, 19)                                # glaring right
    line(mx + mw / 2 - 26, my + 262, mx + mw / 2 + 30, my + 254, 8, INK)     # flat mouth
    for sx, sy, sr in ((mx + 34, my + 238, 17), (mx + mw - 36, my + 252, 13), (mx + 40, my + 92, 11)):
        ell(sx, sy, sr, sr * 0.72, INK)                      # cow spots: it is milk
    # fedora, tipped back so the carton gable still shows
    ell(mx + mw / 2, my + 6, 112, 18, INK)
    rect(mx + 38, my - 62, mw - 76, 70, (70, 58, 92), 16)
    rect(mx + 38, my - 12, mw - 76, 18, RED)
    # arm + magnifying glass over the crumbs
    line(mx + mw - 6, my + 190, 478, 626, 26, INK)
    line(mx + mw - 6, my + 190, 478, 626, 16, WHITE)
    ell(478, 626, 17, 17, CREAM)
    line(500, 648, 536, 684, 16, BROWN)
    ring(472, 618, 52, 11, INK)
    ell(472, 618, 44, 44, (210, 240, 252), a=90)
    line(mx + 4, my + 200, 176, 640, 26, INK)                                # other arm, hip
    line(mx + 4, my + 200, 176, 640, 16, WHITE)
    ell(176, 646, 16, 16, CREAM)

    # ---- the cake, caught ----
    # fork hidden behind its back, tines up
    line(852, 690, 872, 520, 21, INK)
    line(852, 690, 872, 520, 12, (196, 208, 224))
    for dx in (-15, 0, 15):
        line(872 + dx, 522, 872 + dx, 464, 13, INK)
        line(872 + dx, 522, 872 + dx, 464, 7, (196, 208, 224))
    line(856, 524, 888, 524, 12, (196, 208, 224))
    # slice: tall back on the right, tip pointing at the detective
    body = [(560, 618), (812, 428), (812, 704), (560, 704)]
    poly([(x - 7, y - 7) for x, y in body], INK)
    poly(body, CREAM)
    poly([(560, 618), (812, 428), (812, 492), (560, 656)], PINK)             # frosting top
    poly([(560, 656), (812, 492), (812, 548), (560, 704)], (255, 226, 178))  # sponge
    poly([(560, 704), (812, 548), (812, 606), (620, 704)], PINK_D)           # jam layer
    poly([(620, 704), (812, 606), (812, 704)], CHOCO)
    for dx, dy in ((700, 520), (756, 486), (724, 566), (782, 540)):          # sprinkles
        line(dx, dy, dx + 16, dy - 7, 7, BLUE if dx % 3 else GREEN)
    # the missing bite, scalloped out of the tip in the lit-air colour
    for bx, by, br in ((564, 612, 18), (560, 646, 21), (566, 680, 17)):
        ell(bx, by, br, br, (156, 188, 190))
    ell(792, 404, 34, 34, INK)                                               # cherry
    ell(792, 404, 27, 27, RED)
    ell(782, 392, 9, 9, (255, 170, 170))
    line(792, 378, 820, 338, 8, CHOCO)
    eyes(716, 584, 36, -11, -4, 18, worried=True)                            # looking away
    for i in range(9):                                                       # wobbly mouth
        ell(682 + i * 10, 622 + (4 if i % 2 else -4), 5, 5, INK)
    ell(664, 612, 8, 6, CHOCO)                                               # crumb on its cheek
    ell(676, 626, 6, 5, PINK_D)
    ell(652, 622, 16, 10, PINK, a=150)                                       # blush
    ell(782, 622, 16, 10, PINK, a=150)
    for sx, sy in ((640, 500), (612, 556), (664, 452)):                      # sweat drops
        poly([(sx, sy - 26), (sx - 13, sy + 12), (sx + 13, sy + 12)], (120, 205, 250))
        ell(sx, sy + 12, 13, 11, (120, 205, 250))
    line(806, 640, 852, 682, 24, INK)                                        # arm to the fork
    line(806, 640, 852, 682, 14, PINK)

    # table + the evidence
    rect(168, 704, 688, 30, INK, 8)
    rect(176, 710, 672, 18, BROWN, 6)
    rect(206, 734, 26, 66, INK)
    rect(792, 734, 26, 66, INK)
    for cx, cy, cr in ((452, 694, 10), (486, 700, 8), (518, 692, 9), (548, 700, 7), (578, 694, 6)):
        ell(cx, cy, cr, cr * 0.7, CHOCO)                                    # crumb trail
        ell(cx - 2, cy - 2, cr * 0.4, cr * 0.3, PINK)
    ell(472, 690, 13, 8, PINK_D)                                             # under the glass

    # bottom shelf jury
    rect(120, 800, 784, 14, (210, 235, 248))
    rect(120, 814, 784, 6, (110, 165, 200))
    jar(168, 884, 78, 66, (250, 214, 120), RED)
    ell(360, 908, 52, 44, INK)                                               # tomato
    ell(360, 908, 45, 37, RED)
    poly([(336, 872), (360, 850), (384, 872), (360, 884)], GREEN)
    eyes(360, 902, 17, 0, -6, 11, worried=True)
    ell(360, 932, 9, 12, INK)
    ell(540, 906, 40, 48, INK)                                               # lone egg
    ell(540, 906, 33, 41, CREAM)
    eyes(540, 896, 14, 0, -6, 10, worried=True)
    ell(540, 928, 8, 11, INK)
    poly([(648, 950), (648, 862), (756, 950)], INK)                          # cheese, again
    poly([(656, 942), (656, 878), (740, 942)], YELLOW)
    ell(690, 922, 12, 12, (226, 168, 40))
    eyes(694, 898, 14, -4, -5, 10, worried=True)
    ell(694, 926, 8, 11, INK)
    jar(792, 884, 78, 66, (190, 170, 240), (110, 84, 190))
    # cold mist pooling at the bottom
    for cx, cy, rx in ((300, 958, 190), (560, 966, 230), (790, 956, 170)):
        ell(cx, cy, rx, 26, WHITE, a=42)


def png_bytes():
    raw = bytearray()
    stride = W * S * 3
    for y in range(H):
        raw.append(0)
        top = px[y * 2 * stride:(y * 2 + 1) * stride]
        bot = px[(y * 2 + 1) * stride:(y * 2 + 2) * stride]
        row = bytearray(W * 3)
        for x in range(W):
            i = x * 6
            j = x * 3
            row[j] = (top[i] + top[i + 3] + bot[i] + bot[i + 3]) >> 2
            row[j + 1] = (top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4]) >> 2
            row[j + 2] = (top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5]) >> 2
        raw += row

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


EXPECTED_SHA256 = "28c138b2a60988ee065d3380102d96f839c9b89a797a8356248af2787b4dec58"
EXPECTED_BYTES = 28582


def main():
    draw()
    data = png_bytes()
    assert len(data) == EXPECTED_BYTES, len(data)
    assert hashlib.sha256(data).hexdigest() == EXPECTED_SHA256
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(out, len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
