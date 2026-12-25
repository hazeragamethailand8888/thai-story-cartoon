"""Vertical cover (thumbnail) for a "เล่าตำนาน" episode: 1080x1920 JPG.

Same look as the episode stills — red round-head / green-body cast, thick ink
outlines, muted night set, vignette — plus a mysterious glowing light, the
series badge "เล่าตำนาน" and the episode title in big Thai type.

  make_cover(title, out_path, story=None)   # story used to pick bg / prop
  python3 story/story_cover.py --title "ตำนาน..." --out cover.jpg [--bg forest]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import make_anim2d as A
import story_art as SA
import story_engine as E
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

W, H = 1080, 1920
FLOOR = 1700
FONT_BOLD = os.path.join(HERE, "fonts", "Prompt-Bold.ttf")
FONT_SEMI = os.path.join(HERE, "fonts", "Prompt-SemiBold.ttf")

# mood -> (eyes, mouth, arms, sweat) for the three cover characters
COVER_CAST = [
    ("dek", 300, ("wide", "open", "point", False)),
    ("lung", 545, ("wide", "shock", "up", True)),
    ("yai", 790, ("wide", "shock", "hip", True)),
]


def _cover_beat(story):
    """Pick the most used bg + prop from the story (defaults for forest legend)."""
    beats = (story or {}).get("beats") or []
    bgs, props = {}, {}
    for b in beats:
        bg = b.get("bg")
        if bg in E.BG_FN:
            bgs[bg] = bgs.get(bg, 0) + 1
        p = b.get("prop")
        if p and p != "none":
            props[p] = props.get(p, 0) + 1
    bg = max(bgs, key=bgs.get) if bgs else "forest"
    prop = max(props, key=props.get) if props else "lamp"
    prop_x = next((b.get("prop_x") for b in beats if b.get("prop") == prop and b.get("prop_x")), None)
    return bg, prop, prop_x


def _draw_glow(cv, x, y):
    """Mysterious warm light floating in the night set (flat comic style)."""
    for r, col in ((230, (68, 62, 48)), (170, (112, 96, 58)), (118, (176, 146, 78)),
                   (76, (236, 204, 122)), (50, (252, 230, 160))):
        cv.ell(x, y, r, r, col)
    cv.ell(x, y, 24, 24, (255, 246, 214))
    for sx, sy, r in ((x - 150, y + 120, 30), (x + 130, y - 70, 26), (x + 90, y + 150, 20),
                      (x - 110, y - 130, 22), (x + 190, y + 40, 16), (x - 60, y + 200, 18)):
        cv.ell(sx, sy, r * 1.9, r * 1.9, (78, 74, 48))
        cv.ell(sx, sy, r, r, (244, 226, 140))
        cv.ell(sx, sy, r * 0.45, r * 0.45, (255, 248, 220))


def _render_art(story):
    bg, prop, prop_x = _cover_beat(story)
    base = Image.new("RGBA", (int(W * A.SS), int(H * A.SS)), (20, 18, 26, 255))
    cv = A.Canvas(ImageDraw.Draw(base), 1.0, 540, 960)
    E.BG_FN.get(bg, SA.draw_forest)(cv)
    _draw_glow(cv, 800, 830)
    for kind, cx, (eyes, mouth, arms, sweat) in COVER_CAST:
        look = (-6, 2) if cx >= 545 else (6, -2)
        SA.draw_actor(cv, kind, cx, FLOOR, arms=arms, eyes=eyes, mouth=mouth, look=look, sweat=sweat)
    px = prop_x or 150
    SA.draw_story_prop(cv, prop, px, 1660, 0.0, 1.05)
    im = base.convert("RGB").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(0.9)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    vig, dark = E._vignette()
    return Image.composite(dark, im, vig)


def _gradient(top_alpha, bot_alpha, y_top, y_bot):
    """RGBA overlay: dark at top, clear in the middle, dark at bottom."""
    col = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = col.load()
    for y in range(H):
        if y < y_bot * 0.5:
            a = top_alpha * max(0.0, 1.0 - y / y_bot)
        else:
            a = bot_alpha * max(0.0, (y - y_bot) / (H - y_bot))
        if a > 0:
            v = int(a)
            for x in range(W):
                px[x, y] = (10, 8, 14, v)
    return col


def _wrap(text, font, draw, maxw):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if cur and draw.textlength(cur + ch, font=font) > maxw:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return [ln.strip() for ln in lines if ln.strip()]


# Thai words that make good line-break points for titles (no full dictionary needed)
TH_BREAK = ["แห่ง", "ใน", "ที่", "ของ", "กับ", "และ", "แต่", "เมื่อ", "จาก", "ตำนาน", "เรื่อง", "บ้าน", "วัด",
            "ป่า", "คืน", "วัน", "คน", "ไม่", "ใคร", "ผี", "หญิง", "ชาย", "เด็ก", "ลุง", "ยาย", "เมือง",
            "แม่น้ำ", "เขา", "ดอย", "ถ้ำ", "สะพาน", "เรือน", "ทาง", "สาย", "น้ำ", "ไฟ", "แสง", "เสียง",
            "ระฆัง", "กลอง", "เรือ", "ตลาด", "จบ", "สุดท้าย", "ลึกลับ", "ต้องห้าม"]


def _break_two(text, font, draw, maxw):
    """Split a no-space Thai title into two lines, preferring natural word breaks."""
    n = len(text)
    best = None
    for tok in TH_BREAK:
        st = 0
        while True:
            k = text.find(tok, st)
            if k < 0:
                break
            st = k + 1
            if k < 3 or n - k < 3:
                continue
            a, b = text[:k].strip(), text[k:].strip()
            wa, wb = draw.textlength(a, font=font), draw.textlength(b, font=font)
            if wa <= maxw and wb <= maxw:
                score = max(wa, wb) + abs(len(a) - len(b)) * 30
                if best is None or score < best[0]:
                    best = (score, [a, b])
    if best:
        return best[1], True
    for k in range(n // 3, (2 * n) // 3 + 1):
        a, b = text[:k].strip(), text[k:].strip()
        wa, wb = draw.textlength(a, font=font), draw.textlength(b, font=font)
        if wa <= maxw and wb <= maxw:
            score = max(wa, wb) + abs(len(a) - len(b)) * 30
            if best is None or score < best[0]:
                best = (score, [a, b])
    return (best[1], False) if best else (_wrap(text, font, draw, maxw), False)


def _fit_title(title, draw, maxw=930, maxh=430, sizes=(104, 96, 88, 80, 72, 64, 58)):
    fallback = None
    for sz in sizes:
        font = ImageFont.truetype(FONT_BOLD, sz)
        if draw.textlength(title, font=font) <= maxw:
            return font, [title], int(sz * 1.2)
        lines, word_ok = _break_two(title, font, draw, maxw)
        lh = int(sz * 1.2)
        fits = all(draw.textlength(l, font=font) <= maxw for l in lines)
        if word_ok and len(lines) == 2 and fits and lh * len(lines) <= maxh:
            return font, lines, lh
        if fallback is None and fits and len(lines) <= 3 and lh * len(lines) <= maxh:
            fallback = (font, lines, lh)
    if fallback:
        return fallback
    font = ImageFont.truetype(FONT_BOLD, sizes[-1])
    return font, _wrap(title, font, draw, maxw)[:3], int(sizes[-1] * 1.2)


def _text_stroked(draw, xy, text, font, fill, stroke, sw, anchor="mm"):
    x, y = xy
    draw.text((x + 5, y + 7), text, font=font, fill=(8, 6, 10), anchor=anchor, stroke_width=sw, stroke_fill=(8, 6, 10))
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)


def make_cover(title, out_path, story=None):
    """Build the 1080x1920 vertical cover for `title` and save it as JPG."""
    title = " ".join(str(title or "เล่าตำนาน").split()).lstrip("#")
    im = _render_art(story)
    im = Image.alpha_composite(im.convert("RGBA"), _gradient(232, 236, 0, 1560)).convert("RGB")
    draw = ImageDraw.Draw(im)

    # top badge: เล่าตำนาน
    bfont = ImageFont.truetype(FONT_BOLD, 50)
    bw = int(draw.textlength("เล่าตำนาน", font=bfont)) + 84
    x0, y0 = (W - bw) // 2, 116
    draw.rounded_rectangle((x0 + 6, y0 + 8, x0 + bw + 6, y0 + 92), radius=44, fill=(8, 6, 10))
    draw.rounded_rectangle((x0, y0, x0 + bw, y0 + 84), radius=42, fill=SA.HEAD, outline=SA.INK, width=7)
    draw.text((W // 2, y0 + 42), "เล่าตำนาน", font=bfont, fill=(252, 242, 224), anchor="mm")

    # big episode title
    font, lines, lh = _fit_title(title, draw)
    y = 252 + lh // 2
    for ln in lines:
        _text_stroked(draw, (W // 2, y), ln, font, (252, 244, 228), SA.INK, max(7, font.size // 10))
        y += lh

    # gold tagline under the title
    sfont = ImageFont.truetype(FONT_SEMI, 46)
    _text_stroked(draw, (W // 2, y + 24), "ตำนานพื้นบ้านไทย", sfont, (246, 202, 104), SA.INK, 6)

    # bottom tagline
    ffont = ImageFont.truetype(FONT_SEMI, 44)
    _text_stroked(draw, (W // 2, 1790), "เรื่องเล่าพื้นบ้าน · จบในตอน", ffont, (246, 239, 230), SA.INK, 6)
    tfont = ImageFont.truetype(FONT_SEMI, 34)
    _text_stroked(draw, (W // 2, 1850), "คลิปใหม่ทุกวัน", tfont, (226, 190, 120), SA.INK, 5)

    im.save(out_path, quality=93, subsampling=1)
    return out_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--bg", default="")
    ap.add_argument("--story", default="", help="episode story json (optional; picks bg/prop)")
    a = ap.parse_args()
    st = json.load(open(a.story, encoding="utf-8")) if a.story else None
    st = dict(st or {})
    st["title"] = a.title
    if a.bg:
        st["beats"] = [{"bg": a.bg, "prop": "none"}]
    make_cover(a.title, a.out, st)
    print("cover", a.out)
