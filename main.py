"""Brewed to Perfection: a sleepy owl barista's first latte art.

Draws a 1024x1024 PNG with nothing but the Python standard library:
shapes are rasterised onto an RGB bytearray and the PNG container is
encoded by hand (zlib + struct). No Pillow, no vendored image.
"""
import math
import os
import struct
import zlib

W = H = 1024

# Palette: warm morning cafe.
WALL_TOP = (255, 226, 178)
WALL_BOT = (255, 243, 214)
WOOD = (146, 92, 52)
WOOD_D = (112, 66, 36)
WOOD_L = (184, 124, 72)
CREAM = (255, 248, 232)
WHITE = (255, 255, 255)
SUN = (255, 196, 86)
SKY = (255, 214, 150)
OWL = (154, 102, 62)
OWL_D = (116, 72, 40)
OWL_L = (196, 142, 92)
BELLY = (250, 231, 196)
FACE = (255, 240, 210)
INK = (48, 32, 26)
BEAK = (244, 150, 52)
BLUSH = (246, 168, 160)
APRON = (62, 138, 122)
APRON_D = (44, 106, 94)
STEEL = (196, 204, 210)
STEEL_D = (140, 150, 158)
MILK = (255, 252, 244)
COFFEE = (96, 54, 30)
COFFEE_L = (140, 86, 46)
MUG = (214, 84, 72)
MUG_D = (176, 58, 50)
LEAF = (96, 158, 96)
PINK = (238, 138, 150)

P = bytearray(W * H * 3)


