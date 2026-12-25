"""Audio kit for automated episodes: playful marimba music + light SFX + voice-over.
Set music=False (and cues=[]) for voice-only episodes."""
import os, subprocess, wave
import numpy as np

SR = 48000
FF = subprocess.check_output(["python3", "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"]).decode().strip()


def _midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _marimba(freq, dur=0.5, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t * 7)
    s += 0.35 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t * 20)
    s += 0.15 * np.sin(2 * np.pi * freq * 10 * t) * np.exp(-t * 45)
    return s * amp


def _bass(freq, dur=0.45, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2 * t)
    return s * (np.minimum(1, t * 60) * np.exp(-t * 4)) * amp


def _shaker(amp=1.0, seed=7):
    rng = np.random.default_rng(seed)
    n = int(SR * 0.05)
    return rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 90) * amp


def _tone(freq, dur=0.12, amp=1.0, harm=0.3, decay=18):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2 * np.pi * freq * t) + harm * np.sin(2 * np.pi * freq * 2 * t)
    return s * (np.minimum(1, t * 220) * np.exp(-t * decay)) * amp


def _whoosh(dur=0.42, amp=1.0, k=22, seed=3):
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    w = np.convolve(rng.standard_normal(n), np.ones(k) / k, mode="same")
    return w * np.sin(np.pi * t / dur) ** 2 * amp


def _thump(amp=1.0):
    t = np.arange(int(SR * 0.16)) / SR
    f = 130 * np.exp(-t * 16) + 55
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22) * amp


def _boing(amp=1.0):
    t = np.arange(int(SR * 0.42)) / SR
    f = 240 * (3.0 ** (t / 0.42)) * (1 + 0.07 * np.sin(2 * np.pi * 17 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.minimum(1, t * 90) * np.exp(-t * 4.6)) * amp


def _ding(amp=1.0):
    t = np.arange(int(SR * 0.9)) / SR
    s = np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 1975.5 * t) + 0.3 * np.sin(2 * np.pi * 2637 * t)
    return s * np.exp(-t * 6) * amp


def _decode(path, sr=SR):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0


def build_mix(vo, cues, dur, out_wav, with_music=True):
    """vo: [{'path', 'lead', 'who'}] in line order; cues: [(kind, time)]; writes 48 kHz stereo wav."""
    N = int(SR * dur)
    mix = np.zeros((N, 2), dtype=np.float64)

    def add(sig, start, gain=1.0, pan=0.0):
        i0 = int(start * SR)
        if i0 >= N or i0 + len(sig) <= 0:
            return
        if i0 < 0:
            sig = sig[-i0:]
            i0 = 0
        sig = sig[: N - i0]
        l = gain * (1.0 - max(0.0, pan))
        r = gain * (1.0 + min(0.0, pan))
        mix[i0:i0 + len(sig), 0] += sig * l
        mix[i0:i0 + len(sig), 1] += sig * r

    # ---------- background music: 120 BPM, C - Am - F - G ----------
    beat, bar = 0.5, 2.0
    chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    roots = [48, 45, 41, 43]
    lines = {
        0: [(0.0, 72, .5), (0.5, 76, .5), (1.0, 79, .75), (2.0, 76, .5), (3.0, 74, .5)],
        1: [(0.0, 72, .5), (0.5, 76, .5), (1.0, 79, .5), (1.5, 81, .5), (2.0, 79, .75), (3.0, 76, .5)],
        2: [(0.0, 77, .5), (0.5, 81, .5), (1.0, 84, .75), (2.0, 81, .5), (3.0, 79, .5)],
        3: [(0.0, 79, .5), (0.5, 83, .5), (1.0, 86, .5), (2.0, 83, .5), (2.5, 84, .5), (3.0, 86, .5)],
    }
    music = np.zeros((N, 2), dtype=np.float64)

    def madd(sig, start, gain=1.0, pan=0.0):
        i0 = int(start * SR)
        if i0 >= N:
            return
        sig = sig[: N - i0]
        if not with_music:
            return
        music[i0:i0 + len(sig), 0] += sig * gain * (1.0 - max(0.0, pan))
        music[i0:i0 + len(sig), 1] += sig * gain * (1.0 + min(0.0, pan))

    for b in range(int(np.ceil(dur / bar))):
        t0, ci = b * bar, b % 4
        for bo in (0.0, 2.0):
            madd(_bass(_midi(roots[ci]), 0.42, 0.30), t0 + bo * beat)
        arp = [chords[ci][0], chords[ci][1], chords[ci][2], chords[ci][1]] * 2
        for i, m in enumerate(arp):
            madd(_marimba(_midi(m), 0.35, 0.15), t0 + i * beat / 2, pan=-0.25 if i % 2 else 0.25)
        for bo, m, w in lines[ci]:
            madd(_marimba(_midi(m), 0.45, 0.21), t0 + bo * beat)
        for i in range(8):
            madd(_shaker(0.05, seed=7 + b), t0 + i * beat / 2, pan=0.35 if i % 2 else -0.35)
    if with_music:
        music *= 0.26 / (np.max(np.abs(music)) or 1.0)
        mix += music

    # ---------- SFX ----------
    for kind, tt in cues:
        if kind == "whoosh":
            add(_whoosh(0.38, 0.13, seed=3 + len(kind)), tt, pan=-0.1)
        elif kind == "thump":
            add(_thump(0.14), tt, pan=0.15)
        elif kind == "boing":
            add(_boing(0.20), tt, pan=0.15)
        elif kind == "ding":
            add(_ding(0.14), tt, pan=-0.1)

    # ---------- voice-over ----------
    for i, v in enumerate(vo):
        a = _decode(v["path"])
        a = a / (np.max(np.abs(a)) or 1.0)
        pan = -0.22 if v.get("who") in ("lulu", "mom") else 0.22
        add(a, float(v["start"]) - float(v["lead"]), 0.95, pan)

    peak = float(np.max(np.abs(mix)))
    if peak > 0.98:
        mix *= 0.98 / peak
    out = np.clip(mix, -1, 1)
    os.makedirs(os.path.dirname(out_wav), exist_ok=True)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    print("audio:", out_wav, "dur", dur, "peak", round(peak, 3), flush=True)
