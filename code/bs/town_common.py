# shared helpers for the 212t/213t/214t "In this town" plans (plan212t.py, plan213t.py, plan214t.py)
import json, os, re
def C(c, p, yaw=0, a="idle", f="smile", **k): return dict(c=c, p=p, yaw=yaw, a=a, f=f, **k)
def cam(at, fill, az=0, el=0, lens=32, **k): return dict(at=at, fill=fill, az=az, el=el, lens=lens, **k)
def mayor(a="idle", f="smile", p=(0, 0), yaw=0, **k): return C("Mayor", list(p), yaw, a, f, **k)
def kid(n, a="idle", f="smile", p=(0, 0), yaw=0, **k): return C("Kid%d" % n, list(p), yaw, a, f, **k)
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
def words(D):
    W = json.load(open(os.path.join(D, "narration.words.json"), encoding="utf8")); WN = [re.sub("'", "", norm(w[0])) for w in W]; pos = [0]
    def at(anchor):
        """start time of the anchor words, searched in order after the previous anchor"""
        q = [re.sub("'", "", norm(x)) for x in anchor.split()]
        for i in range(pos[0], len(WN) - len(q) + 1):
            if WN[i:i + len(q)] == q: pos[0] = i + 1; return round(W[i][1], 3)
        raise SystemExit("anchor not found: " + anchor)
    def wt(word, after):
        for w in W:
            if w[1] >= after - 1e-3 and re.sub("'", "", norm(w[0])) == re.sub("'", "", norm(word)): return round(w[1], 3)
        raise SystemExit("word not found: " + word)
    return W, at, wt
YELLOW = [1.0, 0.82, 0.22]; WHITE = [1.0, 1.0, 1.0]; RED = [1.0, 0.25, 0.2]
YEL = [0.96, 0.78, 0.22]
LOOKS_T = {"Mayor": dict(skin=YEL, shirt=[0.13, 0.38, 0.9], pants=[0.14, 0.15, 0.22], hair="messy", hc=[0.33, 0.18, 0.07], sleeves=True, sash=[1.0, 0.74, 0.16])}
KIDLOOKS = {
    "Kid0": dict(skin=[0.58, 0.38, 0.24], shirt=[0.95, 0.3, 0.3], pants=[0.2, 0.25, 0.5], hair="short", hc=[0.08, 0.05, 0.03], scale=0.85, sleeves=True),
    "Kid1": dict(skin=[0.93, 0.74, 0.58], shirt=[0.2, 0.75, 0.45], pants=[0.25, 0.25, 0.32], hair="long", hc=[0.9, 0.72, 0.3], scale=0.85, sleeves=True, cap=[0.95, 0.35, 0.3]),
    "Kid2": dict(skin=[0.4, 0.25, 0.15], shirt=[0.98, 0.7, 0.15], pants=[0.15, 0.2, 0.4], hair="short", hc=[0.05, 0.05, 0.05], scale=0.85, sleeves=True),
    "Kid3": dict(skin=YEL, shirt=[0.6, 0.35, 0.9], pants=[0.3, 0.3, 0.35], hair="messy", hc=[0.12, 0.07, 0.04], scale=0.85, sleeves=True),
    "Kid4": dict(skin=[0.93, 0.74, 0.58], shirt=[0.25, 0.7, 0.95], pants=[0.5, 0.35, 0.2], hair="bun", hc=[0.35, 0.18, 0.08], scale=0.85, sleeves=True),
    "Kid5": dict(skin=[0.58, 0.38, 0.24], shirt=[0.95, 0.5, 0.75], pants=[0.2, 0.2, 0.25], hair="long", hc=[0.08, 0.05, 0.03], scale=0.85, sleeves=True),
}
LIGHTS_T = {
    "night_t": dict(world=[0.02, 0.03, 0.09], ws=1.0, sun=[0.5, 0.62, 1.0], se=1.1, srot=[55, 0, 160], key=[0.8, 0.86, 1.0], ke=1.5, rim=2.4, rimc=[0.35, 0.55, 1.0], fx="none"),
    "dark_t": dict(world=[0.01, 0.015, 0.05], ws=1.0, sun=[0.45, 0.55, 1.0], se=0.5, srot=[55, 0, 160], key=[0.7, 0.78, 1.0], ke=0.8, rim=1.8, rimc=[0.35, 0.55, 1.0], fx="none"),
    "glow_t": dict(world=[0.03, 0.04, 0.11], ws=1.0, sun=[0.55, 0.65, 1.0], se=1.2, srot=[55, 0, 160], key=[1.0, 0.9, 0.78], ke=1.6, rim=2.2, rimc=[0.4, 0.6, 1.0], fx="none"),
    "dawn_t": dict(world=[0.3, 0.3, 0.45], ws=0.7, sun=[1.0, 0.72, 0.5], se=2.6, srot=[74, 0, 250], key=[1.0, 0.92, 0.82], ke=0.8, rim=1.6, rimc=[1.0, 0.62, 0.4], fx="none"),
    "day_t": dict(world=[0.45, 0.6, 0.95], ws=0.5, sun=[1.0, 0.95, 0.86], se=3.0, srot=[50, 0, 160], key=[1.0, 0.9, 0.78], ke=0.7, rim=0.6, rimc=[1.0, 0.9, 0.8], fx="none"),
}
FACES_T = ["worry", "tired", "sus", "yell", "grin", "grump"]
def finish(D, plan, S, W, red=()):
    json.dump(plan, open(os.path.join(D, "bplan.json"), "w"), indent=1)
    json.dump({"red": list(red), "font": "Arial Rounded MT Bold", "scale": 1.3, "outline": 11, "y": 0.62, "pop": 130}, open(os.path.join(D, "capstyle.json"), "w"))
    ts = [s["t"] for s in S]; L = W[-1][2] + 0.3; du = [b - a for a, b in zip(ts, ts[1:] + [L])]
    print(len(S), "shots mean %.2f min %.2f max %.2f first cut %.2f" % (sum(du) / len(du), min(du), max(du), ts[1]))
    for s, d in zip(S, du): print(s["id"], s["t"], round(d, 2), s.get("light"), s["cam"].get("move", ""), "|", " ".join(c["c"] + ":" + c["a"] for c in s["cast"]))
