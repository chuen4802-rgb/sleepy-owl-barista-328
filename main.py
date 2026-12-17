#!/usr/bin/env python3
"""Brewed to Perfection: A Sleepy Owl Barista's First Latte Art.

One flat-illustration frame drawn with the Python standard library only.
A tiny, very sleepy owl barista in a teal cafe apron leans over the counter,
one eyelid drooping halfway, head feathers sticking up at odd angles, and
carefully pours steamed milk from a steel pitcher into a big ceramic cup.
The latte art is a gloriously wonky heart: one fat round lobe, one collapsed
lobe, and a tip bent sideways, with a little milk escaping over the rim.
"""
import math
import os
import struct
import zlib

SS = 2                      # supersample factor for antialiasing
W = H = 1024
CW, CH = W * SS, H * SS

# ---- warm morning-cafe palette ----
WALL = (248, 233, 205)
WALL_LOW = (240, 216, 178)
WINDOW_SKY = (255, 226, 160)
WINDOW_SKY2 = (255, 244, 205)
SUN = (255, 196, 86)
WOOD_TOP = (196, 138, 88)
WOOD_FRONT = (158, 102, 62)
WOOD_LINE = (132, 82, 48)
BOARD = (52, 84, 78)
BOARD_FRAME = (120, 78, 48)
CHALK = (226, 238, 230)
LAMP = (198, 84, 52)
LAMP_GLOW = (255, 214, 130)

OWL = (146, 94, 58)
OWL_DARK = (104, 63, 36)
OWL_DEEP = (74, 44, 26)
FACE = (250, 231, 196)
BELLY = (243, 218, 178)
SPECK = (196, 148, 102)
INK = (46, 30, 20)
BEAK = (240, 150, 52)
BLUSH = (242, 160, 138)
APRON = (43, 122, 112)
APRON_DARK = (31, 94, 86)
APRON_STRIPE = (250, 240, 214)
STEEL = (186, 198, 206)
STEEL_DARK = (122, 138, 150)
STEEL_LIGHT = (226, 234, 238)
MILK = (255, 252, 244)
CUP = (198, 84, 52)
CUP_DARK = (160, 62, 38)
CUP_RIM = (255, 240, 220)
COFFEE = (110, 64, 34)
COFFEE_LIGHT = (140, 88, 48)
CREMA = (196, 140, 84)

canvas = bytearray(bytes(WALL) * (CW * CH))


def span(y, x0, x1, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * SS), int(y1 * SS)):
        span(y, int(x0 * SS), int(x1 * SS) - 1, rgb)


def ellipse(cx, cy, rx, ry, rgb, rot=0.0, y_lo=None, y_hi=None):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry)
    top = int(cy - ext) if y_lo is None else max(int(cy - ext), int(y_lo * SS))
    bot = int(cy + ext) if y_hi is None else min(int(cy + ext), int(y_hi * SS))
    for y in range(top, bot + 1):
        dy = y - cy
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * dy * (cr * sr / rx ** 2 - sr * cr / ry ** 2)
        c = (dy * sr / rx) ** 2 + (dy * cr / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        root = math.sqrt(disc)
        dx0 = (-b - root) / (2 * a)
        dx1 = (-b + root) / (2 * a)
        span(y, int(cx + dx0), int(cx + dx1), rgb)


def polygon(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(xs[i]), int(xs[i + 1]), rgb)


def capsule(x0, y0, x1, y1, r, rgb):
    x0, y0, x1, y1, r = x0 * SS, y0 * SS, x1 * SS, y1 * SS, r * SS
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for y in range(int(min(y0, y1) - r), int(max(y0, y1) + r) + 1):
        lo = int(min(x0, x1) - r)
        hi = int(max(x0, x1) + r)
        if abs(dy) > 1e-9:
            lim = r * math.sqrt(length2)
            xa = x0 + ((y - y0) * dx - lim) / dy
            xb = x0 + ((y - y0) * dx + lim) / dy
            lo = max(lo, int(min(xa, xb)))
            hi = min(hi, int(max(xa, xb)))
        for ex, ey in ((x0, y0), (x1, y1)):
            ddy = y - ey
            if abs(ddy) <= r:
                w = math.sqrt(r * r - ddy * ddy)
                lo = min(lo, int(ex - w))
                hi = max(hi, int(ex + w))

        def ok(x):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            px, py = x0 + t * dx, y0 + t * dy
            return (x - px) ** 2 + (y - py) ** 2 <= r * r

        while lo <= hi and not ok(lo):
            lo += 1
        while hi >= lo and not ok(hi):
            hi -= 1
        if lo <= hi:
            span(y, lo, hi, rgb)


def curve(points, r, rgb):
    """Thick polyline through points (for steam, straps, milk stream)."""
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1], points[i + 1][0],
                points[i + 1][1], r, rgb)


