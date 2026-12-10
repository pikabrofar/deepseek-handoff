"""Audio for Studio Shorts (story/audio critique 2026-11-11).
  python studio_work/audio.py sfx              -> (re)synthesise the SFX library in sfx/ (whoosh boom hit knock tap footsteps poof siren riser ding heartbeat creak)
  python studio_work/audio.py tighten <dir>    -> narration gaps > 0.15 s cut to 0.15 s (keeps narration.raw.mp3 / narration.raw.words.json), shifts word times
  python studio_work/audio.py audit <dir>      -> hard audio gate on video.mp4: LUFS -14 +-1, true peak <= -1, first 100 ms loudness, voice gaps,
                                                  music 4-8 dB under voice, SFX on >= 80% of cuts, twist word time. Exit 1 on FAIL.
"""
import json, os, re, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(ROOT, "sfx"); SR = 48000


def wav(path, x):
    x = np.clip(x / max(1e-9, np.abs(x).max()) * 0.89, -1, 1)  # peak -1 dBFS
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


def synth():
    os.makedirs(SFX, exist_ok=True); rng = np.random.default_rng(7)
    def t(d): return np.arange(int(d * SR)) / SR
    def env(n, a, r): e = np.ones(n); ai = int(a * SR); ri = int(r * SR); e[:ai] = np.linspace(0, 1, ai) if ai else 1; e[-ri:] *= np.linspace(1, 0, ri) ** 2; return e
    def bp(x, lo, hi):
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
    def sweep_noise(d, f0, f1):  # band-limited noise whose band slides f0 -> f1 (STFT-ish in 20 ms blocks)
        n = int(d * SR); out = np.zeros(n); blk = int(0.02 * SR); noise = rng.standard_normal(n + blk)
        for i in range(0, n, blk):
            k = i / n; fc = f0 * (f1 / f0) ** k; seg = bp(noise[i:i + blk * 2], fc * 0.5, fc * 1.6)[:min(blk, n - i)]
            out[i:i + len(seg)] = seg
        return out
    lib = {}
    w = sweep_noise(0.45, 300, 3500) * np.sin(np.pi * np.linspace(0, 1, int(0.45 * SR))) ** 1.5; lib["whoosh"] = w
    tb = t(1.2); lib["boom"] = (np.sin(2 * np.pi * (55 - 25 * tb) * tb) * np.exp(-tb * 3.2) + 0.4 * bp(rng.standard_normal(len(tb)), 30, 400) * np.exp(-tb * 8))
    th = t(0.35); lib["hit"] = np.sin(2 * np.pi * 90 * th) * np.exp(-th * 14) + 0.5 * bp(rng.standard_normal(len(th)), 200, 4000) * np.exp(-th * 30)
    tk = t(0.18); knock1 = np.sin(2 * np.pi * 180 * tk) * np.exp(-tk * 40) + 0.6 * bp(rng.standard_normal(len(tk)), 300, 2500) * np.exp(-tk * 60)
    gap = np.zeros(int(0.17 * SR)); lib["knock"] = np.concatenate([knock1, gap, knock1, gap, knock1])
    tt = t(0.08); lib["tap"] = bp(rng.standard_normal(len(tt)), 1500, 7000) * np.exp(-tt * 90)
    st = bp(rng.standard_normal(int(0.12 * SR)), 80, 1500) * np.exp(-t(0.12) * 35); lib["footsteps"] = np.concatenate([np.concatenate([st, np.zeros(int(0.33 * SR))]) for _ in range(4)])
    tp = t(0.5); lib["poof"] = bp(rng.standard_normal(len(tp)), 150, 2500) * np.exp(-tp * 7) * env(len(tp), 0.01, 0.2)
    ts_ = t(2.0); lib["siren"] = np.sin(2 * np.pi * np.cumsum(700 + 250 * np.sin(2 * np.pi * 0.8 * ts_)) / SR) * env(len(ts_), 0.05, 0.3)
    tr = t(1.5); lib["riser"] = sweep_noise(1.5, 200, 6000) * (tr / 1.5) ** 2
    tdg = t(1.0); lib["ding"] = (np.sin(2 * np.pi * 1320 * tdg) + 0.5 * np.sin(2 * np.pi * 2640 * tdg)) * np.exp(-tdg * 4)
    hb = t(0.12); beat = np.sin(2 * np.pi * 50 * hb) * np.exp(-hb * 30); lib["heartbeat"] = np.concatenate([beat, np.zeros(int(0.18 * SR)), beat * 0.7, np.zeros(int(0.55 * SR))] * 2)
    tc = t(0.9); lib["creak"] = np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(2 * np.pi * 7 * tc)) / SR) * env(len(tc), 0.05, 0.3) * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 31 * tc)))
    # Real Kenney CC0 recordings replaced most of these on 2026-11-20 (synth copies in sfx/_synth); never overwrite an existing file.
    for k, x in lib.items():
        if not os.path.exists(os.path.join(SFX, k + ".wav")): wav(os.path.join(SFX, k + ".wav"), x)
    print("sfx:", ", ".join(sorted(lib)))


