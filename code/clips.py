import sys, math; sys.path.insert(0, r"<PROJECT_ROOT>\anim_work")
from rigkit import *
S = math.sin; PI = math.pi
def sm(t, a, b):
    if t <= a: return 0.0
    if t >= b: return 1.0
    u = (t-a)/(b-a); return u*u*(3-2*u)
def lerp(a, b, u):
    if isinstance(a, (int,float)): return a + (b-a)*u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))
def _pad(a, b):
    if len(a) == len(b): return a, b
    # root with a pivot point vs without: copy the pivot onto the shorter one
    if len(a) < len(b): return a + b[len(a):], b
    return a, b + a[len(b):]
def blend(p, q, u):
    out = {}
    for k in set(p) | set(q):
        a = p.get(k, NEUTRAL[k]); b = q.get(k, NEUTRAL[k])
        a, b = _pad(a, b)
        out[k] = lerp(a, b, u)
    return out
def add(p, **kw):
    out = dict(p)
    for k, v in kw.items():
        a = out.get(k, NEUTRAL[k]); out[k] = tuple(x+y for x, y in zip(a, v)) + tuple(a[len(v):])
    return out
def seq(t, stops):
    """stops: [(time, pose)] -> blended pose at t (smoothstep between stops)"""
    if t <= stops[0][0]: return stops[0][1]
    for (t0, p0), (t1, p1) in zip(stops, stops[1:]):
        if t <= t1: return blend(p0, p1, sm(t, t0, t1))
    return stops[-1][1]
def P(**kw): return kw
CLIPS = {}
def clip(name, length, hz=15):
    def deco(fn): CLIPS[name] = (length, hz, fn); return fn
    return deco

# ---- 1 cower: crouch, arms over head, trembling ----
@clip("cower", 1.8)
def cower(t):
    base = seq(t, [(0, P()), (0.12, P(root=(0,0,-0.25,0,0,0), torso=(-6,0,0), head=(-6,0,0), RA=(95,-5,0), LA=(95,5,0))),
        (0.5, P(root=(0,0.1,-1.05,-8,0,0), torso=(-32,0,0), head=(-22,0,0), RA=(140,-40,0), LA=(140,40,0), LF=(0.15,0.2,0,0), RF=(-0.15,0.2,0,0)))])
    a = sm(t, 0.5, 0.7)
    tr = S(2*PI*6*t)
    return add(base, root=(0.05*a*tr, 0, 0.03*a*S(2*PI*12*t), 0,0,0), torso=(1.2*a*S(2*PI*3*t), 3*a*tr, 0), head=(0, 0, 5*a*S(2*PI*5*t+1)))

# ---- 2 scared run: loop 0.8 s (2 steps), flailing arms, head back ----
@clip("scared_run", 0.8, 30)
def scared_run(t):
    ph = 2*PI*t/0.8; s = S(ph); c = math.cos(ph)
    lift = lambda x: max(0, x)
    return P(root=(0,0,0.14*abs(c)-0.1,-14,0,4*s), torso=(-14,6*s,-10*s), head=(14,0,-10*s),
             RA=(105+35*s, 15, 0), LA=(105-35*s, -15, 0),
             RF=(0,1.5*s,1.0*lift(S(ph+PI/2)),0), LF=(0,-1.5*s,1.0*lift(S(ph-PI/2)),0))

# ---- 3 hug ----
@clip("hug", 1.9)
def hug(t):
    base = seq(t, [(0, P()), (0.35, P(root=(0,0,0,4,0,0), torso=(5,0,0), head=(6,0,0), RA=(88,75,10), LA=(88,75,10))),
        (0.9, P(root=(0,0.15,-0.1,-6,0,0), torso=(-9,0,0), head=(-4,6,0), RA=(88,-38,0), LA=(88,-38,0))),
        (1.15, P(root=(0,0.2,-0.18,-8,0,0), torso=(-13,0,0), head=(-4,6,0), RA=(92,-52,0), LA=(92,-52,0)))])
    a = sm(t, 1.15, 1.4)
    return add(base, torso=(0, 3*a*S(2*PI*0.8*t), 0), root=(0, 0, 0, 0, 2*a*S(2*PI*0.8*t), 0))

# ---- 4 fall backward ----
@clip("fall_back", 1.9)
def fall_back(t):
    sh = P(root=(0,0,0.05,3,0,0), torso=(8,0,0), head=(10,0,0), RA=(115,40,0), LA=(115,40,0))
    fl = P(root=(0,0,0,40,0,0,0,0,1.0), torso=(6,0,0), head=(4,0,0), RA=(160,70,0), LA=(160,70,0))
    lie = P(root=(0,0,0,90,0,0,0,0,1.0), torso=(0,0,0), head=(-10,0,0), RA=(115,60,0), LA=(115,60,0))
    bnc = P(root=(0,0,0,80,0,0,0,0,1.0), torso=(0,0,0), head=(-14,0,0), RA=(100,70,0), LA=(100,70,0))
    ls = P(root=(0,0,0,90,0,0,0,0,1.0), torso=(0,0,0), head=(-6,0,0), RA=(95,85,0), LA=(95,85,0))
    return seq(t, [(0, P()), (0.18, sh), (0.62, fl), (0.95, lie), (1.1, bnc), (1.3, ls), (1.9, ls)])

