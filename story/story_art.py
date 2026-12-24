"""Art for the Thai comedy story series "บ้านนี้มีเรื่อง" (Mom, Lulu, Ben).

Adds one new character (Mom) and three new sets (kitchen, market, street) plus a few
props, all drawn with the same Canvas API as make_anim2d.py.
"""
import math

import make_anim2d as A

SKIN = A.SKIN
SKIN_D = A.SKIN_D
HAIR = A.HAIR
FLOOR = A.FLOOR
WOOD = A.WOOD
WOOD_D = A.WOOD_D
WOOD_L = A.WOOD_L
WALL = A.WALL

M_TOP = (166, 96, 200)
M_TOPD = (124, 64, 158)
M_APRON = (252, 240, 216)
M_APROND = (214, 194, 160)
M_HAIR = (78, 50, 40)
M_HAIRD = (56, 34, 26)
SLIP = (250, 150, 170)


# ---------------- Mom: bun hair, purple blouse, apron ----------------
def draw_mom(cv, cx, feet, jump=0.0, arms="hip", eyes="normal", mouth="smile",
             look=(0, 0), mouth_open=0.5, sweat=False, lean=0.0, hop=0.0):
    fy = feet - jump - hop
    hx = cx + lean
    # slippers + legs
    for sx in (-1, 1):
        cv.rr(cx + sx * 42 - 20, fy - 120, cx + sx * 42 + 20, fy - 60, 14, SKIN, outline=SKIN_D, width=4)
        cv.ell(cx + sx * 46, fy - 12, 44, 22, SLIP, outline=(206, 104, 128), width=4)
    # legs
    cv.rr(cx - 66, fy - 200, cx - 22, fy - 110, 16, SKIN, outline=SKIN_D, width=4)
    cv.rr(cx + 22, fy - 200, cx + 66, fy - 110, 16, SKIN, outline=SKIN_D, width=4)
    # skirt
    cv.rr(cx - 104, fy - 262, cx + 104, fy - 168, 20, M_TOPD, outline=(100, 50, 132), width=5)
    # blouse
    cv.rr(cx - 100, fy - 420, cx + 100, fy - 230, 44, M_TOP, outline=M_TOPD, width=5)
    # apron
    cv.rr(cx - 62, fy - 380, cx + 62, fy - 176, 20, M_APRON, outline=M_APROND, width=4)
    cv.arc(cx, fy - 360, 30, 22, 0, 180, M_APROND, 5)
    cv.rr(cx - 30, fy - 250, cx + 30, fy - 222, 8, M_APROND, outline=M_APROND, width=3)
    # arms
    if arms == "up":
        for sx in (-1, 1):
            cv.ln([(cx + sx * 86, fy - 392), (cx + sx * 148, fy - 520)], M_TOP, 38)
            cv.ell(cx + sx * 152, fy - 540, 29, 29, SKIN, outline=SKIN_D, width=4)
    elif arms == "hip":
        for sx in (-1, 1):
            cv.ln([(cx + sx * 90, fy - 392), (cx + sx * 136, fy - 300), (cx + sx * 88, fy - 258)], M_TOP, 38)
            cv.ell(cx + sx * 84, fy - 254, 27, 27, SKIN, outline=SKIN_D, width=4)
    elif arms == "point":
        cv.ln([(cx + 86, fy - 392), (cx + 150, fy - 350), (cx + 214, fy - 366)], M_TOP, 38)
        cv.ell(cx + 228, fy - 368, 29, 29, SKIN, outline=SKIN_D, width=4)
        cv.ln([(cx - 90, fy - 392), (cx - 118, fy - 268)], M_TOP, 36)
        cv.ell(cx - 122, fy - 246, 27, 27, SKIN, outline=SKIN_D, width=4)
    else:
        for sx in (-1, 1):
            cv.ln([(cx + sx * 92, fy - 388), (cx + sx * 122, fy - 250)], M_TOP, 36)
            cv.ell(cx + sx * 126, fy - 228, 27, 27, SKIN, outline=SKIN_D, width=4)
    # head
    hy = fy - 500
    cv.ell(hx, hy - 96, 46, 40, M_HAIR, outline=M_HAIRD, width=4)          # bun
    cv.ell(hx, hy - 20, 112, 100, M_HAIR)                                   # hair back
    cv.ell(hx - 112, hy + 20, 20, 30, M_HAIR)                               # side hair
    cv.ell(hx + 112, hy + 20, 20, 30, M_HAIR)
    cv.ell(hx - 92, hy + 80, 12, 12, (255, 214, 100), outline=(200, 150, 40), width=3)   # earrings
    cv.ell(hx + 92, hy + 80, 12, 12, (255, 214, 100), outline=(200, 150, 40), width=3)
    cv.ell(hx, hy + 16, 90, 86, SKIN)
    cv.ell(hx, hy - 44, 98, 44, M_HAIR)                                     # bangs
    cv.ell(hx - 56, hy - 22, 32, 30, M_HAIR)
    cv.ell(hx + 56, hy - 22, 32, 30, M_HAIR)
    lx, ly = look
    if eyes == "closed":
        cv.arc(hx - 38, hy + 16, 24, 16, 200, 340, HAIR, 8)
        cv.arc(hx + 38, hy + 16, 24, 16, 200, 340, HAIR, 8)
    elif eyes == "wide":
        for sx in (-1, 1):
            ex, ey = hx + sx * 38, hy + 8
            cv.ell(ex, ey, 28, 32, (255, 255, 255), outline=HAIR, width=6)
            cv.ell(ex + lx, ey + ly, 10, 12, (40, 32, 28))
    elif eyes == "pout":
        for sx in (-1, 1):
            ex, ey = hx + sx * 38, hy + 10
            cv.ell(ex, ey, 22, 25, (255, 255, 255), outline=HAIR, width=5)
            cv.ell(ex + lx, ey + ly, 12, 14, (45, 36, 30))
            cv.ln([(ex - sx * 24, ey - 40), (ex + sx * 22, ey - 26)], HAIR, 9)
    else:
        for sx in (-1, 1):
            ex, ey = hx + sx * 38, hy + 10
            cv.ell(ex, ey, 22, 25, (255, 255, 255), outline=HAIR, width=5)
            cv.ell(ex + lx, ey + ly, 12, 14, (45, 36, 30))
            cv.ell(ex + lx - 4, ey + ly - 5, 4, 4, (255, 255, 255))
    cv.ell(hx - 62, hy + 44, 16, 11, (255, 170, 160))
    cv.ell(hx + 62, hy + 44, 16, 11, (255, 170, 160))
    my = hy + 56
    if mouth == "laugh":
        cv.pie(hx - 48, my - 26, hx + 48, my + 40, 0, 180, (110, 40, 36))
        cv.pie(hx - 34, my - 26, hx + 34, my + 8, 0, 180, (255, 255, 255))
    elif mouth == "shock":
        cv.ell(hx, my + 4, 26, 34, (105, 38, 36), outline=(70, 26, 26), width=5)
    elif mouth == "talk":
        o = mouth_open
        cv.ell(hx, my + 4, 26, 12 + 22 * o, (105, 38, 36), outline=(70, 26, 26), width=5)
        cv.ell(hx, my + 12 + 10 * o, 12, 5 + 7 * o, (232, 110, 110))
    elif mouth == "pout":
        cv.arc(hx, my + 18, 26, 20, 200, 340, (120, 50, 40), 8)
    else:
        cv.arc(hx, my - 8, 32, 24, 20, 160, (120, 50, 40), 8)
    if sweat:
        cv.ell(hx + 106, hy - 40, 12, 19, (160, 216, 244), outline=(92, 162, 208), width=4)


