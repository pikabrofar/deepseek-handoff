# 214t_town3 bplan: python anim_work/bs/plan214t3.py [video_dir]
# T3 before/after: "This is my town right now. One road, one tree, and me." -> the full town if you help -> how it works, one house at a time -> back to the tree.
# Standalone: own hero (Sam: red hoodie, backwards blue cap), empty dawn land with giant MY TOWN letters, golden after-city; no reference to other posts.
import json, os, re, sys
D = sys.argv[1] if len(sys.argv) > 1 else r"<PROJECT_ROOT>\videos\214t_town3"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from town_common import *
W, at, wt = words(D)
HS = [round(w[1], 3) for w in W if norm(w[0]).startswith("huss")][:3]
S = []
def sh(t, light, cam_, cast=(), **k): S.append(dict(id="s%02d" % (len(S) + 1), t=t, set="town", light=light, cam=cam_, cast=list(cast), **k))
def sam(a="idle", f="smile", p=(0, 0), yaw=0, **k): return C("Mayor", list(p), yaw, a, f, **k)   # cast slot "Mayor" = Sam's look below
BEFORE = dict(sky="dawn", amb="amb/birds_dawn"); DAY = dict(sky="day")
ALLH = ["house%d" % k for k in range(20)]
AFTER = dict(show=ALLH + ["coaster", "pools", "city", "statue"], lit="all", porch="all", sky="day")
SAM = (0.0, -3.0); TREE = (8.0, -16.0); H5 = (26.0, 21.0)
LOTS = ["lot1", "lot2", "lot3"]
# ---- before: one road, one tree, and me ----
sh(0.0, "gold_t", cam([SAM[0], SAM[1], 4.4], 14, 0, 8, 30, move="spiral", center=[SAM[0] + 10.2, SAM[1]], R0=10.2, h0=27.0, ground=0.0, lens0=28, drift=2.5, lookp=0.05,
                      cands=[[SAM[0] + 12.0, SAM[1]], [SAM[0] + 10.2, SAM[1] + 2.0]]),
   [sam("wave", "happy", p=SAM, yaw=-90, talk=0)], show=["board.mytown"] + LOTS, ex=0.35, **BEFORE)
sh(at("one road"), "dawn_t", cam([-30.0, 0.0, 1.2], 22, 90, 3, 22, move="track", tv=[-5, 0, 0], roll=5), [], show=["board.mytown"], **BEFORE)
sh(at("one tree"), "dawn_t", cam([TREE[0], TREE[1], 6.0], 16, 200, -12, 24, move="rise", amt=0.5), [], show=["board.mytown"], **BEFORE)
sh(at("and me"), "dawn_t", cam("Mayor.head", 4.2, 0, 2, 40, move="in", off=[0, 0, 0.15]), [sam("shrug", "grin", p=SAM, yaw=-90)], show=["board.mytown"], **BEFORE)
# ---- after: the town if you help ----
sh(at("and this"), "day_t", cam([0.0, 0.0, 3.0], 95, 200, 26, 22, move="orbit+", amt=0.6), [],
   crowd=dict(n=36, area=[-30, 30, -8, 8], yaw=180, a=["cheer", "wave", "dance"], seed=3), confetti=[0.0, 0.0, 0.0, 30.0], **AFTER)
sh(at("rollercoasters"), "day_t", cam([42.0, -60.0, 8.0], 60, 185, 8, 24, move="in", amt=0.4, roll=-5), [], **AFTER)
sh(at("pools"), "day_t", cam([-40.0, 26.0, 12.0], 58, 205, 18, 24, move="orbit+", amt=0.5), [], **AFTER)
sh(at("a whole"), "day_t", cam([0.0, 120.0, 40.0], 170, 180, 6, 24, move="rise", amt=0.4), [], **AFTER)
# ---- how it works: one house at a time ----
sh(at("here's how"), "dawn_t", cam("Mayor.head", 11.0, 30, 6, 28, move="in", amt=0.5, off=[0, 0, -1.0]), [sam("present_t", "happy", p=[20.0, 12.0], yaw=200)], show=LOTS, **BEFORE)
sh(at("every follow"), "day_t", cam([H5[0], H5[1] + 5, 5.0], 30, 200, 8, 24, move="in", amt=0.5), [sam("cheer_t", "happy", p=[18.0, 11.0], yaw=210)],
   grow=[["house5", 0.05, 0.5, "z"]], **DAY)
