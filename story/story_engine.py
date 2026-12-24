"""Long-form 2D renderer for the Thai comedy story series "บ้านนี้มีเรื่อง".

A story is a list of beats (5-12 s each): background + actors + optional prop +
1-6 Thai narration/dialogue lines. Frames are drawn with Pillow (same vector style
as the shorts), Thai subtitles are burned in directly, and audio comes from
audio_kit.build_mix (music + SFX + Thai voice-over).

  render_frame(t, story, tl) -> RGB image 1080x1920
  build_video(out_path, story, tl, wav)
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import make_anim2d as A
import story_art as SA
from PIL import Image, ImageDraw, ImageFont

A.SS = 1.5
W, H, FF = A.W, A.H, A.FF
FPS = 24
SS = A.SS
FLOOR = 1700
lerp, seg, eout, clamp = A.lerp, A.seg, A.eout, A.clamp
X_POS = {"lulu": 285, "ben": 795, "mom": 545}
IMG = None
_FONTS = {}

EMO = {
    "lulu": {
        "calm": ("open", "smile", "down"), "happy": ("open", "grin", "down"), "excited": ("open", "open", "up"),
        "laugh": ("closed", "grin", "down"), "angry": ("pout", "pout", "down"), "shocked": ("open", "open", "up"),
        "sad": ("open", "pout", "down"), "smug": ("open", "smile", "hold"),
    },
    "ben": {
        "calm": ("normal", "smile", "crossed"), "happy": ("normal", "smile", "down"), "excited": ("normal", "laugh", "down"),
        "laugh": ("closed_laugh", "laugh", "down"), "angry": ("wide", "smile", "down"), "shocked": ("wide", "shock", "down"),
        "sad": ("wide", "smile", "down"), "smug": ("sheepish", "smile", "crossed"),
    },
    "mom": {
        "calm": ("normal", "smile", "hip"), "happy": ("normal", "smile", "down"), "excited": ("normal", "laugh", "up"),
        "laugh": ("closed", "laugh", "down"), "angry": ("pout", "pout", "hip"), "shocked": ("wide", "shock", "up"),
        "sad": ("normal", "pout", "down"), "smug": ("normal", "smile", "hip"),
    },
}
BG_FN = {"room": A.draw_bg, "kitchen": SA.draw_kitchen, "market": SA.draw_market, "street": SA.draw_street}
LABEL = {"mom": "แม่: ", "lulu": "ลูลู่: ", "ben": "เบน: "}


def font(size):
    k = ("b", size)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(os.path.join(HERE, "fonts", "Prompt-Bold.ttf"), size)
    return _FONTS[k]


def _bob(u, mood):
    if mood in ("excited", "happy"):
        return 9 * abs(math.sin(2 * math.pi * 1.3 * u))
    if mood == "laugh":
        return 5 * abs(math.sin(2 * math.pi * 1.8 * u))
    return 2.5 * abs(math.sin(2 * math.pi * 0.45 * u))


def _draw_actor(cv, key, u, emo, talking):
    x = X_POS[key]
    eyes, mouth, arms = EMO[key].get(emo, EMO[key]["calm"])
    mo = 0.5
    if talking:
        mouth = "talk"
        mo = 0.30 + 0.40 * abs(math.sin(2 * math.pi * 3.0 * u))
    hop = _bob(u, emo)
    if key == "lulu":
        A.draw_lulu(cv, x, FLOOR, jump=hop, arms="down" if arms == "hold" else arms, eyes=eyes, mouth=mouth,
                    look=(-8 if x > 600 else 8, 0), mouth_open=mo, head_dy=-2 if arms == "up" else 0)
    elif key == "ben":
        A.draw_ben(cv, x, FLOOR, eyes=eyes, mouth=mouth, arms=arms, bob=hop,
                   look=(-10 if x > 600 else 10, 2), mouth_open=mo, head_dy=-2, hop=0)
    else:
        SA.draw_mom(cv, x, FLOOR, jump=hop, arms=arms, eyes=eyes, mouth=mouth,
                    look=(-8, 2), mouth_open=mo, sweat=(emo == "shocked"))


def _actors_and_lines(story, beat, t):
    """Returns (talking set, list of beats cast)"""
    return None


def render_frame(t, story, tl):
    global IMG
    IMG = Image.new("RGBA", (int(W * SS), int(H * SS)), (247, 228, 196, 255))
    beats = tl["beats"]
    bidx = len(beats) - 1
    for i, b in enumerate(beats):
        if t < b["t1"]:
            bidx = i
            break
    b = beats[bidx]
    beat = story["beats"][bidx]
    u = t - b["t0"]
    p = eout(seg(u, 0, b["dur"]))
    z = lerp(1.04, 1.09, p)
    cy = lerp(1206, 1196, p)
    cv = A.Canvas(ImageDraw.Draw(IMG), z, 540, cy)
    BG_FN.get(beat.get("bg", "room"), A.draw_bg)(cv)
    talking = set()
    for w in b["lw"]:
        if w["u0"] <= u <= w["u1"]:
            talking.add(w["who"])
    present = beat.get("present") or ["mom", "lulu", "ben"]
    for key in ("lulu", "ben", "mom"):
        if key in present:
            _draw_actor(cv, key, u, (beat.get("mood") or {}).get(key, "calm"), key in talking)
    prop = beat.get("prop")
    if prop and prop != "none":
        SA.draw_story_prop(cv, prop, beat.get("prop_x", 430), 1712, 0.0, 1.15)
    im = IMG.convert("RGB").resize((W, H), Image.LANCZOS)
    # ---- burned-in Thai subtitle ----
    d = ImageDraw.Draw(im)
    cur = None
    for w in b["lw"]:
        if w["ds"] <= u <= w["de"]:
            cur = w
            break
    if cur is not None:
        txt = LABEL.get(cur["who"], "") + cur["th"]
        size = 60
        while True:
            f = font(size)
            lines = wrap(d, txt, f, 960)
            if len(lines) <= 3 or size <= 44:
                break
            size -= 2
        total = len(lines)
        lh = int(size * 1.3)
        y0 = int(1490 - (total - 1) * lh / 2)
        for k, ln in enumerate(lines):
            y = y0 + k * lh
            d.text((540, y), ln, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(24, 20, 18))
            d.text((540, y), ln, font=f, fill=(255, 250, 220), anchor="mm")
    return im


def wrap(d, text, f, maxw):
    """Wrap by pixel width; Thai has no spaces, so break between characters when needed."""
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur.rstrip()); cur = ""; continue
        t = cur + ch
        if not cur or d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur.rstrip())
            cur = "" if ch == " " else ch
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def plan(story, speech):
    """speech[i] = seconds of real speech for beat line i (flattened in order)."""
    beats_out = []
    t = 0.0
    n = 0
    for bi, beat in enumerate(story["beats"]):
        u = 0.66
        lw = []
        for ln in beat["lines"]:
            d = float(speech[n])
            n += 1
            lw.append({"who": ln["who"], "th": ln["th"], "u0": u, "u1": u + d})
            u = u + d + 0.36
        dur = max(float(beat.get("min_dur", 2.6)), u + 0.55)
        for i, w in enumerate(lw):
            nxt = lw[i + 1]["u0"] if i + 1 < len(lw) else 1e9
            w["ds"] = max(0.0, w["u0"] - 0.06)
            w["de"] = min(w["u1"] + 0.55, nxt - 0.10, dur - 0.05)
            if w["de"] - w["ds"] < 0.9:
                w["de"] = min(w["ds"] + 0.9, dur - 0.02)
        beats_out.append({"t0": round(t, 3), "t1": round(t + dur, 3), "dur": round(dur, 3), "lw": lw})
        t += dur
    return {"dur": round(t, 3), "beats": beats_out}


def plan_estimate(story):
    """Rough timeline for still checks (estimated Thai speech length)."""
    speech = []
    for beat in story["beats"]:
        for ln in beat["lines"]:
            speech.append(max(0.7, min(6.0, len(ln["th"]) / 14.0)))
    return plan(story, speech)


def build_video(out_path, story, tl, wav):
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(tl["dur"] * FPS))
    for i in range(n):
        proc.stdin.write(render_frame(i / FPS, story, tl).tobytes())
        if i % 480 == 0:
            print(f"frame {i}/{n}", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}")
    print("wrote", out_path, os.path.getsize(out_path), "bytes", flush=True)


if __name__ == "__main__":
    # still check:  python3 story/story_engine.py story.json t1 t2 ...
    sp = sys.argv[1]
    story = json.load(open(sp, encoding="utf-8"))
    tl = plan_estimate(story)
    outdir = os.path.join(ROOT, "build", "story_check")
    os.makedirs(outdir, exist_ok=True)
    for ts in sys.argv[2:]:
        im = render_frame(float(ts), story, tl)
        p = os.path.join(outdir, f"s_{float(ts):05.1f}.jpg")
        im.save(p, quality=86)
        print("still", p)
