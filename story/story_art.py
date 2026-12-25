"""Art for the Thai story series "บ้านนี้มีเรื่อง".

Style: simple story-time comic look — plain white round-head characters with dot
eyes and black gloves, thick dark ink outlines, muted colors, moody lit sets.
Everything is drawn with the same Canvas API as make_anim2d.py.
"""
import math

import make_anim2d as A

INK = (28, 26, 30)
INK_SOFT = (58, 54, 58)
HEAD = (250, 248, 242)
HEAD_SH = (204, 202, 198)
GLOVE = (26, 26, 28)
DARK = (32, 30, 34)
PALE = (236, 232, 222)

KIND = {
    "mom": {"s": 1.00, "shirt": (176, 174, 168), "shirt_d": (130, 128, 124), "pants": (72, 74, 80),
            "apron": True, "bun": "bun"},
    "ben": {"s": 1.06, "shirt": (112, 128, 112), "shirt_d": (80, 96, 84), "pants": (68, 70, 78),
            "hood": True},
    "lulu": {"s": 0.74, "shirt": (204, 176, 108), "shirt_d": (156, 132, 76), "pants": (68, 72, 84),
             "bun": "pigtails"},
}


# ---------------- drawing helpers ----------------
def vgrad(cv, x0, y0, x1, y1, top, bot, n=26):
    for i in range(n):
        t = i / (n - 1)
        col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        cv.rect(x0, y0 + (y1 - y0) * i / n, x1, y0 + (y1 - y0) * (i + 1) / n + 1, col)


def poly(cv, pts, fill, width=7):
    cv.pg(pts, fill)
    cv.ln(list(pts) + [pts[0]], INK, width)


def bulb(cv, x, y, drop=110, s=1.0, lit=(255, 226, 152)):
    cv.ln([(x, y - drop), (x, y - 20 * s)], INK, 5 * s)
    cv.pg([(x - 28 * s, y + 4 * s), (x + 28 * s, y + 4 * s), (x + 12 * s, y - 24 * s), (x - 12 * s, y - 24 * s)],
          (52, 46, 44))
    cv.ln([(x - 28 * s, y + 4 * s), (x + 28 * s, y + 4 * s)], INK, 6 * s)
    cv.ell(x, y + 16 * s, 15 * s, 17 * s, lit, outline=(140, 112, 60), width=3 * s)


def steam(cv, x, y, s=1.0, col=(210, 208, 204)):
    for k in range(3):
        px = x + (k - 1) * 30 * s
        cv.arc(px, y - 30 * s, 20 * s, 44 * s, 40, 230, col, 9 * s)
        cv.arc(px + 10 * s, y - 86 * s, 18 * s, 38 * s, 40, 230, col, 7 * s)


def cloud(cv, x, y, s=1.0, col=(214, 214, 210)):
    cv.ell(x, y, 80 * s, 34 * s, col)
    cv.ell(x - 56 * s, y + 10 * s, 52 * s, 26 * s, col)
    cv.ell(x + 62 * s, y + 10 * s, 56 * s, 28 * s, col)


def _arm(cv, pts, s, sleeve, ink_w=46, fill_w=31):
    cv.ln(pts, INK, ink_w * s)
    cv.ln(pts, sleeve, fill_w * s)
    hx, hy = pts[-1]
    cv.ell(hx, hy, 22 * s, 22 * s, GLOVE, outline=INK, width=4)


