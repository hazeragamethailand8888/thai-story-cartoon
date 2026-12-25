"""Gemini story writer for the Thai comedy series "บ้านนี้มีเรื่อง".

Two stages (few requests, to stay inside the Gemini free-tier rate limits):
  1. make_outline(cfg, state)          -> title, caption, logline, 16-20 beats
  2. make_lines_batch(cfg, outline, i) -> Thai narration/dialogue lines for 3 beats at once
Both use responseSchema JSON so the output is always parsable.
"""
import json, os, time
import requests

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

BGS = ["room", "kitchen", "market", "street"]
CAST = ["mom", "lulu", "ben"]
MOODS = ["calm", "happy", "excited", "laugh", "angry", "shocked", "sad", "smug"]
PROPS = ["none", "bag", "phone", "pot", "money", "chili", "fish", "box", "banana"]
SPEAKERS = ["narrator", "mom", "lulu", "ben"]
BATCH = 3

CAST_DESC = """- แม่ (mom): แม่บ้านวัย 40 กว่า ๆ ผมมวย ใส่ผ้ากันเปื้อน ขี้บ่น เสียงดัง แต่รักลูกมาก (เสียงผู้หญิง)
- ลูลู่ (lulu): ลูกสาวคนเล็ก วัย 8 ขวบ ผมทวินเทล เสื้อเหลือง ขี้เล่น ช่างเจรจา ชอบเอาตัวรอด (เสียงผู้หญิง)
- เบน (ben): ลูกชายคนโต วัยรุ่น เสื้อฮู้ดเขียว ขี้เกียจ ปากจัด ชอบแกล้งน้องแต่ก็รักน้อง (เสียงผู้ชาย)
- ผู้เล่า (narrator): เสียงเล่าชาย ตลก กวน ๆ เล่าเรื่องแทนทุกคน มีมุกตลกแทรกทุกช่วง (ไม่ปรากฏตัวในภาพ)"""

BG_DESC = """- room: ห้องนั่งเล่นในบ้าน (โซฟา โต๊ะ หน้าต่าง)
- kitchen: ครัวในบ้าน (เตา หม้อ ตู้เย็น)
- market: ตลาดกลางคืน (รถเข็นอาหาร เตาย่าง ป้ายไฟ)
- street: ถนนร้านแถวหน้าบ้าน (รถเข็น รั้ว ถนน)"""


