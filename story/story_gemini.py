"""Gemini story writer for the Thai legend series "เล่าตำนาน".

Two stages (few requests, to stay inside the Gemini free-tier rate limits):
  1. make_outline(cfg, state)          -> title, caption, logline, 16-24 beats
  2. make_lines_batch(cfg, outline, i) -> Thai narration/dialogue lines for 3 beats at once
Both use responseSchema JSON so the output is always parsable.
"""
import json, os, time
import requests

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

BGS = ["house", "village", "temple", "forest", "river", "market"]
CAST = ["lung", "yai", "dek"]
MOODS = ["calm", "happy", "excited", "scared", "angry", "shocked", "sad", "smug"]
PROPS = ["none", "lamp", "jar", "basket", "bell", "garland", "amulet", "rope"]
SPEAKERS = ["narrator", "lung", "yai", "dek"]
BATCH = 3

CAST_DESC = """- ลุงแก้ว (lung): ชายวัยกลางคนหัวกลมแดง ใส่เสื้อเขียวคาดผ้าขาวม้า เป็นคนในหมู่บ้านที่พบเห็นเหตุการณ์ (เสียงผู้ชาย)
- ยายจัน (yai): หญิงสูงวัยหัวกลมแดง ผมมวย เสื้อเขียวเข้ม ปากจัดแต่ใจดี (เสียงผู้หญิง)
- เด็กน้อย (dek): เด็กในหมู่บ้านหัวกลมแดง ผมมวยคู่ เสื้อเขียวอ่อน ขี้สงสัย (เสียงผู้หญิง)
- ผู้เล่า (narrator): เสียงเล่าชายทุ้ม ช้า ชวนขนลุก เล่าเรื่องแทนทุกคน มีมุกขำ ๆ แทรกบ้าง (ไม่ปรากฏตัวในภาพ)"""

BG_DESC = """- house: บ้านไม้เก่าในหมู่บ้านตอนกลางคืน (ตะเกียง โต๊ะ หน้าต่าง ประตู)
- village: หมู่บ้านไทยโบราณตอนกลางคืน (บ้านไม้ยกพื้น ทางดิน ตะเกียง พระจันทร์)
- temple: วัดร้างตอนกลางคืน (โบสถ์ เจดีย์ ต้นโพธิ์)
- forest: ป่าทึบตอนกลางคืน (ต้นไม้ใหญ่ หมอก แสงจันทร์ หิ่งห้อย)
- river: ริมแม่น้ำตอนกลางคืน (ท่าเรือ เรือหางยาว กระทง แสงจันทร์)
- market: ตลาดเก่าตอนกลางคืน (ร้านไม้ รถเข็น เตาย่าง โคมไฟ ถนนเปียก)"""


def _post(key, model, prompt, schema, temperature=1.0):
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "responseMimeType": "application/json", "responseSchema": schema},
    }
    url = API.format(model=model) + "?key=" + key
    last = None
    for attempt in range(10):
        try:
            r = requests.post(url, json=body, timeout=120)
            if r.status_code == 429 or r.status_code >= 500:
                raise RuntimeError(f"gemini http {r.status_code}: {r.text[:160]}")
            if r.status_code >= 300:
                raise SystemExit(f"gemini http {r.status_code}: {r.text[:300]}")
            text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001 - rate limit / 503 spike / bad json -> back off and retry
            last = e
            print(f"gemini attempt {attempt + 1} failed: {str(e)[:120]}", flush=True)
            time.sleep(min(75, 12 + 12 * attempt))
    raise SystemExit(f"gemini failed: {last}")


def _outline_schema():
    return {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "caption": {"type": "string"},
            "logline": {"type": "string"},
            "beats": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "bg": {"type": "string", "enum": BGS},
                        "present": {"type": "array", "items": {"type": "string", "enum": CAST}},
                        "mood": {
                            "type": "object",
                            "properties": {a: {"type": "string", "enum": MOODS} for a in CAST},
                            "required": CAST,
                        },
                        "prop": {"type": "string", "enum": PROPS},
                        "note": {"type": "string"},
                    },
                    "required": ["bg", "present", "mood", "prop", "note"],
                },
            },
        },
        "required": ["title", "caption", "logline", "beats"],
    }