def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def tighten(d, keep=0.15):
    """Cut every voice gap > keep s to keep s; word times shift. Idempotent: always works from narration.raw.*"""
    raw_mp3, raw_w = f"{d}/narration.raw.mp3", f"{d}/narration.raw.words.json"
    if not os.path.exists(raw_mp3):
        os.replace(f"{d}/narration.mp3", raw_mp3); os.replace(f"{d}/narration.words.json", raw_w)
    W = json.load(open(raw_w, encoding="utf8")); x = pcm(raw_mp3)
    segs, words, cur, removed = [], [], 0.0, 0.0
    t0 = max(0.0, W[0][1] - 0.02)  # first word at ~0.00 (FORMULA: first word at 0.00 s)
    pos = t0
    for i, (w, a, b) in enumerate(W):
        if i > 0:
            g = a - W[i - 1][2]; kk = 0.08 if W[i - 1][0].rstrip('"”’').endswith((",", ";", ":")) else keep  # commas 0.08 s, sentences 0.15 s
            if g > kk: segs.append((pos, W[i - 1][2] + kk / 2)); pos = a - kk / 2
        words.append([w, a, b])
    segs.append((pos, min(len(x) / SR, W[-1][2] + 0.25)))
    out, shift, nw, wi = [], [], [], 0
    acc = 0.0
    for s, e in segs:
        out.append(x[int(s * SR):int(e * SR)])
        while wi < len(words) and words[wi][1] < e:
            nw.append([words[wi][0], round(words[wi][1] - s + acc, 3), round(words[wi][2] - s + acc, 3)]); wi += 1
        acc += e - s
    y = np.concatenate(out); fade = int(0.004 * SR)
    p = f"{d}/narration.tight.f32"; y.astype(np.float32).tofile(p)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", p, "-c:a", "libmp3lame", "-b:a", "192k", f"{d}/narration.mp3"], check=True)
    os.remove(p); json.dump(nw, open(f"{d}/narration.words.json", "w", encoding="utf8"))
    before = W[-1][2] - W[0][1]; after = nw[-1][2]
    print(f"tighten: {before:.1f} s -> {after:.1f} s ({before - after:.1f} s of gaps removed)")
    return after


def gaps(words):
    return [round(words[i][1] - words[i - 1][2], 3) for i in range(1, len(words))]