# ---- 5 cry: hands to face, shoulders shaking ----
@clip("cry", 2.0)
def cry(t):
    base = seq(t, [(0, P()), (0.5, P(root=(0,0,-0.1,-4,0,0), torso=(-10,0,0), head=(-24,0,0), RA=(128,-30,0), LA=(128,30,0)))])
    a = sm(t, 0.4, 0.65); ph = 2*PI*7*t
    return add(base, root=(0,0,0.07*a*S(ph),0,0,0), torso=(2.5*a*S(ph), 2*a*S(ph*0.5), 0), head=(3*a*S(ph+0.8), 0, 4*a*S(ph*0.5)),
               RA=(3*a*S(ph),0,0), LA=(3*a*S(ph),0,0))

# ---- 6 shrug ----
@clip("shrug", 1.5)
def shrug(t):
    ant = P(root=(0,0,-0.12,0,0,0), torso=(-4,0,0), RA=(30,12,0), LA=(30,12,0))
    sh = P(root=(0,0,0.14,0,0,0), torso=(5,0,-5), head=(6,16,-8), RA=(62,55,70), LA=(62,55,70))
    sh2 = P(root=(0,0,0.12,0,0,0), torso=(4,0,5), head=(5,-14,8), RA=(60,52,75), LA=(60,52,75))
    return seq(t, [(0,P()),(0.2,ant),(0.5,sh),(0.8,sh2),(1.15,sh),(1.5,P(torso=(1,0,0)))])

# ---- 7 grab arm / pull ----
@clip("grab_pull", 1.6)
def grab_pull(t):
    rch = P(root=(0,0.5,-0.15,-12,0,0), torso=(-14,0,-14), head=(-4,0,12), RA=(92,-8,0), LA=(60,60,0), RF=(0,0.9,0,0), LF=(0,-0.4,0,0))
    grb = P(root=(0,0.55,-0.2,-14,0,0), torso=(-16,0,-12), head=(-4,0,10), RA=(92,-8,0), LA=(55,65,0), RF=(0,0.9,0,0), LF=(0,-0.4,0,0))
    pul = P(root=(0,-0.5,-0.2,12,0,0), torso=(14,0,-4), head=(4,0,4), RA=(60,-5,0), LA=(50,70,0), RF=(0,-0.2,0,0), LF=(0,-1.0,0,0))
    base = seq(t, [(0,P()),(0.3,rch),(0.5,grb),(1.0,pul),(1.6,pul)])
    a = sm(t, 1.0, 1.15)
    return add(base, torso=(1.5*a*S(2*PI*3*t),0,0), root=(0,0.06*a*S(2*PI*3*t),0,0,0,0))

# ---- 8 look back over shoulder ----
@clip("look_back", 1.5)
def look_back(t):
    st = P(root=(0,0.05,-0.1,-5,0,0), torso=(-5,0,-30), head=(0,0,-35), RA=(25,10,0), LA=(15,12,0), RF=(0.05,0.3,0,-12), LF=(0,-0.2,0,0))
    ov = P(root=(0,0.05,-0.1,-5,0,0), torso=(-5,0,-34), head=(0,0,-60), RA=(25,10,0), LA=(20,12,0), RF=(0.05,0.3,0,-12), LF=(0,-0.2,0,0))
    return seq(t, [(0,P()),(0.3,st),(0.5,ov),(0.8,add(ov,head=(0,0,6))),(1.5,add(ov,head=(0,0,3)))])

# ---- 9 knock on door ----
@clip("knock", 1.5)
def knock(t):
    up = P(root=(0,0.15,-0.05,-4,0,0), torso=(-5,0,0), head=(5,0,0), RA=(112,-6,0), LA=(8,10,0))
    hit = P(root=(0,0.25,-0.05,-6,0,0), torso=(-8,0,0), head=(5,0,0), RA=(94,-6,0), LA=(8,10,0))
    st = [(0,P()),(0.2,up)]
    tt = 0.2
    for i in range(3):
        st += [(tt+0.1, hit), (tt+0.22, up)]; tt += 0.34
    st += [(1.5, up)]
    return seq(t, st)

# ---- 10 wave (loop) ----
@clip("wave", 1.2, 30)
def wave(t):
    ph = 2*PI*3*t/1.2
    return P(root=(0,0,0.03*S(ph*0.5),0,0,0), torso=(0,2*S(ph*0.5),2), head=(0,7,0), RA=(158,32+28*S(ph),0), LA=(5,8,0))