# ---------------- sets ----------------
def draw_kitchen(cv):
    wall = (255, 240, 214)
    cv.rect(-400, -400, 1480, 1700, wall)
    # tile band
    for i in range(-3, 10):
        cv.rect(i * 140, 300, i * 140 + 4, 900, (240, 224, 194))
    for j in range(5):
        cv.rect(-400, 300 + j * 120, 1480, 304 + j * 120, (240, 224, 194))
    # window (left)
    cv.rr(70, 150, 430, 520, 18, (255, 252, 245), outline=WOOD_D, width=6)
    cv.rr(92, 172, 408, 498, 10, (176, 224, 242))
    cv.rect(242, 172, 258, 498, (255, 252, 245))
    cv.rect(92, 330, 408, 344, (255, 252, 245))
    cv.ell(360, 230, 34, 34, (255, 238, 150))
    cv.rr(56, 140, 110, 530, 16, (250, 176, 130))
    cv.rr(392, 140, 446, 530, 16, (250, 176, 130))
    # upper cabinets (right)
    cv.rr(610, 110, 1040, 400, 16, WOOD, outline=WOOD_D, width=6)
    cv.rect(820, 120, 828, 390, WOOD_D)
    cv.ell(800, 260, 11, 11, (255, 240, 200), outline=WOOD_D, width=3)
    cv.ell(850, 260, 11, 11, (255, 240, 200), outline=WOOD_D, width=3)
    # hanging utensils
    cv.ln([(520, 170), (520, 250)], (150, 150, 156), 8)
    cv.ell(520, 276, 26, 34, (200, 204, 210), outline=(140, 144, 150), width=4)
    cv.ln([(570, 170), (570, 260)], (150, 150, 156), 8)
    cv.ell(570, 300, 30, 42, (190, 194, 200), outline=(140, 144, 150), width=4)
    # counter + lower cabinets
    cv.rr(-60, 1272, 1080, 1712, 8, WOOD, outline=WOOD_D, width=6)
    cv.rr(-60, 1250, 1080, 1304, 14, WOOD_L, outline=WOOD_D, width=6)
    for i in range(4):
        x0 = 40 + i * 252
        cv.rr(x0, 1330, x0 + 220, 1462, 16, (228, 176, 114), outline=WOOD_D, width=4)
        cv.ell(x0 + 110, 1396, 14, 14, (255, 236, 190), outline=WOOD_D, width=3)
        cv.rr(x0, 1500, x0 + 220, 1694, 10, (228, 176, 114), outline=WOOD_D, width=4)
        cv.ell(x0 + 20, 1560, 11, 11, (255, 236, 190), outline=WOOD_D, width=3)
    # stove + pot (left on counter)
    cv.rr(150, 1300, 400, 1330, 8, (70, 74, 84))
    cv.rr(170, 1160, 380, 1300, 16, (198, 202, 210), outline=(130, 134, 142), width=5)
    cv.rr(150, 1140, 400, 1176, 12, (222, 226, 232), outline=(130, 134, 142), width=5)
    cv.ell(275, 1124, 22, 12, (150, 154, 162))
    # steam
    for k in range(3):
        cv.ell(240 + k * 36, 1090 - (k % 2) * 20, 14, 26, (255, 255, 255))
    # fridge (right edge)
    cv.rr(880, 640, 1090, 1290, 18, (220, 236, 240), outline=(150, 180, 190), width=6)
    cv.rect(880, 920, 1090, 934, (150, 180, 190))
    cv.rr(896, 760, 916, 880, 8, (150, 180, 190))
    cv.rr(896, 980, 916, 1100, 8, (150, 180, 190))
    # floor
    cv.rect(-400, 1700, 1480, 2210, (226, 210, 190))
    cv.rect(-400, 1688, 1480, 1714, (168, 122, 70))
    for x in range(-400, 1500, 140):
        cv.rect(x, 1714, x + 5, 2210, (208, 192, 172))
    for y in (1790, 1880, 1980):
        cv.rect(-400, y, 1480, y + 6, (208, 192, 172))
    # rug
    cv.rr(200, 1810, 880, 1910, 34, (250, 170, 150))
    cv.rr(230, 1830, 850, 1890, 22, (255, 214, 200))


