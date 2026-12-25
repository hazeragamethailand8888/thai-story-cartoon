"""Rebuild docs/index.html + docs/episodes.json from docs/v/*.mp4 (+ .json metadata).

Keeps the newest KEEP episodes, deletes older mp4/json to keep the repo small.
  python3 story/make_index.py docs
"""
import html, json, os, sys

KEEP = 7


def main():
    docs = sys.argv[1] if len(sys.argv) > 1 else "docs"
    vdir = os.path.join(docs, "v")
    os.makedirs(vdir, exist_ok=True)
    eps = []
    for fn in sorted(os.listdir(vdir)):
        if not fn.endswith(".json"):
            continue
        base = fn[:-5]
        mp4 = os.path.join(vdir, base + ".mp4")
        if not os.path.exists(mp4):
            continue
        try:
            meta = json.load(open(os.path.join(vdir, fn), encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        jpg = base + ".jpg"
        eps.append({"base": base, "mp4": base + ".mp4", "size_mb": round(os.path.getsize(mp4) / 1e6, 1),
                    "cover": jpg if os.path.exists(os.path.join(vdir, jpg)) else "", **meta})
    eps.sort(key=lambda e: e["base"], reverse=True)
    for old in eps[KEEP:]:
        for p in (os.path.join(vdir, old["base"] + ".mp4"), os.path.join(vdir, old["base"] + ".json"),
                  os.path.join(vdir, old["base"] + ".jpg")):
            if os.path.exists(p):
                os.remove(p)
    eps = eps[:KEEP]
    json.dump(eps, open(os.path.join(docs, "episodes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    cards = []
    for i, e in enumerate(eps):
        mins = int(e.get("duration", 0) // 60)
        secs = int(e.get("duration", 0) % 60)
        cap = html.escape(e.get("caption", ""))
        title = html.escape(e.get("title", "ตอนใหม่"))
        newest = '<span class="badge">ใหม่ล่าสุด</span>' if i == 0 else ""
        cover = e.get("cover", "")
        poster = f' poster="v/{cover}"' if cover else ""
        cover_btn = (f'\n  <a class="btn alt" href="v/{cover}" download="{cover}">🖼️ บันทึกหน้าปก (แนวตั้ง)</a>'
                     if cover else "")
        cards.append(f"""
<div class="card">
  <div class="head"><h2>{title}</h2>{newest}</div>
  <div class="meta">⏱ {mins}:{secs:02d} นาที · {e.get('size_mb', 0)} MB</div>
  <video controls playsinline preload="{'metadata' if i == 0 else 'none'}" src="v/{e['mp4']}"{poster}></video>
  <a class="btn" href="v/{e['mp4']}" download="{e['mp4']}">⬇ บันทึกวิดีโอลงมือถือ</a>{cover_btn}
  <button class="btn alt" onclick="copyCap(this)" data-cap="{cap}">📋 คัดลอกแคปชัน</button>
  <pre class="cap">{cap}</pre>
</div>""")

    page = f"""<!doctype html>
<html lang="th"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>เล่าตำนาน — เรื่องเล่าทุกวัน</title>
<style>
body{{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:#1c1612;color:#f6efe6}}
.wrap{{max-width:560px;margin:0 auto;padding:18px 14px 50px}}
h1{{font-size:24px;margin:0 0 4px}} .sub{{color:#c9b8a4;margin:0 0 16px;font-size:15px}}
.card{{background:#2a221c;border-radius:18px;padding:14px;margin:0 0 20px;box-shadow:0 4px 18px rgba(0,0,0,.35)}}
.head{{display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
h2{{font-size:19px;margin:0}}
.badge{{background:#ffbe3b;color:#2a1c00;font-size:12px;font-weight:700;border-radius:20px;padding:3px 10px}}
.meta{{color:#c9b8a4;font-size:13px;margin:4px 0 10px}}
video{{width:100%;border-radius:12px;background:#000;aspect-ratio:9/16;max-height:70vh}}
.btn{{display:block;text-align:center;background:#ffbe3b;color:#2a1c00;font-weight:700;font-size:17px;text-decoration:none;
border:0;border-radius:14px;padding:14px;margin-top:12px;width:100%;box-sizing:border-box}}
.btn.alt{{background:#4a3d33;color:#f6efe6}}
.cap{{white-space:pre-wrap;font-family:inherit;font-size:14px;color:#d8cbbb;background:#1c1612;border-radius:10px;padding:10px;margin:10px 0 0}}
.how{{background:#2a221c;border-radius:14px;padding:12px 14px;font-size:14px;color:#d8cbbb;line-height:1.6;margin-bottom:18px}}
</style></head><body><div class="wrap">
<h1>🕯️ เล่าตำนาน</h1>
<p class="sub">เรื่องเล่าตำนานพื้นบ้าน · ภาพนิ่งเล่าเรื่อง · คลิปใหม่ทุกวัน</p>
<div class="how">วิธีลง TikTok: ① แตะ "บันทึกวิดีโอ" ② เปิดแอป TikTok → + → อัปโหลด ③ แตะ "คัดลอกแคปชัน" แล้ววาง → โพสต์<br>อยากได้หน้าปกแนวตั้ง: แตะ "บันทึกหน้าปก" แล้วตั้งเป็นปกคลิปในแอป TikTok</div>
{''.join(cards) or '<div class="how">คลิปแรกกำลังจะมา...</div>'}
</div>
<script>
function copyCap(b){{var t=b.getAttribute('data-cap');if(navigator.clipboard){{navigator.clipboard.writeText(t).then(function(){{b.textContent='✅ คัดลอกแล้ว!';setTimeout(function(){{b.textContent='📋 คัดลอกแคปชัน'}},1500)}})}}else{{window.prompt('คัดลอกข้อความนี้:',t)}}}}
</script></body></html>
"""
    open(os.path.join(docs, "index.html"), "w", encoding="utf-8").write(page)
    print("index:", len(eps), "episodes", [e["base"] for e in eps])


if __name__ == "__main__":
    main()