def px(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        P[i:i + 3] = bytes(col)


def span(y, x0, x1, col):
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        P[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(H, y1 + 1)):
        span(y, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def rot_ellipse(cx, cy, rx, ry, deg, col):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    q = max(rx, ry)
    for y in range(cy - q, cy + q + 1):
        for x in range(cx - q, cx + q + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                px(x, y, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col)


def line(x1, y1, x2, y2, w, col):
    n = max(1, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(n + 1):
        t = i / n
        circle(round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t), w // 2, col)


def curve(a, b, c, w, col):
    prev = None
    for i in range(81):
        t = i / 80
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]
        cur = (round(x), round(y))
        if prev:
            line(prev[0], prev[1], cur[0], cur[1], w, col)
        prev = cur


def heart(cx, cy, s, col, bend=0):
    """Heart; bend shifts the tip sideways for the crooked latte art."""
    circle(cx - s // 2, cy - s // 4, s // 2, col)
    circle(cx + s // 2, cy - s // 4, s // 2, col)
    poly([(cx - s, cy - s // 6), (cx + s, cy - s // 6),
          (cx + bend, cy + s)], col)


# --- background: wall gradient -------------------------------------------
for y in range(H):
    t = y / (H - 1)
    col = tuple(round(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                for i in range(3))
    span(y, 0, W - 1, col)

# Arched sunrise window, upper left.
ellipse(168, 250, 118, 150, WOOD_D)
ellipse(168, 250, 102, 134, SKY)
rect(66, 250, 270, 392, SKY)
circle(168, 300, 52, SUN)
ellipse(120, 210, 46, 16, WHITE)
ellipse(216, 176, 38, 13, WHITE)
line(168, 116, 168, 392, 10, WOOD_D)
line(66, 258, 270, 258, 10, WOOD_D)
rect(52, 388, 284, 408, WOOD)
# Tiny plant on the sill.
poly([(232, 388), (268, 388), (260, 352), (240, 352)], MUG)
for dx, dy in ((-16, -34), (0, -46), (16, -34)):
    rot_ellipse(250 + dx, 352 + dy, 12, 24, dx, LEAF)

# Shelf with cups and jars, upper right.
rect(742, 238, 986, 256, WOOD)
for i, col in enumerate((APRON, MUG, SUN)):
    x = 800 + i * 64
    rect(x, 196, x + 44, 238, col)
    ellipse(x + 22, 196, 22, 7, CREAM)
rect(742, 404, 986, 422, WOOD)
for i, col in enumerate((PINK, APRON, MUG)):
    x = 786 + i * 68
    circle(x, 374, 27, col)
    circle(x, 374, 17, CREAM)

# Hanging lamps.
for x in (430, 640):
    line(x, 0, x, 84, 6, WOOD_D)
    poly([(x - 52, 140), (x + 52, 140), (x + 20, 84), (x - 20, 84)], APRON_D)
    circle(x, 148, 20, SUN)

# Bunting across the top.
curve((300, 36), (512, 96), (724, 36), 5, WOOD_D)
for i, col in enumerate((MUG, SUN, APRON, PINK, SUN, MUG)):
    x = 340 + i * 68
    y = 52 + int(26 * math.sin(i / 5 * math.pi))
    poly([(x, y), (x + 44, y + 4), (x + 22, y + 52)], col)

# --- the sleepy owl -------------------------------------------------------
# Ruffled ear tufts (deliberately asymmetric) and stray head feathers.
poly([(282, 238), (238, 128), (348, 190)], OWL_D)
poly([(560, 196), (632, 104), (596, 252)], OWL_D)
poly([(300, 220), (268, 150), (352, 196)], OWL)
poly([(548, 208), (606, 138), (578, 240)], OWL)
for x, y, a in ((262, 330, -50), (252, 410, -70), (606, 330, 50),
                (618, 416, 70), (420, 168, -12), (486, 172, 18)):
    rot_ellipse(x, y, 16, 44, a, OWL_L)

# Body and head.
ellipse(432, 660, 212, 240, OWL)
# A floppy nightcap still clinging to one side of the head: first shift,
# barely awake. Drawn after the body so its brim sits over the feathers.
curve((300, 252), (360, 150), (478, 168), 58, APRON)
curve((478, 168), (540, 182), (566, 252), 40, APRON_D)
circle(572, 266, 24, CREAM)
for x, y in ((356, 196), (414, 178), (470, 196)):
    heart(x, y, 12, SUN)
circle(432, 392, 202, OWL)
ellipse(432, 700, 140, 170, BELLY)
# Belly feather scallops.
for row in range(3):
    for i in range(3):
        curve((356 + i * 56, 640 + row * 54), (384 + i * 56, 664 + row * 54),
              (412 + i * 56, 640 + row * 54), 5, OWL_L)

# Facial discs.
ellipse(356, 392, 92, 104, FACE)
ellipse(508, 392, 92, 104, FACE)
ellipse(432, 452, 74, 62, FACE)

# Left eye: half-shut, heavy lid, lashes. Right eye: open but droopy.
ellipse(356, 392, 46, 52, WHITE)
ellipse(356, 362, 48, 34, OWL_L)          # lid pulled halfway down
curve((314, 398), (356, 424), (398, 398), 9, INK)
for x in (322, 356, 390):
    line(x, 412, x - 6, 432, 6, INK)
ellipse(508, 392, 46, 52, WHITE)
circle(508, 404, 30, INK)
circle(496, 390, 11, WHITE)
circle(520, 418, 6, WHITE)
ellipse(508, 352, 48, 26, OWL_L)          # droopy upper lid
curve((464, 368), (508, 386), (552, 368), 8, INK)
# Sleepy raised brows.
curve((308, 318), (356, 296), (404, 320), 10, OWL_D)
curve((462, 322), (508, 302), (554, 318), 10, OWL_D)

# Tiny beak, open in a small yawn; blush cheeks.
poly([(404, 452), (460, 452), (432, 492)], BEAK)
ellipse(432, 466, 15, 10, (160, 84, 40))
circle(292, 478, 30, BLUSH)
circle(572, 478, 30, BLUSH)

# Apron with straps, pocket and a heart pin.
poly([(332, 560), (532, 560), (566, 856), (298, 856)], APRON)
poly([(332, 560), (532, 560), (540, 616), (324, 616)], APRON_D)
line(352, 560, 392, 500, 18, APRON_D)
line(512, 560, 472, 500, 18, APRON_D)
rect(382, 726, 482, 806, APRON_D)
rect(382, 726, 482, 744, APRON)
heart(432, 650, 26, PINK)
circle(516, 592, 16, SUN)
heart(516, 594, 10, MUG)

# Left wing hangs limp; right wing reaches out holding the milk pitcher.
rot_ellipse(238, 660, 58, 150, 18, OWL_D)
rot_ellipse(252, 676, 38, 118, 18, OWL)
curve((560, 620), (648, 596), (676, 548), 74, OWL_D)
curve((560, 620), (648, 596), (676, 548), 48, OWL)
for dx in (-18, 0, 18):
    line(676 + dx, 540, 684 + dx, 574, 9, OWL_D)

# --- counter --------------------------------------------------------------
rect(0, 852, W - 1, H - 1, WOOD)
rect(0, 852, W - 1, 884, WOOD_L)
for y in (924, 972):
    line(0, y, W - 1, y, 5, WOOD_D)
for x in (140, 420, 700):
    line(x, 892, x + 180, 892, 5, WOOD_D)

# Croissant on a plate, left of the mug.
ellipse(168, 928, 118, 30, WHITE)
ellipse(168, 922, 96, 22, CREAM)
rot_ellipse(168, 902, 84, 34, -8, (222, 160, 84))
for dx in (-48, -16, 16, 48):
    curve((168 + dx, 878), (178 + dx, 902), (168 + dx, 926), 6, WOOD)
# Scattered coffee beans.
for x, y, a in ((356, 946, 30), (404, 972, -24), (610, 962, 40),
                (920, 940, -30), (880, 978, 18)):
    rot_ellipse(x, y, 17, 12, a, COFFEE)
    line(x - 10, y, x + 10, y, 4, COFFEE_L)

# --- the mug with hilariously crooked latte art ---------------------------
ellipse(742, 958, 196, 34, WHITE)          # saucer
ellipse(742, 950, 160, 26, CREAM)
poly([(586, 806), (898, 806), (862, 950), (622, 950)], MUG)
poly([(586, 806), (650, 806), (640, 950), (622, 950)], MUG_D)
curve((898, 832), (978, 856), (884, 926), 34, MUG_D)   # handle
curve((898, 832), (978, 856), (884, 926), 18, CREAM)
ellipse(742, 806, 156, 48, COFFEE)         # coffee surface
ellipse(742, 802, 138, 40, COFFEE_L)
ellipse(742, 800, 124, 34, COFFEE)
# Crooked heart: one fat lobe, one shrivelled lobe, tip bent hard left,
# plus a wobbly milk trail and a drip escaping over the rim.
circle(700, 792, 30, MILK)
circle(762, 786, 16, MILK)
poly([(672, 796), (778, 790), (688, 832)], MILK)
circle(800, 806, 9, MILK)
circle(822, 818, 6, MILK)
curve((640, 812), (624, 848), (634, 884), 12, MILK)
circle(636, 892, 9, MILK)
heart(742, 884, 30, CREAM)

# Steam curls rising off the mug.
curve((676, 742), (640, 690), (680, 636), 11, WHITE)
curve((748, 738), (784, 686), (744, 630), 11, WHITE)
curve((816, 742), (786, 696), (820, 648), 9, WHITE)

# --- steel milk pitcher, tilted, mid-pour ---------------------------------
poly([(622, 500), (724, 452), (762, 548), (668, 606)], STEEL)
poly([(622, 500), (660, 484), (700, 580), (668, 606)], STEEL_D)
poly([(724, 452), (786, 470), (762, 548)], STEEL_D)     # spout
ellipse(674, 476, 56, 18, STEEL_D)
ellipse(674, 474, 46, 13, MILK)
curve((636, 512), (586, 540), (640, 592), 16, STEEL_D)  # handle
# The thin, slightly wobbly stream of steamed milk into the mug.
curve((772, 492), (756, 620), (742, 772), 13, MILK)
curve((772, 492), (760, 620), (746, 772), 6, WHITE)
circle(742, 782, 14, MILK)
circle(716, 796, 7, MILK)
circle(770, 798, 6, MILK)

# Floating sleepy Z's drifting from the owl's head.
def zed(x, y, s, col):
    line(x, y, x + s, y, 9, col)
    line(x + s, y, x, y + s, 9, col)
    line(x, y + s, x + s, y + s, 9, col)


zed(632, 322, 30, APRON_D)
zed(676, 264, 40, APRON)
zed(724, 196, 50, APRON_D)

# --- write PNG (hand-rolled encoder, stdlib only) -------------------------
out_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR")
           or os.environ.get("OUTPUT_DIR") or "/output")
os.makedirs(out_dir, exist_ok=True)
path = os.path.join(out_dir, "entry.png")

raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += P[y * W * 3:(y + 1) * W * 3]


def chunk(name, data):
    body = name + data
    return (struct.pack(">I", len(data)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))
with open(path, "wb") as fh:
    fh.write(png)
print("wrote", path, len(png), "bytes", f"{W}x{H}")