sh(at("with your"), "day_t", cam([H5[0], H5[1] - 0.3, 6.9], 5.0, 180, 8, 42, move="in", amt=0.4), [], show=["house5"], grow=[["name5", 0.15, 0.45]], plateu=[5, 0.1], porch=[5], **DAY)
sh(at("every like"), "glow_t", cam([H5[0], H5[1], 4.5], 22, 196, 6, 26, move="in", amt=0.5), [], show=["house5", "name5"], lit=[5], porch=[5], lamps="pop", lampfrom=[26, 8],
   lampu=[0.4, 6.0], sky="night")
sh(at("so nobody's"), "glow_t", cam([26.0, 0.0, 3.0], 60, 196, 24, 24, move="orbit+", amt=0.5), [], show=["house%d" % k for k in (3, 4, 5, 6, 7, 13, 14, 15, 16)] + ["name5"],
   lit="all", porch="all", lamps=1, sky="night", ex=0.6)
sh(at("every share"), "day_t", cam([39.0, 14.0, 6.0], 26, 200, 18, 24, move="in", amt=0.5), [], show=["house5", "house6", "name5"], xgrow=[["path", 0.05, 0.8]], **DAY)
sh(at("so you"), "day_t", cam("Kid1.head", 9.0, -40, 4, 30, move="track", tv=[3.0, 0, 0], follow=1), [kid(1, "walk", "happy", p=[30.0, 13.5], yaw=-90, to=[34.0, 13.5], ease=0)],
   show=["house5", "house6", "name5", "path"], **DAY)
# ---- comments pick the next build ----
sh(at("every comment"), "day_t", cam("Mayor.head", 9.0, 22, 2, 30, move="in", amt=0.5, off=[-1.5, 0, -0.6]), [sam("think_t", "sus", p=[-3.0, -8.0], yaw=180, fseq=[[0.6, "grin"]])],
   show=["board.next", "house5", "house6"], **DAY)
sh(at("a skate"), "day_t", cam([-50.0, -60.0, 4.0], 36, 200, 14, 24, move="in", amt=0.4, roll=5), [], grow=[["skate", 0.0, 0.5, "z"]], **DAY)
sh(at("a castle"), "day_t", cam([50.0, -62.0, 10.0], 44, 190, 4, 24, move="rise", amt=0.5), [], grow=[["castle", 0.0, 0.5, "z"]], **DAY)
sh(at("a gym"), "day_t", cam([-168.0, 0.0, 7.0], 48, -70, 6, 24, move="in", amt=0.4), [sam("cheer_t", "happy", p=[-150.0, -3.0], yaw=90)], grow=[["gym", 0.0, 0.5, "z"]], **DAY)
HG = dict(show=["gym"], **DAY)
sh(HS[0], "day_t", cam("Mayor.head", 4.8, -14, 2, 40, move="in", off=[0, 0, -0.2]), [sam("flex_t", "determined", p=[-152.0, -3.0], yaw=90)], **HG)
sh(HS[1], "day_t", cam([-152.0, -3.0, 3.0], 20, -90, 4, 26, roll=-7),
   [sam("flex_t", "yell", p=[-152.0, -3.0], yaw=90, t0=0.1), kid(1, "flex_t", "yell", p=[-151.0, 1.0], yaw=90), kid(2, "flex_t", "yell", p=[-151.0, -7.0], yaw=90, t0=0.2)],
   crowd=dict(n=14, area=[-161, -156, -13, 7], yaw=90, a="flex"), **HG)
sh(HS[2], "day_t", cam("Mayor.head", 3.6, -6, 0, 44, move="in", off=[0, 0, 0.1]), [sam("flex_t", "yell", p=[-152.0, -3.0], yaw=90, t0=0.05)], shake=[0.0, 0.25, 0.08], **HG)
# ---- milestones ----
sh(at("at one"), "day_t", cam([0.0, -118.0, 6.0], 50, 160, 12, 24, move="orbit+", amt=0.5), [], grow=[["beach", 0.0, 0.4, "s"]],
   crowd=dict(n=30, area=[-30, 30, -128, -112], yaw=200, a=["cheer", "dance"], seed=6), confetti=[0.0, -118.0, 0.25, 26.0], **DAY)
sh(at("at ten"), "day_t", cam([0.0, 110.0, 6.0], 80, 180, 30, 24, move="rise", amt=0.4, roll=4), [], grow=[["stadium", 0.0, 0.5, "z"]],
   crowd=dict(n=36, area=[-20, 20, 102, 118], yaw=180, a=["cheer", "wave"], seed=7), show=ALLH, **DAY)
sh(at("with all"), "day_t", cam([0.0, 91.4, 1.2], 14.0, 0, 24, 28, move="in", amt=0.4), [], show=["stadium"] + ALLH, **DAY)
# ---- back to now: just me and this tree ----
sh(at("right now"), "dawn_t", cam([5.0, -14.0, 2.8], 16, 210, 8, 26, move="in", amt=0.5), [sam("sit", "sad", p=[3.4, -15.0], yaw=200, talk=1, fseq=[[0.6, "smile"]])],
   show=["board.mytown"], **BEFORE)
