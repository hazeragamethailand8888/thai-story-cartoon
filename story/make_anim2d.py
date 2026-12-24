"""2D code-drawn animation for "Mochi the Tiny Kitten" ep.1 (1080x1920, 30 fps, 17.5 s).

Every frame is drawn with Pillow (flat cartoon vector style), piped to ffmpeg, then the
existing English voice-over / music / SFX mix and EN+ZH subtitle PNGs are added.

Usage:
  python3 assets/make_anim2d.py --stills 1.2 5.2 8.6 12.8 15.6     # preview PNGs -> build/check2d/
  python3 assets/make_anim2d.py                                    # full render -> mp4
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw

W, H, FPS, DUR, SS = 1080, 1920, 30, 17.5, 2
BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
BUILD = os.path.join(ROOT, "build")
FF = subprocess.check_output(["python3", "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"]).decode().strip()

# ---------------- palette ----------------
HAIR = (43, 35, 32)
SKIN = (255, 214, 180)
SKIN_D = (230, 166, 128)
L_SHIRT = (255, 208, 63)
L_SHIRT_D = (230, 176, 30)
L_SHORTS = (59, 111, 212)
B_HOOD = (79, 174, 90)
B_HOOD_D = (58, 135, 69)
B_PANTS = (92, 102, 114)
B_SHOE = (74, 59, 51)
M_O = (246, 162, 59)
M_OD = (218, 128, 36)
M_W = (255, 246, 234)
M_PINK = (255, 157, 166)
M_EYE = (150, 190, 70)
WOOD = (222, 166, 102)
WOOD_D = (182, 121, 62)
WOOD_L = (238, 198, 146)
WALL = (247, 228, 196)
FLOOR = (232, 193, 146)

# ---------------- math helpers ----------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, t0, t1):
    return clamp((t - t0) / (t1 - t0))


def lerp(a, b, t):
    return a + (b - a) * t


def eio(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def eout(t):
    t = clamp(t)
    return 1 - (1 - t) ** 2


def ein(t):
    t = clamp(t)
    return t * t


def ease_out_back(t):
    t = clamp(t)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


# ---------------- camera-aware drawing canvas ----------------
class Canvas:
    def __init__(self, draw, zoom=1.0, cx=540, cy=960):
        self.d = draw
        self.z = zoom
        self.cx = cx
        self.cy = cy
        self.k = zoom * SS

    def X(self, x):
        return (x - self.cx) * self.k + W * SS / 2

    def Y(self, y):
        return (y - self.cy) * self.k + H * SS / 2

    def L(self, v):
        return v * self.k

    def pt(self, x, y):
        return (self.X(x), self.Y(y))

    def box(self, x0, y0, x1, y1):
        return [self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)]

    def rect(self, x0, y0, x1, y1, fill):
        self.d.rectangle(self.box(x0, y0, x1, y1), fill=fill)

    def ell(self, cx, cy, rx, ry, fill, outline=None, width=0):
        self.d.ellipse(self.box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=outline,
                       width=max(1, int(self.L(width))) if width else 0)

    def rr(self, x0, y0, x1, y1, r, fill, outline=None, width=0):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=self.L(r), fill=fill, outline=outline,
                                 width=max(1, int(self.L(width))) if width else 0)

    def pg(self, pts, fill):
        self.d.polygon([self.pt(x, y) for x, y in pts], fill=fill)

    def pie(self, x0, y0, x1, y1, a0, a1, fill):
        self.d.pieslice(self.box(x0, y0, x1, y1), a0, a1, fill=fill)

    def ln(self, pts, fill, width):
        w = max(1, int(self.L(width)))
        self.d.line([self.pt(x, y) for x, y in pts], fill=fill, width=w, joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.ell(x, y, width / 2, width / 2, fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, width):
        self.d.arc(self.box(cx - rx, cy - ry, cx + rx, cy + ry), a0, a1, fill=fill,
                   width=max(1, int(self.L(width))))

    def sparkle(self, x, y, r, fill=(255, 236, 140)):
        self.pg([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28),
                 (x, y + r), (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)], fill)
        self.ell(x, y, r * 0.22, r * 0.22, (255, 255, 255))


# ---------------- background ----------------
def draw_bg(cv):
    cv.rect(-400, -400, W + 400, 1700, WALL)
    # soft wall stripes
    for i in range(-2, 9):
        cv.rect(i * 160 - 40, -400, i * 160 + 20, 1270, (243, 220, 182))
    # window (right)
    cv.rr(820, 150, 1075, 650, 20, (255, 252, 245), outline=WOOD_D, width=6)
    cv.rr(842, 172, 1053, 628, 10, (186, 227, 242))
    cv.rect(940, 172, 956, 628, (255, 252, 245))
    cv.rect(842, 392, 1053, 408, (255, 252, 245))
    cv.ell(1005, 250, 40, 40, (255, 240, 170))          # sun in window
    # curtains
    cv.rr(808, 140, 862, 660, 18, (255, 176, 140))
    cv.rr(1032, 140, 1086, 660, 18, (255, 176, 140))
    # upper cabinet (left)
    cv.rr(40, 30, 480, 340, 16, WOOD, outline=WOOD_D, width=6)
    cv.rect(258, 40, 266, 330, WOOD_D)
    cv.ell(228, 180, 12, 12, (255, 240, 200), outline=WOOD_D, width=3)
    cv.ell(296, 180, 12, 12, (255, 240, 200), outline=WOOD_D, width=3)
    # shelf board + brackets
    cv.rr(70, 448, 510, 484, 12, WOOD, outline=WOOD_D, width=6)
    cv.pg([(100, 484), (150, 484), (100, 540)], WOOD_D)
    cv.pg([(480, 484), (430, 484), (480, 540)], WOOD_D)
    # jars on upper cabinet (decoration)
    cv.rr(110, 250, 190, 340, 14, (222, 234, 240), outline=(150, 190, 210), width=4)
    cv.rr(116, 232, 184, 258, 8, (236, 230, 220), outline=(200, 192, 180), width=4)
    cv.rr(380, 268, 452, 340, 12, (238, 206, 170), outline=WOOD_D, width=4)
    # counter
    cv.rr(-60, 1272, W + 60, 1712, 8, WOOD, outline=WOOD_D, width=6)
    cv.rr(-60, 1250, W + 60, 1304, 14, WOOD_L, outline=WOOD_D, width=6)
    for i in range(4):
        x0 = 40 + i * 252
        cv.rr(x0, 1330, x0 + 220, 1462, 16, (228, 176, 114), outline=WOOD_D, width=4)
        cv.ell(x0 + 110, 1396, 14, 14, (255, 236, 190), outline=WOOD_D, width=3)
        cv.rect(x0 - 16, 1470, x0 + 236, 1478, WOOD_D)
        cv.rr(x0, 1500, x0 + 220, 1694, 10, (228, 176, 114), outline=WOOD_D, width=4)
        cv.ell(x0 + 220, 1560, 11, 11, (255, 236, 190), outline=WOOD_D, width=3)
    # baseboard + floor
    cv.rect(-400, 1700, W + 400, 2210, FLOOR)
    cv.rect(-400, 1690, W + 400, 1716, (192, 134, 74))
    for y in (1760, 1830, 1905):
        cv.rect(-400, y, W + 400, y + 8, (214, 172, 124))
    # small rug
    cv.rr(150, 1800, 930, 1930, 40, (255, 196, 170))
    cv.rr(180, 1822, 900, 1908, 26, (255, 224, 206))


# ---------------- cookie jar ----------------
def draw_jar(cv, cx, bottom, s=1.0):
    h, w = 150 * s, 78 * s
    glass, hl = (205, 232, 244), (246, 252, 255)
    lid, lid_d = (236, 230, 220), (198, 190, 176)
    cv.rr(cx - w, bottom - h, cx + w, bottom, 30 * s, glass, outline=(150, 200, 222), width=5)
    ck, ch = (228, 166, 86), (88, 56, 32)
    for dx, dy in [(-36, -44), (4, -50), (40, -42), (-18, -84), (26, -88), (2, -116)]:
        cv.ell(cx + dx * s, bottom + dy * s, 26 * s, 24 * s, ck, outline=(186, 126, 58), width=3)
        for ox, oy in ((-9, -6), (6, 4), (-2, 9), (10, -8)):
            cv.ell(cx + (dx + ox) * s, bottom + (dy + oy) * s, 4 * s, 4 * s, ch)
    cv.rr(cx - w + 12 * s, bottom - h + 22 * s, cx - w + 26 * s, bottom - 34 * s, 7 * s, hl)
    cv.rr(cx - 64 * s, bottom - h - 30 * s, cx + 64 * s, bottom - h + 12 * s, 16 * s, lid, outline=lid_d, width=4)
    cv.rr(cx - 30 * s, bottom - h - 52 * s, cx + 30 * s, bottom - h - 24 * s, 12 * s, lid, outline=lid_d, width=4)


def draw_cookie(cv, x, y, r=26, rot=0.0):
    ck, ch = (228, 166, 86), (88, 56, 32)
    cv.ell(x, y, r, r * 0.94, ck, outline=(186, 126, 58), width=3)
    for ox, oy in ((-9, -6), (6, 4), (-2, 9), (10, -8), (-11, 6)):
        a = rot
        px = x + (ox * math.cos(a) - oy * math.sin(a)) * r / 26
        py = y + (ox * math.sin(a) + oy * math.cos(a)) * r / 26
        cv.ell(px, py, r * 0.16, r * 0.16, ch)


def draw_bulb(cv, x, y, s):
    if s <= 0.02:
        return
    cv.ell(x, y, 52 * s, 52 * s, (255, 232, 120), outline=(210, 160, 40), width=5)
    cv.rr(x - 20 * s, y + 44 * s, x + 20 * s, y + 74 * s, 8 * s, (190, 190, 196), outline=(130, 130, 138), width=4)
    for k in range(8):
        ar = math.radians(k * 45 + 22)
        r0, r1 = 70 * s, 96 * s
        cv.ln([(x + r0 * math.cos(ar), y + r0 * math.sin(ar)), (x + r1 * math.cos(ar), y + r1 * math.sin(ar))],
              (240, 190, 60), 10 * s)


# ---------------- Lulu ----------------
def draw_lulu(cv, cx, feet, jump=0.0, arms="down", carry_p=0.0, eyes="open", mouth="smile",
              look=(0, -8), mouth_open=0.5, head_dy=0.0):
    fy = feet - jump
    # pigtails + ties
    cv.ell(cx - 152, fy - 415, 44, 72, HAIR)
    cv.ell(cx + 152, fy - 415, 44, 72, HAIR)
    cv.ell(cx - 150, fy - 480, 22, 22, L_SHIRT_D)
    cv.ell(cx + 150, fy - 480, 22, 22, L_SHIRT_D)
    # legs + shoes
    cv.rr(cx - 58, fy - 104, cx - 16, fy - 8, 14, SKIN, outline=SKIN_D, width=3)
    cv.rr(cx + 16, fy - 104, cx + 58, fy - 8, 14, SKIN, outline=SKIN_D, width=3)
    cv.ell(cx - 44, fy - 8, 40, 21, (250, 247, 242), outline=(206, 200, 192), width=4)
    cv.ell(cx + 44, fy - 8, 40, 21, (250, 247, 242), outline=(206, 200, 192), width=4)
    # shorts
    cv.rr(cx - 94, fy - 212, cx + 94, fy - 86, 30, L_SHORTS, outline=(40, 80, 160), width=4)
    # shirt
    cv.rr(cx - 98, fy - 378, cx + 98, fy - 190, 44, L_SHIRT, outline=L_SHIRT_D, width=5)
    cv.ell(cx, fy - 372, 46, 22, SKIN, outline=SKIN_D, width=3)      # collar
    # arms
    if arms == "up":
        for sx in (-1, 1):
            cv.ln([(cx + sx * 86, fy - 348), (cx + sx * 150, fy - 552)], L_SHIRT, 38)
            cv.ell(cx + sx * 156, fy - 572, 30, 30, SKIN, outline=SKIN_D, width=4)
    elif arms in ("hold", "carry"):
        p = 1.0 if arms == "hold" else carry_p
        hx_ = lerp(152, 62, p)
        hy_ = lerp(-540, -172, p)
        for sx in (-1, 1):
            cv.ln([(cx + sx * 86, fy - 348), (cx + sx * hx_, fy + hy_)], L_SHIRT, 38)
            cv.ell(cx + sx * hx_, fy + hy_, 29, 29, SKIN, outline=SKIN_D, width=4)
    elif arms == "catch":
        for sx in (-1, 1):
            cv.ln([(cx + sx * 86, fy - 348), (cx + sx * 148, fy - 522)], L_SHIRT, 38)
            cv.ell(cx + sx * 150, fy - 544, 30, 30, SKIN, outline=SKIN_D, width=4)
    else:
        for sx in (-1, 1):
            cv.ln([(cx + sx * 92, fy - 335), (cx + sx * 112, fy - 195)], L_SHIRT, 36)
            cv.ell(cx + sx * 114, fy - 176, 27, 27, SKIN, outline=SKIN_D, width=4)
    # head
    hx, hy = cx, fy - 470 + head_dy
    cv.ell(hx, hy - 16, 130, 120, HAIR)
    cv.ell(hx, hy + 20, 102, 96, SKIN)
    cv.ell(hx, hy - 50, 124, 62, HAIR)
    cv.ell(hx - 60, hy - 26, 40, 34, HAIR)
    cv.ell(hx + 60, hy - 26, 40, 34, HAIR)
    lx, ly = look
    if eyes == "closed":
        cv.arc(hx - 40, hy + 24, 24, 16, 200, 340, HAIR, 8)
        cv.arc(hx + 40, hy + 24, 24, 16, 200, 340, HAIR, 8)
        cv.ell(hx - 64, hy + 44, 18, 12, (255, 175, 160))
        cv.ell(hx + 64, hy + 44, 18, 12, (255, 175, 160))
    else:
        for sx in (-1, 1):
            ex, ey = hx + sx * 40, hy + 14
            cv.ell(ex, ey, 26, 30, (255, 255, 255), outline=(70, 50, 40), width=4)
            cv.ell(ex + lx * 0.8, ey + ly * 0.7, 15, 17, (50, 38, 32))
            cv.ell(ex + lx * 0.8 - 5, ey + ly * 0.7 - 6, 5, 5, (255, 255, 255))
        if eyes == "pout":
            cv.ln([(hx - 64, hy - 16), (hx - 22, hy - 2)], HAIR, 8)
            cv.ln([(hx + 64, hy - 16), (hx + 22, hy - 2)], HAIR, 8)
        cv.ell(hx - 66, hy + 42, 18, 12, (255, 175, 160))
        cv.ell(hx + 66, hy + 42, 18, 12, (255, 175, 160))
    my = hy + 58
    if mouth == "smile":
        cv.arc(hx, my - 10, 30, 24, 20, 160, (120, 50, 40), 8)
    elif mouth == "pout":
        cv.arc(hx, my + 14, 22, 18, 200, 340, (120, 50, 40), 8)
    elif mouth == "open":
        cv.ell(hx, my + 2, 28, 24, (120, 45, 40), outline=(80, 30, 28), width=4)
        cv.ell(hx, my + 10, 14, 10, (230, 120, 120))
    elif mouth == "grin":
        cv.pie(hx - 44, my - 32, hx + 44, my + 26, 0, 180, (120, 45, 40))
        cv.pie(hx - 34, my - 26, hx + 34, my + 6, 0, 180, (255, 255, 255))
    elif mouth == "talk":
        o = mouth_open
        cv.ell(hx, my + 2, 26 * (0.62 + 0.38 * o), 22 * (0.35 + 0.65 * o), (120, 45, 40), outline=(80, 30, 28), width=4)
        cv.ell(hx, my + 6 + 8 * o, 12 * (0.5 + 0.5 * o), 8 * (0.4 + 0.6 * o), (230, 120, 120))


# ---------------- Ben ----------------
def draw_ben(cv, cx, feet, eyes="normal", mouth="smile", arms="down", bob=0.0, lean=0.0,
             mouth_open=0.5, sweat=False, look=(0, 0), head_dy=0.0, hop=0.0):
    fy = feet + bob - hop
    hx = cx + lean
    # legs + shoes
    cv.rr(cx - 98, fy - 244, cx - 14, fy - 10, 22, B_PANTS, outline=(70, 78, 88), width=4)
    cv.rr(cx + 14, fy - 244, cx + 98, fy - 10, 22, B_PANTS, outline=(70, 78, 88), width=4)
    cv.ell(cx - 62, fy - 8, 52, 24, B_SHOE)
    cv.ell(cx + 62, fy - 8, 52, 24, B_SHOE)
    # hood + body
    cv.ell(hx, fy - 574, 130, 52, B_HOOD_D)
    cv.rr(cx - 128, fy - 612, cx + 128, fy - 222, 56, B_HOOD, outline=B_HOOD_D, width=6)
    cv.rr(cx - 72, fy - 378, cx + 72, fy - 288, 26, B_HOOD_D)
    # arms
    if arms == "crossed":
        cv.ln([(cx - 122, fy - 548), (cx - 140, fy - 468), (cx + 10, fy - 448)], B_HOOD, 46)
        cv.ln([(cx + 122, fy - 548), (cx + 140, fy - 468), (cx - 10, fy - 488)], B_HOOD, 46)
        cv.ell(cx + 44, fy - 446, 30, 26, SKIN, outline=SKIN_D, width=4)
        cv.ell(cx - 44, fy - 488, 30, 26, SKIN, outline=SKIN_D, width=4)
    elif arms == "scratch":
        cv.ln([(hx - 116, fy - 540), (hx - 152, fy - 690), (hx - 100, fy - 770)], B_HOOD, 46)
        cv.ell(hx - 88, fy - 782, 31, 29, SKIN, outline=SKIN_D, width=4)
        cv.ln([(cx + 124, fy - 535), (cx + 148, fy - 288)], B_HOOD, 46)
        cv.ell(cx + 152, fy - 266, 29, 29, SKIN, outline=SKIN_D, width=4)
    elif arms == "down":
        for sx in (-1, 1):
            cv.ln([(cx + sx * 122, fy - 545), (cx + sx * 178, fy - 318)], B_HOOD, 46)
            cv.ell(cx + sx * 184, fy - 294, 29, 29, SKIN, outline=SKIN_D, width=4)
    # head
    hy = fy - 700 + head_dy
    cv.ell(hx, hy - 26, 120, 110, HAIR)
    cv.pg([(hx - 76, hy - 98), (hx - 40, hy - 158), (hx - 6, hy - 106)], HAIR)
    cv.pg([(hx - 22, hy - 110), (hx + 20, hy - 164), (hx + 48, hy - 102)], HAIR)
    cv.ell(hx - 104, hy + 12, 17, 23, SKIN, outline=SKIN_D, width=4)
    cv.ell(hx + 104, hy + 12, 17, 23, SKIN, outline=SKIN_D, width=4)
    cv.ell(hx, hy + 10, 100, 108, SKIN)
    cv.ell(hx, hy - 56, 114, 56, HAIR)
    cv.ell(hx - 62, hy - 28, 36, 34, HAIR)
    cv.ell(hx + 62, hy - 28, 36, 34, HAIR)
    lx, ly = look
    if eyes == "closed_laugh":
        cv.arc(hx - 42, hy + 14, 28, 20, 200, 340, HAIR, 9)
        cv.arc(hx + 42, hy + 14, 28, 20, 200, 340, HAIR, 9)
    elif eyes == "wide":
        for sx in (-1, 1):
            ex, ey = hx + sx * 42, hy + 8
            cv.ell(ex, ey, 40, 46, (255, 255, 255), outline=HAIR, width=6)
            cv.ell(ex + lx, ey + ly, 12, 13, (40, 32, 28))
            cv.ln([(ex - 34, ey - 52), (ex + 30, ey - 60)], HAIR, 8)
    else:
        for sx in (-1, 1):
            ex, ey = hx + sx * 42, hy + 8
            cv.ell(ex, ey, 26, 30, (255, 255, 255), outline=HAIR, width=5)
            cv.ell(ex + lx, ey + ly, 14, 16, (45, 36, 30))
            cv.ell(ex + lx - 4, ey + ly - 5, 4, 4, (255, 255, 255))
        if eyes == "sheepish":
            cv.ln([(hx - 70, hy - 34), (hx - 22, hy - 50)], HAIR, 9)
            cv.ln([(hx + 70, hy - 34), (hx + 22, hy - 50)], HAIR, 9)
    my = hy + 62
    if mouth == "laugh":
        cv.pie(hx - 56, my - 34, hx + 56, my + 52, 0, 180, (110, 40, 36))
        cv.pie(hx - 42, my - 34, hx + 42, my + 10, 0, 180, (255, 255, 255))
        cv.ell(hx, my + 34, 22, 12, (232, 110, 110))
    elif mouth == "shock":
        cv.ell(hx, my + 6, 34, 44, (105, 38, 36), outline=(70, 26, 26), width=6)
        cv.ell(hx, my + 28, 16, 14, (232, 110, 110))
    elif mouth == "talk":
        o = mouth_open
        cv.ell(hx, my + 4, 30, 16 + 26 * o, (105, 38, 36), outline=(70, 26, 26), width=6)
        cv.ell(hx, my + 14 + 12 * o, 14, 6 + 8 * o, (232, 110, 110))
    elif mouth == "sheepish":
        cv.ln([(hx - 40, my + 8), (hx - 14, my - 4), (hx + 10, my + 8), (hx + 40, my - 2)], (110, 45, 40), 9)
    else:
        cv.arc(hx, my - 10, 34, 26, 20, 160, (110, 45, 40), 9)
    if sweat:
        cv.ell(hx + 112, hy - 46, 12, 19, (160, 216, 244), outline=(92, 162, 208), width=4)


# ---------------- Mochi ----------------
def draw_mochi(cv, cx, base, squash=1.0, eyes="normal", look=(0, -4), tail=0.0, ear=0.0, tilt=0.0):
    # tail
    pts = []
    for i in range(6):
        u = i / 5
        pts.append((cx + 56 + u * 54, base - 24 - u * 72 + 12 * math.sin(tail + u * 3)))
    cv.ln(pts, M_O, 24)
    cv.ell(pts[-1][0], pts[-1][1], 14, 14, M_W)
    # body
    cv.ell(cx, base - 52 * squash, 66, 56 * squash, M_O)
    cv.ell(cx, base - 44 * squash, 38, 38 * squash, M_W)
    # front paws
    cv.ell(cx - 34, base - 8, 24, 15, M_W, outline=M_OD, width=3)
    cv.ell(cx + 34, base - 8, 24, 15, M_W, outline=M_OD, width=3)
    # head
    hx, hy = cx + tilt, base - 130 * squash
    e = ear * 14
    cv.pg([(hx - 58, hy - 24), (hx - 70, hy - 94 + e), (hx - 12, hy - 56)], M_O)
    cv.pg([(hx - 52, hy - 36), (hx - 60, hy - 78 + e), (hx - 26, hy - 56)], M_PINK)
    cv.pg([(hx + 58, hy - 24), (hx + 70, hy - 94 + e), (hx + 12, hy - 56)], M_O)
    cv.pg([(hx + 52, hy - 36), (hx + 60, hy - 78 + e), (hx + 26, hy - 56)], M_PINK)
    cv.ell(hx, hy, 70, 62, M_O)
    # body behind head stays orange; white muzzle
    for dx in (-16, 0, 16):
        cv.ln([(hx + dx, hy - 54), (hx + dx * 0.7, hy - 36)], M_OD, 7)
    cv.ell(hx, hy + 22, 40, 29, M_W)
    cv.ell(hx, hy + 12, 11, 8, M_PINK)
    cv.arc(hx - 11, hy + 20, 11, 11, 20, 160, M_OD, 6)
    cv.arc(hx + 11, hy + 20, 11, 11, 20, 160, M_OD, 6)
    for sx in (-1, 1):
        cv.ln([(hx + sx * 42, hy + 16), (hx + sx * 90, hy + 6)], M_OD, 5)
        cv.ln([(hx + sx * 42, hy + 27), (hx + sx * 88, hy + 34)], M_OD, 5)
    lx, ly = look
    if eyes == "happy":
        cv.arc(hx - 29, hy - 4, 21, 17, 200, 340, (50, 40, 30), 8)
        cv.arc(hx + 29, hy - 4, 21, 17, 200, 340, (50, 40, 30), 8)
    elif eyes in ("narrow", "determined"):
        for sx in (-1, 1):
            ex, ey = hx + sx * 30, hy - 8
            cv.ell(ex, ey, 23, 23, M_EYE, outline=(60, 50, 30), width=5)
            cv.ell(ex + lx, ey + ly, 9, 14, (45, 38, 28))
            cv.ell(ex + lx - 3, ey + ly - 5, 4, 4, (255, 255, 255))
            cv.rr(ex - 27, ey - 30, ex + 27, ey - (6 if eyes == "narrow" else 1), 9, M_O)
            cv.ln([(ex - 27, ey - (12 if eyes == "narrow" else 6) + sx * 5), (ex + 27, ey - (20 if eyes == "narrow" else 12) - sx * 5)], (150, 90, 35), 8)
    else:
        for sx in (-1, 1):
            ex, ey = hx + sx * 30, hy - 8
            cv.ell(ex, ey, 22, 24, (255, 255, 255), outline=(60, 50, 30), width=5)
            cv.ell(ex + lx, ey + ly, 17, 19, M_EYE)
            cv.ell(ex + lx, ey + ly, 9, 11, (45, 38, 28))
            cv.ell(ex + lx - 5, ey + ly - 6, 5, 5, (255, 255, 255))


# ---------------- shots ----------------
def shot1(t):
    """0-4.0s wide: Lulu jumps for the jar, Ben laughs, Mochi watches."""
    zoom = lerp(1.0, 1.05, eio(t / 4.0))
    cv = Canvas(ImageDraw.Draw(IMG), zoom, 540, lerp(960, 975, eio(t / 4.0)))
    draw_bg(cv)
    # Lulu: 3 jumps
    jumps = [(0.15, 0.85), (1.15, 1.85), (2.15, 2.85)]
    jump, arms, eyes, mouth = 0.0, "down", "open", "smile"
    for a, b in jumps:
        if a <= t < b:
            p = (t - a) / (b - a)
            jump = 100 * math.sin(math.pi * p)
            arms, eyes, mouth = "up", "open", "talk"
            break
    if t < 3.0:
        if arms != "up":
            arms = "up"
            jump = 6
    else:
        arms, eyes, mouth = "down", "pout", "pout"
        if 3.05 <= t < 3.35:
            jump = 14 * math.sin(math.pi * (t - 3.05) / 0.3)
    lu_x = 420
    mouth_open = 0.35 + 0.35 * abs(math.sin(2 * math.pi * 3.0 * t)) if t < 3.0 else 0.4
    draw_lulu(cv, lu_x, 1700, jump=jump, arms=arms, eyes=eyes, mouth=mouth, look=(0, -10),
              mouth_open=mouth_open, head_dy=-6 if arms == "up" else 0)
    # Ben laughing
    bob = 7 * abs(math.sin(2 * math.pi * 1.5 * t))
    lean = 6 * math.sin(2 * math.pi * 1.5 * t)
    draw_ben(cv, 780, 1700, eyes="closed_laugh", mouth="laugh", arms="crossed", bob=bob, lean=lean, head_dy=-6)
    # Mochi watching
    ear = 0.6 * max(0.0, math.sin(2 * math.pi * 0.9 * (t - 0.4)) - 0.7) / 0.3
    draw_mochi(cv, 165, 1700, eyes="normal", look=(2, -8), tail=2 * math.pi * 0.8 * t, ear=ear, tilt=-6)
    # jar on shelf
    draw_jar(cv, 295, 452)
    return cv


def shot2(u):
    """4.0-6.6s close on Ben laughing, Lulu pouting behind."""
    p = eio(u / 2.6)
    cv = Canvas(ImageDraw.Draw(IMG), lerp(1.42, 1.5, p), lerp(640, 652, p), lerp(1060, 1048, p))
    draw_bg(cv)
    # Lulu pouting, arms down
    draw_lulu(cv, 395, 1700, arms="down", eyes="pout", mouth="pout", look=(6, -6), head_dy=4)
    # Ben: big laugh
    bob = 9 * abs(math.sin(2 * math.pi * 1.8 * u))
    lean = 8 * math.sin(2 * math.pi * 1.8 * u)
    draw_ben(cv, 720, 1700, eyes="closed_laugh", mouth="laugh", arms="crossed", bob=bob, lean=lean, head_dy=-10)
    draw_jar(cv, 295, 452)
    return cv


def shot3(u):
    """6.6-10.9s close on Mochi: narrow eyes, idea bulb, crouch."""
    p = eio(u / 4.3)
    cv = Canvas(ImageDraw.Draw(IMG), lerp(2.3, 2.45, p), 540, lerp(1512, 1494, p))
    draw_bg(cv)
    ear = max(0.0, math.sin(2 * math.pi * 1.3 * (u - 0.5))) if 0.5 < u < 1.2 else 0.0
    if u < 0.45:
        eyes, look, squash, tilt = "normal", (0, -6), 1.0, 0
    elif u < 1.35:
        eyes, look, squash, tilt = "narrow", (0, -3), 1.0, 0
    elif u < 2.2:
        eyes, look, squash, tilt = "narrow", (0, 0), 1.03, 0
    elif u < 3.3:
        eyes, look, squash, tilt = "determined", (-6, 0), 1.0, -10
    else:
        c = eout(seg(u, 3.3, 3.55))
        eyes, look, squash, tilt = "determined", (0, -2), lerp(1.0, 0.84, c), 0
    tail_speed = 0.8 if u < 2.2 else 1.8
    draw_mochi(cv, 540, 1700, squash=squash, eyes=eyes, look=look, tail=2 * math.pi * tail_speed * u, ear=ear, tilt=tilt)
    # idea bulb above head
    bs = ease_out_back(seg(u, 1.4, 1.72)) if u >= 1.4 else 0.0
    pulse = 1.0 + 0.06 * math.sin(2 * math.pi * 2.2 * u)
    draw_bulb(cv, 540, 1354 - 10 * bs, bs * pulse)
    # sparkle ticks around bulb
    if u >= 1.6:
        a = 0.5 + 0.5 * math.sin(2 * math.pi * 2.0 * u)
        cv.sparkle(450, 1322, 16 * bs * (0.7 + 0.3 * a), (255, 240, 150))
        cv.sparkle(636, 1310, 13 * bs * (0.7 + 0.3 * a), (255, 240, 150))
    return cv


def shot4(u):
    """10.9-14.0s action: Mochi leaps from Ben's head, grabs the jar, jar drops into Lulu's arms."""
    p = eio(u / 3.1)
    cv = Canvas(ImageDraw.Draw(IMG), lerp(1.0, 1.06, p), 540, lerp(960, 972, p))
    draw_bg(cv)
    lu_x, ben_x = 340, 690

    # ---- Lulu ----
    lu_jump = 0.0
    if u < 0.45:
        lu_arms, lu_eyes, lu_mouth, carry = "down", "pout", "smile", 1.0
    elif u < 2.6:
        lu_arms, lu_eyes, lu_mouth, carry = "catch", "open", "talk", 0.0
    else:
        carry = eio(seg(u, 2.6, 2.82))
        lu_arms = "carry"
        lu_eyes, lu_mouth = "closed", "open"
        if u >= 2.85:
            lu_jump = 28 * math.sin(math.pi * seg(u, 2.85, 3.1))
    draw_lulu(cv, lu_x, 1700, jump=lu_jump, arms=lu_arms, carry_p=carry, eyes=lu_eyes, mouth=lu_mouth,
              look=(10, -8), mouth_open=0.35 + 0.3 * abs(math.sin(2 * math.pi * 3.0 * u)), head_dy=-8 if u >= 0.45 else 0)

    # ---- Ben shocked ----
    wob = 0.0
    if u >= 0.02:
        wob = 10 * math.exp(-2.5 * (u - 0.02)) * math.sin(2 * math.pi * 6.5 * (u - 0.02))
    if 1.34 <= u < 2.3:
        ben_mouth, mo = "talk", abs(math.sin(2 * math.pi * 4.2 * (u - 1.34)))
    elif u >= 2.75:
        ben_mouth, mo = "talk", 0.15
    else:
        ben_mouth, mo = "shock", 0.5
    draw_ben(cv, ben_x + wob, 1700, eyes="wide", mouth=ben_mouth, arms="down", mouth_open=mo,
             look=(-8, 2), head_dy=-10)

    # ---- Mochi path ----
    head_base = 884
    if u < 0.35:
        c = eout(seg(u, 0.12, 0.35))
        draw_mochi(cv, ben_x, head_base, squash=lerp(1.0, 0.86, c), eyes="determined", look=(-8, -4),
                   tail=2 * math.pi * 2.0 * u, tilt=-6)
    elif u < 1.12:
        k = seg(u, 0.35, 1.12)
        kk = eio(k)
        mx = lerp(ben_x, 300, kk)
        my = lerp(head_base, 505, k) - 95 * math.sin(math.pi * k)
        draw_mochi(cv, mx, my, squash=1.14, eyes="determined", look=(-8, -6), tail=2 * math.pi * 6 * u, ear=0.4)
    elif u < 1.32:
        draw_mochi(cv, 300, 520 - 20 * math.sin(math.pi * seg(u, 1.12, 1.32)), squash=1.05, eyes="determined", look=(-4, 0),
                   tail=2 * math.pi * 5 * u)
    elif u < 2.05:
        k = seg(u, 1.32, 2.05)
        mx = lerp(300, 500, k)
        my = lerp(505, 1290, eio(k)) - 230 * math.sin(math.pi * k)
        draw_mochi(cv, mx, my, squash=1.06, eyes="happy", look=(0, 0), tail=2 * math.pi * 6 * u)
    else:
        d = u - 2.05
        sq = 1 - 0.20 * math.exp(-d * 9) * math.cos(d * 22)
        draw_mochi(cv, 500, 1290, squash=sq, eyes="happy", look=(-6, 2), tail=2 * math.pi * 1.6 * u)

    # ---- jar ----
    if u < 1.12:
        draw_jar(cv, 295, 452)
    else:
        # falling from shelf to Lulu's hands
        lu_jump_now = lu_jump
        fy_now = 1700 - lu_jump_now
        target_bottom = fy_now + lerp(-540, -172, carry) + 6
        k = ein(seg(u, 1.12, 2.6)) if u < 2.6 else 1.0
        jx = lerp(295, lu_x, eio(seg(u, 1.12, 2.6))) if u < 2.6 else lu_x
        jb = lerp(452, target_bottom, k)
        if u >= 2.6:
            jb = target_bottom
        if u < 1.32:
            jx = 295 + 6 * math.sin(2 * math.pi * 8 * (u - 1.12))
            jb = 452 + 8 * abs(math.sin(2 * math.pi * 6 * (u - 1.12)))
        draw_jar(cv, jx, jb)
        # loose cookies flying out
        for i, (vx, vy, x0, y0) in enumerate([(-300, -520, 250, 400), (-40, -620, 300, 400), (230, -470, 330, 400)]):
            dt = u - 1.12
            if dt < 0:
                continue
            cy_ = y0 + vy * dt + 560 * dt * dt
            cx_ = x0 + vx * dt
            floor_y = 1226 if abs(vx) < 100 else 1226
            if abs(vx) > 150:
                if cy_ > 1226:
                    cy_ = 1226
            else:
                if cy_ > 1226:
                    cy_ = 1226
            draw_cookie(cv, cx_, cy_, 26, rot=dt * 7 * (1 if i % 2 else -1))
        # sparkle when caught
        if u >= 2.58:
            a = seg(u, 2.58, 2.75) * (1 - 0.35 * seg(u, 2.75, 3.1))
            for dx, dy, r in [(-120, -160, 30), (116, -200, 24), (10, -230, 20)]:
                cv.sparkle(lu_x + dx, target_bottom + dy, r * a, (255, 238, 140))
        # "pop" lines at grab moment
        if 1.10 <= u < 1.36:
            a = 1 - seg(u, 1.10, 1.36)
            for ang in range(0, 360, 45):
                r0, r1 = 110, 110 + 60 * a
                ar = math.radians(ang)
                cv.ln([(295 + r0 * math.cos(ar), 470 + r0 * math.sin(ar)),
                       (295 + r1 * math.cos(ar), 470 + r1 * math.sin(ar))], (255, 236, 140), 9 * a + 2)
    return cv


def shot5(u):
    """14.0-17.5s: Lulu holds the jar, Mochi has a cookie, Ben scratches his head."""
    p = eio(u / 3.5)
    cv = Canvas(ImageDraw.Draw(IMG), lerp(1.0, 1.07, p), 540, lerp(1000, 985, p))
    draw_bg(cv)
    # Lulu with jar
    lu_x = 350
    jump = 9 * abs(math.sin(2 * math.pi * 1.1 * u)) if u < 2.2 else 0.0
    eyes = "closed" if u < 2.0 else "open"
    talk = 0.35 + 0.35 * abs(math.sin(2 * math.pi * 3.2 * u)) if 0.35 <= u <= 3.25 else 0.0
    mouth = "talk" if 0.35 <= u <= 3.25 else "grin"
    draw_lulu(cv, lu_x, 1700, jump=jump, arms="hold", eyes=eyes, mouth=mouth,
              look=(10, -2), mouth_open=talk, head_dy=-4)
    draw_jar(cv, lu_x, 1700 - jump - 172 + 6)
    # Mochi with a cookie
    hop = 6 * abs(math.sin(2 * math.pi * 1.2 * u)) if u < 2.0 else 0.0
    draw_mochi(cv, 590, 1700 - hop, eyes="happy", look=(-6, 0), tail=2 * math.pi * 1.5 * u, ear=0.5 * max(0.0, math.sin(2 * math.pi * 0.8 * u) - 0.6) / 0.4)
    draw_cookie(cv, 654, 1666 - hop, 25, rot=-0.2)
    # Ben sheepish
    lean = 6 * math.sin(2 * math.pi * 0.55 * u)
    draw_ben(cv, 800, 1700, eyes="sheepish", mouth="sheepish", arms="scratch", lean=lean, sweat=True,
             look=(-9, 2), head_dy=2)
    # little sweat sparkle
    if u > 0.6:
        cv.sparkle(lu_x - 110, 1330 - jump, 16 + 4 * math.sin(2 * math.pi * 2 * u), (255, 240, 150))
    return cv


def render_frame(t):
    global IMG
    IMG = Image.new("RGBA", (W * SS, H * SS), (247, 228, 196, 255))
    if t < 4.0:
        shot1(t)
    elif t < 6.6:
        shot2(t - 4.0)
    elif t < 10.9:
        shot3(t - 6.6)
    elif t < 14.0:
        shot4(t - 10.9)
    else:
        shot5(t - 14.0)
    return IMG.convert("RGB").resize((W, H), Image.LANCZOS)


def build_video(out_path):
    subs = [("sub1.png", 0.40, 4.00), ("sub2.png", 4.15, 6.70), ("sub3.png", 6.75, 10.95),
            ("sub4.png", 12.30, 14.05), ("sub5.png", 14.35, 17.25)]
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", os.path.join(BUILD, "audio_mix.wav")]
    for name, _, _ in subs:
        cmd += ["-i", os.path.join(BUILD, "subs", name)]
    fc, prev = [], "[0:v]"
    for i, (name, s, e) in enumerate(subs):
        fc.append(f"{prev}[{i+2}:v]overlay=0:0:enable='between(t,{s},{e})'[v{i}]")
        prev = f"[v{i}]"
    fc.append(f"{prev}format=yuv420p[vout]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "1:a",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(DUR * FPS))
    for i in range(n):
        proc.stdin.write(render_frame(i / FPS).tobytes())
        if i % 75 == 0:
            print(f"frame {i}/{n}", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        print("ffmpeg failed rc=", rc)
        sys.exit(1)
    print("wrote", out_path, os.path.getsize(out_path), "bytes")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--stills":
        outdir = os.path.join(BUILD, "check2d")
        os.makedirs(outdir, exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts)
            im = render_frame(t)
            p = os.path.join(outdir, f"t_{t:04.1f}.jpg")
            im.save(p, quality=88)
            print("still", p)
    else:
        out = os.path.join(ROOT, "mochi_ep1_2D_animated_1080x1920.mp4")
        build_video(out)
