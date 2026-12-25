"""Build one Thai legend episode ("เล่าตำนาน") end to end.

  python3 story/story_pipeline.py --out-dir out            # Gemini story + TTS + render
  python3 story/story_pipeline.py --spec story.json --out-dir out   # hand-written story

Steps: legend story (Gemini, Thai) -> slow Thai TTS (retries) -> measured speech timing ->
voice-only mix (no music, no SFX) -> 24 fps 1080x1920 still-image scenes (red-head /
green-body style, no subtitles, scene cuts with a short fade) -> mp4.
"""
import argparse, asyncio, json, os, re, subprocess, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import numpy as np
import edge_tts
import audio_kit
import story_cover
import story_engine
import story_gemini

CFG = json.load(open(os.path.join(HERE, "story_config.json"), encoding="utf-8"))
STATE_PATH = os.path.join(HERE, "story_state.json")
FF = story_engine.FF

# speaker -> (voice, rate)
VOICE = {
    "narrator": ("th-TH-NiwatNeural", "-14%"),
    "lung": ("th-TH-NiwatNeural", "-10%"),
    "yai": ("th-TH-PremwadeeNeural", "-10%"),
    "dek": ("th-TH-PremwadeeNeural", "-4%"),
}


def load_state():
    if os.path.exists(STATE_PATH):
        return json.load(open(STATE_PATH, encoding="utf-8"))
    return {"recent_titles": [], "history": []}