def _lines_schema(n):
    return {
        "type": "object",
        "properties": {
            "scenes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "lines": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {"who": {"type": "string", "enum": SPEAKERS}, "th": {"type": "string"}},
                                "required": ["who", "th"],
                            },
                        }
                    },
                    "required": ["lines"],
                },
            }
        },
        "required": ["scenes"],
    }


def make_outline(cfg, state):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set")
    n = int(cfg.get("beats", 21))
    recent = state.get("recent_titles", [])[-12:]
    recent_notes = [h.get("logline", "") for h in state.get("history", [])[-6:]]
    prompt = f"""คุณเป็นนักเล่าเรื่องตำนานไทยสำหรับช่อง TikTok "เล่าตำนาน" (เล่าเรื่องตำนานพื้นบ้านแบบชวนขนลุกเบา ๆ ความยาว 4-8 นาที)

วันนี้ให้แต่ง "ตำนาน" ขึ้นใหม่ 1 เรื่อง จบในตอน มี {n} ฉาก (beats) เรื่องต้องเล่าเป็นลำดับเวลา ตรงไปตรงมา คนฟังตามง่าย ห้ามวกไปวนมา ห้ามقطعฉากไปมาโดยไม่บอก
โครงเรื่องที่ต้องมี:
1) เปิดเรื่อง: แนะนำสถานที่ (เช่น หมู่บ้านหนึ่ง ริมแม่น้ำ วัดร้าง) และตัวละครหลัก 1-2 ฉาก
2) จุดเริ่ม: มีสิ่งแปลก ๆ เกิดขึ้น אחתชัดเจน เช่น ของหาย เสียงในคืนดื่น เงาในป่า แสงในวัด
3) ทวีความลึกลับ: เกิดอีก 2-3 ครั้ง หนักขึ้นเรื่อย ๆ แต่ละครั้งระบุเวลาให้ชัด (คืนแรก คืนที่สอง ต่อมา)
4) จุดพีค: ตัวละครเผชิญหน้ากับสิ่งที่เกิดขึ้น และเข้าใจความจริง
5) จบ: เปิดเผยที่มาของตำนาน (ทำไมคนจึงเรียกที่นี่ว่าอย่างนั้น / สิ่งของชิ้นนั้นมาจากไหน) + แง่คิดสั้น ๆ + ชวนติดตามตอนหน้า
ข้อห้าม: ไม่มีคำหยาบ ไม่มีความรุนแรงหรือเลือดสยอง ไม่มีการเมือง ไม่มีเรื่องเพศ ไม่ล้อเลียนศาสนาหรือบุคคลจริง (ความเชื่อพื้นบ้านให้เล่าแบบเคารพ) ไม่ก๊อปปี้การ์ตูนหรือช่องอื่น เป็นเรื่องเดิมของเราเอง

กติกาต่อ 1 beat:
- "bg": เลือก 1 จาก {BGS} — กระจายฉาก ให้ทุกฉากถูกใช้อย่างน้อย 1 ครั้ง และไม่ใช้ฉากเดิมติดกันเกิน 2 บีต
- "present": ตัวละครที่อยู่ในฉากนั้น (1-3 ตัว จาก {CAST}) ให้ผู้เล่าอยู่นอกภาพเสมอ (ฉากที่ไม่มีคน เช่น วิวหมู่บ้านหรือแม่น้ำ ให้ใส่ "lung" หรือ "dek" ยืนมองฉากนั้น)
- "mood": อารมณ์ของ lung, yai, dek (ตัวที่ไม่อยู่ในฉากก็ใส่ calm)
- "prop": พร็อพ 1 อย่าง (หรือ none) จาก {PROPS} ให้ตรงกับเนื้อหาฉาก
- "note": เหตุการณ์ของฉากนี้ 1 ประโยคไทย (20-80 ตัวอักษร) บอกชัดว่าใครทำอะไร ที่ไหน เมื่อไหร่ และต่อจากฉากก่อนอย่างไร

- "title": ชื่อตอนภาษาไทย สั้น น่าสงสัย ไม่เกิน 45 ตัวอักษร ไม่มี #
- "caption": คำบรรยายใต้คลิป 1-2 ประโยคภาษาไทย ชวนให้คนดู
- "logline": สรุปเรื่องทั้งเรื่อง 1 ประโยค
- ห้ามซ้ำชื่อตอนเก่าเหล่านี้: {json.dumps(recent, ensure_ascii=False)}
- หัวข้อที่เพิ่งทำไปแล้ว (หาหัวข้อใหม่): {json.dumps(recent_notes, ensure_ascii=False)}
ตอบเป็น JSON ตาม schema เท่านั้น"""
    out = _post(key, cfg.get("gemini_model", "gemini-3.5-flash-lite"), prompt, _outline_schema())
    return validate_outline(out, cfg)