def arc(cx, cy, r, a0, a1, width, rgb, ry=None):
    ry = r if ry is None else ry
    steps = max(10, int(abs(a1 - a0) * max(r, ry) / 3))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], width / 2, rgb)
        prev = p


def rounded_rect(x0, y0, x1, y1, rad, rgb):
    rect(x0 + rad, y0, x1 - rad, y1, rgb)
    rect(x0, y0 + rad, x1, y1 - rad, rgb)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        ellipse(cx, cy, rad, rad, rgb)


def wonky_heart(cx, cy, scale, squash, rgb, wonk=1.0):
    """A latte-art heart that went wrong in the funniest way.

    Parametric heart, then deliberately broken: the left lobe is fat and
    round, the right lobe is squashed flat, and the bottom tip bends
    sideways like it is trying to escape the cup. wonk=0 draws it straight.
    """
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        # break the symmetry: squeeze the right half, stretch the left
        if x > 0:
            x *= 1 - 0.45 * wonk
            y = y * (1 - 0.18 * wonk) - 1.6 * wonk
        else:
            x *= 1 + 0.18 * wonk
        # bend the tip (low y in heart space) off to the right
        bend = max(0.0, (-y - 4) / 12.0) ** 2 * 7.5 * wonk
        pts.append((cx + (x + bend) * scale, cy - y * scale * squash))
    polygon(pts, rgb)
    return pts


def draw_background():
    # wall with a slightly deeper lower band
    rect(0, 0, W, H, WALL)
    rect(0, 560, W, 862, WALL_LOW)

    # arched morning window, upper left
    rounded_rect(56, 64, 316, 470, 26, BOARD_FRAME)
    rounded_rect(74, 82, 298, 452, 20, WINDOW_SKY)
    ellipse(186, 268, 112, 186, WINDOW_SKY2)
    ellipse(140, 190, 52, 52, SUN)                      # low morning sun
    rect(180, 82, 192, 452, BOARD_FRAME)                # mullions
    rect(74, 258, 298, 270, BOARD_FRAME)
    # soft light spilling diagonally across the wall
    polygon([(316, 180), (700, 470), (640, 640), (300, 430)],
            (252, 238, 200))

    # chalk menu board, upper right — lines and dots only, no words
    rounded_rect(736, 66, 976, 318, 14, BOARD_FRAME)
    rounded_rect(752, 82, 960, 302, 10, BOARD)
    for i, ln in enumerate((120, 150, 96)):
        y = 120 + i * 44
        capsule(782, y, 782 + ln, y, 5, CHALK)
        for d in range(3):
            ellipse(896 + d * 18, y, 4.5, 4.5, CHALK)
    # little chalk cup doodle on the board
    arc(856, 272, 26, 0.15 * math.pi, 0.85 * math.pi, 5, CHALK, ry=20)
    capsule(830, 256, 882, 256, 4, CHALK)

    # pendant lamp hanging between window and board
    capsule(618, 0, 618, 96, 5, OWL_DEEP)
    polygon([(556, 168), (680, 168), (644, 92), (592, 92)], LAMP)
    ellipse(618, 170, 62, 13, (166, 62, 38))
    ellipse(618, 184, 30, 17, LAMP_GLOW)

    # shelf with two spare cups, mid right
    rect(820, 470, 992, 486, BOARD_FRAME)
    for cx, col in ((872, APRON), (940, CUP)):
        polygon([(cx - 26, 428), (cx + 26, 428), (cx + 19, 470),
                 (cx - 19, 470)], col)
        ellipse(cx, 428, 26, 7, CUP_RIM)
        arc(cx + 30, 448, 13, -1.2, 1.2, 7, col, ry=15)