def save_state(state):
    state["recent_titles"] = state.get("recent_titles", [])[-40:]
    state["history"] = state.get("history", [])[-100:]
    json.dump(state, open(STATE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


async def _tts_try(text, voice, rate, path, pitch="+0Hz"):
    try:
        await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)
        return os.path.exists(path) and os.path.getsize(path) > 1000
    except Exception:  # noqa: BLE001 - the Thai female voice is flaky; caller retries
        return False


async def _tts_one(text, voice, rate, path, sem):
    """Retries hard (the Thai female voice often closes the connection), then falls back."""
    async with sem:
        for attempt in range(14):
            if await _tts_try(text, voice, rate, path):
                return True
            await asyncio.sleep(0.6 + 0.12 * attempt)
        if voice == "th-TH-PremwadeeNeural":
            fb = max(-14, int(rate.replace("%", "")) + 8)
            for attempt in range(6):
                if await _tts_try(text, voice, f"{fb}%", path, pitch="+10Hz"):
                    return True
                await asyncio.sleep(1.0)
            for attempt in range(8):
                if await _tts_try(text, voice, f"{fb + 4}%", path, pitch="+22Hz"):
                    return True
                await asyncio.sleep(1.0)
            print("  WARNING: female voice unavailable, using raised-pitch male fallback", flush=True)
            for attempt in range(8):
                if await _tts_try(text, "th-TH-NiwatNeural", "-6%", path, pitch="+45Hz"):
                    return True
                await asyncio.sleep(1.0)
        else:
            fb = min(0, int(rate.replace("%", "")) + 8)
            for attempt in range(10):
                if await _tts_try(text, voice, f"{fb}%", path):
                    return True
                await asyncio.sleep(1.0)
        return False


async def make_vo_all(lines, vo_dir):
    os.makedirs(vo_dir, exist_ok=True)
    sem = asyncio.Semaphore(4)
    paths = [os.path.join(vo_dir, f"vo{i + 1}.mp3") for i in range(len(lines))]
    done = [0]

    async def one(i, ln):
        voice, rate = VOICE[ln["who"]]
        ok = await _tts_one(ln["th"], voice, rate, paths[i], sem)
        if not ok:
            raise SystemExit(f"tts failed for line {i + 1}")
        done[0] += 1
        if done[0] % 15 == 0:
            print(f"  tts {done[0]}/{len(lines)}", flush=True)

    await asyncio.gather(*[one(i, ln) for i, ln in enumerate(lines)])
    return paths


def measure(path):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    idx = np.where(np.abs(a) > 0.008)[0]
    if len(idx) == 0:
        return 0.1, 0.8
    return float(idx[0]) / 16000.0, max(0.4, float(idx[-1] - idx[0]) / 16000.0)


def slugify(title):
    s = re.sub(r"[^\w\u0E00-\u0E7F]+", "-", title.strip())
    return s.strip("-")[:40] or "story"


def build_caption(story, cfg):
    tags = []
    for t in list(story.get("hashtags", [])) + list(cfg.get("hashtags", [])):
        t = str(t).strip().lstrip("#")
        if t and t.lower() not in [x.lower() for x in tags]:
            tags.append(t)
    cap = story["caption"].strip() + "\n\n" + " ".join("#" + re.sub(r"[^0-9A-Za-z_\u0E00-\u0E7F]", "", t) for t in tags[:10])
    return cap, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="", help="path to a hand-written story json (skip Gemini)")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--work-dir", default="")
    ap.add_argument("--skip-render", action="store_true")
    args = ap.parse_args()

    state = load_state()
    if args.spec:
        story = json.load(open(args.spec, encoding="utf-8"))
    else:
        story = story_gemini.make_story(CFG, state)

    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    slug = f"{stamp}_{slugify(story['title'])}"
    work = args.work_dir or os.path.join(ROOT, "build", "story", slug)
    os.makedirs(args.out_dir, exist_ok=True)
    os.makedirs(os.path.join(work, "vo"), exist_ok=True)

    flat = []
    for b in story["beats"]:
        for ln in b["lines"]:
            flat.append(ln)
    print(f"story: {story['title']} | {len(story['beats'])} beats | {len(flat)} lines", flush=True)

    vo_paths = asyncio.run(make_vo_all(flat, os.path.join(work, "vo")))
    meas = [measure(p) for p in vo_paths]
    speech = [m[1] for m in meas]
    tl = story_engine.plan(story, speech)
    dur = tl["dur"]
    print(f"duration: {dur:.1f}s ({dur / 60:.2f} min)", flush=True)
    if dur < 180 or dur > 600:
        print(f"WARNING: duration {dur:.0f}s is outside the 4-8 minute target", flush=True)

    # voice-over entries with absolute start times; no music, no SFX
    vo, n = [], 0
    for bi, (beat, b) in enumerate(zip(story["beats"], tl["beats"])):
        for w in b["lw"]:
            vo.append({"path": vo_paths[n], "lead": meas[n][0], "who": w["who"], "start": b["t0"] + w["u0"]})
            n += 1
    wav = os.path.join(work, "audio_mix.wav")
    audio_kit.build_mix(vo, [], dur, wav, with_music=False)

    caption, tags = build_caption(story, CFG)
    out_mp4 = os.path.join(args.out_dir, f"{slug}.mp4")
    out_cover = os.path.join(args.out_dir, f"{slug}.jpg")
    story_cover.make_cover(story["title"], out_cover, story)
    print("cover:", out_cover, flush=True)
    if args.skip_render:
        print("skip render", flush=True)
    else:
        story_engine.build_video(out_mp4, story, tl, wav)
    meta = {"title": story["title"], "caption": caption, "tags": tags, "duration": round(dur, 1),
            "beats": len(story["beats"]), "lines": len(flat), "slug": slug, "date": stamp,
            "mp4": os.path.basename(out_mp4), "cover": os.path.basename(out_cover)}
    json.dump({"story": story, "timeline": tl, "meta": meta}, open(os.path.join(work, "episode.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(meta, open(os.path.join(args.out_dir, f"{slug}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("meta:", json.dumps(meta, ensure_ascii=False), flush=True)

    if not args.spec:
        state.setdefault("recent_titles", []).append(story["title"])
        state.setdefault("history", []).append({"date": datetime.now().isoformat(timespec="seconds"), "title": story["title"],
                                                "logline": story.get("logline", ""), "duration": round(dur, 1),
                                                "slug": slug})
        save_state(state)
    print("done:", out_mp4, flush=True)


if __name__ == "__main__":
    main()
