# sfxplan: rule-based sfx.json ("lib": "sfx2") for a Blender Short - rules: research/SFX_RULES.md
#   python anim_work/bs/sfxplan.py <video_dir>
# reads bplan.json, narration.words.json, narration.mp3, capstyle.json, overlays.json, sfx_extra.json (all optional except the first three)
# and sfx2/catalog.json; writes <dir>/sfx.json (an old list-style sfx.json is kept as build/sfx_v1.json). assemble_b.py mixes it.
import sys, os, re, json, math, random, zlib, itertools, subprocess
from array import array   # no numpy: anim_work/bs/inspect.py (Blender helper) shadows the stdlib module numpy imports
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); BS = os.path.dirname(os.path.abspath(__file__))
CAT = {e["name"]: e for e in json.load(open(os.path.join(ROOT, "sfx2", "catalog.json"), encoding="utf8"))}
# peak dB re voice RMS (files peak at -3 dBFS); beds: RMS 28 dB under the voice
LV = {"impact": 13, "braam": 10, "riser": 7, "w3": 11, "w2": 9, "w1": 7, "action": 8, "motif": 9, "animal": 7, "vehicle": 8, "step": 4, "body": 6, "ui": 7}
BED_DB = -28   # bed RMS re voice RMS; bed peaks are capped at the voice RMS (sparse crackle / horn beds)
LOCO = {"walk": 1.0, "limp_walk": 1.0, "oldwalk": 1.4, "sleepwalk": 1.8, "sneak": 1.2, "run": 0.8, "scared_run": 0.8, "carry_run": 0.8}
ONE = {  # action -> (sound or pool prefix, delay s after the clip starts, level)
    "gasp": ("body/pant_man", 0.05, "body"), "cough": ("body/cough_man", 0.12, "body"), "lie_cough": ("body/cough_man", 0.12, "body"),
    "cry": ("body/sniff", 0.3, "body"), "shiver": ("body/teeth_chatter", 0.1, "body"), "shiver_sit": ("body/teeth_chatter", 0.1, "body"),
    "hug": ("foley/grab", 0.1, "action"), "side_hug": ("foley/grab", 0.1, "action"), "hug7": ("foley/grab", 0.1, "action"),
    "push": ("foley/grab", 0.15, "action"), "pull": ("foley/grab", 0.15, "action"), "tug": ("foley/grab", 0.15, "action"),
    "lift": ("foley/grab", 0.15, "action"), "drag": ("foley/grab", 0.15, "action"), "reach_down": ("foley/grab", 0.2, "action"),
    "fall_back": ("foley/bodyfall", 0.35, "action"), "fall": ("foley/bodyfall", 0.35, "action"), "trip": ("foley/bodyfall", 0.4, "action"),
    "jump_down": ("foot/jump_land", 0.45, "action"), "celebrate_jump": ("foot/jump_land", 0.4, "action"),
    "throw": ("whoosh/s_", 0.2, "w1"), "knock": ("door/knock_wood", 0.1, "action"),
    "feed": ("animal/pigeon", 0.5, "animal"), "feed_sit": ("animal/pigeon", 0.5, "animal"),
}
RHYTHM = {"cpr": (0.55, 0.1375, "foley/grab"), "hammer": (0.5, 0.125, "impact/wood_thud")}   # period, hit phase, pool
LOW = ("kneel", "cpr", "sit", "lie", "scream", "ride")   # low poses: standing -> low gets a cloth grab
MOTIFS = ["magic/bowl_strike", "magic/chimes_wind", "magic/gliss_up", "magic/musicbox_do", "magic/finger_cymbal", "magic/idea",
          "magic/triangle", "magic/sleigh_bells", "magic/glass_ting", "magic/mbira"]