def draw_counter():
    # counter top and front, drawn after the owl so the owl stands behind it
    rect(0, 852, W, 884, WOOD_TOP)
    rect(0, 852, W, 860, (214, 162, 110))
    rect(0, 884, W, H, WOOD_FRONT)
    for x in range(64, W, 128):
        rect(x, 884, x + 6, H, WOOD_LINE)
    rect(0, 884, W, 894, WOOD_LINE)


def draw_owl():
    cx = 392
    # ---- messy head feathers first (behind the head silhouette) ----
    # ear tufts, one upright, one flopped over sideways
    polygon([(cx - 168, 300), (cx - 238, 150), (cx - 92, 216)], OWL)
    polygon([(cx - 150, 282), (cx - 200, 186), (cx - 104, 230)], OWL_DARK)
    polygon([(cx + 150, 292), (cx + 268, 212), (cx + 196, 330)], OWL)
    polygon([(cx + 152, 292), (cx + 232, 238), (cx + 186, 318)], OWL_DARK)
    # stray feathers: short, soft, uneven tufts leaning every which way —
    # bed-head, not a crown
    for bx, by, tx, ty, r in (
            (cx - 84, 246, cx - 128, 176, 15),
            (cx - 30, 228, cx - 44, 150, 17),
            (cx + 30, 228, cx + 64, 158, 15),
            (cx + 86, 250, cx + 142, 206, 13)):
        capsule(bx, by, tx, ty, r, OWL)
    # one feather bent double, drooping in a smooth arc
    bent = [(cx - 132 + 52 * math.sin(a), 268 - 96 * math.sin(a * 0.72))
            for a in (i / 10 * 1.9 for i in range(11))]
    curve(bent, 10, OWL)
    ellipse(bent[-1][0], bent[-1][1], 13, 10, OWL_DARK, 0.5)

    # ---- body: one big round owl, leaning a touch toward the cup ----
    ellipse(cx, 548, 238, 330, OWL)
    ellipse(cx, 548, 238, 330, OWL_DARK, y_lo=806)      # shaded hem
    # feather speckles on the shoulders
    for dx, dy in ((-196, 470), (-208, 548), (-188, 626), (202, 500),
                   (210, 584), (-168, 700), (196, 664)):
        arc(cx + dx, dy, 17, 0.3, math.pi - 0.3, 6, SPECK, ry=12)

    # ---- face disc: two overlapping cream lobes (classic owl heart-face)
    ellipse(cx - 84, 404, 118, 138, FACE)
    ellipse(cx + 84, 404, 118, 138, FACE)
    ellipse(cx, 478, 118, 96, FACE)

    # sleepy brow ridges: soft curves drooping toward the middle —
    # concentrating hard, not angry
    curve([(cx - 158, 338), (cx - 100, 342), (cx - 40, 350)], 8, OWL_DARK)
    curve([(cx + 158, 330), (cx + 100, 338), (cx + 42, 348)], 8, OWL_DARK)

    # ---- eyes: left half-closed, right drooping, both locked on the cup
    # left eye — lid down past halfway, only a sleepy crescent showing
    ex, ey = cx - 86, 424
    ellipse(ex, ey, 54, 58, (255, 255, 255))
    ellipse(ex + 16, ey + 20, 27, 29, INK)             # pupil, down-right
    ellipse(ex + 25, ey + 10, 9, 9, (255, 255, 255))
    ellipse(ex, ey, 56, 60, OWL, y_hi=ey + 6)          # heavy eyelid
    arc(ex, ey, 56, 0.12 * math.pi, 0.88 * math.pi, 9, OWL_DEEP, ry=60)
    # the lid's lower edge, sagging in the middle, with drooping lashes
    curve([(ex - 52, ey + 2), (ex, ey + 12), (ex + 52, ey + 2)], 5.5,
          OWL_DARK)
    for dx in (-40, -6, 30):
        capsule(ex + dx, ey + 9, ex + dx - 7, ey + 26, 4.5, OWL_DEEP)
    # bag under the eye
    arc(ex, ey + 44, 36, 0.25 * math.pi, 0.75 * math.pi, 6, SPECK, ry=20)

    # right eye — more open, but the lid is clearly losing the fight
    ex, ey = cx + 88, 420
    ellipse(ex, ey, 56, 62, (255, 255, 255))
    ellipse(ex + 18, ey + 22, 29, 31, INK)
    ellipse(ex + 28, ey + 11, 10, 10, (255, 255, 255))
    ellipse(ex - 6, ey + 34, 7, 7, (255, 255, 255))
    ellipse(ex, ey, 58, 64, OWL, y_hi=ey - 16)         # drooping lid
    arc(ex, ey, 58, 0.2 * math.pi, 0.8 * math.pi, 9, OWL_DEEP, ry=64)
    curve([(ex - 54, ey - 20), (ex, ey - 10), (ex + 54, ey - 20)], 5.5,
          OWL_DARK)
    for dx in (6, 40):
        capsule(ex + dx, ey - 13, ex + dx + 7, ey + 4, 4.5, OWL_DEEP)
    arc(ex, ey + 50, 38, 0.25 * math.pi, 0.75 * math.pi, 6, SPECK, ry=20)

    # blush, and a tiny determined beak pressed flat with effort
    ellipse(cx - 152, 508, 34, 20, BLUSH)
    ellipse(cx + 156, 504, 34, 20, BLUSH)
    polygon([(cx - 34, 492), (cx + 38, 488), (cx + 4, 544)], BEAK)
    polygon([(cx - 34, 492), (cx + 38, 488), (cx + 2, 516)], (248, 178, 92))
    capsule(cx - 27, 496, cx + 31, 492, 5, (196, 110, 36))
    # tiny tongue-tip of concentration poking out under the beak
    ellipse(cx + 16, 540, 11, 8, (240, 130, 130), 0.4)

    # ---- apron: teal bib over the belly, cream stripes, pocket, bow ----
    # (neck strap disappears behind the cheeks — only its buttons show
    # on the bib corners, added below)
    # bib + skirt as one trapezoid hugging the round belly
    polygon([(cx - 104, 566), (cx + 106, 566), (cx + 168, 852),
             (cx - 168, 852)], APRON)
    polygon([(cx - 104, 566), (cx - 58, 566), (cx - 104, 852),
             (cx - 168, 852)], APRON_DARK)              # side shade
    rect(cx - 104, 566, cx + 106, 584, APRON_DARK)      # bib top band
    ellipse(cx - 88, 575, 8, 8, APRON_STRIPE)           # strap buttons
    ellipse(cx + 90, 575, 8, 8, APRON_STRIPE)
    # cream pinstripes
    for dx in (-120, -72, -24, 24, 72, 120):
        capsule(cx + dx * 0.72, 596, cx + dx, 848, 6, APRON_STRIPE)
    # waist tie and a bow at the side
    rect(cx - 138, 690, cx + 140, 712, APRON_DARK)
    # (waist tie knot hides behind the wing — the band alone reads clean)
    # pocket with a spoon and a folded towel peeking out
    rounded_rect(cx + 34, 736, cx + 128, 826, 12, APRON_DARK)
    rounded_rect(cx + 44, 746, cx + 118, 816, 9, APRON)
    capsule(cx + 66, 752, cx + 58, 706, 7, STEEL_DARK)  # spoon handle
    ellipse(cx + 57, 696, 13, 17, STEEL)
    polygon([(cx + 86, 748), (cx + 116, 748), (cx + 110, 706),
             (cx + 92, 718)], (250, 240, 214))          # towel corner
    capsule(cx + 92, 718, cx + 110, 706, 4, CUP)
    # little coral heart stitched on the bib (the one that came out right)
    wonky_heart(cx + 2, 640, 2.3, 1.0, (232, 120, 92), wonk=0.0)

    # ---- left wing resting on the counter, holding a cloth ----
    ellipse(cx - 216, 700, 62, 148, OWL, 0.32)
    ellipse(cx - 216, 700, 62, 148, OWL_DARK, 0.32, y_lo=760)
    for i in range(3):
        arc(cx - 238 + i * 26, 742 + i * 6, 20, 0.2, math.pi - 0.4, 6,
            OWL_DEEP, ry=15)
    # (left wing tip simply rests on the counter)