# ---------------- white round-head characters ----------------
def draw_actor(cv, kind, cx, feet, jump=0.0, arms="down", eyes="normal", mouth="smile",
               look=(0, 2), mouth_open=0.5, sweat=False, hop=0.0):
    k = KIND[kind]
    s = k["s"]
    fy = feet - jump - hop
    shirt, shirt_d, pants = k["shirt"], k["shirt_d"], k["pants"]

    # ground shadow
    cv.ell(cx, feet + 14 * s, 126 * s, 22 * s, (24, 22, 26))

    # legs + shoes
    for sx in (-1, 1):
        cv.rr(cx + sx * 42 * s - 24 * s, fy - 178 * s, cx + sx * 42 * s + 24 * s, fy - 16 * s, 14 * s,
              pants, outline=INK, width=6)
        cv.ell(cx + sx * 48 * s, fy - 12 * s, 44 * s, 21 * s, (32, 32, 36), outline=INK, width=5)

    # hood behind head (ben) / bun behind head (mom)
    if k.get("hood"):
        cv.ell(cx, fy - 462 * s, 114 * s, 78 * s, shirt_d, outline=INK, width=7)
    if k.get("bun") == "bun":
        cv.ell(cx + 6 * s, fy - 612 * s, 40 * s, 36 * s, (64, 58, 56), outline=INK, width=7)
        cv.arc(cx + 6 * s, fy - 600 * s, 30 * s, 24 * s, 200, 340, (122, 114, 108), 5 * s)

    # torso
    cv.rr(cx - 98 * s, fy - 410 * s, cx + 98 * s, fy - 132 * s, 42 * s, shirt, outline=INK, width=8)
    cv.arc(cx - 92 * s, fy - 290 * s, 26 * s, 108 * s, 110, 250, shirt_d, 12 * s)
    cv.arc(cx + 92 * s, fy - 290 * s, 26 * s, 108 * s, -70, 70, shirt_d, 12 * s)

    if k.get("apron"):
        cv.ln([(cx - 52 * s, fy - 390 * s), (cx - 78 * s, fy - 420 * s)], INK, 13 * s)
        cv.ln([(cx + 52 * s, fy - 390 * s), (cx + 78 * s, fy - 420 * s)], INK, 13 * s)
        cv.rr(cx - 68 * s, fy - 376 * s, cx + 68 * s, fy - 140 * s, 16 * s, (212, 200, 170), outline=INK, width=6)
        cv.ln([(cx - 68 * s, fy - 256 * s), (cx - 100 * s, fy - 256 * s)], (212, 200, 170), 16 * s)
        cv.ln([(cx + 68 * s, fy - 256 * s), (cx + 100 * s, fy - 256 * s)], (212, 200, 170), 16 * s)
        cv.ln([(cx - 100 * s, fy - 248 * s), (cx - 100 * s, fy - 264 * s)], INK, 5 * s)
        cv.ln([(cx + 100 * s, fy - 248 * s), (cx + 100 * s, fy - 264 * s)], INK, 5 * s)
        cv.rr(cx - 34 * s, fy - 300 * s, cx + 34 * s, fy - 238 * s, 8 * s, (194, 180, 148), outline=INK, width=4)
    if k.get("hood"):
        cv.arc(cx, fy - 398 * s, 76 * s, 34 * s, 0, 180, INK, 6 * s)
        cv.ln([(cx - 24 * s, fy - 372 * s), (cx - 28 * s, fy - 314 * s)], INK, 6 * s)
        cv.ln([(cx + 24 * s, fy - 372 * s), (cx + 28 * s, fy - 314 * s)], INK, 6 * s)
        cv.rr(cx - 58 * s, fy - 246 * s, cx + 26 * s, fy - 210 * s, 10 * s, shirt_d, outline=INK, width=4)
    if kind == "lulu":
        cv.arc(cx, fy - 406 * s, 46 * s, 24 * s, 0, 180, INK, 6 * s)

    # arms
    sh_y = fy - 368 * s

    def arm_pts(side):
        if arms == "up":
            return [(cx + side * 86 * s, sh_y), (cx + side * 150 * s, fy - 506 * s)]
        if arms == "hip":
            return [(cx + side * 86 * s, sh_y), (cx + side * 150 * s, fy - 276 * s), (cx + side * 94 * s, fy - 210 * s)]
        if arms == "point":
            if side > 0:
                return [(cx + 86 * s, sh_y), (cx + 160 * s, fy - 332 * s), (cx + 226 * s, fy - 348 * s)]
            return [(cx - 86 * s, sh_y), (cx - 122 * s, fy - 252 * s), (cx - 112 * s, fy - 176 * s)]
        if arms == "crossed":
            return [(cx + side * 86 * s, sh_y), (cx + side * 148 * s, fy - 292 * s), (cx + side * 26 * s, fy - 262 * s)]
        if arms in ("hold", "carry"):
            return [(cx + side * 86 * s, sh_y), (cx + side * 126 * s, fy - 264 * s), (cx + side * 74 * s, fy - 226 * s)]
        return [(cx + side * 86 * s, sh_y), (cx + side * 124 * s, fy - 260 * s), (cx + side * 114 * s, fy - 164 * s)]

    if arms != "none":
        for side in (-1, 1):
            _arm(cv, arm_pts(side), s, shirt)

    # neck + head
    hy = fy - 512 * s
    hx = cx
    if k.get("bun") == "pigtails":
        for side in (-1, 1):
            cv.ell(hx + side * 86 * s, hy - 60 * s, 31 * s, 33 * s, (64, 58, 56), outline=INK, width=7)
    cv.rr(cx - 27 * s, hy + 56 * s, cx + 27 * s, fy - 394 * s, 10 * s, HEAD_SH, outline=INK, width=5)
    cv.ell(hx, hy, 98 * s, 102 * s, HEAD, outline=INK, width=9)
    cv.arc(hx, hy, 84 * s, 88 * s, 35, 140, HEAD_SH, 8 * s)
    if k.get("bun") == "bun":
        cv.arc(hx, hy - 78 * s, 70 * s, 46 * s, 200, 340, (64, 58, 56), 12 * s)

    # eyes
    lx, ly = look[0] * 0.9 * s, look[1] * 0.9 * s
    for side in (-1, 1):
        ex, ey = hx + side * 36 * s, hy - 8 * s
        if eyes == "closed":
            cv.arc(ex, ey + 4 * s, 21 * s, 13 * s, 200, 340, INK, 6 * s)
        elif eyes == "wide":
            cv.ell(ex, ey, 23 * s, 26 * s, (255, 255, 255), outline=INK, width=6)
            cv.ell(ex + lx, ey + ly, 9 * s, 11 * s, INK)
        elif eyes == "pout":
            cv.ell(ex + lx, ey + ly, 11 * s, 13 * s, INK)
            cv.ln([(ex - side * 22 * s, ey - 40 * s), (ex + side * 18 * s, ey - 26 * s)], INK, 8 * s)
        else:
            cv.ell(ex + lx, ey + ly, 11 * s, 13 * s, INK)

    # mouth
    my = hy + 46 * s
    if mouth == "laugh":
        cv.pie(hx - 30 * s, my - 18 * s, hx + 30 * s, my + 26 * s, 0, 180, (86, 46, 44))
        cv.ln([(hx - 30 * s, my + 4 * s), (hx + 30 * s, my + 4 * s)], INK, 6 * s)
        cv.arc(hx, my - 4 * s, 30 * s, 24 * s, 0, 180, INK, 6 * s)
    elif mouth == "grin":
        cv.pie(hx - 28 * s, my - 16 * s, hx + 28 * s, my + 14 * s, 0, 180, (250, 248, 240))
        cv.arc(hx, my - 8 * s, 28 * s, 22 * s, 0, 180, INK, 6 * s)
        cv.ln([(hx - 28 * s, my), (hx + 28 * s, my)], INK, 6 * s)
    elif mouth == "shock":
        cv.ell(hx, my + 2 * s, 15 * s, 19 * s, (86, 46, 44), outline=INK, width=5)
    elif mouth == "talk":
        cv.ell(hx, my, 13 * s, 7 * s + 15 * s * mouth_open, (86, 46, 44), outline=INK, width=5)
    elif mouth == "open":
        cv.ell(hx, my, 12 * s, 14 * s, (86, 46, 44), outline=INK, width=5)
    elif mouth == "pout":
        cv.arc(hx, my + 14 * s, 20 * s, 12 * s, 200, 340, INK, 6 * s)
    elif mouth == "smile":
        cv.arc(hx, my - 12 * s, 21 * s, 15 * s, 25, 155, INK, 6 * s)
    else:
        cv.ln([(hx - 15 * s, my), (hx + 15 * s, my)], INK, 6 * s)
    if sweat:
        cv.ell(hx + 98 * s, hy - 54 * s, 11 * s, 17 * s, (154, 194, 214), outline=INK, width=4)