def _post(key, model, prompt, schema, temperature=1.0):
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "responseMimeType": "application/json", "responseSchema": schema},
    }
    url = API.format(model=model) + "?key=" + key
    last = None
    for attempt in range(5):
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
        except Exception as e:  # noqa: BLE001 - rate limit / bad json -> back off and retry
            last = e
            print(f"gemini attempt {attempt + 1} failed: {str(e)[:120]}", flush=True)
            time.sleep(12 + 10 * attempt)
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
    n = int(cfg.get("beats", 18))
    recent = state.get("recent_titles", [])[-12:]
    recent_notes = [h.get("logline", "") for h in state.get("history", [])[-6:]]
    prompt = f"""คุณเป็นนักเขียนบทการ์ตูนเล่าเรื่องตลก ๆ ภาษาไทย สำหรับช่อง TikTok "บ้านนี้มีเรื่อง" (การ์ตูนตลกชีวิตครอบครัว ความยาว 4-8 นาที)

ตัวละครประจำเรื่อง (ห้ามเปลี่ยนชื่อ/นิสัย):
{CAST_DESC}

ฉากที่วาดได้:
{BG_DESC}

วันนี้ให้เขียนโครงเรื่องตลกสดใหม่ 1 เรื่อง เป็นตอนจบในตัว (ไม่ต้องต่อตอน) มี {n} ฉาก (beats) เรื่องต้องมี: จุดเริ่มตลก -> ปัญหา -> ปมยุ่งขึ้นเรื่อย ๆ 2-3 รอบ -> จุดพีค -> บทสรุปตลก ๆ กลับด้าน (punchline)
ข้อห้าม: ไม่มีคำหยาบ ไม่มีความรุนแรง ไม่มีการเมือง ไม่มีเรื่องเพศ ไม่ล้อเลียนบุคคลจริง ไม่ก๊อปปี้การ์ตูนหรือช่องอื่น เป็นเรื่องเดิมของเราเอง

กติกาต่อ 1 beat:
- "bg": เลือก 1 จาก {BGS} — ต้องกระจายฉาก ให้แต่ละฉากถูกใช้อย่างน้อย 2 ครั้ง และไม่ใช้ฉากเดิมติดกันเกิน 2 บีต
- "present": ตัวละครที่อยู่ในฉากนั้น (1-3 ตัว จาก {CAST}) ให้ผู้เล่าอยู่นอกภาพเสมอ
- "mood": อารมณ์ของ mom, lulu, ben (ตัวที่ไม่อยู่ในฉากก็ใส่ calm)
- "prop": พร็อพ 1 อย่าง (หรือ none) จาก {PROPS} ให้ตรงกับเนื้อหาฉาก
- "note": สรุปเหตุการณ์ของฉากนี้ 1 ประโยคไทย (20-80 ตัวอักษร) บอกว่าฉากนี้มีมุกอะไร

- "title": ชื่อตอนภาษาไทย สั้น กวน ๆ มีอารมณ์ขัน ไม่เกิน 45 ตัวอักษร ไม่มี #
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
    if not isinstance(beats, list) or not (12 <= len(beats) <= 24):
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
    blocks, cur = [], None
    for i in idxs:
        b = beats[i]
        pos = "เปิดเรื่อง" if i == 0 else ("ปิดเรื่อง" if i == len(beats) - 1 else "กลางเรื่อง")
        nxt = beats[i + 1]["note"] if i + 1 < len(beats) else "จบเรื่อง (ปิดด้วยมุกตลกปิดเรื่อง + ชวนติดตามตอนหน้าเบา ๆ)"
        blocks.append(f"ฉากที่ {i + 1} ({pos}): bg={b['bg']}, ตัวละครในฉาก={b['present']}, พร็อพ={b['prop']}\n"
                      f"   เหตุการณ์: {b['note']}\n   ฉากถัดไป: {nxt}")
    prompt = f"""เขียนบทพูด/เสียงเล่าภาษาไทยสำหรับการ์ตูนตลกสั้น "บ้านนี้มีเรื่อง" จำนวน {len(idxs)} ฉากติดกัน

เรื่อง: {outline['title']} — {outline['logline']}
คำพูดท้ายฉากก่อนหน้า: {json.dumps(prev_tail, ensure_ascii=False)}

ฉากที่ต้องเขียน (เรียงตามนี้):
{chr(10).join(blocks)}

ตัวละคร/เสียง:
{CAST_DESC}

เขียน "scenes" ให้มี {len(idxs)} ฉาก ตามลำดับข้างบน แต่ละฉากมี "lines" 4-6 บรรทัด รวมกันประมาณ 260-330 ตัวอักษรไทย (พูดประมาณ 18-23 วินาที) เพื่อให้เรื่องยาวครบ 4-8 นาที:
- who: "narrator" (เสียงผู้เล่า) เป็นส่วนใหญ่, บางบรรทัดเป็น "mom"/"lulu"/"ben" พูดเองให้ตลก (ประมาณ 1-3 บรรทัดต่อฉาก)
- th: ภาษาไทยพูดธรรมชาติ ตลก ขบขัน แบบเล่าเรื่องปากเปล่า แต่ละบรรทัด 15-90 ตัวอักษร
- ห้ามมีคำหยาบ/รุนแรง/การเมือง/เรื่องเพศ, ห้ามใส่ emoji
- ต้องอ้างถึงสิ่งที่เห็นในภาพของฉากนั้น (ฉาก/ตัวละคร/พร็อพ) ให้ตรง
- ฉากสุดท้ายของเรื่อง: ปิดเรื่องด้วยมุกตลกกลับด้าน แล้วชวนติดตามตอนหน้า
- ต่อเนื่องจากคำพูดท้ายฉากก่อนหน้า ห้ามซ้ำคำหรือมุกเดิม ๆ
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
    if not (3 <= len(clean) <= 7) or not (130 <= total <= 430):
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
