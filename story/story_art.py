"""Art for the Thai legend series "เล่าตำนาน".

Style: still-image comic panels — red round-head characters with dot eyes and
black gloves, green clothes, thick dark ink outlines, muted colors, moody lit
Thai night sets. One still illustration per scene (no character animation).
Everything is drawn with the same Canvas API as make_anim2d.py.
"""
import math

import make_anim2d as A

INK = (26, 24, 28)
INK_SOFT = (58, 54, 58)
HEAD = (188, 58, 48)
HEAD_SH = (138, 40, 36)
HEAD_HI = (218, 104, 84)
GREEN = (74, 122, 76)
GREEN_D = (50, 90, 58)
GREEN_LT = (98, 146, 94)
GREEN_DK = (56, 92, 66)
GLOVE = (24, 24, 26)
DARK = (32, 30, 34)
PALE = (236, 232, 222)

KIND = {
    "lung": {"s": 1.00, "shirt": GREEN, "shirt_d": GREEN_D, "pants": (62, 62, 70),
             "cloth": True, "stache": True},
    "yai": {"s": 0.92, "shirt": GREEN_DK, "shirt_d": (42, 72, 52), "pants": (60, 58, 66),
            "bun": "bun"},
    "dek": {"s": 0.72, "shirt": GREEN_LT, "shirt_d": GREEN, "pants": (60, 64, 78),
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


def cone(cv, x, y0, y1, w0, w1, col):
    """Light beam from a lamp at (x, y0) down to y1."""
    cv.pg([(x - w0, y0), (x + w0, y0), (x + w1, y1), (x - w1, y1)], col)


def bulb(cv, x, y, drop=110, s=1.0, lit=(255, 224, 146)):
    cv.ln([(x, y - drop), (x, y - 20 * s)], INK, 5 * s)
    cv.ell(x, y - drop, 12 * s, 8 * s, (40, 38, 40), outline=INK, width=4)
    cv.pg([(x - 28 * s, y + 4 * s), (x + 28 * s, y + 4 * s), (x + 12 * s, y - 24 * s), (x - 12 * s, y - 24 * s)],
          (52, 46, 44))
    cv.ln([(x - 28 * s, y + 4 * s), (x + 28 * s, y + 4 * s)], INK, 6 * s)
    cv.ell(x, y + 16 * s, 15 * s, 17 * s, lit, outline=(140, 112, 60), width=3 * s)


def moon(cv, x, y, r, col=(228, 222, 198), halo=(52, 56, 84)):
    cv.ell(x, y, r * 2.1, r * 2.1, halo)
    cv.ell(x, y, r, r, col, outline=(150, 146, 132), width=5)
    cv.ell(x - r * 0.3, y - r * 0.25, r * 0.22, r * 0.18, (204, 198, 176))
    cv.ell(x + r * 0.35, y + r * 0.2, r * 0.16, r * 0.14, (204, 198, 176))


def stars(cv, pts):
    for x, y, r in pts:
        cv.ell(x, y, r, r, (206, 204, 190))


def steam(cv, x, y, s=1.0, col=(210, 208, 204)):
    for k in range(3):
        px = x + (k - 1) * 30 * s
        cv.arc(px, y - 30 * s, 20 * s, 44 * s, 40, 230, col, 9 * s)
        cv.arc(px + 10 * s, y - 86 * s, 18 * s, 38 * s, 40, 230, col, 7 * s)


def cloud(cv, x, y, s=1.0, col=(214, 214, 210)):
    cv.ell(x, y, 80 * s, 34 * s, col)
    cv.ell(x - 56 * s, y + 10 * s, 52 * s, 26 * s, col)
    cv.ell(x + 62 * s, y + 10 * s, 56 * s, 28 * s, col)


def tuft(cv, x, y, s=1.0, col=(46, 62, 48)):
    for dx, h in ((-26, 44), (0, 62), (26, 40)):
        cv.ln([(x + dx * s, y), (x + dx * 1.3 * s, y - h * s)], INK, 9 * s)
        cv.ln([(x + dx * s, y), (x + dx * 1.3 * s, y - h * s)], col, 5 * s)


def _arm(cv, pts, s, sleeve, ink_w=46, fill_w=31):
    cv.ln(pts, INK, ink_w * s)
    cv.ln(pts, sleeve, fill_w * s)
    hx, hy = pts[-1]
    cv.ell(hx, hy, 22 * s, 22 * s, GLOVE, outline=INK, width=4)


# ---------------- red round-head, green-body characters ----------------
def draw_actor(cv, kind, cx, feet, jump=0.0, arms="down", eyes="normal", mouth="smile",
               look=(0, 2), mouth_open=0.5, sweat=False, hop=0.0):
    k = KIND[kind]
    s = k["s"]
    fy = feet - jump - hop
    shirt, shirt_d, pants = k["shirt"], k["shirt_d"], k["pants"]

    # ground shadow
    cv.ell(cx, feet + 14 * s, 126 * s, 22 * s, (22, 20, 26))

    # legs + shoes
    for sx in (-1, 1):
        cv.rr(cx + sx * 42 * s - 24 * s, fy - 178 * s, cx + sx * 42 * s + 24 * s, fy - 16 * s, 14 * s,
              pants, outline=INK, width=6)
        cv.ell(cx + sx * 48 * s, fy - 12 * s, 44 * s, 21 * s, (32, 32, 36), outline=INK, width=5)

    # pigtails / bun behind head
    if k.get("bun") == "pigtails":
        for side in (-1, 1):
            cv.ell(cx + side * 80 * s, fy - 566 * s, 31 * s, 34 * s, (56, 50, 48), outline=INK, width=7)
    if k.get("bun") == "bun":
        cv.ell(cx + 4 * s, fy - 606 * s, 42 * s, 38 * s, (168, 162, 154), outline=INK, width=7)
        cv.arc(cx + 4 * s, fy - 592 * s, 30 * s, 24 * s, 200, 340, (206, 200, 190), 5 * s)

    # torso
    cv.rr(cx - 98 * s, fy - 410 * s, cx + 98 * s, fy - 132 * s, 42 * s, shirt, outline=INK, width=8)
    cv.arc(cx - 92 * s, fy - 290 * s, 26 * s, 108 * s, 110, 250, shirt_d, 12 * s)
    cv.arc(cx + 92 * s, fy - 290 * s, 26 * s, 108 * s, -70, 70, shirt_d, 12 * s)
    # collar
    cv.ln([(cx - 40 * s, fy - 404 * s), (cx, fy - 372 * s), (cx + 40 * s, fy - 404 * s)], INK, 6 * s)

    if k.get("cloth"):
        # pha khao ma (checkered waist cloth) wrapped round the waist with a hanging flap
        cv.rr(cx - 102 * s, fy - 252 * s, cx + 102 * s, fy - 176 * s, 12 * s, (152, 120, 84), outline=INK, width=7)
        for i in range(5):
            cv.ln([(cx - 94 * s + i * 44 * s, fy - 246 * s), (cx - 94 * s + i * 44 * s, fy - 182 * s)], (96, 74, 52), 7 * s)
        for j in range(2):
            cv.ln([(cx - 98 * s, fy - 232 * s + j * 36 * s), (cx + 98 * s, fy - 232 * s + j * 36 * s)], (96, 74, 52), 7 * s)
        cv.rr(cx + 62 * s, fy - 246 * s, cx + 112 * s, fy - 120 * s, 8 * s, (162, 130, 92), outline=INK, width=6)
        cv.ln([(cx + 76 * s, fy - 226 * s), (cx + 76 * s, fy - 140 * s)], (96, 74, 52), 6 * s)
        cv.ln([(cx + 96 * s, fy - 226 * s), (cx + 96 * s, fy - 140 * s)], (96, 74, 52), 6 * s)
    if kind == "dek":
        cv.arc(cx, fy - 404 * s, 46 * s, 24 * s, 0, 180, INK, 6 * s)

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

    # neck + red round head
    hy = fy - 512 * s
    hx = cx
    cv.rr(cx - 27 * s, hy + 56 * s, cx + 27 * s, fy - 394 * s, 10 * s, HEAD_SH, outline=INK, width=5)
    cv.ell(hx, hy, 98 * s, 102 * s, HEAD, outline=INK, width=9)
    cv.arc(hx, hy, 84 * s, 88 * s, 35, 140, HEAD_SH, 8 * s)
    cv.arc(hx, hy, 66 * s, 70 * s, 205, 250, HEAD_HI, 10 * s)
    if k.get("bun") == "bun":
        cv.arc(hx, hy - 78 * s, 70 * s, 46 * s, 200, 340, (168, 162, 154), 12 * s)
    if k.get("bun") == "pigtails":
        for side in (-1, 1):
            cv.ell(hx + side * 88 * s, hy - 34 * s, 14 * s, 14 * s, (196, 120, 104), outline=INK, width=4)

    # eyes
    lx, ly = look[0] * 0.9 * s, look[1] * 0.9 * s
    for side in (-1, 1):
        ex, ey = hx + side * 36 * s, hy - 8 * s
        if eyes == "closed":
            cv.arc(ex, ey + 4 * s, 21 * s, 13 * s, 200, 340, INK, 6 * s)
        elif eyes == "wide":
            cv.ell(ex, ey, 23 * s, 26 * s, (255, 250, 240), outline=INK, width=6)
            cv.ell(ex + lx, ey + ly, 9 * s, 11 * s, INK)
        elif eyes == "pout":
            cv.ell(ex + lx, ey + ly, 11 * s, 13 * s, INK)
            cv.ln([(ex - side * 22 * s, ey - 40 * s), (ex + side * 18 * s, ey - 26 * s)], INK, 8 * s)
        else:
            cv.ell(ex + lx, ey + ly, 11 * s, 13 * s, INK)
    if eyes in ("normal", "pout"):
        # brows: worried when scared, flat otherwise
        for side in (-1, 1):
            yb = hy - 44 * s
            cv.ln([(hx + side * 24 * s, yb), (hx + side * 50 * s, yb - (8 if sweat else 0) * s)], INK, 7 * s)

    # moustache (lung)
    if k.get("stache"):
        cv.ln([(hx - 34 * s, hy + 26 * s), (hx - 12 * s, hy + 32 * s)], INK, 9 * s)
        cv.ln([(hx + 34 * s, hy + 26 * s), (hx + 12 * s, hy + 32 * s)], INK, 9 * s)

    # mouth
    my = hy + 46 * s
    if mouth == "laugh":
        cv.pie(hx - 30 * s, my - 18 * s, hx + 30 * s, my + 26 * s, 0, 180, (74, 34, 34))
        cv.ln([(hx - 30 * s, my + 4 * s), (hx + 30 * s, my + 4 * s)], INK, 6 * s)
        cv.arc(hx, my - 4 * s, 30 * s, 24 * s, 0, 180, INK, 6 * s)
    elif mouth == "grin":
        cv.pie(hx - 28 * s, my - 16 * s, hx + 28 * s, my + 14 * s, 0, 180, (250, 248, 240))
        cv.arc(hx, my - 8 * s, 28 * s, 22 * s, 0, 180, INK, 6 * s)
        cv.ln([(hx - 28 * s, my), (hx + 28 * s, my)], INK, 6 * s)
    elif mouth == "shock":
        cv.ell(hx, my + 2 * s, 15 * s, 19 * s, (74, 34, 34), outline=INK, width=5)
    elif mouth == "talk":
        cv.ell(hx, my, 13 * s, 7 * s + 15 * s * mouth_open, (74, 34, 34), outline=INK, width=5)
    elif mouth == "open":
        cv.ell(hx, my, 12 * s, 14 * s, (74, 34, 34), outline=INK, width=5)
    elif mouth == "pout":
        cv.arc(hx, my + 14 * s, 20 * s, 12 * s, 200, 340, INK, 6 * s)
    elif mouth == "smile":
        cv.arc(hx, my - 12 * s, 21 * s, 15 * s, 25, 155, INK, 6 * s)
    else:
        cv.ln([(hx - 15 * s, my), (hx + 15 * s, my)], INK, 6 * s)
    if sweat:
        cv.ell(hx + 98 * s, hy - 54 * s, 11 * s, 17 * s, (154, 194, 214), outline=INK, width=4)


def draw_lung(cv, cx, feet, **kw):
    draw_actor(cv, "lung", cx, feet, **kw)


def draw_yai(cv, cx, feet, **kw):
    draw_actor(cv, "yai", cx, feet, **kw)


def draw_dek(cv, cx, feet, **kw):
    draw_actor(cv, "dek", cx, feet, **kw)


# ---------------- sets ----------------
def draw_house(cv):
    # dark old wooden house interior at night (hanging bulb + cone of light)
    vgrad(cv, -400, -400, 1480, 1420, (46, 50, 58), (86, 82, 74))
    # wall cracks
    for pts in ([(60, 500), (96, 620), (70, 720), (104, 840)], [(1020, 380), (980, 520), (1010, 610)],
                [(300, 980), (340, 1080), (310, 1160)], [(860, 1040), (820, 1120)]):
        cv.ln(pts, (52, 48, 48), 5)
    # wall planks
    for x in range(-400, 1500, 180):
        cv.rect(x, -400, x + 5, 1400, (58, 56, 56))
    # moonlight window (left)
    cv.rr(70, 380, 400, 900, 12, (32, 44, 66), outline=INK, width=9)
    cv.ell(320, 500, 40, 40, (222, 216, 190), outline=INK, width=5)
    cv.ln([(235, 390), (235, 892)], INK, 8)
    cv.ln([(80, 640), (392, 640)], INK, 8)
    cv.rr(52, 358, 418, 382, 6, (104, 88, 70), outline=INK, width=5)
    cv.pg([(70, 390), (150, 390), (126, 892), (70, 892)], (84, 86, 98))
    cv.pg([(400, 390), (330, 390), (352, 892), (400, 892)], (84, 86, 98))
    cv.ln([(70, 390), (150, 390), (126, 892), (70, 892)], INK, 6)
    cv.ln([(400, 390), (330, 390), (352, 892), (400, 892)], INK, 6)
    # wall shelf with jars
    cv.rr(470, 520, 840, 542, 6, (104, 84, 60), outline=INK, width=7)
    for x0, h0, col in ((500, 86, (140, 106, 72)), (580, 66, (108, 124, 106)), (660, 92, (150, 114, 82)),
                        (750, 70, (118, 110, 126))):
        cv.rr(x0, 520 - h0, x0 + 58, 520, 8, col, outline=INK, width=6)
    # cloth hanging
    cv.rr(880, 860, 1010, 888, 6, (98, 88, 76), outline=INK, width=6)
    cv.ln([(896, 888), (902, 1090)], INK, 8)
    cv.ln([(994, 888), (988, 1090)], INK, 8)
    cv.pg([(892, 888), (1000, 888), (988, 1090), (902, 1090)], (96, 104, 92))
    cv.ln([(892, 888), (1000, 888), (988, 1090), (902, 1090)], INK, 7)
    # old metal cabinet (right)
    cv.rr(760, 980, 1090, 1520, 14, (118, 124, 122), outline=INK, width=9)
    cv.rr(790, 1010, 1060, 1230, 10, (132, 138, 134), outline=INK, width=6)
    cv.rr(790, 1262, 1060, 1490, 10, (132, 138, 134), outline=INK, width=6)
    cv.rr(1044, 1110, 1064, 1180, 8, (60, 60, 64), outline=INK, width=5)
    # floor
    cv.rect(-400, 1420, 1480, 2210, (78, 62, 48))
    for x in range(-400, 1500, 190):
        cv.rect(x, 1420, x + 6, 2210, (58, 44, 34))
    for y in (1620, 1860):
        cv.rect(-400, y, 1480, y + 5, (58, 44, 34))
    cv.rect(-400, 1404, 1480, 1428, (40, 34, 30))
    # hanging bulb + cone of light + pool on floor
    cone(cv, 540, 250, 1800, 36, 330, (102, 98, 88))
    bulb(cv, 540, 230, drop=160, s=1.2)
    cv.ell(540, 1760, 360, 66, (112, 98, 76))


def draw_village(cv):
    # old Thai village at night under the moon
    vgrad(cv, -400, -400, 1480, 1320, (18, 24, 46), (56, 52, 82))
    stars(cv, ((150, 200, 5), (300, 120, 4), (430, 260, 5), (640, 150, 4), (940, 220, 5), (1020, 60, 4), (760, 80, 3)))
    moon(cv, 820, 290, 72)
    # distant treeline
    for k in range(9):
        x0 = -60 + k * 150
        cv.ell(x0, 900, 110, 84, (26, 36, 44))
        cv.rect(x0 - 8, 900, x0 + 8, 1100, (26, 36, 44))
    # stilt houses
    for i, (x0, roof) in enumerate(((20, (96, 62, 52)), (420, (74, 84, 80)), (830, (92, 66, 54)))):
        top = 700 if i == 1 else 760
        # stilts
        for sx in (x0 + 30, x0 + 130, x0 + 230, x0 + 300):
            cv.ln([(sx, top + 220), (sx, 1300)], INK, 16)
            cv.ln([(sx, top + 220), (sx, 1300)], (78, 62, 48), 8)
        # house body
        cv.rr(x0, top + 40, x0 + 330, top + 220, 6, (112, 94, 72), outline=INK, width=9)
        for p in range(1, 5):
            cv.ln([(x0 + p * 66, top + 46), (x0 + p * 66, top + 216)], (88, 72, 56), 5)
        # roof
        cv.pg([(x0 - 34, top + 44), (x0 + 165, top - 110), (x0 + 364, top + 44)], roof)
        cv.ln([(x0 - 34, top + 44), (x0 + 165, top - 110), (x0 + 364, top + 44)], INK, 9)
        cv.ln([(x0 + 165, top - 110), (x0 + 165, top + 44)], (70, 56, 44), 5)
        # lit window + door
        cv.rr(x0 + 50, top + 90, x0 + 140, top + 180, 6, (204, 166, 94), outline=INK, width=7)
        cv.ln([(x0 + 95, top + 90), (x0 + 95, top + 180)], (120, 92, 52), 5)
        cv.ln([(x0 + 50, top + 135), (x0 + 140, top + 135)], (120, 92, 52), 5)
        cv.rr(x0 + 210, top + 96, x0 + 292, top + 220, 6, (58, 44, 36), outline=INK, width=7)
        # ladder
        cv.ln([(x0 + 360, top + 220), (x0 + 410, 1400)], INK, 12)
        cv.ln([(x0 + 310, top + 220), (x0 + 346, 1400)], INK, 12)
        for r in range(4):
            cv.ln([(x0 + 356 - r * 8, top + 320 + r * 90), (x0 + 312 + r * 8, top + 320 + r * 90)], (96, 78, 58), 7)
    # ground + dirt road
    vgrad(cv, -400, 1280, 1480, 2210, (64, 56, 50), (32, 30, 36))
    cv.pg([(430, 1320), (610, 1320), (960, 2210), (60, 2210)], (88, 76, 60))
    cv.ln([(430, 1320), (60, 2210)], (56, 48, 40), 6)
    cv.ln([(610, 1320), (960, 2210)], (56, 48, 40), 6)
    # fence left
    for k in range(4):
        x0 = 40 + k * 78
        cv.rr(x0, 1180, x0 + 20, 1430, 6, (84, 66, 48), outline=INK, width=6)
    cv.ln([(30, 1250), (340, 1250)], INK, 12)
    cv.ln([(30, 1250), (340, 1250)], (96, 76, 56), 5)
    cv.ln([(30, 1340), (330, 1340)], INK, 12)
    cv.ln([(30, 1340), (330, 1340)], (96, 76, 56), 5)
    # lantern post + hanging lanterns
    cv.ln([(1000, 760), (1000, 1360)], INK, 18)
    cv.ln([(1000, 760), (1000, 1360)], (74, 60, 46), 9)
    cv.ln([(860, 790), (1000, 790)], INK, 14)
    cv.ln([(860, 790), (1000, 790)], (74, 60, 46), 7)
    for lx in (880, 950):
        cv.ln([(lx, 792), (lx, 840)], INK, 5)
        cv.ell(lx, 872, 26, 34, (250, 212, 128), outline=(140, 108, 56), width=4)
        cv.pie(lx - 26, 830, lx + 26, 886, 180, 360, (140, 108, 56))
    cone(cv, 915, 880, 1720, 36, 270, (86, 78, 62))
    cv.ell(760, 1740, 400, 70, (104, 90, 68))
    # foreground grass
    for x0 in (120, 260, 880, 980):
        tuft(cv, x0, 1700 if x0 < 500 else 1640, 1.0)


def draw_temple(cv):
    # abandoned temple at night: ordination hall, chedi, banyan tree
    vgrad(cv, -400, -400, 1480, 1360, (14, 20, 38), (44, 42, 66))
    stars(cv, ((120, 160, 5), (360, 90, 4), (520, 220, 5), (720, 120, 4), (980, 180, 5), (1040, 300, 4)))
    moon(cv, 190, 280, 62)
    # far mist
    cv.rect(-400, 1160, 1480, 1240, (52, 56, 68))
    # chedi (right)
    cx = 790
    cv.rr(cx - 150, 1240, cx + 150, 1330, 8, (120, 112, 96), outline=INK, width=8)
    cv.rr(cx - 120, 1140, cx + 120, 1250, 8, (142, 132, 110), outline=INK, width=8)
    cv.ell(cx, 1060, 116, 96, (152, 140, 114), outline=INK, width=9)
    cv.arc(cx, 1060, 96, 76, 200, 340, (110, 100, 84), 10)
    cv.rr(cx - 40, 900, cx + 40, 980, 10, (146, 134, 110), outline=INK, width=8)
    poly(cv, [(cx - 40, 904), (cx, 720), (cx + 40, 904)], (136, 126, 104), 8)
    cv.ln([(cx, 720), (cx, 660)], INK, 10)
    cv.ell(cx, 660, 14, 14, (198, 172, 96), outline=INK, width=4)
    # banyan tree (far right)
    cv.ln([(1010, 1320), (1000, 900), (1040, 620)], INK, 62)
    cv.ln([(1010, 1320), (1000, 900), (1040, 620)], (58, 50, 44), 46)
    for dx, dy, rx, ry in ((-120, 520, 170, 110), (30, 450, 190, 120), (150, 540, 150, 100), (-40, 600, 160, 90)):
        cv.ell(1020 + dx, dy - 60, rx, ry, (26, 46, 40), outline=INK, width=8)
    for k, (lx, ly) in enumerate(((900, 560), (980, 660), (1060, 600))):
        cv.ln([(lx, ly - 60), (lx, ly)], INK, 5)
        cv.ell(lx, ly + 26, 20, 26, (248, 208, 126), outline=(138, 106, 54), width=4)
    # ordination hall (left)
    hx0, hy0 = -120, 800
    cv.rr(hx0 - 20, 1310, hx0 + 640, 1420, 8, (100, 96, 90), outline=INK, width=9)
    cv.rr(hx0 + 30, 900, hx0 + 570, 1320, 4, (150, 140, 122), outline=INK, width=9)
    # columns
    for i in range(5):
        x0 = hx0 + 46 + i * 122
        cv.rr(x0, 900, x0 + 44, 1310, 8, (168, 156, 132), outline=INK, width=7)
        cv.rr(x0 - 8, 900, x0 + 52, 928, 6, (130, 120, 100), outline=INK, width=6)
    # door
    cv.rr(hx0 + 210, 980, hx0 + 400, 1310, 8, (60, 44, 36), outline=INK, width=8)
    cv.ln([(hx0 + 305, 980), (hx0 + 305, 1310)], (40, 28, 24), 8)
    for gx, gy in ((hx0 + 270, 1080), (hx0 + 340, 1080), (hx0 + 270, 1200), (hx0 + 340, 1200)):
        cv.ell(gx, gy, 12, 12, (188, 160, 84), outline=INK, width=4)
    # tiered roof
    poly(cv, [(hx0 - 60, 900), (hx0 + 250, 560), (hx0 + 610, 900)], (86, 56, 46), 9)
    poly(cv, [(hx0 + 30, 760), (hx0 + 250, 470), (hx0 + 500, 760)], (100, 66, 52), 9)
    cv.ln([(hx0 + 250, 470), (hx0 + 250, 390)], INK, 12)
    cv.ln([(hx0 - 60, 900), (hx0 + 250, 560), (hx0 + 610, 900)], INK, 9)
    cv.ln([(hx0 + 30, 760), (hx0 + 250, 470), (hx0 + 500, 760)], INK, 9)
    # low wall + stone floor
    vgrad(cv, -400, 1380, 1480, 2210, (70, 70, 74), (34, 34, 42))
    for x in range(-380, 1480, 230):
        cv.rect(x, 1380, x + 6, 2210, (50, 50, 58))
    for y in (1560, 1780, 2000):
        cv.rect(-400, y, 1480, y + 6, (50, 50, 58))
    cv.rr(-40, 1330, 700, 1410, 6, (116, 110, 100), outline=INK, width=8)
    # candle glow + cone
    cone(cv, 560, 520, 1760, 38, 290, (68, 66, 64))
    cv.ell(560, 1740, 340, 62, (92, 88, 76))


def draw_forest(cv):
    # dense forest at night, moon shafts, mist and fireflies
    vgrad(cv, -400, -400, 1480, 1420, (14, 32, 36), (40, 58, 48))
    moon(cv, 250, 250, 58)
    # light shafts
    for k in range(4):
        x0 = 250 + k * 60
        cv.pg([(x0, 260), (x0 + 34, 260), (x0 + 240 + k * 70, 1500), (x0 + 40 + k * 70, 1500)], (52, 74, 60))
    # far trunks
    for x0 in (60, 390, 620, 900, 1060):
        cv.ln([(x0, 120), (x0 + 14, 1400)], INK, 46)
        cv.ln([(x0, 120), (x0 + 14, 1400)], (30, 40, 38), 34)
    # canopy
    for dx, dy, rx, ry in ((-40, 40, 300, 160), (330, 20, 280, 150), (700, 50, 320, 170), (1080, 30, 280, 160)):
        cv.ell(dx, dy, rx, ry, (20, 40, 34), outline=INK, width=8)
    # mid trunks with branches
    cv.ln([(160, 300), (150, 1420)], INK, 66)
    cv.ln([(160, 300), (150, 1420)], (46, 42, 40), 48)
    cv.ln([(170, 520), (330, 420)], INK, 28)
    cv.ln([(930, 260), (950, 1440)], INK, 74)
    cv.ln([(930, 260), (950, 1440)], (50, 44, 42), 54)
    cv.ln([(940, 500), (760, 400)], INK, 30)
    # mist bands
    for y, x0, x1 in ((900, -200, 760), (1020, 300, 1400), (1180, -200, 1080), (1300, 200, 1400)):
        cv.rr(x0, y, x1, y + 54, 26, (74, 94, 82))
    # ground + path
    vgrad(cv, -400, 1380, 1480, 2210, (44, 46, 40), (22, 24, 26))
    cv.pg([(470, 1400), (610, 1400), (900, 2210), (140, 2210)], (86, 74, 58))
    cv.ln([(470, 1400), (140, 2210)], (48, 42, 36), 7)
    cv.ln([(610, 1400), (900, 2210)], (48, 42, 36), 7)
    # ferns / bushes foreground
    for x0, y0, s in ((80, 1720, 1.2), (1000, 1700, 1.1), (240, 1660, 0.8)):
        for dx, h in ((-50, 90), (-16, 130), (18, 120), (52, 84)):
            cv.ln([(x0, y0), (x0 + dx * s, y0 - h * s)], INK, 14)
            cv.ln([(x0, y0), (x0 + dx * s, y0 - h * s)], (42, 72, 52), 8)
    # fireflies
    for x, y in ((360, 800), (560, 980), (760, 760), (880, 1120), (420, 1200), (680, 1320)):
        cv.ell(x, y, 16, 16, (72, 82, 50))
        cv.ell(x, y, 7, 7, (238, 224, 132))


def draw_river(cv):
    # riverside at night: moon, river, wooden pier, long-tail boat, floating lights
    vgrad(cv, -400, -400, 1480, 1240, (14, 22, 44), (50, 50, 80))
    stars(cv, ((120, 180, 5), (330, 110, 4), (470, 250, 5), (600, 130, 4), (900, 200, 5), (1030, 90, 4)))
    moon(cv, 700, 340, 78)
    # far bank
    cv.rect(-400, 1130, 1480, 1250, (30, 36, 48))
    for k in range(7):
        x0 = -40 + k * 170
        cv.ell(x0, 1110, 96, 66, (24, 30, 42))
    for x0 in (380, 470):
        cv.rr(x0, 1040, x0 + 110, 1130, 6, (38, 36, 42), outline=INK, width=6)
        cv.pg([(x0 - 14, 1044), (x0 + 55, 960), (x0 + 124, 1044)], (48, 40, 42))
        cv.rect(x0 + 36, 1074, x0 + 62, 1106, (196, 160, 90))
    # water
    vgrad(cv, -400, 1240, 1480, 1790, (30, 42, 66), (14, 24, 42))
    for y, x0, x1 in ((1290, 620, 780), (1340, 640, 760), (1400, 600, 800), (1460, 650, 750), (1530, 610, 790), (1610, 660, 740)):
        cv.rr(x0, y, x1, y + 14, 7, (176, 174, 154))
    for y, x0, x1 in ((1330, 120, 420), (1440, 480, 700), (1560, 80, 360), (1660, 380, 620), (1700, 820, 1100)):
        cv.rr(x0, y, x1, y + 10, 5, (56, 68, 96))
    # floating lights (krathong)
    for x, y in ((250, 1500), (560, 1400), (850, 1560), (420, 1680)):
        cv.ell(x, y, 44, 16, (60, 44, 30))
        cv.ell(x, y - 22, 18, 22, (248, 212, 132), outline=(140, 108, 56), width=4)
        cv.ell(x, y + 8, 70, 14, (94, 84, 52))
    # wooden pier (right side)
    poly(cv, [(640, 1700), (1180, 1620), (1180, 1720), (640, 1800)], (112, 88, 62), 9)
    for k in range(5):
        x0 = 700 + k * 96
        cv.ln([(x0, 1690 - k * 14), (x0, 1820 - k * 14)], (84, 64, 46), 6)
    for k in range(4):
        x0 = 680 + k * 130
        cv.ln([(x0, 1740), (x0 - 10, 2000)], INK, 22)
        cv.ln([(x0, 1740), (x0 - 10, 2000)], (88, 68, 48), 12)
    # long-tail boat (left, moored)
    pts = [(60, 1600), (520, 1560), (640, 1440), (660, 1500), (560, 1660), (120, 1700)]
    poly(cv, pts, (98, 74, 52), 10)
    cv.ln([(90, 1630), (540, 1590)], (66, 48, 34), 8)
    cv.ln([(640, 1440), (700, 1720)], INK, 20)
    cv.ln([(640, 1440), (700, 1720)], (70, 70, 74), 10)
    cv.rr(250, 1480, 420, 1560, 8, (60, 56, 56), outline=INK, width=7)
    cv.ell(330, 1470, 54, 30, (120, 100, 70), outline=INK, width=7)
    # bank / ground bottom
    vgrad(cv, -400, 1760, 1480, 2210, (70, 62, 52), (36, 34, 38))
    cv.rr(-400, 1746, 1480, 1780, 14, (92, 80, 62))
    for x0 in (60, 160, 980, 1040):
        tuft(cv, x0, 1860, 1.1)
    # moon cone on the ground
    cone(cv, 400, 700, 1800, 40, 280, (64, 62, 62))
    cv.ell(400, 1800, 340, 60, (88, 82, 68))


def draw_market(cv):
    # old Thai night market: wooden shop stalls, red cloth roof, hanging bulbs, wet street
    vgrad(cv, -400, -400, 1480, 1560, (20, 22, 42), (58, 44, 66))
    for k in range(4):
        x0 = 780 + k * 34
        cv.pg([(x0, 220), (x0 + 16, 220), (x0 + 130 + k * 30, 780), (x0 + 46 + k * 30, 780)], (64, 40, 94))
    # far buildings with lit windows
    for x0, h0, col in ((-120, 300, (30, 32, 50)), (160, 380, (36, 36, 56)), (420, 330, (30, 32, 50)),
                        (700, 420, (34, 32, 52)), (960, 350, (32, 34, 54))):
        cv.rr(x0, 780 - h0, x0 + 250, 780, 6, col, outline=INK, width=7)
        for k in range(3):
            for j in range(3):
                if (k + j + int(x0)) % 3:
                    cv.rect(x0 + 30 + k * 66, 780 - h0 + 40 + j * 70, x0 + 74 + k * 66,
                            780 - h0 + 96 + j * 70, (172, 152, 102))
    # shophouse row with awnings
    for i, x0 in enumerate((-140, 200, 540, 880)):
        cv.rr(x0, 760, x0 + 340, 1480, 6, (64, 64, 76), outline=INK, width=9)
        cv.rr(x0 + 20, 1330, x0 + 140, 1480, 4, (108, 102, 88), outline=INK, width=7)
        cv.rr(x0 + 190, 1330, x0 + 310, 1480, 4, (108, 102, 88), outline=INK, width=7)
        c1 = ((146, 78, 68), (72, 98, 136), (146, 116, 74))[i % 3]
        for k in range(5):
            cv.pie(x0 - 6 + k * 72, 700, x0 + 66 + k * 72, 880, 180, 360, c1 if k % 2 == 0 else (184, 178, 162))
        cv.rr(x0 - 10, 790, x0 + 350, 822, 6, c1, outline=INK, width=6)
        cv.rr(x0 + 40, 860, x0 + 300, 1030, 10, (98, 90, 72), outline=INK, width=7)
        cv.rect(x0 + 54, 874, x0 + 286, 1016, (56, 50, 42))
    # bulb string
    pts = [(-120, 480), (160, 570), (460, 580), (760, 540), (1180, 580)]
    cv.ln(pts, INK, 6)
    for bx, by in ((20, 528), (180, 568), (340, 578), (500, 578), (660, 560), (820, 546), (980, 552), (1140, 570)):
        cv.ln([(bx, by), (bx, by + 34)], INK, 4)
        cv.ell(bx, by + 46, 14, 17, (254, 218, 140), outline=(130, 104, 56), width=3)
    # wooden food stall with red cloth roof (center-right)
    sx0 = 560
    for px in (sx0 + 20, sx0 + 300):
        cv.ln([(px, 960), (px, 1560)], INK, 22)
        cv.ln([(px, 960), (px, 1560)], (96, 74, 52), 12)
    poly(cv, [(sx0 - 60, 980), (sx0 + 160, 800), (sx0 + 380, 980)], (148, 70, 58), 10)
    cv.ln([(sx0 + 160, 800), (sx0 + 160, 980)], (108, 50, 44), 7)
    cv.ln([(sx0 - 60, 980), (sx0 + 380, 980)], INK, 10)
    cv.rr(sx0 - 30, 1090, sx0 + 350, 1130, 8, (146, 142, 132), outline=INK, width=9)
    cv.rr(sx0 + 10, 1130, sx0 + 310, 1370, 10, (108, 86, 62), outline=INK, width=9)
    for p in range(1, 4):
        cv.ln([(sx0 + 10 + p * 75, 1136), (sx0 + 10 + p * 75, 1364)], (80, 62, 44), 6)
    # trays of snacks
    cv.rr(sx0 + 20, 1050, sx0 + 150, 1094, 8, (72, 72, 78), outline=INK, width=6)
    cv.rr(sx0 + 180, 1050, sx0 + 320, 1094, 8, (72, 72, 78), outline=INK, width=6)
    for k in range(4):
        cv.ell(sx0 + 54 + k * 26, 1046, 11, 9, (176, 88, 66))
        cv.ell(sx0 + 210 + k * 27, 1046, 11, 9, (206, 170, 92))
    # hanging stall bulb + cone
    cv.ln([(sx0 + 160, 980), (sx0 + 160, 1030)], INK, 5)
    cv.ell(sx0 + 160, 1054, 20, 24, (252, 220, 140), outline=(140, 108, 56), width=4)
    cone(cv, sx0 + 160, 1060, 1800, 30, 250, (86, 80, 64))
    # grill cart (left)
    cv.ln([(80, 1240), (80, 1560)], INK, 14)
    cv.ln([(420, 1240), (420, 1560)], INK, 14)
    for k in range(5):
        cv.pie(60 + k * 76, 1060, 136 + k * 76, 1250, 180, 360, (168, 168, 160) if k % 2 else (118, 130, 138))
    cv.rr(50, 1230, 450, 1270, 8, (134, 130, 122), outline=INK, width=8)
    cv.rr(90, 1300, 430, 1430, 14, (68, 68, 74), outline=INK, width=9)
    cv.rr(110, 1400, 410, 1436, 8, (212, 116, 52), outline=INK, width=6)
    for k in range(4):
        cv.ell(150 + k * 70, 1400, 22, 12, (244, 158, 62))
        steam(cv, 150 + k * 70, 1300, 0.5, col=(188, 186, 182))
    # wet street with reflections
    vgrad(cv, -400, 1540, 1480, 2210, (50, 50, 64), (22, 22, 32))
    cv.rect(-400, 1524, 1480, 1552, (120, 116, 108))
    for x, col in ((180, (74, 54, 40)), (700, (54, 44, 70)), (900, (76, 64, 44)), (420, (42, 44, 56))):
        cv.rr(x - 14, 1620, x + 14, 1980, 10, col)
    for k in range(9):
        x0 = 40 + k * 122
        if 240 < x0 < 840:
            continue
        cv.ell(x0, 1390, 30, 34, (46, 44, 56), outline=INK, width=4)
        cv.rr(x0 - 34, 1424, x0 + 34, 1540, 18, (46, 44, 56), outline=INK, width=4)


# ---------------- props ----------------
def draw_story_prop(cv, name, x, y, ang=0.0, s=1.0):
    if name == "lamp":
        # old oil lantern
        cv.ell(x, y - 6, 70 * s, 16 * s, (30, 28, 32))
        cv.rr(x - 46 * s, y - 96 * s, x + 46 * s, y - 12 * s, 12 * s, (86, 96, 98), outline=INK, width=8)
        cv.rr(x - 56 * s, y - 120 * s, x + 56 * s, y - 86 * s, 8 * s, (108, 118, 120), outline=INK, width=8)
        cv.ell(x, y - 58 * s, 24 * s, 30 * s, (250, 214, 130), outline=(140, 108, 56), width=5)
        cv.arc(x, y - 140 * s, 46 * s, 60 * s, 200, 340, INK, 8 * s)
    elif name == "jar":
        cv.ell(x, y - 122 * s, 66 * s, 80 * s, (132, 94, 68), outline=INK, width=9)
        cv.rr(x - 48 * s, y - 244 * s, x + 48 * s, y - 196 * s, 10 * s, (112, 78, 56), outline=INK, width=8)
        cv.arc(x - 6 * s, y - 130 * s, 40 * s, 56 * s, 120, 240, (96, 66, 46), 10 * s)
        cv.ell(x, y - 248 * s, 54 * s, 14 * s, (44, 36, 32), outline=INK, width=6)
    elif name == "basket":
        cv.pie(x - 96 * s, y - 170 * s, x + 96 * s, y + 40 * s, 0, 180, (152, 118, 74))
        cv.rr(x - 96 * s, y - 170 * s, x + 96 * s, y - 140 * s, 10 * s, (176, 140, 92), outline=INK, width=8)
        cv.arc(x, y - 170 * s, 96 * s, 170 * s, 0, 180, INK, 9 * s)
        for k in range(-2, 3):
            cv.ln([(x + k * 30 * s, y - 140 * s), (x + k * 22 * s, y - 10 * s)], (100, 76, 48), 6 * s)
        cv.ell(x - 22 * s, y - 168 * s, 26 * s, 20 * s, (108, 142, 82), outline=INK, width=5)
        cv.ell(x + 24 * s, y - 166 * s, 24 * s, 19 * s, (176, 88, 70), outline=INK, width=5)
    elif name == "bell":
        cv.pie(x - 84 * s, y - 220 * s, x + 84 * s, y - 10 * s, 180, 360, (156, 136, 84))
        cv.rr(x - 84 * s, y - 60 * s, x + 84 * s, y - 14 * s, 10 * s, (138, 120, 74), outline=INK, width=8)
        cv.arc(x, y - 120 * s, 84 * s, 110 * s, 180, 360, INK, 9 * s)
        cv.ln([(x, y - 220 * s), (x, y - 268 * s)], INK, 12 * s)
        cv.ell(x, y - 276 * s, 18 * s, 18 * s, (156, 136, 84), outline=INK, width=6)
        cv.ell(x, y - 30 * s, 20 * s, 16 * s, (80, 68, 42), outline=INK, width=6)
    elif name == "garland":
        cv.arc(x, y - 44 * s, 74 * s, 80 * s, 0, 180, INK, 26 * s)
        for k in range(9):
            t = k / 8
            ang = math.pi * t
            gx = x - 74 * s * math.cos(ang)
            gy = y - 44 * s + 80 * s * math.sin(ang)
            col = (196, 146, 92) if k % 2 else (168, 74, 66)
            cv.ell(gx, gy, 15 * s, 15 * s, col, outline=INK, width=4)
            if k % 3 == 1:
                cv.ell(gx, gy - 18 * s, 10 * s, 10 * s, (224, 212, 190), outline=INK, width=3)
    elif name == "amulet":
        cv.pg([(x - 54 * s, y - 150 * s), (x + 54 * s, y - 150 * s), (x, y - 8 * s)], (168, 138, 82))
        cv.ln([(x - 54 * s, y - 150 * s), (x + 54 * s, y - 150 * s), (x, y - 8 * s), (x - 54 * s, y - 150 * s)], INK, 8 * s)
        cv.ell(x, y - 106 * s, 24 * s, 28 * s, (206, 170, 96), outline=INK, width=5)
        cv.ln([(x, y - 150 * s), (x, y - 208 * s)], INK, 8 * s)
        cv.arc(x, y - 236 * s, 28 * s, 34 * s, 180, 360, (146, 92, 66), 7 * s)
    elif name == "rope":
        for k in range(3):
            cv.ell(x + k * 8 * s, y - 40 * s - k * 26 * s, 84 * s, 28 * s, (186, 156, 104), outline=INK, width=8)
        cv.ln([(x + 74 * s, y - 22 * s), (x + 136 * s, y - 14 * s)], INK, 16 * s)
        cv.ln([(x + 74 * s, y - 22 * s), (x + 136 * s, y - 14 * s)], (166, 136, 88), 9 * s)
    else:
        cv.ell(x, y - 6, 50 * s, 12 * s, (30, 28, 32))