def draw_mom(cv, cx, feet, **kw):
    draw_actor(cv, "mom", cx, feet, **kw)


def draw_lulu(cv, cx, feet, **kw):
    draw_actor(cv, "lulu", cx, feet, **kw)


def draw_ben(cv, cx, feet, **kw):
    draw_actor(cv, "ben", cx, feet, **kw)


# ---------------- sets ----------------
def draw_room(cv):
    # evening living room
    vgrad(cv, -400, -400, 1480, 1440, (78, 82, 92), (124, 118, 108))
    # wall trims
    cv.rect(-400, 1380, 1480, 1450, (60, 52, 46))
    # floor
    cv.rect(-400, 1450, 1480, 2210, (82, 64, 50))
    for x in range(-400, 1500, 210):
        cv.rect(x, 1450, x + 5, 2210, (64, 48, 38))
    cv.rect(-400, 1436, 1480, 1458, (44, 36, 30))
    # night window (left)
    cv.rr(80, 320, 470, 900, 12, (34, 46, 66), outline=INK, width=9)
    cv.ell(392, 450, 46, 46, (220, 214, 186), outline=INK, width=5)
    cv.ln([(275, 330), (275, 892)], INK, 8)
    cv.ln([(90, 616), (462, 616)], INK, 8)
    cv.rr(66, 300, 484, 320, 6, (110, 92, 74), outline=INK, width=5)
    cv.pg([(80, 330), (160, 330), (132, 890), (80, 890)], (96, 90, 100))
    cv.pg([(470, 330), (390, 330), (418, 890), (470, 890)], (96, 90, 100))
    cv.ln([(80, 330), (160, 330), (132, 890), (80, 890)], INK, 6)
    cv.ln([(470, 330), (390, 330), (418, 890), (470, 890)], INK, 6)
    # picture frames on wall
    cv.rr(540, 300, 690, 470, 8, (110, 104, 92), outline=INK, width=7)
    cv.rect(558, 320, 672, 450, (150, 146, 128))
    cv.rr(730, 340, 840, 470, 8, (100, 96, 90), outline=INK, width=7)
    cv.rect(746, 358, 824, 452, (140, 132, 116))
    # wall clock
    cv.ell(1000, 300, 46, 46, (216, 210, 194), outline=INK, width=8)
    cv.ln([(1000, 300), (1000, 270)], INK, 5)
    cv.ln([(1000, 300), (1022, 314)], INK, 5)
    # sofa (right)
    cv.rr(520, 1180, 1090, 1580, 40, (84, 104, 102), outline=INK, width=9)
    cv.rr(548, 960, 1064, 1290, 44, (96, 116, 112), outline=INK, width=9)
    cv.rr(572, 1000, 800, 1250, 30, (112, 132, 126), outline=INK, width=6)
    cv.rr(812, 1000, 1040, 1250, 30, (112, 132, 126), outline=INK, width=6)
    cv.ln([(560, 1350), (1060, 1350)], INK, 6)
    cv.rr(500, 1250, 580, 1560, 24, (72, 92, 90), outline=INK, width=8)
    cv.rr(1036, 1250, 1116, 1560, 24, (72, 92, 90), outline=INK, width=8)
    # coffee table (left)
    cv.rr(230, 1490, 700, 1540, 12, (128, 96, 68), outline=INK, width=8)
    cv.ln([(268, 1540), (268, 1700)], INK, 16)
    cv.ln([(662, 1540), (662, 1700)], INK, 16)
    cv.rr(420, 1420, 500, 1490, 10, (206, 200, 190), outline=INK, width=6)
    # plant right corner
    cv.rr(960, 560, 1060, 700, 16, (128, 96, 68), outline=INK, width=7)
    for dx, dy in ((-60, -80), (10, -120), (70, -70), (-20, -40)):
        cv.ell(1008 + dx, 600 + dy, 46, 28, (72, 112, 78), outline=INK, width=6)
    # hanging lamp + warm pool
    bulb(cv, 760, 230, drop=160, s=1.1)
    cv.ell(760, 1490, 220, 46, (118, 100, 76))