def draw_market(cv):
    # sky + far buildings
    cv.rect(-400, -400, 1480, 900, (180, 226, 246))
    for cx0, w0, h0, col in ((60, 200, 300, (250, 226, 196)), (300, 170, 380, (236, 214, 190)),
                             (620, 230, 260, (252, 232, 204)), (880, 180, 340, (240, 218, 192))):
        cv.rr(cx0, 900 - h0, cx0 + w0, 900, 10, col, outline=(196, 170, 140), width=5)
        for k in range(2):
            cv.rr(cx0 + 24 + k * 70, 900 - h0 + 40, cx0 + 70 + k * 70, 900 - h0 + 110, 8, (170, 214, 232))
    cv.ell(200, 150, 70, 70, (255, 236, 140))
    # stalls: awnings + posts + crates
    awn = [((230, 90, 80), (255, 250, 240)), ((80, 150, 220), (255, 250, 240)), ((250, 190, 70), (255, 250, 240))]
    for i in range(3):
        x0 = 40 + i * 340
        c1, c2 = awn[i]
        cv.ln([(x0 + 30, 760), (x0 + 30, 1560)], (150, 110, 70), 16)
        cv.ln([(x0 + 300, 760), (x0 + 300, 1560)], (150, 110, 70), 16)
        cv.rr(x0 + 10, 730, x0 + 320, 790, 10, (170, 120, 80), outline=(120, 84, 52), width=5)
        for k in range(5):
            cv.pie(x0 + 4 + k * 64, 560, x0 + 68 + k * 64, 760, 180, 360, c1 if k % 2 == 0 else c2)
        cv.rr(x0 + 10, 740, x0 + 320, 780, 8, c1)
        # table + crates of goods
        cv.rr(x0 + 20, 1240, x0 + 310, 1290, 10, (200, 154, 100), outline=(140, 98, 56), width=5)
        cv.ln([(x0 + 60, 1290), (x0 + 60, 1560)], (140, 98, 56), 12)
        cv.ln([(x0 + 270, 1290), (x0 + 270, 1560)], (140, 98, 56), 12)
        for k in range(4):
            for j in range(2):
                cx0, cy0 = x0 + 62 + k * 58, 1222 - j * 26
                colr = [(240, 90, 80), (250, 200, 70), (120, 190, 90), (250, 140, 60)][(i + k) % 4]
                cv.ell(cx0, cy0, 21, 19, colr, outline=(140, 70, 50), width=3)
        # basket basket
        cv.rr(x0 + 90, 1330, x0 + 240, 1540, 20, (224, 190, 130), outline=(160, 120, 70), width=5)
        for j in range(4):
            cv.ln([(x0 + 100, 1380 + j * 44), (x0 + 230, 1380 + j * 44)], (160, 120, 70), 4)
        cv.ell(x0 + 120, 1340, 22, 18, (250, 150, 70), outline=(160, 90, 40), width=3)
        cv.ell(x0 + 170, 1336, 22, 18, (250, 200, 90), outline=(160, 120, 40), width=3)
        cv.ell(x0 + 215, 1344, 22, 18, (130, 196, 100), outline=(70, 130, 60), width=3)
    # ground
    cv.rect(-400, 1550, 1480, 2210, (206, 196, 184))
    cv.rect(-400, 1550, 1480, 1700, (188, 178, 166))
    cv.rr(-400, 1684, 1480, 1716, 6, (150, 142, 132))
    for y in (1790, 1870, 1960):
        cv.rect(-400, y, 1480, y + 6, (190, 180, 168))
    # hanging signs / bags on posts
    for x0 in (60, 720):
        cv.ln([(x0, 800), (x0, 860)], (110, 80, 50), 6)
        cv.rr(x0 - 44, 860, x0 + 44, 940, 10, (250, 230, 180), outline=(160, 120, 70), width=4)
        cv.rr(x0 - 26, 882, x0 + 26, 896, 5, (220, 90, 70))