def audit(d, twist_max=2.6):
    """Hard audio gate on video.mp4. Returns (ok, metrics)."""
    W = json.load(open(f"{d}/narration.words.json", encoding="utf8")); plan = json.load(open(f"{d}/bplan.json"))
    meta = json.load(open(f"{d}/build/meta.json")) if os.path.exists(f"{d}/build/meta.json") else {}
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{d}/video.mp4", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    mix = pcm(f"{d}/video.mp4"); voice = pcm(f"{d}/narration.mp3")
    n = min(len(mix), len(voice)); win = int(0.1 * SR)
    def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-9)
    w100 = [rms(mix[i:i + win]) for i in range(0, n - win, win)]
    first = w100[0] / (np.median(w100) + 1e-9)
    speech = np.zeros(n, bool)
    for w, a, b in W: speech[int(a * SR):int(b * SR)] = True
    # stems by subtraction (reviewer method): least-squares voice gain in speech, residual = music + SFX; gap measured during speech
    sp = speech[:n]; v, mx_ = voice[:n], mix[:n]
    best = None
    for lag in range(-600, 601, 40):  # small alignment search (encoder delay)
        vv = np.roll(v, lag); g = float(np.dot(mx_[sp], vv[sp]) / (np.dot(vv[sp], vv[sp]) + 1e-9)); r_ = rms(mx_[sp] - g * vv[sp])
        if best is None or r_ < best[0]: best = (r_, g, lag)
    music_gap = 20 * np.log10(rms(best[1] * np.roll(v, best[2])[sp]) / best[0])
    if os.path.exists(f"{d}/build/music_stem.wav"):  # exact: pre-master voice vs ducked music stem during speech
        ms_ = pcm(f"{d}/build/music_stem.wav"); k_ = min(len(ms_), n)
        music_gap = 20 * np.log10(rms(v[:k_][sp[:k_]]) / rms(ms_[:k_][sp[:k_]]))
    cuts = [s["t"] for s in plan["shots"][1:]]
    cues = set(round(c["t"], 2) for c in json.load(open(f"{d}/build/cues.json")) if c["name"] != "cut") if os.path.exists(f"{d}/build/cues.json") else set()
    covered = sum(1 for c in cuts if any(abs(c - x) < 0.35 for x in cues)) / max(1, len(cuts))
    g = gaps(W); big = [x for x in g if x > 0.4]; pause = sum(max(0, x) for x in g if x > 0.15) / W[-1][2]
    tw = meta.get("info", {}).get("twist")
    m = {"lufs": I, "true_peak": TP, "first100": round(first, 2), "music_gap_db": round(music_gap, 1), "sfx_cut_cover": round(covered, 2),
         "gaps_over_0.4": len(big), "pause_pct": round(pause * 100, 1), "twist_s": tw}
    bad = []
    if not -15 <= I <= -13: bad.append(f"LUFS {I}")
    if TP > -0.9: bad.append(f"true peak {TP}")
    if first < 0.8: bad.append(f"first 100 ms {first:.2f} < 0.8")
    # stem gap reads ~3 dB higher than the reviewer's mix-subtraction measure (it7: 10.9 vs 8.1); band = 6-8 dB on that measure
    if not 8 <= music_gap <= 11: bad.append(f"music gap {music_gap:.1f} dB on stems (target 8-11 = 5-8 dB by subtraction)")
    s2 = os.path.exists(f"{d}/sfx.json") and isinstance(json.load(open(f"{d}/sfx.json")), dict)   # sfx2: no whoosh on every cut (research/SFX_RULES.md)
    if covered < (0.4 if s2 else 0.8): bad.append(f"SFX on {covered:.0%} of cuts")
    if big: bad.append(f"{len(big)} voice gaps > 0.4 s")
    if tw is not None and tw > twist_max: bad.append(f"twist at {tw:.2f} s > {twist_max}")
    print("AUDIO " + json.dumps(m)); print("AUDIO GATE " + ("FAIL: " + "; ".join(bad) if bad else "ok"))
    return not bad, m


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sfx": synth()
    elif a[0] == "tighten": tighten(a[1])
    elif a[0] == "audit": sys.exit(0 if audit(a[1])[0] else 1)