def draw_kitchen(cv):
    # moody home kitchen
    vgrad(cv, -400, -400, 1480, 1250, (80, 86, 86), (116, 112, 102))
    for i in range(-3, 10):
        cv.rect(i * 140, 240, i * 140 + 4, 1210, (96, 100, 98))
    for j in range(8):
        cv.rect(-400, 240 + j * 130, 1480, 244 + j * 130, (96, 100, 98))
    # window right (dusk)
    cv.rr(720, 240, 1080, 680, 12, (168, 176, 176), outline=INK, width=9)
    cv.rect(744, 264, 1056, 656, (116, 130, 140))
    cv.ell(980, 360, 40, 40, (222, 212, 180))
    cv.ln([(900, 250), (900, 670)], INK, 8)
    cv.ln([(730, 460), (1070, 460)], INK, 8)
    cv.rr(690, 220, 1110, 242, 6, (110, 92, 74), outline=INK, width=5)
    # shelf with jars (left)
    cv.rr(40, 420, 470, 440, 6, (110, 84, 58), outline=INK, width=7)
    for x0, h0, col in ((70, 90, (150, 110, 70)), (150, 70, (110, 130, 110)), (230, 96, (160, 120, 90)),
                        (320, 76, (120, 112, 130)), (400, 88, (150, 130, 80))):
        cv.rr(x0, 420 - h0, x0 + 54, 420, 8, col, outline=INK, width=6)
        cv.rr(x0 + 14, 420 - h0 - 14, x0 + 40, 420 - h0, 5, (90, 80, 70), outline=INK, width=5)
    # hanging utensils
    cv.rr(540, 250, 700, 264, 5, (96, 90, 84), outline=INK, width=5)
    for k, x0 in enumerate((560, 610, 660)):
        cv.ln([(x0, 264), (x0, 360 + k * 14)], INK, 7)
        cv.ell(x0, 390 + k * 14, 26, 34, (150, 154, 160), outline=INK, width=6)
    # counter + cabinets
    cv.rr(-60, 1230, 1140, 1720, 10, (120, 100, 78), outline=INK, width=9)
    cv.rr(-60, 1200, 1140, 1262, 16, (160, 156, 144), outline=INK, width=9)
    for i in range(4):
        x0 = 30 + i * 268
        cv.rr(x0, 1300, x0 + 230, 1436, 14, (104, 86, 66), outline=INK, width=7)
        cv.ell(x0 + 115, 1368, 14, 14, (206, 190, 150), outline=INK, width=4)
        cv.rr(x0, 1470, x0 + 230, 1700, 10, (104, 86, 66), outline=INK, width=7)
        cv.ell(x0 + 26, 1540, 12, 12, (206, 190, 150), outline=INK, width=4)
    # stove + big pan (left on counter)
    cv.rr(120, 1252, 360, 1294, 8, (48, 48, 54), outline=INK, width=6)
    cv.ell(240, 1180, 128, 42, (56, 56, 62), outline=INK, width=9)
    cv.ell(240, 1170, 114, 34, (176, 140, 78), outline=INK, width=7)
    cv.ell(240, 1166, 92, 24, (206, 162, 84))
    cv.ln([(368, 1180), (446, 1150)], INK, 16)
    cv.ln([(368, 1180), (446, 1150)], (96, 96, 102), 8)
    steam(cv, 240, 1080, 1.0)
    # pots on right
    cv.rr(840, 1090, 1010, 1200, 14, (150, 154, 160), outline=INK, width=8)
    cv.rr(820, 1068, 1030, 1104, 12, (176, 180, 186), outline=INK, width=8)
    cv.ln([(822, 1150), (790, 1150)], INK, 12)
    cv.ln([(1028, 1150), (1062, 1150)], INK, 12)
    steam(cv, 925, 1010, 0.8)
    # hanging bulb + pool of light
    bulb(cv, 560, 180, drop=120, s=1.15)
    # floor
    cv.rect(-400, 1720, 1480, 2210, (66, 58, 52))
    for y in (1820, 1940, 2060):
        cv.rect(-400, y, 1480, y + 6, (52, 46, 42))
    cv.ell(560, 1900, 320, 56, (96, 82, 60))