def validate_outline(out, cfg):
    errs = []
    if not isinstance(out.get("title"), str) or not out["title"].strip():
        errs.append("title")
    if not isinstance(out.get("caption"), str) or not out["caption"].strip():
        errs.append("caption")
    beats = out.get("beats")
    if not isinstance(beats, list) or not (12 <= len(beats) <= 26):
        errs.append("beats count")
    else:
        for i, b in enumerate(beats):
            if b.get("bg") not in BGS:
                errs.append(f"beat {i + 1} bg")
            pres = [a for a in (b.get("present") or []) if a in CAST]
            if not pres:
                errs.append(f"beat {i + 1} present")
            b["present"] = pres
            mood = b.get("mood") or {}
            b["mood"] = {a: (mood.get(a) if mood.get(a) in MOODS else "calm") for a in CAST}
            b["prop"] = b.get("prop") if b.get("prop") in PROPS else "none"
            b["note"] = (b.get("note") or "").strip()
    if errs:
        raise ValueError("bad outline: " + ", ".join(errs))
    out["title"] = out["title"].strip().lstrip("#")
    out["caption"] = out["caption"].strip()
    return out


def make_lines_batch(cfg, outline, idxs, prev_tail):
    key = os.environ.get("GEMINI_API_KEY")
    beats = outline["beats"]
    blocks = []
    for i in idxs:
        b = beats[i]
        pos = "เปิดเรื่อง" if i == 0 else ("ปิดเรื่อง" if i == len(beats) - 1 else "กลางเรื่อง")
        nxt = beats[i + 1]["note"] if i + 1 < len(beats) else "จบเรื่อง (ปิดด้วยการเปิดเผยที่มาของตำนาน + แง่คิด + ชวนติดตามตอนหน้า)"
        blocks.append(f"ฉากที่ {i + 1} ({pos}): bg={b['bg']}, ตัวละครในฉาก={b['present']}, พร็อพ={b['prop']}\n"
                      f"   เหตุการณ์: {b['note']}\n   ฉากถัดไป: {nxt}")
    prompt = f"""เขียนบทเสียงเล่าภาษาไทยสำหรับการ์ตูนภาพนิ่งเล่าตำนาน "เล่าตำนาน" จำนวน {len(idxs)} ฉากติดกัน

เรื่อง: {outline['title']} — {outline['logline']}
คำพูดท้ายฉากก่อนหน้า: {json.dumps(prev_tail, ensure_ascii=False)}

ฉากที่ต้องเขียน (เรียงตามนี้): 
{chr(10).join(blocks)}

ตัวละคร/เสียง:
{CAST_DESC}

เขียน "scenes" ให้มี {len(idxs)} ฉาก ตามลำดับข้างบน แต่ละฉากมี "lines" 4-5 บรรทัด รวมกันประมาณ 180-250 ตัวอักษรไทย (เล่าช้า ๆ ประมาณ 16-22 วินาที):
- who: "narrator" เป็นส่วนใหญ่ (3-4 บรรทัด), บางบรรทัดเป็น "lung"/"yai"/"dek" พูดเอง 1-2 บรรทัดให้เห็นนิสัย
- th: ภาษาไทยพูดง่าย ๆ ธรรมชาติ เหมือนเล่านิทานปากเปล่าให้คนแก่และเด็กฟังพร้อมกัน แต่ละบรรทัดสั้น 1 ประโยค (12-70 ตัวอักษร) ห้ามใส่ emoji
- ลำดับเหตุการณ์ต้องชัด: ใช้คำเชื่อมบอกเวลา เช่น "คืนนั้น", "รุ่งเช้า", "ต่อมา", "แต่แล้ว", "จนกระทั่ง", "หลังจากนั้น"
- ห้ามวกไปวนมา ห้ามกระโดดไปเรื่องอื่น ห้ามพูดซ้ำความเดิม ต้องเล่าต่อจากฉากก่อนหน้าเสมอ
- ต้องอ้างถึงสิ่งที่เห็นในภาพของฉากนั้น (สถานที่ ตัวละคร พร็อพ) ให้ตรง
- ฉากสุดท้ายของเรื่อง: เปิดเผยที่มาของตำนานให้เข้าใจชัด แล้วแง่คิดสั้น ๆ ปิดด้วยชวนติดตามตอนหน้า
- ห้ามมีคำหยาบ/รุนแรง/การเมือง/เรื่องเพศ และไม่ล้อเลียนศาสนา
ตอบเป็น JSON ตาม schema เท่านั้น"""
    out = _post(key, cfg.get("gemini_model", "gemini-3.5-flash-lite"), prompt, _lines_schema(len(idxs)))
    scenes = out.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != len(idxs):
        raise ValueError(f"expected {len(idxs)} scenes, got {len(scenes) if isinstance(scenes, list) else '?'}")
    return [validate_lines(sc.get("lines"), cfg) for sc in scenes]