def draw_pitcher_and_cup():
    # ---- right wing reaching out, gripping the pitcher handle ----
    ellipse(588, 612, 118, 58, OWL, -0.42)
    ellipse(588, 612, 118, 58, OWL_DARK, -0.42, y_lo=640)
    for i in range(3):
        arc(556 + i * 34, 636 - i * 8, 18, 0.2, math.pi - 0.4, 6,
            OWL_DEEP, ry=13)

    # ---- steel milk pitcher, tilted mid-pour (spout low, right side) ----
    # handle first, behind the body
    arc(648, 548, 44, 0.55 * math.pi, 1.5 * math.pi, 15, STEEL_DARK, ry=52)
    # body: a tapered jug leaning toward the cup
    polygon([(646, 470), (748, 448), (776, 566), (742, 640),
             (664, 632), (632, 540)], STEEL)
    polygon([(646, 470), (686, 462), (678, 634), (664, 632),
             (632, 540)], STEEL_LIGHT)                  # bright flank
    polygon([(724, 452), (748, 448), (776, 566), (742, 640),
             (716, 638)], STEEL_DARK)                   # shaded flank
    # rim and the milk surface inside, tilted with the pour
    ellipse(698, 460, 56, 17, STEEL_DARK, -0.18)
    ellipse(702, 460, 47, 13, MILK, -0.18)
    # spout lip pointing down at the cup
    polygon([(740, 446), (792, 470), (758, 500), (730, 478)], STEEL)
    polygon([(758, 466), (792, 470), (762, 492)], STEEL_LIGHT)
    # wing-tip feathers wrapped over the handle
    for dx, dy in ((-6, -34), (-16, -4), (-12, 28)):
        ellipse(632 + dx, 552 + dy, 26, 17, OWL, 0.5)
        arc(632 + dx, 552 + dy, 18, 0.2, math.pi - 0.4, 5, OWL_DEEP, ry=12)

    # ---- the milk stream: one careful, wobbling thread, with a soft
    # shadow edge so it reads against the pale wall ----
    curve([(788, 476), (782, 556), (790, 636), (784, 716)], 7,
          (232, 214, 186))
    curve([(784, 476), (778, 556), (786, 636), (780, 716)], 5.5, MILK)
    ellipse(780, 724, 20, 7, MILK)                      # splash pool
    for dx, dy, r in ((-34, -8, 6), (30, -14, 5), (44, 2, 4), (-48, 4, 4)):
        ellipse(780 + dx, 722 + dy, r, r, MILK)         # stray droplets

    # ---- big ceramic cup on a saucer, right foreground ----
    cup_x, rim_y = 772, 738
    ellipse(cup_x + 6, 912, 196, 34, (140, 88, 52))     # counter shadow
    ellipse(cup_x, 898, 188, 36, CUP_RIM)               # saucer
    ellipse(cup_x, 894, 188, 36, CUP)
    ellipse(cup_x, 890, 140, 26, CUP_RIM)
    # handle
    arc(cup_x + 150, 806, 52, -1.25, 1.25, 26, CUP_DARK, ry=58)
    arc(cup_x + 150, 806, 52, -1.25, 1.25, 17, CUP, ry=58)
    # cup body: wide mouth tapering to a foot
    polygon([(cup_x - 152, rim_y), (cup_x + 152, rim_y),
             (cup_x + 118, 878), (cup_x - 118, 878)], CUP)
    ellipse(cup_x, 878, 118, 24, CUP)
    polygon([(cup_x - 152, rim_y), (cup_x - 96, rim_y),
             (cup_x - 78, 878), (cup_x - 118, 878)], (214, 106, 70))
    # cream band + dots around the cup
    polygon([(cup_x - 140, 806), (cup_x + 140, 806), (cup_x + 132, 842),
             (cup_x - 132, 842)], CUP_RIM)
    for dx in (-96, -48, 0, 48, 96):
        ellipse(cup_x + dx, 824, 9, 9, CUP)
    # rim and coffee surface
    ellipse(cup_x, rim_y, 156, 46, CUP_RIM)
    ellipse(cup_x, rim_y, 142, 40, COFFEE)
    ellipse(cup_x - 30, rim_y - 6, 96, 26, COFFEE_LIGHT)
    arc(cup_x, rim_y, 132, 0.15 * math.pi, 0.85 * math.pi, 7, CREMA, ry=36)

    # ---- the star: a gloriously wonky latte-art heart ----
    wonky_heart(cup_x - 8, rim_y + 1, 4.7, 0.52, MILK)
    # a milk blob that escaped the heart entirely, plus bubbles
    ellipse(cup_x + 96, rim_y + 14, 17, 8, MILK)
    ellipse(cup_x - 108, rim_y - 12, 12, 6, MILK)
    for dx, dy, r in ((-70, 16, 5), (58, -20, 4), (112, -6, 5),
                      (-122, 6, 4)):
        ellipse(cup_x + dx, rim_y + dy, r, r * 0.6, CREMA)
    # one drip sliding down the front of the cup
    curve([(cup_x - 88, rim_y + 26), (cup_x - 92, 792),
           (cup_x - 86, 826)], 8, MILK)
    ellipse(cup_x - 86, 836, 11, 13, MILK)

    # steam curls: smooth S-curves rising either side of the stream
    for x0, sway in ((668, 17), (884, -17)):
        pts = [(x0 + sway * math.sin(i / 12 * 2 * math.pi), 694 - i * 12)
               for i in range(13)]
        curve(pts, 6, (248, 238, 220))


def draw():
    draw_background()
    draw_owl()
    draw_counter()
    draw_pitcher_and_cup()
    # a few coffee beans scattered on the counter
    for x, y, rot in ((150, 872, 0.5), (196, 866, -0.4), (566, 870, 0.9),
                      (612, 864, 0.2)):
        ellipse(x, y, 15, 10, COFFEE, rot)
        arc(x, y, 11, -1.2, 1.2, 4, COFFEE_LIGHT, ry=7)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * CW * 3
        row1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = row0 + 2 * x * 3
            i1 = row1 + 2 * x * 3
            for c in range(3):
                raw.append((canvas[i0 + c] + canvas[i0 + 3 + c] +
                            canvas[i1 + c] + canvas[i1 + 3 + c]) // 4)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        write_png(os.path.join(out_dir, "entry.png"))
    except OSError:
        write_png(os.path.join(os.getcwd(), "entry.png"))


if __name__ == "__main__":
    main()