def draw_market(cv):
    # night street-food market
    vgrad(cv, -400, -400, 1480, 1560, (22, 24, 44), (60, 46, 68))
    # purple light beams
    for k in range(4):
        x0 = 760 + k * 34
        cv.pg([(x0, 240), (x0 + 16, 240), (x0 + 120 + k * 30, 760), (x0 + 40 + k * 30, 760)], (70, 42, 100))
    # far buildings with lit windows
    for x0, h0, col in ((-120, 300, (32, 34, 52)), (160, 380, (38, 38, 58)), (420, 330, (32, 34, 52)),
                        (700, 420, (36, 34, 54)), (960, 350, (34, 36, 56))):
        cv.rr(x0, 780 - h0, x0 + 250, 780, 6, col, outline=INK, width=7)
        for k in range(3):
            for j in range(3):
                if (k + j + int(x0)) % 3:
                    cv.rect(x0 + 30 + k * 66, 780 - h0 + 40 + j * 70, x0 + 74 + k * 66,
                            780 - h0 + 96 + j * 70, (176, 156, 106))
    # shophouse row with awnings
    for i, x0 in enumerate((-140, 200, 540, 880)):
        cv.rr(x0, 760, x0 + 340, 1480, 6, (66, 66, 78), outline=INK, width=9)
        cv.rr(x0 + 20, 1330, x0 + 140, 1480, 4, (110, 104, 90), outline=INK, width=7)
        cv.rr(x0 + 190, 1330, x0 + 310, 1480, 4, (110, 104, 90), outline=INK, width=7)
        c1 = ((150, 80, 70), (74, 100, 140), (150, 120, 76))[i % 3]
        for k in range(5):
            cv.pie(x0 - 6 + k * 72, 700, x0 + 66 + k * 72, 880, 180, 360, c1 if k % 2 == 0 else (188, 182, 166))
        cv.rr(x0 - 10, 790, x0 + 350, 822, 6, c1, outline=INK, width=6)
        cv.ln([(x0 + 4, 790), (x0 + 4, 820)], INK, 4)
        cv.rr(x0 + 40, 860, x0 + 300, 1030, 10, (100, 92, 74), outline=INK, width=7)
        cv.rect(x0 + 54, 874, x0 + 286, 1016, (58, 52, 44))
    # hanging bulb string across the sky
    pts = [(-120, 500), (160, 590), (460, 600), (760, 560), (1180, 600)]
    cv.ln(pts, INK, 6)
    for bx, by in ((20, 548), (180, 588), (340, 598), (500, 598), (660, 580), (820, 566), (980, 572), (1140, 590)):
        cv.ln([(bx, by), (bx, by + 34)], INK, 4)
        cv.ell(bx, by + 46, 14, 17, (254, 220, 142), outline=(130, 104, 56), width=3)
    # food cart (left)
    cv.ln([(80, 1240), (80, 1560)], INK, 14)
    cv.ln([(420, 1240), (420, 1560)], INK, 14)
    for k in range(5):
        cv.pie(60 + k * 76, 1060, 136 + k * 76, 1250, 180, 360, (170, 170, 162) if k % 2 else (120, 132, 140))
    cv.rr(50, 1230, 450, 1270, 8, (136, 132, 124), outline=INK, width=8)
    cv.rr(110, 1000, 390, 1070, 10, (96, 90, 84), outline=INK, width=8)
    # grill with glowing coals + skewers
    cv.rr(90, 1300, 430, 1430, 14, (70, 70, 76), outline=INK, width=9)
    cv.rr(104, 1314, 416, 1340, 6, (26, 24, 28))
    for k in range(5):
        cv.ln([(120 + k * 62, 1330), (160 + k * 62, 1420)], INK, 7)
    cv.rr(110, 1400, 410, 1436, 8, (214, 118, 52), outline=INK, width=6)
    for k in range(4):
        cv.ell(150 + k * 70, 1400, 22, 12, (246, 160, 64))
        steam(cv, 150 + k * 70, 1300, 0.5, col=(190, 188, 184))
    # counter with skewers, bottles, pan
    cv.rr(430, 1250, 1010, 1300, 10, (150, 146, 136), outline=INK, width=9)
    cv.rr(470, 1300, 970, 1500, 10, (108, 104, 96), outline=INK, width=9)
    cv.ell(760, 1220, 104, 30, (58, 58, 64), outline=INK, width=9)
    cv.ell(760, 1212, 88, 22, (192, 150, 76), outline=INK, width=6)
    cv.ell(760, 1208, 66, 15, (220, 172, 88))
    steam(cv, 760, 1120, 0.9)
    for k in range(5):
        cv.ln([(480 + k * 26, 1250), (476 + k * 26, 1160)], INK, 12)
        cv.ell(476 + k * 26, 1150, 13, 16, (150, 92, 60) if k % 2 else (196, 120, 66), outline=INK, width=4)
    for k in range(3):
        cv.rr(680 + k * 42, 1100, 712 + k * 42, 1250, 12, (120, 150, 160), outline=INK, width=6)
    # ground: wet street with reflections
    vgrad(cv, -400, 1540, 1480, 2210, (52, 52, 66), (24, 24, 34))
    cv.rect(-400, 1524, 1480, 1552, (120, 116, 108))
    for x, col in ((180, (74, 54, 40)), (700, (54, 44, 70)), (900, (76, 64, 44)), (420, (42, 44, 56))):
        cv.rr(x - 14, 1620, x + 14, 1980, 10, col)
    # distant crowd silhouettes
    for k in range(9):
        x0 = 40 + k * 122
        if 240 < x0 < 840:
            continue
        cv.ell(x0, 1390, 30, 34, (48, 46, 58), outline=INK, width=4)
        cv.rr(x0 - 34, 1424, x0 + 34, 1540, 18, (48, 46, 58), outline=INK, width=4)