def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def main(d):
    P = json.load(open(os.path.join(d, "bplan.json"), encoding="utf8")); W = json.load(open(os.path.join(d, "narration.words.json"), encoding="utf8"))
    J = lambda f, dflt: json.load(open(os.path.join(d, f), encoding="utf8")) if os.path.exists(os.path.join(d, f)) else dflt
    caps, ovl, extra = J("capstyle.json", {}), J("overlays.json", []), J("sfx_extra.json", [])
    rng = random.Random(zlib.crc32(os.path.basename(d).encode()))
    x = array("h"); x.frombytes(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(d, "narration.mp3"), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                                               capture_output=True, check=True).stdout)
    L = len(x) / 8000; seg = [v for _, a, b in W for v in x[int(a * 8000):int(b * 8000)]]
    V = 10 * math.log10(sum(v * v for v in seg) / max(1, len(seg)) / 32768 ** 2 + 1e-12)   # voice RMS during words, dBFS
    SH = P["shots"]
    for s in SH: s.setdefault("t", W[s["w"]][1] if s.get("w") else 0.0)
    SH[0]["t"] = 0.0; T = [s["t"] for s in SH]; E = T[1:] + [L]; cuts = T[1:]

    used, rr = {}, {}
    def pick(ref):   # exact name, name prefix (pool) or list of either: round-robin from a seeded start
        if isinstance(ref, str) and ref in CAT: return ref
        pool = [r for r in ref] if isinstance(ref, list) else sorted(n for n in CAT if n.startswith(ref))
        if not pool: raise SystemExit(f"sfx2 has no {ref}*")
        key = str(ref); i = rr.get(key, rng.randrange(len(pool))); rr[key] = i + 1; return pick(pool[i % len(pool)])
    def cue(t, ref, lvl, off=0.0, dur=None, fade=None, pitch=0.0, why="", vary=True, al=None):
        n = pick(ref); c = CAT[n]; k = used.get(n, 0); used[n] = k + 1; v = V + LV[lvl] + 3
        if al: off = max(off, c[al + "_t"] - 0.02)   # sync: skip the file's pre-roll so its onset / peak lands on t
        if k and vary: pitch += rng.choice((-1, 1)) * rng.uniform(0.4, 1.5); v += rng.uniform(-1.5, 1.5)   # no identical repeats
        if t < 0: off, t = off - t, 0.0
        r = 2 ** (pitch / 12); full = (c["dur"] - off) / r; du = min(full, dur) if dur else full
        e = dict(t=round(t, 3), name=n, vol=round(min(2.0, 10 ** (v / 20)), 3), dur=round(du, 3), why=why)
        if off: e["off"] = round(off, 3)
        if pitch: e["pitch"] = round(pitch, 2)
        e["fade"] = round(fade if fade is not None else (min(0.4, du * 0.3) if du < full - 0.01 else 0.02), 3)
        return e
    EV = []   # events: t, pri, cues, kind; kind "layer" = continuous foley (not a spot effect), "fixed" = exempt from density
    def ev(t, pri, cues, kind="spot", tag=""): EV.append(dict(t=t, pri=pri, cues=cues, kind=kind, tag=tag))

    # ---- sentences, line 1, echo-flip line, red words ----
    sents, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        if re.search(r"[.!?][\"”’']*$", w[0]) or i == len(W) - 1: sents.append(cur); cur = []
    line1 = {norm(W[i][0]) for i in sents[0]}; red = {norm(r) for r in caps.get("red", [])}
    tflip = W[sents[-1][0]][1] if len(sents) > 1 else L
    def near_cut(t, lo, hi):
        c = [x for x in cuts if lo - 0.05 <= x <= hi]; return min(c, key=lambda x: abs(x - t)) if c else None

    # ---- opener: spiral descent 0 -> landing; large whoosh from 0.00 + riser, impact on landing ----
    spiral = SH[0].get("cam", {}).get("move") == "spiral"
    land = T[1] if spiral and len(T) > 1 else next((c for c in cuts if 0.9 <= c <= 1.6), 1.1)
    wl = pick("whoosh/l_"); c0 = CAT[wl]
    op = [cue(0.0, wl, "w3", off=max(0.0, c0["peak_t"] - 0.35), dur=land + 0.25, fade=0.3, why="opener whoosh")]
    RIS = ["cine/cymbal_reverse", "cine/gong_reverse", "cine/cymbal_reverse_long", "cine/bowl_reverse"]
    rz = pick(RIS); lr = min(1.0, land - 0.1)
    op.append(cue(land - lr, rz, "riser", off=CAT[rz]["dur"] - lr, why="opener riser"))
    HIT = ["impact/drum_low", "cine/gong_hit", "cine/boom_rumble"]   # gong_big / braam: top reveal only; boom_far (distant fireworks): flashes only
    im = pick(HIT)
    op.append(cue(land, im, "impact", dur=2.5, fade=1.2, why="landing", al="onset"))
    ev(0.0, 100, op, "fixed", "opener")

    # ---- signature motif: hook object word, glow/beam/spark/power shots, echo-flip line ----
    motif = P.get("motif") or MOTIFS[zlib.crc32(os.path.basename(d).encode()) % len(MOTIFS)]; mp = itertools.cycle([0, -1, 2, 1, -2, 4])
    hook_t = next((W[i][1] - 0.05 for i in sents[0] if norm(W[i][0]) in red), 0.3)
    mt = [(min(hook_t, land + 0.6), "hook")]
    G = lambda s: s.get("glow") or s.get("beam") or s.get("spark") or s.get("power")
    for i, (s, e) in enumerate(zip(SH, E)):
        g = G(s); tin = next((c.get("tin") for c in s.get("cast", []) if c.get("tin")), None)
        if (g and not (i and G(SH[i - 1]))) or tin or any(c.get("a") == "power_up" for c in s.get("cast", [])):   # effect onset only
            fr = g[4] if isinstance(g, list) and len(g) > 4 else (tin[0] if tin else 0.1)
            mt.append((s["t"] + fr * (e - s["t"]), "glow"))
    for t, why in mt:
        if abs(t - tflip) > 0.8: ev(t, 65 if why != "hook" else 100, [cue(t, motif, "motif", dur=3.0, fade=1.2, pitch=next(mp), vary=False, why="motif " + why)], "fixed" if why == "hook" else "spot", "motif")
    # ---- echo-flip: 0.45 s silence drop, then the motif (brightest) ----
    drop = [[round(tflip - 0.45, 3), round(tflip - 0.02, 3)]] if len(sents) > 1 else []
    if drop: ev(tflip, 95, [cue(tflip, motif, "motif", dur=3.5, fade=1.5, pitch=3, vary=False, why="motif echo-flip")], "fixed", "flip")

    # ---- reveals: riser before, impact/braam on the cut nearest the punch word ----
    cand = []
    for k, ids in enumerate(sents[1:-1], 1):
        ws = [norm(W[i][0]) for i in ids]; txt = " ".join(ws); t0, t1 = W[ids[0]][1], W[ids[-1]][2]; sc = 0
        rw = [i for i in ids if norm(W[i][0]) in red - line1]
        if rw: sc += 3
        if re.search(r"\b(was me|it was|turns out|the truth|was him|was her)\b", txt): sc += 2
        if ws[0] in ("but", "then", "until", "suddenly", "not") or txt.startswith("that's when"): sc += 1
        if any("boom" in s.get("tags", []) and t0 - 0.05 <= s["t"] <= t1 and s["t"] > 2 for s in SH): sc += 3
        if not sc or t0 < land + 1: continue
        pw = W[rw[-1]][1] if rw else W[ids[-1]][1]; c = near_cut(pw, t0, t1)
        cand.append((sc, c if c is not None else t0))
    rev = []
    while cand and len(rev) < max(1, round(4 * L / 60)):
        ok = [c for c in cand if all(abs(c[1] - r[1]) >= 5 for r in rev) and abs(c[1] - tflip) >= 3]
        if not ok: break
        b = max(ok, key=lambda c: (c[0], min([abs(c[1] - r[1]) for r in rev] or [99]))); rev.append(b); cand.remove(b)
    rev.sort(key=lambda c: c[1]); top = max(rev, key=lambda c: c[0])[1] if rev else None
    for i, (sc, t) in enumerate(rev):
        prev = rev[i - 1][1] if i else land
        lr = max(0.6, min(1.3, t - prev - 1.0)); rz = pick(RIS)
        big = t == top
        imp = pick(["cine/gong_big", "cine/braam_foghorn"] if big else HIT)
        cs = [cue(t - lr, rz, "riser", off=max(0.0, CAT[rz]["dur"] - lr), why="riser"),
              cue(t, imp, "braam" if "braam" in imp else "impact", dur=3.0, fade=1.5, why=f"reveal (score {sc})", al="onset"),
              cue(t, "impact/drum_low" if "drum" not in imp else "cine/cymbal_crash", "riser", dur=2.0, fade=1.0, why="reveal layer")]   # low body + metal tail
        if big:   # tension after the main reveal: heartbeat until the next action / sentence
            nxt = min([c for c in cuts if c > t + 1.5] + [t + 3.5]); hb = nxt - (t + 0.35)
            if hb >= 1.2: cs.append(cue(t + 0.35, "body/heartbeat_loop", "body", dur=hb, fade=0.6, why="tension"))
        ev(t, 90, cs, "spot", "reveal")
    rtimes = [r[1] for r in rev]

    # ---- ambience bed per set (one loop per run of shots, 0.5 s equal-power crossfade on the cut) ----
    def amb_for(s):
        if s.get("amb"): return s["amb"]
        if P.get("amb", {}).get(s["set"]): return P["amb"][s["set"]]
        st, li = s["set"].lower(), s.get("light", "")
        night = "night" in li.lower() or li.lower() in ("dark", "navy", "blk") or li.endswith("N") or s.get("sky") == "night"
        if s.get("fx") == "ember" or li == "fire" or "smoke" in s.get("show", []): return "amb/fire_big"
        if "rain" in s or "rain" in li.lower(): return "amb/rain"
        if s.get("fx") == "snow" or any(k in st for k in ("snow", "frost", "ice", "winter")) or li in ("frz", "cold"): return "amb/wind_whistle"
        if any(k in st for k in ("barn", "stable")): return "amb/stable"
        if "station" in st: return "amb/train_station"
        if any(k in st for k in ("cave", "vault", "tunnel", "mine")): return "amb/cave"
        if any(k in st for k in ("beach", "sea", "coast", "dock", "port")): return "amb/sea_waves"
        if any(k in st for k in ("forest", "woods")): return "amb/country_night" if night else "amb/forest"
        if any(k in st for k in ("valley", "field", "farm", "park", "garden", "meadow", "hill", "yard")):
            return "amb/country_night" if night else ("amb/creek" if s.get("water") else "amb/country_morning")
        if any(k in st for k in ("apt", "bed", "living", "kitchen", "room", "house", "home", "bath", "class", "shop", "lib", "office", "hall", "stair", "insert", "busin")):
            return "amb/room_apartment"
        return "amb/city_night" if night else "amb/city_day"
    runs = []
    for i, s in enumerate(SH):
        a = amb_for(s)
        if runs and runs[-1][0] == a: runs[-1][2] = E[i]
        else: runs.append([a, T[i], E[i]])
    bed = []
    for k, (a, t0, t1) in enumerate(runs):
        c = CAT[a]; s0 = max(0.0, t0 - 0.25) if k else 0.0; s1 = min(L, t1 + 0.25) if k < len(runs) - 1 else L
        bed.append(dict(t=round(s0, 3), name=a, vol=round(min(10 ** ((V + BED_DB - c["rms_db"]) / 20), 10 ** ((V + 3) / 20)), 4), dur=round(s1 - s0, 3), loop=True,
                        fin=0.5 if k else 0.05, fade=0.5 if k < len(runs) - 1 else 0.3))

    # ---- on-screen actions (frame-synced) ----
    clipL = dict(LOCO)
    for e_ in P.get("ext", []):
        p_ = os.path.join(BS, e_)
        if os.path.exists(p_):
            for nm, ln in re.findall(r'@clip\("([a-z_0-9]+)",\s*([\d.]+)', open(p_, encoding="utf8").read()):
                if "walk" in nm or "run" in nm: clipL.setdefault(nm, float(ln))
    def surface(s):
        st = s["set"].lower()
        if s.get("water"): return "water"
        if s.get("fx") == "snow" or any(k in st for k in ("snow", "frost", "ice", "winter")): return "snow"
        if "stair" in st: return "stairs_wood"
        if any(k in st for k in ("kitchen", "bath", "station", "shop", "hospital", "school", "class")): return "tile"
        if any(k in st for k in ("apt", "bed", "living", "room", "house", "home", "lib", "office", "barn", "cabin", "attic", "hall")): return "wood"
        if any(k in st for k in ("valley", "field", "farm", "park", "garden", "meadow", "hill", "yard", "lawn")): return "grass"
        if any(k in st for k in ("forest", "woods")): return "leaves"
        if any(k in st for k in ("path", "trail", "beach")): return "gravel"
        return "concrete"
    for i, (s, e) in enumerate(zip(SH, E)):
        pv = SH[i - 1] if i else {}; prev = {c["c"]: c.get("a", "") for c in pv.get("cast", [])}
        same = bool(pv) and (pv["set"], pv.get("light")) == (s["set"], s.get("light"))
        cast = s.get("cast", []); at = s.get("cam", {}).get("at"); subj = at.split(".")[0] if isinstance(at, str) else None
        walkers = [c for c in cast if c.get("a") in clipL]
        walkers = [c for c in walkers if c.get("sp", 1.0) > 0]   # sp 0 = frozen pose
        sub = next((c for c in walkers if c["c"] == subj), walkers[0] if walkers else None)
        if sub:   # footsteps on the rig's foot plants: clip time tau = (t - start) * sp + t0, plants at L/4 + k L/2
            Lc, spd, t0 = clipL[sub["a"]], sub.get("sp", 1.0), sub.get("t0", 0.0); run = "run" in sub["a"]; srf = surface(s)
            pool = {"concrete": "foot/run_concrete_step", "grass": "foot/run_grass_step", "leaves": "foot/run_grass_step"}.get(srf, f"foot/{srf}_step") if run else f"foot/{srf}_step"
            steps, k = [], math.ceil((t0 - Lc / 4) / (Lc / 2) - 1e-9)
            while True:
                tt = s["t"] + (Lc / 4 + k * Lc / 2 - t0) / spd; k += 1
                if tt >= e - 0.05: break
                if tt < s["t"] + 0.02 or any(-0.15 < tt - r < 0.4 for r in rtimes): continue
                steps.append(cue(tt - 0.01, pool, "step", pitch=rng.uniform(-0.6, 0.6), why=f"step {sub['c']}"))
                if sub["a"] == "oldwalk" and k % 2: steps.append(cue(tt + 0.05, "foot/cane_tap", "step", why="cane"))
            if steps: ev(steps[0]["t"], 20, steps, "layer", "steps")
        for c in cast:
            a = c.get("a", ""); was = prev.get(c["c"]); first = was != a
            if a in RHYTHM and c.get("sp", 1.0) > 0:
                per, ph, pool = RHYTHM[a]; tau0 = c.get("t0", 0.0); spd = c.get("sp", 1.0); k = math.ceil((tau0 - ph) / per - 1e-9); hits = []
                while True:
                    tt = s["t"] + (ph + k * per - tau0) / spd; k += 1
                    if tt >= e - 0.03: break
                    if tt >= s["t"] + 0.02: hits.append(cue(tt, pool, "step", pitch=rng.uniform(-0.8, 0.8), why=a))
                if hits: ev(hits[0]["t"], 25, hits, "layer", a)
            elif a in ONE and first:
                ref, dl, lvl = ONE[a]; ev(s["t"] + dl, 70 if lvl != "animal" else 55, [cue(s["t"] + dl, ref, lvl, dur=3.0, fade=0.5, why=f"{c['c']} {a}", al="peak" if "bodyfall" in ref or "land" in ref else "onset")], "spot", a)
            elif a.startswith("laugh") and c["c"].lower().startswith("kid") and first and not any(e_["tag"] == "kids" and abs(e_["t"] - s["t"]) < 0.2 for e_ in EV):
                ev(s["t"] + 0.1, 50, [cue(s["t"] + 0.1, "crowd/kids_laugh", "animal", dur=min(2.5, e - s["t"]), fade=0.4, why="kids laugh")], "spot", "kids")
            elif first and same and was is not None and any(k_ in a for k_ in LOW) and not any(k_ in was for k_ in LOW):
                ev(s["t"] + 0.08, 55, [cue(s["t"] + 0.08, "foley/grab", "action", why=f"{c['c']} down")], "spot", "down")
        for an in s.get("anim", []):   # doors keyed from the shot's first to last frame
            if "door" in an[0].lower() and abs(an[4]) > abs(an[3]):
                ref = "door/slam" if any("run" in c.get("a", "") for c in cast) else "door/creak_long" if s.get("light", "").endswith("N") or "night" in s.get("light", "") or s.get("sky") == "night" else "door/apt_open"
                ev(s["t"] + 0.05, 65, [cue(s["t"] + 0.05, ref, "action", dur=min(4.0, e - s["t"] + 1.0), fade=0.6, why=f"{an[0]} opens", al="peak" if "slam" in ref else "onset")], "spot", "door")
        for h in s.get("horses", []):   # hooves = continuous layer for the whole shot (+ water when it splashes)
            if h.get("a") in ("gallop", "trot", "walk"):
                ref = {"gallop": "animal/horse_gallop_hard", "trot": "animal/horse_trot", "walk": "animal/horse_walk"}[h["a"]]
                hv = [cue(s["t"], ref, "step", dur=e - s["t"], fade=0.15, why=f"{h.get('h')} {h['a']}")]
                if h.get("splash"): hv.append(cue(s["t"] + 0.05, "element/water_drips" if h["a"] == "walk" else "foot/water_step", "step", why="splash"))
                ev(s["t"], 22, hv, "layer", "horse")
        for vk, ref in (("truck", "vehicle/truck_pass"), ("train", "vehicle/train_pass"), ("bus", "vehicle/car_pass"), ("car", "vehicle/car_pass")):
            if isinstance(s.get(vk), dict) and s[vk].get("to") and not (isinstance(pv.get(vk), dict) and pv[vk].get("to")):   # moving vehicle enters
                ev(s["t"] + 0.05, 58, [cue(s["t"] + 0.05, ref, "vehicle", dur=min(4.0, e - s["t"] + 1.5), fade=0.8, why=f"{vk} moves")], "spot", vk)
        if s.get("flash") is not None and isinstance(s.get("flash"), (int, float)):
            tf = s["t"] + s["flash"] * (e - s["t"]); ev(tf, 85, [cue(tf, "cine/boom_far", "impact", dur=2.5, fade=1.0, why="flash")], "spot", "flash")
    for o in ovl:
        ev(o["t0"], 30, [cue(o["t0"], "ui/pop_", "ui", why="text card")], "spot", "ui")
    for c in extra:   # builder's story-specific cues: kept as written (exempt from density)
        if c.get("name") not in CAT: raise SystemExit(f"sfx_extra.json: {c.get('name')} is not in sfx2/catalog.json")
        ev(c["t"], 75, [dict(c, why=c.get("why", "extra"))], "fixed", "extra")

    # ---- whooshes sized to the camera move; not on every cut, never stacked, none on reveals ----
    mvsz = {"spiral": 3, "rise": 2, "orbit+": 0, "orbit-": 0, "out": 0, "in": 0}
    for i in range(1, len(SH)):
        a, b = SH[i - 1], SH[i]; t = T[i]
        if t < land + 0.3 or any(abs(t - r) < 0.3 for r in rtimes) or abs(t - tflip) < 0.3: continue
        ca, cb = a.get("cam", {}), b.get("cam", {})
        jf = abs(math.log(max(0.5, cb.get("fill", 6)) / max(0.5, ca.get("fill", 6))))
        mv = cb.get("move", ""); sz = 0 if jf < 1.4 else 2 if jf < 2.1 else 3
        sz = max(sz, mvsz.get(mv, 0), 2 if mv == "track" and math.hypot(*cb.get("tv", [0, 0])[:2]) >= 6 else 0, 2 if "whip" in b.get("tags", []) else 0)
        if (a["set"], a.get("light")) != (b["set"], b.get("light")): sz = max(sz, 1) if jf < 1.4 else max(sz, 2)
        if not sz: continue
        nm = pick({1: "whoosh/s_", 2: "whoosh/m_", 3: "whoosh/l_"}[sz])
        ev(t, 40, [cue(t - CAT[nm]["peak_t"], nm, f"w{sz}", why=f"cut {b['id']} whoosh {'SML'[sz - 1]} (jump {jf:.1f}, {mv})")], "spot", "whoosh")

    # ---- density: <= 2 spot effects per 2.4 s, >= 0.35 s apart, whooshes >= 1.0 s apart; hook exempt ----
    keep, spots, fixed, wh = [], [], [], [(0.0, land + 0.25)]   # fixed (hook, echo-flip, extras) never count toward density; wh = whoosh audio spans
    for e_ in sorted(EV, key=lambda z: (z["kind"] != "fixed", -z["pri"])):
        t = e_["t"]
        if e_["kind"] == "spot":   # the hook carries only the opener stack + motif; nothing after the echo-flip motif
            if t <= land + 0.6 or t > tflip - 0.5 or any(abs(t - u) < 0.35 for u in spots + fixed): continue
            z = sorted(spots + [t]); k = z.index(t)
            if any(z[j + 2] - z[j] < 2.4 for j in range(max(0, k - 2), min(k + 1, len(z) - 2))): continue
            if e_["tag"] == "whoosh":
                a_, b_ = e_["cues"][0]["t"], e_["cues"][0]["t"] + e_["cues"][0]["dur"]
                if any(a_ < y - 0.05 and x < b_ - 0.05 or abs(t - x) < 1.0 for x, y in wh): continue   # never one whoosh on top of another
        (spots if e_["kind"] == "spot" else fixed if e_["kind"] == "fixed" else []).append(t)
        if e_["tag"] == "whoosh": wh.append((e_["cues"][0]["t"], e_["cues"][0]["t"] + e_["cues"][0]["dur"]))
        keep.append(e_)
    cues = sorted([c for e_ in keep for c in e_["cues"]], key=lambda c: c["t"])
    # self-check of the rules (fails loudly if the logic breaks)
    z = sorted(e_["t"] for e_ in keep if e_["kind"] == "spot"); w = sorted(wh)
    assert not any(z[j + 2] - z[j] < 2.4 for j in range(len(z) - 2)), "density"
    assert all(b[0] >= a[1] - 0.05 for a, b in zip(w, w[1:])), "stacked whooshes"
    _k = [(c["name"], c.get("pitch", 0), c["vol"]) for c in cues]; assert len(set(_k)) == len(_k), ("identical repeat", [x for x in _k if _k.count(x) > 1])
    sp_, old = os.path.join(d, "sfx.json"), J("sfx.json", None)
    if isinstance(old, list):
        os.makedirs(os.path.join(d, "build"), exist_ok=True); json.dump(old, open(os.path.join(d, "build", "sfx_v1.json"), "w"), indent=1)
    json.dump(dict(lib="sfx2", voice_db=round(V, 1), motif=motif, amb=bed, cues=cues, drop=drop), open(sp_, "w", encoding="utf8"), indent=1)
    marks = [c["t"] for c in cues] + [c["t"] + 0.25 for c in bed[1:]]
    cover = sum(1 for c in cuts if any(abs(c - m) < 0.35 for m in marks)) / max(1, len(cuts))
    nspot = sum(1 for e_ in keep if e_["kind"] != "layer")
    print(f"sfx2 plan {os.path.basename(d)}: voice {V:.1f} dB, {len(bed)} beds {[b['name'] for b in bed]}, {len(cues)} cues ({nspot} spot events = 1 per {L / max(1, nspot):.1f} s), "
          f"{len(set(c['name'] for c in cues))} files, motif {motif}, reveals {rtimes}, drop {drop}, cut cover {cover:.0%}")
    for c in cues: print(f"  {c['t']:6.2f} {c['name']:30s} vol {c['vol']:.2f} p {c.get('pitch', 0):+.1f}  {c['why']}")
    return cover


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