# ---- 11 gasp / recoil ----
@clip("gasp", 1.4)
def gasp(t):
    rec = P(root=(0,-0.1,0.15,10,0,0), torso=(14,0,0), head=(16,0,0), RA=(105,60,0), LA=(105,60,0), RF=(0,-0.3,0,0), LF=(0,-0.3,0,0))
    mouth = P(root=(0,-0.05,0.05,5,0,0), torso=(7,0,0), head=(7,0,0), RA=(132,-14,0), LA=(132,14,0))
    base = seq(t, [(0,P()),(0.1,rec),(0.28,rec),(0.6,mouth),(1.4,mouth)])
    a = sm(t, 0.6, 0.8)
    return add(base, torso=(1.2*a*S(2*PI*2*t),0,0), RA=(2*a*S(2*PI*2*t),0,0), LA=(2*a*S(2*PI*2*t),0,0))

# ---- 12 celebrate jump ----
@clip("celebrate_jump", 1.5)
def celebrate(t):
    cr = P(root=(0,0,-0.55,-8,0,0), torso=(-16,0,0), head=(-6,0,0), RA=(-35,10,0), LA=(-35,10,0))
    ap = P(root=(0,0,1.5,0,0,0), torso=(4,0,0), head=(8,0,0), RA=(168,38,0), LA=(168,38,0), RF=(0,0.2,0.9,0), LF=(0,-0.2,0.7,0))
    ld = P(root=(0,0,-0.3,-4,0,0), torso=(-8,0,0), head=(2,0,0), RA=(150,45,0), LA=(150,45,0))
    fin = P(root=(0,0,0,0,0,0), torso=(3,0,0), head=(6,0,0), RA=(165,35,0), LA=(165,35,0))
    return seq(t, [(0,P()),(0.3,cr),(0.62,ap),(0.95,ld),(1.15,fin),(1.5,fin)])

# ---- 13 sneak (loop) ----
@clip("sneak", 1.2, 30)
def sneak(t):
    ph = 2*PI*t/1.2; s = S(ph); lift = lambda x: max(0, x)
    return P(root=(0,0,-0.65+0.04*abs(math.cos(ph)),-6,0,0), torso=(-16,3*s,-6*s), head=(8,0,16*S(ph*0.5+0.3)),
             RA=(48+10*s,14,0), LA=(48-10*s,14,0), RF=(0,0.7*s,0.5*lift(S(ph+PI/2)),0), LF=(0,-0.7*s,0.5*lift(S(ph-PI/2)),0))

# ---- 14 phone to ear ----
@clip("phone_ear", 1.5)
def phone(t):
    ph = P(root=(0.05,0,0,0,2,0), torso=(0,-3,4), head=(0,10,10), RA=(158,10,0), LA=(78,-62,0), RF=(0.1,0.1,0,5))
    base = seq(t, [(0,P()),(0.45,ph),(1.5,ph)])
    a = sm(t, 0.45, 0.6)
    return add(base, head=(3*a*S(2*PI*2.5*t), 0, 0), torso=(0.8*a*S(2*PI*1.25*t),0,0))

# ---- 15 pointing shout ----
@clip("point_shout", 1.4)
def point_shout(t):
    wind = P(root=(0,-0.1,-0.05,6,0,0), torso=(6,0,6), head=(6,0,8), RA=(60,10,0), LA=(15,25,0), RF=(0.1,0.5,0,0), LF=(-0.15,-0.5,0,0))
    fwd = P(root=(0,0.35,-0.1,-8,0,0), torso=(-16,0,-6), head=(10,0,-4), RA=(94,6,0), LA=(18,30,0), RF=(0.1,0.7,0,0), LF=(-0.2,-0.6,0,0))
    base = seq(t, [(0,P()),(0.18,wind),(0.38,fwd),(1.4,fwd)])
    a = sm(t, 0.4, 0.5); ph = 2*PI*3*t
    return add(base, torso=(-3*a*S(ph),0,0), head=(4*a*S(ph+1),0,0), root=(0,0.05*a*S(ph),0,0,0,0), RA=(2*a*S(ph),0,0))

def run(names=None, sheet=True, size=200):
    store = {}
    for name, (length, hz, fn) in CLIPS.items():
        if names and name not in names: continue
        n = int(round(length*FPS)); step = max(1, int(round(FPS/hz)))
        keys = [(f/FPS, fn(f/FPS)) for f in range(0, n+1, step)]
        if keys[-1][0] < n/FPS - 1e-6: keys.append((n/FPS, fn(n/FPS)))
        act, last = build(name, keys)
        dump(name, last, store)
        if sheet:
            render_frames(name, [round(last*x) for x in (0.1,0.3,0.5,0.7,0.9)], size)
        print("CLIP", name, last, "frames")
    return store