def draw_street(cv):
    # morning sky
    cv.rect(-400, -400, 1480, 980, (176, 222, 246))
    cv.ell(880, 200, 84, 84, (255, 236, 140), outline=(250, 210, 90), width=6)
    for cx0, cy0, s in ((220, 180, 1.0), (560, 110, 0.8)):
        cv.ell(cx0, cy0, 80 * s, 38 * s, (255, 255, 255))
        cv.ell(cx0 - 56 * s, cy0 + 12 * s, 52 * s, 28 * s, (255, 255, 255))
        cv.ell(cx0 + 62 * s, cy0 + 12 * s, 56 * s, 30 * s, (255, 255, 255))
    # row houses
    hcols = [(252, 232, 200), (250, 214, 190), (232, 236, 210)]
    for i, x0 in enumerate((-60, 280, 620, 960)):
        col = hcols[i % 3]
        cv.rr(x0, 520, x0 + 320, 1200, 8, col, outline=(190, 160, 130), width=6)
        cv.pg([(x0 - 24, 524), (x0 + 160, 420), (x0 + 344, 524)], (206, 110, 86))
        for k in range(2):
            cv.rr(x0 + 44 + k * 130, 600, x0 + 130 + k * 130, 720, 8, (170, 214, 232), outline=(120, 150, 170), width=5)
            cv.rect(x0 + 87 + k * 130, 604, x0 + 94 + k * 130, 716, (255, 250, 240))
        cv.rr(x0 + 104, 900, x0 + 210, 1200, 10, (168, 116, 76), outline=(120, 80, 50), width=5)
        cv.ell(x0 + 190, 1060, 9, 9, (255, 220, 140))
    # tree (right)
    cv.rr(1010, 900, 1046, 1300, 8, (130, 90, 56))
    for dx, dy, r in ((-60, -80, 90), (40, -100, 100), (110, -50, 84), (-10, -30, 96)):
        cv.ell(1028 + dx, 900 + dy, r, r, (110, 190, 100), outline=(70, 140, 70), width=5)
    # fence
    for k in range(18):
        cv.rr(-40 + k * 66, 1160, 14 + k * 66, 1330, 8, (250, 246, 236), outline=(190, 180, 160), width=4)
    cv.rr(-40, 1180, 1140, 1206, 6, (240, 234, 222))
    cv.rr(-40, 1280, 1140, 1306, 6, (240, 234, 222))
    # sidewalk + road
    cv.rect(-400, 1330, 1480, 1560, (226, 220, 208))
    cv.rect(-400, 1340, 1480, 1352, (190, 182, 170))
    for x in range(-400, 1500, 180):
        cv.rect(x, 1352, x + 5, 1560, (204, 198, 186))
    cv.rect(-400, 1560, 1480, 1760, (110, 114, 122))
    for x in range(-380, 1500, 220):
        cv.rr(x, 1646, x + 120, 1666, 8, (246, 240, 220))
    cv.rect(-400, 1700, 1480, 2210, (226, 214, 196))
    cv.rect(-400, 1688, 1480, 1714, (168, 122, 70))