def draw_street(cv):
    # daytime shophouse alley
    vgrad(cv, -400, -400, 1480, 1000, (150, 164, 170), (200, 198, 186))
    cloud(cv, 190, 220, 0.9, (206, 208, 206))
    cloud(cv, 820, 150, 0.7, (210, 210, 206))
    # power pole + wires
    cv.ln([(70, 180), (70, 1420)], (70, 62, 54), 22)
    cv.rr(16, 240, 126, 256, 4, (70, 62, 54), outline=INK, width=5)
    cv.rr(26, 300, 116, 312, 4, (70, 62, 54), outline=INK, width=5)
    cv.arc(70, 420, 620, 120, 188, 352, INK, 4)
    cv.arc(70, 470, 640, 150, 188, 352, INK, 4)
    # row shophouses
    hs = [((172, 164, 150), (92, 78, 68)), ((156, 160, 156), (84, 84, 80)),
          ((186, 176, 152), (98, 80, 66)), ((160, 162, 154), (86, 78, 70))]
    for i, x0 in enumerate((-120, 200, 520, 840)):
        col, roof = hs[i]
        cv.rr(x0, 540, x0 + 340, 1200, 6, col, outline=INK, width=9)
        cv.pg([(x0 - 20, 544), (x0 + 170, 420), (x0 + 360, 544)], roof)
        cv.ln([(x0 - 20, 544), (x0 + 170, 420), (x0 + 360, 544)], INK, 9)
        cv.rr(x0 + 30, 620, x0 + 150, 760, 8, (104, 122, 132), outline=INK, width=7)
        cv.rr(x0 + 190, 620, x0 + 310, 760, 8, (104, 122, 132), outline=INK, width=7)
        cv.ln([(x0 + 90, 612), (x0 + 90, 768)], INK, 7)
        cv.ln([(x0 + 250, 612), (x0 + 250, 768)], INK, 7)
        cv.rr(x0 + 50, 820, x0 + 290, 900, 6, (208, 200, 182), outline=INK, width=6)
        for k in range(3):
            cv.ln([(x0 + 76 + k * 74, 836), (x0 + 76 + k * 74, 884)], (96, 90, 84), 8)
        cv.rr(x0 + 34, 960, x0 + 306, 1200, 8, (98, 94, 88), outline=INK, width=8)
        for k in range(9):
            cv.rect(x0 + 44 + k * 29, 972, x0 + 50 + k * 29, 1194, (74, 70, 66))
    # awning over cart (striped, muted)
    for k in range(6):
        cv.pie(748 + k * 58, 840, 806 + k * 58, 1000, 180, 360, (156, 74, 64) if k % 2 == 0 else (206, 198, 182))
    cv.rr(742, 860, 1070, 990, 8, (156, 88, 76), outline=INK, width=8)
    cv.ln([(752, 862), (752, 960)], INK, 5)
    cv.ln([(1060, 862), (1060, 960)], INK, 5)
    cv.ln([(748, 990), (748, 1560)], INK, 14)
    cv.ln([(1064, 990), (1064, 1560)], INK, 14)
    # glass cart with orange bottles
    cv.rr(770, 1150, 1050, 1420, 14, (150, 156, 160), outline=INK, width=9)
    cv.rect(786, 1166, 1034, 1300, (176, 190, 192))
    for k in range(4):
        cv.rr(798 + k * 58, 1180, 838 + k * 58, 1296, 12, (208, 150, 86), outline=INK, width=5)
        cv.rr(810 + k * 58, 1160, 826 + k * 58, 1184, 5, (150, 100, 60), outline=INK, width=4)
    cv.rr(770, 1310, 1050, 1330, 6, (120, 126, 130), outline=INK, width=6)
    cv.ell(910, 1380, 84, 22, (66, 66, 72), outline=INK, width=7)
    cv.ell(910, 1372, 70, 16, (196, 156, 82), outline=INK, width=5)
    # fence + gate on the left
    for k in range(9):
        cv.rr(20 + k * 48, 1150, 48 + k * 48, 1400, 10, (206, 202, 190), outline=INK, width=6)
    cv.rr(0, 1180, 460, 1206, 6, (190, 186, 174), outline=INK, width=5)
    cv.rr(0, 1330, 460, 1356, 6, (190, 186, 174), outline=INK, width=5)
    # tree right edge
    cv.rr(1064, 1000, 1100, 1400, 8, (92, 72, 56), outline=INK, width=7)
    for dx, dy, r in ((-40, -80, 80), (50, -110, 90), (110, -50, 76), (-10, -30, 86)):
        cv.ell(1080 + dx, 1000 + dy, r, r, (98, 128, 92), outline=INK, width=7)
    # sidewalk, road, foreground
    cv.rect(-400, 1400, 1480, 1600, (158, 154, 144))
    cv.rect(-400, 1400, 1480, 1416, (92, 86, 78))
    for x in range(-400, 1500, 190):
        cv.rect(x, 1416, x + 5, 1600, (136, 132, 122))
    cv.rect(-400, 1600, 1480, 1760, (96, 100, 106))
    for x in range(-380, 1500, 230):
        cv.rr(x, 1672, x + 120, 1690, 6, (206, 200, 180))
    vgrad(cv, -400, 1760, 1480, 2210, (126, 122, 114), (96, 92, 86))
    cv.rect(-400, 1746, 1480, 1772, (72, 68, 62))
    # crates on the left foreground
    cv.rr(40, 1540, 200, 1700, 10, (150, 126, 92), outline=INK, width=8)
    for j in range(3):
        cv.ln([(52, 1580 + j * 38), (188, 1580 + j * 38)], (96, 78, 56), 5)
    for k in range(3):
        cv.ell(86 + k * 44, 1532, 24, 18, (190, 140, 70), outline=INK, width=5)