def validate_lines(lines, cfg):
    if not isinstance(lines, list):
        raise ValueError("lines not list")
    clean = []
    for ln in lines:
        who = ln.get("who") if ln.get("who") in SPEAKERS else "narrator"
        th = " ".join((ln.get("th") or "").split())
        th = th.replace('"', "").replace("“", "").replace("”", "")
        if 6 <= len(th) <= 110:
            clean.append({"who": who, "th": th})
    total = sum(len(l["th"]) for l in clean)
    if not (3 <= len(clean) <= 7) or not (110 <= total <= 340):
        raise ValueError(f"bad lines: n={len(clean)} chars={total}")
    return clean


def make_story(cfg, state):
    outline = make_outline(cfg, state)
    beats = outline["beats"]
    print("outline:", outline["title"], "|", len(beats), "beats", flush=True)
    out_beats, tail = [], []
    idxs_all = list(range(len(beats)))
    for start in range(0, len(beats), BATCH):
        idxs = idxs_all[start:start + BATCH]
        got = None
        for attempt in range(4):
            try:
                got = make_lines_batch(cfg, outline, idxs, tail)
                break
            except Exception as e:  # noqa: BLE001
                print(f"lines batch {start + 1}-{start + len(idxs)} attempt {attempt + 1} failed: {str(e)[:120]}", flush=True)
                time.sleep(3 + 4 * attempt)
        if got is None:
            raise SystemExit(f"could not write lines for beats {start + 1}..{start + len(idxs)}")
        for i, lines in zip(idxs, got):
            b2 = dict(beats[i])
            b2["lines"] = lines
            out_beats.append(b2)
            print(f"  beat {i + 1}/{len(beats)} [{b2['bg']}] {len(lines)} lines, {sum(len(l['th']) for l in lines)} chars", flush=True)
        tail = [l["th"] for l in got[-1][-2:]]
        time.sleep(2.5)
    story = {"title": outline["title"], "caption": outline["caption"], "logline": outline["logline"], "beats": out_beats}
    total = sum(len(l["th"]) for bb in out_beats for l in bb["lines"])
    print("story:", len(out_beats), "beats,", total, "chars", flush=True)
    return story