# ---------------- props ----------------
def draw_story_prop(cv, name, x, y, ang=0.0, s=1.0):
    if name == "bag":
        # shopping bag full of groceries
        cv.rr(x - 62 * s, y - 128 * s, x + 62 * s, y - 4 * s, 12 * s, (250, 240, 220), outline=(190, 170, 140), width=5)
        cv.ln([(x - 38 * s, y - 128 * s), (x - 20 * s, y - 170 * s), (x + 20 * s, y - 170 * s), (x + 38 * s, y - 128 * s)], (190, 170, 140), 8 * s)
        cv.ell(x - 30 * s, y - 124 * s, 18 * s, 20 * s, (240, 90, 80), outline=(170, 50, 50), width=4)
        cv.ell(x + 8 * s, y - 126 * s, 18 * s, 22 * s, (250, 200, 70), outline=(170, 130, 50), width=4)
        cv.ell(x + 40 * s, y - 122 * s, 16 * s, 20 * s, (120, 190, 100), outline=(70, 140, 70), width=4)
    elif name == "phone":
        cv.rr(x - 44 * s, y - 140 * s, x + 44 * s, y - 4 * s, 12 * s, (50, 54, 64), outline=(30, 32, 40), width=5)
        cv.rr(x - 34 * s, y - 128 * s, x + 34 * s, y - 16 * s, 6 * s, (150, 214, 240))
        cv.rr(x - 14 * s, y - 10 * s, x + 14 * s, y - 6 * s, 3 * s, (140, 144, 152))
    elif name == "pot":
        cv.rr(x - 80 * s, y - 110 * s, x + 80 * s, y - 8 * s, 14 * s, (198, 202, 210), outline=(130, 134, 142), width=5)
        cv.rr(x - 92 * s, y - 126 * s, x + 92 * s, y - 96 * s, 10 * s, (222, 226, 232), outline=(130, 134, 142), width=5)
        cv.ell(x, y - 140 * s, 18 * s, 10 * s, (150, 154, 162))
        for k in (-1, 1):
            cv.ln([(x + k * 80 * s, y - 80 * s), (x + k * 112 * s, y - 80 * s)], (130, 134, 142), 12 * s)
    elif name == "money":
        cv.rr(x - 66 * s, y - 76 * s, x + 66 * s, y - 6 * s, 8 * s, (150, 200, 150), outline=(90, 140, 90), width=5)
        cv.rr(x - 54 * s, y - 64 * s, x + 54 * s, y - 18 * s, 5 * s, (190, 230, 190), outline=(90, 140, 90), width=3)
        cv.ell(x, y - 41 * s, 16 * s, 16 * s, (110, 170, 110))
        cv.rr(x - 40 * s, y - 140 * s, x + 24 * s, y - 82 * s, 8 * s, (170, 214, 170), outline=(90, 140, 90), width=5)
    elif name == "chili":
        for k in range(4):
            cv.ln([(x - 50 * s + k * 26 * s, y - 14 * s), (x + 10 * s + k * 26 * s, y - 52 * s)], (224, 60, 50), 18 * s)
            cv.ell(x + 14 * s + k * 26 * s, y - 56 * s, 8 * s, 8 * s, (90, 160, 70))
    elif name == "fish":
        bx, by = x, y - 40 * s
        cv.pg([(bx + 46 * s, by - 8 * s), (bx + 86 * s, by - 34 * s), (bx + 86 * s, by + 20 * s)], (236, 110, 60))
        cv.ell(bx, by, 60 * s, 38 * s, (250, 150, 70), outline=(200, 100, 40), width=5)
        cv.ell(bx - 32 * s, by - 8 * s, 8 * s, 8 * s, (50, 40, 30))
        cv.arc(bx - 8 * s, by + 4 * s, 12 * s, 9 * s, 20, 160, (200, 100, 40), 4 * s)
    elif name == "box":
        cv.rr(x - 74 * s, y - 110 * s, x + 74 * s, y, 10 * s, (206, 168, 122), outline=WOOD_D, width=5)
        cv.rr(x - 82 * s, y - 118 * s, x + 82 * s, y - 96 * s, 8 * s, (228, 196, 152), outline=WOOD_D, width=5)
        cv.rect(x - 12 * s, y - 114 * s, x + 12 * s, y - 6 * s, (238, 212, 172))
    elif name == "banana":
        pts = []
        for i in range(9):
            t = i / 8
            pts.append((x - 64 * s + 128 * s * t, y - 16 * s - 84 * s * math.sin(math.pi * t)))
        cv.ln(pts, (214, 160, 40), 36 * s)
        cv.ln(pts, (255, 214, 70), 28 * s)