# ---------------- props ----------------
def draw_story_prop(cv, name, x, y, ang=0.0, s=1.0):
    if name == "bag":
        cv.rr(x - 62 * s, y - 128 * s, x + 62 * s, y - 4 * s, 12 * s, (196, 186, 162), outline=INK, width=7)
        cv.ln([(x - 38 * s, y - 128 * s), (x - 20 * s, y - 172 * s), (x + 20 * s, y - 172 * s), (x + 38 * s, y - 128 * s)],
              INK, 9 * s)
        cv.ell(x - 30 * s, y - 124 * s, 18 * s, 20 * s, (170, 82, 74), outline=INK, width=5)
        cv.ell(x + 8 * s, y - 126 * s, 18 * s, 22 * s, (192, 160, 84), outline=INK, width=5)
        cv.ell(x + 40 * s, y - 122 * s, 16 * s, 20 * s, (104, 132, 86), outline=INK, width=5)
    elif name == "phone":
        cv.rr(x - 44 * s, y - 144 * s, x + 44 * s, y - 4 * s, 12 * s, (42, 44, 52), outline=INK, width=7)
        cv.rr(x - 34 * s, y - 132 * s, x + 34 * s, y - 18 * s, 6 * s, (138, 168, 184), outline=INK, width=4)
        cv.rr(x - 14 * s, y - 10 * s, x + 14 * s, y - 6 * s, 3 * s, (110, 112, 120))
    elif name == "pot":
        cv.rr(x - 84 * s, y - 114 * s, x + 84 * s, y - 8 * s, 14 * s, (150, 152, 158), outline=INK, width=8)
        cv.rr(x - 98 * s, y - 132 * s, x + 98 * s, y - 100 * s, 10 * s, (176, 178, 184), outline=INK, width=8)
        cv.ell(x, y - 148 * s, 18 * s, 10 * s, (96, 96, 102), outline=INK, width=4)
        for k in (-1, 1):
            cv.ln([(x + k * 84 * s, y - 84 * s), (x + k * 118 * s, y - 84 * s)], INK, 13 * s)
            cv.ln([(x + k * 84 * s, y - 84 * s), (x + k * 118 * s, y - 84 * s)], (120, 122, 128), 6 * s)
    elif name == "money":
        cv.rr(x - 66 * s, y - 78 * s, x + 66 * s, y - 6 * s, 8 * s, (126, 152, 122), outline=INK, width=7)
        cv.rr(x - 54 * s, y - 66 * s, x + 54 * s, y - 18 * s, 5 * s, (166, 190, 160), outline=INK, width=4)
        cv.ell(x, y - 42 * s, 16 * s, 16 * s, (86, 112, 86), outline=INK, width=4)
        cv.rr(x - 40 * s, y - 144 * s, x + 24 * s, y - 84 * s, 8 * s, (144, 170, 140), outline=INK, width=7)
    elif name == "chili":
        for k in range(4):
            cv.ln([(x - 50 * s + k * 26 * s, y - 14 * s), (x + 10 * s + k * 26 * s, y - 54 * s)], INK, 22 * s)
            cv.ln([(x - 50 * s + k * 26 * s, y - 14 * s), (x + 10 * s + k * 26 * s, y - 54 * s)], (176, 62, 52), 12 * s)
            cv.ell(x + 14 * s + k * 26 * s, y - 58 * s, 8 * s, 8 * s, (86, 122, 74), outline=INK, width=4)
    elif name == "fish":
        bx, by = x, y - 42 * s
        poly(cv, [(bx + 46 * s, by - 8 * s), (bx + 88 * s, by - 34 * s), (bx + 88 * s, by + 22 * s)], (170, 104, 70), 6)
        cv.ell(bx, by, 62 * s, 40 * s, (190, 140, 88), outline=INK, width=8)
        cv.ell(bx - 32 * s, by - 8 * s, 9 * s, 9 * s, INK)
        cv.arc(bx - 8 * s, by + 6 * s, 13 * s, 9 * s, 20, 160, INK, 5)
    elif name == "box":
        cv.rr(x - 74 * s, y - 112 * s, x + 74 * s, y, 10 * s, (162, 140, 108), outline=INK, width=8)
        cv.rr(x - 84 * s, y - 122 * s, x + 84 * s, y - 96 * s, 8 * s, (186, 164, 128), outline=INK, width=8)
        cv.rect(x - 12 * s, y - 118 * s, x + 12 * s, y - 6 * s, (196, 176, 142))
    elif name == "banana":
        for off, col in ((-16, (170, 142, 60)), (0, (200, 170, 74)), (16, (184, 154, 66))):
            pts = []
            for i in range(9):
                t = i / 8
                pts.append((x - 34 * s + 68 * s * t, y - 20 * s + off * s - 46 * s * math.sin(math.pi * t)))
            cv.ln(pts, INK, 24 * s)
            cv.ln(pts, col, 14 * s)
