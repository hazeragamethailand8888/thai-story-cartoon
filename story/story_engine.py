"""Still-image renderer for the Thai legend series "เล่าตำนาน".

A story is a list of beats. Every beat = ONE static illustration (background +
red round-head / green-body actors + optional prop) that stays on screen while
the Thai narration plays. At the next beat the picture cuts to a new scene
(quick 0.3 s fade-in from dark). No character animation, no subtitles, no music.

  render_still(story, tl, bidx) -> RGB image 1080x1920
  render_frame(t, story, tl)    -> RGB image at time t (still or fade)
  build_video(out_path, story, tl, wav)
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import make_anim2d as A
import story_art as SA
from PIL import Image, ImageDraw, ImageEnhance

A.SS = 1.5
W, H, FF = A.W, A.H, A.FF
FPS = 24
SS = A.SS
FLOOR = 1700
FADE = 0.30
X_POS = {"dek": 300, "lung": 540, "yai": 790}
BG_FN = {"house": SA.draw_house, "village": SA.draw_village, "temple": SA.draw_temple,
         "forest": SA.draw_forest, "river": SA.draw_river, "market": SA.draw_market}
IMG = None
_VIG = None
_DARK = None

# mood -> (eyes, mouth, arms)
EMO = {
    "lung": {
        "calm": ("normal", "smile", "down"), "happy": ("normal", "grin", "down"),
        "excited": ("normal", "open", "up"), "scared": ("wide", "shock", "up"),
        "angry": ("pout", "pout", "hip"), "shocked": ("wide", "shock", "up"),
        "sad": ("normal", "pout", "down"), "smug": ("normal", "smile", "hip"),
    },
    "yai": {
        "calm": ("normal", "smile", "hip"), "happy": ("normal", "grin", "down"),
        "excited": ("normal", "open", "up"), "scared": ("wide", "shock", "hip"),
        "angry": ("pout", "pout", "hip"), "shocked": ("wide", "shock", "up"),
        "sad": ("normal", "pout", "down"), "smug": ("normal", "smile", "hip"),
    },
    "dek": {
        "calm": ("normal", "smile", "down"), "happy": ("normal", "grin", "up"),
        "excited": ("normal", "open", "up"), "scared": ("wide", "shock", "up"),
        "angry": ("pout", "pout", "hip"), "shocked": ("wide", "shock", "up"),
        "sad": ("normal", "pout", "down"), "smug": ("normal", "smile", "down"),
    },
}


def _vignette():
    """Soft dark corners mask, built once (L image, white at the edges)."""
    global _VIG, _DARK
    if _VIG is None:
        import numpy as np
        w, h = 135, 240
        yy, xx = np.mgrid[0:h, 0:w]
        dx = (xx - w / 2) / (w / 2)
        dy = (yy - h / 2) / (h / 2)
        r = np.sqrt(dx * dx * 0.85 + dy * dy * 0.72)
        a = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 0.55
        _VIG = Image.fromarray((a * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
        _DARK = Image.new("RGB", (W, H), (10, 8, 14))
    return _VIG, _DARK


def render_still(story, tl, bidx):
    """One full still illustration for beat `bidx` (graded + vignette)."""
    global IMG
    IMG = Image.new("RGBA", (int(W * SS), int(H * SS)), (20, 18, 26, 255))
    beat = story["beats"][bidx]
    cv = A.Canvas(ImageDraw.Draw(IMG), 1.06, 540, 1206)
    BG_FN.get(beat.get("bg", "village"), SA.draw_village)(cv)
    present = [k for k in beat.get("present") or ["lung"] if k in X_POS] or ["lung"]
    moods = beat.get("mood") or {}
    for key in sorted(present, key=lambda k: X_POS[k]):
        mood = moods.get(key, "calm")
        eyes, mouth, arms = EMO[key].get(mood, EMO[key]["calm"])
        look = (-6 if X_POS[key] > 600 else 6, 2)
        SA.draw_actor(cv, key, X_POS[key], FLOOR, arms=arms, eyes=eyes, mouth=mouth, look=look,
                      sweat=(mood == "scared"))
    prop = beat.get("prop")
    if prop and prop != "none":
        px = 940 if "yai" in present else 170
        SA.draw_story_prop(cv, prop, beat.get("prop_x") or px, 1760, 0.0, 1.1)
    im = IMG.convert("RGB").resize((W, H), Image.LANCZOS)
    # no subtitles: moody grade + dark corners instead
    im = ImageEnhance.Color(im).enhance(0.88)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    vig, dark = _vignette()
    return Image.composite(dark, im, vig)


def _beat_index(t, beats):
    for i, b in enumerate(beats):
        if t < b["t1"]:
            return i
    return len(beats) - 1


def render_frame(t, story, tl):
    beats = tl["beats"]
    bidx = _beat_index(t, beats)
    b = beats[bidx]
    im = render_still(story, tl, bidx)
    u = t - b["t0"]
    if u < FADE:
        dark = Image.new("RGB", (W, H), (8, 8, 12))
        im = Image.blend(dark, im, max(0.0, u / FADE))
    return im


def plan(story, speech):
    """speech[i] = seconds of real speech for beat line i (flattened in order)."""
    beats_out = []
    t = 0.0
    n = 0
    for bi, beat in enumerate(story["beats"]):
        u = 0.85
        lw = []
        for ln in beat["lines"]:
            d = float(speech[n])
            n += 1
            lw.append({"who": ln["who"], "th": ln["th"], "u0": u, "u1": u + d})
            u = u + d + 0.55
        dur = max(float(beat.get("min_dur", 3.6)), u + 0.9)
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
    """Rough timeline for still checks (estimated slow Thai speech length)."""
    speech = []
    for beat in story["beats"]:
        for ln in beat["lines"]:
            speech.append(max(0.7, min(8.0, len(ln["th"]) / 11.0)))
    return plan(story, speech)


def build_video(out_path, story, tl, wav):
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(tl["dur"] * FPS))
    stills, still_bytes = {}, {}
    dark = Image.new("RGB", (W, H), (8, 8, 12))
    nfade = max(1, int(round(FADE * FPS)))
    last = -1
    for i in range(n):
        t = i / FPS
        bidx = _beat_index(t, tl["beats"])
        b = tl["beats"][bidx]
        if bidx != last:
            if bidx not in stills:
                stills[bidx] = render_still(story, tl, bidx)
                still_bytes[bidx] = stills[bidx].tobytes()
            fade_bytes = []
            for k in range(1, nfade):
                fade_bytes.append(Image.blend(dark, stills[bidx], k / nfade).tobytes())
            stills[bidx] = fade_bytes
            last = bidx
        li = int(round((t - b["t0"]) * FPS))
        fades = stills[bidx]
        proc.stdin.write(fades[li] if li < len(fades) else still_bytes[bidx])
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