sh(at("and the tree"), "dawn_t", cam([5.5, -14.5, 4.0], 17, 170, 4, 28, move="in", amt=0.4), [sam("talk", "sus", p=[3.4, -13.0], yaw=240, fseq=[[0.55, "grin"]])],
   show=["board.mytown"], **BEFORE)
sh(at("follow to"), "day_t", cam([4.0, 3.0, 2.5], 28, 190, 40, 26, move="out", amt=0.5, roll=-4), [sam("beckon_t", "happy", p=[10.5, 2.0], yaw=190)],
   show=["board.mytown"] + LOTS, **DAY)
LOOKS = dict(LOOKS_T); LOOKS["Mayor"] = dict(skin=[0.4, 0.25, 0.15], shirt=[0.86, 0.14, 0.14], pants=[0.12, 0.12, 0.16], hair="short", hc=[0.05, 0.04, 0.04], sleeves=True,
                                    hood=True, capback=[0.15, 0.35, 0.9], shirtlogo=[1.0, 0.8, 0.15])
LOOKS["Kid1"] = dict(KIDLOOKS["Kid1"], shirt=[0.6, 0.8, 1.0], pants=[0.6, 0.8, 1.0], cap=None); LOOKS["Kid2"] = KIDLOOKS["Kid2"]
LIGHTS = dict(LIGHTS_T); LIGHTS["day_t"] = dict(world=[0.3, 0.45, 0.85], ws=0.55, sun=[1.0, 0.84, 0.62], se=3.6, srot=[48, 0, 150], key=[1.0, 0.88, 0.74], ke=0.6, rim=0.9,
                                               rimc=[0.6, 0.75, 1.0], fx="none")
LIGHTS["gold_t"] = dict(world=[0.62, 0.58, 0.6], ws=0.9, sun=[1.0, 0.82, 0.58], se=4.2, srot=[52, 0, 230], key=[1.0, 0.9, 0.78], ke=0.9, rim=1.2, rimc=[1.0, 0.7, 0.5], fx="none")
LIGHTS["dawn_t"] = dict(world=[0.4, 0.38, 0.5], ws=0.7, sun=[1.0, 0.7, 0.45], se=3.0, srot=[72, 0, 240], key=[1.0, 0.86, 0.72], ke=0.8, rim=1.8, rimc=[1.0, 0.6, 0.4], fx="none")
TOWN = dict(names={"5": "YOUR NAME"}, pools=[3, 4, 5, 6, 7], cols=None, housegrp=1, hidden=list(range(20)), noplaza=1, notrees=1, noprops=1, trees=[TREE], treescale=1.8,
            boards=dict(mytown=dict(ground=1, p=[0.0, 7.6], yaw=0, lines=[["MY", 4.2, YELLOW, 0.3, 3.4, 0.8], ["TOWN", 4.7, RED, 0.3, -2.4, 0.8]], outline=0.12),
                        next=dict(p=[-6.0, -1.0], yaw=0, w=11, h=5.2, bz=5.5, lines=[["NEXT BUILD?", 1.5, YELLOW, 3.0], ["YOU PICK", 1.1, WHITE, 1.5]], glow=300)),
            builds=dict(coaster=dict(p=[40.0, -60.0]), statue=dict(p=[0.0, 9.0]), gym=dict(p=[-170.0, 0.0], yaw=90), city=dict(p=[0.0, 150.0]),
                        skate=dict(p=[-50.0, -60.0]), castle=dict(p=[50.0, -66.0]), beach=dict(p=[0.0, -120.0]), stadium=dict(p=[0.0, 110.0]),
                        path=dict(p=[27.5, 13.5], len=24.0), lot1=dict(kind="lot", p=[-26.0, 18.0]), lot2=dict(kind="lot", p=[26.0, -18.0], yaw=180), lot3=dict(kind="lot", p=[-52.0, -18.0], yaw=180)))
plan = dict(style="hybrid", hero="Mayor", motif="magic/musicbox_do", ext=["ext212t.py", "ext214t3.py"], people=list(LOOKS), looks=LOOKS, lights=LIGHTS, face3d=True, look2=1,
            blink=["Mayor", "Kid1", "Kid2"], faces=FACES_T, town=TOWN, mouthflap=["Mayor"], crowd_n=36, lampfix=1, amb={"town": "amb/country_morning"}, shots=S)
finish(D, plan, S, W, red=["follow", "join", "huss", "comment", "me"])
