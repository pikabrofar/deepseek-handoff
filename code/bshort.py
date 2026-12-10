# Blender-only Roblox-story Short renderer.
# blender -b anim_work/r6_work.blend --python anim_work/bshort.py -- <video_dir> [preview|bench|full] [WxH] [samples]
# Reads <video_dir>/bplan.json (shots: time, set, light, cast, creature, camera) and renders every shot on ONE 60 fps timeline.
import sys, os, json, math, random, subprocess, time
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
AW = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AW)
from clips import *          # rigkit pose(), CLIPS, P, seq, add, blend, sm, S, PI
T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:]
VD = os.path.abspath(argv[0]); MODE = argv[1] if len(argv) > 1 else "full"
RES = tuple(map(int, argv[2].split("x"))) if len(argv) > 2 else (720, 1280)
SAMPLES = int(argv[3]) if len(argv) > 3 else 4
PLAN = json.load(open(os.path.join(VD, "bplan.json")))
WORDS = json.load(open(os.path.join(VD, "narration.words.json")))
RF = 60
TEX = os.path.join(AW, "bs", "tex")
NARR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(VD, "narration.mp3")]))
NF = round(NARR * RF)
R = math.radians
random.seed(7)

# ---------------- shot timing ----------------
SH = PLAN["shots"]
for s in SH:
    if "t" not in s: s["t"] = WORDS[s["w"]][1] if s["w"] else 0.0
SH[0]["t"] = 0.0
for i, s in enumerate(SH):
    s["a"] = round(s["t"] * RF); s["b"] = round(SH[i + 1]["t"] * RF) if i + 1 < len(SH) else NF
    s["dur"] = (s["b"] - s["a"]) / RF

# ---------------- extra clips ----------------
LOOP = {"scared_run", "wave", "sneak"}
def clip(name, length, loop=False):
    def deco(fn):
        CLIPS[name] = (length, 30, fn)
        if loop: LOOP.add(name)
        return fn
    return deco
@clip("idle", 4, True)
def _idle(t): return P(head=(2 * S(2 * PI * t * 0.25), 0, 7 * S(2 * PI * t * 0.25)), RA=(5, 10, 0), LA=(5, 10, 0))
@clip("talk", 2, True)
def _talk(t): return P(head=(5 * S(2 * PI * 2.0 * t), 0, 7 * S(2 * PI * 0.5 * t)), RA=(40 + 18 * S(2 * PI * 1.0 * t), 12, 0), LA=(10, 10, 0), torso=(0, 0, 4 * S(2 * PI * 0.5 * t)))
@clip("walk", 1.0, True)
def _walk(t):
    ph = 2 * PI * t; s = S(ph); c = math.cos(ph)
    arm = lambda v: (abs(v) * 28, 0 if v > 0 else 180, 0)
    return P(root=(0, 0, 0.08 * abs(c), 0, 0, 3 * s), RA=arm(s), LA=arm(-s), head=(0, 0, -3 * s),
             RF=(0, 0.7 * s, 0.35 * max(0, S(ph + PI / 2)), 0), LF=(0, -0.7 * s, 0.35 * max(0, S(ph - PI / 2)), 0))
@clip("sleepwalk", 1.8, True)
def _sleepwalk(t):
    ph = 2 * PI * t / 1.8; s = S(ph)
    return P(root=(0, 0, 0.05 * abs(math.cos(ph)), 0, 2 * s, 0), head=(-8, 18, 0), torso=(-4, 3 * s, 0), RA=(88, -4, 0), LA=(84, -4, 0),
             RF=(0, 0.45 * s, 0.25 * max(0, S(ph + PI / 2)), 0), LF=(0, -0.45 * s, 0.25 * max(0, S(ph - PI / 2)), 0))
SIT = P(root=(0, 0, -1.0, 0, 0, 0), LF=(0, 2.0, 1.0, 0), RF=(0, 2.0, 1.0, 0), RA=(20, 12, 0), LA=(20, 12, 0))
@clip("sit", 4, True)
def _sit(t): return add(SIT, head=(3 * S(2 * PI * 0.3 * t), 0, 8 * S(2 * PI * 0.25 * t)))
@clip("sit_scared", 2, True)
def _sit_scared(t):
    p = dict(SIT); p.update(RA=(75, -35, 0), LA=(75, -35, 0), torso=(-14, 0, 0), head=(4, 0, 0))
    return add(p, root=(0.04 * S(2 * PI * 6 * t), 0, 0, 0, 0, 0), head=(0, 0, 10 * S(2 * PI * 0.7 * t)))
@clip("sit_happy", 2, True)
def _sit_happy(t):
    p = dict(SIT); p.update(RA=(120 + 20 * S(2 * PI * 1.2 * t), 30, 0), LA=(30, 15, 0))
    return add(p, head=(6, 8 * S(2 * PI * 0.6 * t), 0))
@clip("sleep_sit", 3, True)
def _sleep_sit(t):
    p = dict(SIT); p.update(head=(-14, 26, 0), torso=(4, 8, 0), RA=(12, 5, 0), LA=(12, 5, 0))
    return add(p, torso=(2 * S(2 * PI * t / 3), 0, 0))
@clip("snore", 2, True)
def _snore(t):
    p = dict(SIT); p.update(head=(22, 10, 0), torso=(8, 0, 0))
    return add(p, head=(5 * S(2 * PI * t / 2), 0, 0), torso=(3 * S(2 * PI * t / 2), 0, 0))
@clip("protect", 2, True)
def _protect(t): return P(root=(0, 0, -0.2, 0, 0, 0), torso=(-6, 0, 3 * S(2 * PI * t)), head=(4, 0, 0), RA=(85, 82, 0), LA=(85, 82, 0),
                          LF=(-0.35, 0, 0, 0), RF=(0.35, 0, 0, 0))
@clip("lookup", 2, True)
def _lookup(t): return P(torso=(8, 0, 0), head=(26, 0, 6 * S(2 * PI * 0.5 * t)), RA=(20 + 3 * S(2 * PI * 5 * t), 25, 0), LA=(20, 25, 0),
                         root=(0.03 * S(2 * PI * 6 * t), 0, 0, 0, 0, 0))
@clip("pocket", 1.6)
def _pocket(t):
    return seq(t, [(0, P()), (0.35, P(RA=(18, 30, 0), head=(-10, 0, -10), torso=(0, 4, 0))), (0.75, P(RA=(18, 30, 0), head=(-10, 0, -10))),
                   (1.2, P(RA=(100, -8, 0), head=(6, 0, 0))), (1.6, P(RA=(104, -8, 0), head=(8, 0, 0)))])
@clip("hold_glue", 2, True)
def _hold(t): return P(RA=(100 + 4 * S(2 * PI * 0.8 * t), -10, 0), head=(4, 0, -6), torso=(0, 0, -4), LA=(10, 10, 0))
@clip("reach_up", 2, True)
def _reach(t): return P(RA=(150 + 5 * S(2 * PI * 1.5 * t), -5, 0), LA=(30, 20, 0), torso=(10, 0, 0), head=(22, 0, 0), RF=(0, 0.3, 0, 0))
@clip("hammer", 0.5, True)
def _hammer(t): return P(RA=(120 + 35 * S(2 * PI * 2 * t), -10, 0), LA=(85, -25, 0), torso=(-4, 0, -6), head=(6, 0, 0))
@clip("run", 0.8, True)
def _run(t): return CLIPS["scared_run"][2](t)
@clip("shiver", 2, True)
def _shiver(t):
    ph = 2 * PI * 9 * t
    return P(root=(0.035 * S(ph), 0, -0.05, 0, 0, 0), torso=(-8, 0, 0), head=(-10, 0, 4 * S(2 * PI * 0.6 * t)), RA=(72 + 3 * S(ph), -78, 0), LA=(66 + 3 * S(ph + 1), -84, 0))
@clip("shiver_sit", 2, True)
def _shiver_sit(t):
    ph = 2 * PI * 9 * t; p = dict(SIT); p.update(torso=(-10, 0, 0), head=(-12, 0, 0), RA=(72, -78, 0), LA=(66, -84, 0))
    return add(p, root=(0.035 * S(ph), 0, 0, 0, 0, 0), RA=(3 * S(ph), 0, 0), LA=(3 * S(ph + 1), 0, 0))
@clip("press", 2, True)
def _press(t): return P(root=(0, 0, -0.08, 0, 0, 0), torso=(-8, 0, 0), head=(-14 + 3 * S(2 * PI * 0.4 * t), 0, 0), RA=(90, -6, 0), LA=(90, -6, 0), RF=(0, -0.3, 0, 0), LF=(0, 0.25, 0, 0))
@clip("wallback", 2, True)
def _wallback(t): return P(torso=(4, 0, 0), head=(-12 + 2 * S(2 * PI * 0.4 * t), 0, 5 * S(2 * PI * 0.25 * t)), RA=(-12, 18, 0), LA=(-12, 18, 0))

EXT = {}   # plan extensions: bplan "ext": ["ext205.py"] (anim_work/bs/), exec'd here (may add clips); hooks: EXT sets/build/post_cast/shot/pre_render
for _e in PLAN.get("ext", []): exec(open(os.path.join(AW, "bs", _e), encoding="utf-8").read())
if PLAN.get("hair2") or PLAN.get("body2"): exec(open(os.path.join(AW, "bs", "look_hair2.py"), encoding="utf-8").read())   # opt-in sculpted hair / body detail
if PLAN.get("cloth2"): exec(open(os.path.join(AW, "bs", "look_cloth2.py"), encoding="utf-8").read())   # opt-in outfit library (bs/look_cloth2.py)
if PLAN.get("char2"): exec(open(os.path.join(AW, "bs", "look_char2.py"), encoding="utf-8").read())   # opt-in characters: bodies, hands, accessories, gestures, pets (research/char_upgrade/NOTES.md)
if PLAN.get("bldg2"): exec(open(os.path.join(AW, "bs", "look_bldg2.py"), encoding="utf-8").read())   # opt-in building detail
if PLAN.get("face2"): exec(open(os.path.join(AW, "bs", "look_face2.py"), encoding="utf-8").read())   # opt-in expressive faces (research/face_upgrade/NOTES.md)
if PLAN.get("sign2") or PLAN.get("day2"): exec(open(os.path.join(AW, "bs", "look_hero2.py"), encoding="utf-8").read())   # opt-in rule sign / daylight level opener
if PLAN.get("setpack"): exec(open(os.path.join(AW, "bs", "look_setpack.py"), encoding="utf-8").read())   # opt-in signature set library (research/setpack_1208/NOTES.md); plans without "setpack" never load it
def clip_pose(name, t):
    L, hz, fn = CLIPS[name]
    tt = (t % L) if name in LOOP else min(t, L)
    p = fn(tt)
    ph = (sum(map(ord, name)) % 7) * 0.5
    return add(p, torso=(1.2 * S(2 * PI * 0.45 * t + ph), 0, 0), head=(0, 0, 2.5 * S(2 * PI * 0.3 * t + ph)))

# ---------------- pose precompute (rig only) ----------------
PARTS = ["Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"]
RIGO = {p: bpy.data.objects[p + "_MBlocky"] for p in PARTS}
pose({}); bpy.context.view_layer.update()
REST = {p: RIGO[p].matrix_world.copy() for p in PARTS}
POSES = {}   # (shot idx, cast idx) -> [(frame, {part: Matrix})]
for i, s in enumerate(SH):
    for j, c in enumerate(s.get("cast", [])):
        fr = list(range(s["a"], s["b"], 2))
        if fr[-1] != s["b"] - 1: fr.append(s["b"] - 1)
        out = []
        for f in fr:
            t = (f - s["a"]) / RF * c.get("sp", 1.0) + c.get("t0", 0.0)
            pose(clip_pose(c.get("a", "idle"), t))
            out.append((f, {p: RIGO[p].matrix_world.copy() for p in PARTS}))
        POSES[(i, j)] = out
pose({})
print("poses", round(time.time() - T0, 1), "s")
ORIG = list(bpy.data.objects)
for o in bpy.data.objects:
    o.hide_render = True
    if o.animation_data: o.animation_data.action = None

# ---------------- scene basics ----------------
sc = bpy.context.scene
COL = bpy.data.collections.new("SHORT"); sc.collection.children.link(COL)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
MATS = {}
def mat(rgb, emit=0.0, rough=0.55, name=None, metal=0.0):
    k = (tuple(round(x, 3) for x in rgb), emit, rough, name, metal)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(name or "m%d" % len(MATS)); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    MATS[k] = m; return m
DUMMY = mat((0.5, 0.5, 0.5), name="dummy")
MESH = {}
def base_mesh(kind):
    if kind in MESH: return MESH[kind]
    ops = {"cube": lambda: bpy.ops.mesh.primitive_cube_add(size=2), "cyl": lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1, depth=2),
           "sph": lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1), "plane": lambda: bpy.ops.mesh.primitive_plane_add(size=2),
           "ico": lambda: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1), "cone": lambda: bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=1, radius2=0.38, depth=2),
           "torus": lambda: bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.25, major_segments=24, minor_segments=8),
           "oct": lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1, depth=2)}
    ops[kind](); o = bpy.context.object; m = o.data; bpy.data.objects.remove(o); m.materials.append(DUMMY)
    if kind in ("sph", "torus"):
        for p in m.polygons: p.use_smooth = True
    MESH[kind] = m; return m
def obj(kind, name, loc, scale, m, rot=(0, 0, 0), parent=None, pinv=None):
    o = bpy.data.objects.new(name, base_mesh(kind)); COL.objects.link(o)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    o.location = loc; o.scale = scale; o.rotation_euler = tuple(R(a) for a in rot)
    if parent: o.parent = parent; o.matrix_parent_inverse = pinv if pinv is not None else Matrix()
    return o
def box(name, x0, x1, y0, y1, z0, z1, m, parent=None, pinv=None, rot=(0, 0, 0)):
    return obj("cube", name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), m, rot, parent, pinv)
def empty(name, loc=(0, 0, 0), parent=None, pinv=None):
    e = bpy.data.objects.new(name, None); COL.objects.link(e); e.location = loc
    if parent: e.parent = parent; e.matrix_parent_inverse = pinv if pinv is not None else Matrix()
    return e
FONT = None
for fp in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
    if os.path.exists(fp): FONT = bpy.data.fonts.load(fp); break
def text(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = extrude
    if FONT: cu.font = FONT
    o = bpy.data.objects.new(name, cu); COL.objects.link(o); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = tuple(R(a) for a in rot)
    if parent: o.parent = parent
    return o
def light(kind, name, loc, energy, rgb, size=1.0, dist=60, rot=(0, 0, 0), parent=None, spot=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = rgb
    if kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    if kind == "AREA": d.size = size
    if spot and kind == "SPOT": d.spot_size = R(spot)
    try: d.use_custom_distance = True; d.cutoff_distance = dist
    except Exception: pass
    o = bpy.data.objects.new(name, d); COL.objects.link(o); o.location = loc; o.rotation_euler = tuple(R(a) for a in rot)
    if parent: o.parent = parent
    return o
def img_mat(name, path, base=None, emit=0.0, alpha=False):
    """face/decal material: image alpha mixes the image over `base` (opaque) or over transparency (alpha=True)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(path, check_existing=True); im.extension = "CLIP"
    if alpha:
        nt.links.new(im.outputs["Color"], b.inputs["Base Color"]); nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"])
        try: m.surface_render_method = "BLENDED"
        except Exception: m.blend_method = "BLEND"
        if emit: nt.links.new(im.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    else:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(im.outputs["Alpha"], mx.inputs[0]); mx.inputs[6].default_value = (*base, 1); nt.links.new(im.outputs["Color"], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    return m

# ---------------- keying helpers ----------------
def kloc(o, f, loc=None):
    if loc is not None: o.location = loc
    o.keyframe_insert("location", frame=f)
def krot(o, f, rot=None):
    if rot is not None: o.rotation_euler = rot
    o.keyframe_insert("rotation_euler", frame=f)
TOG = {}       # toggle name -> (objects, default visible)
def toggle(name, objs, default=False):
    TOG.setdefault(name, ([], default))[0].extend(objs)
def tree(o): return [o] + [c for ch in o.children for c in tree(ch)]
ANCH = {}      # anchor name -> (object, local offset vector, owner root)

# ---------------- characters ----------------
YEL = (0.96, 0.78, 0.22)
LOOKS = {
    "Max": dict(skin=YEL, shirt=(0.93, 0.93, 0.9), pants=(0.12, 0.3, 0.75), hair="messy", hc=(0.95, 0.4, 0.06), sleeves=True),
    "Leo": dict(skin=(0.58, 0.38, 0.24), shirt=(0.15, 0.62, 0.3), pants=(0.25, 0.25, 0.3), hair="short", hc=(0.12, 0.07, 0.04), casts=["L"]),
    "Mom": dict(skin=(0.93, 0.74, 0.58), shirt=(0.9, 0.35, 0.55), pants=(0.35, 0.25, 0.55), hair="long", hc=(0.35, 0.18, 0.08), sleeves=True),
    "Dad": dict(skin=(0.93, 0.74, 0.58), shirt=(0.75, 0.15, 0.15), pants=(0.62, 0.52, 0.35), hair="short", hc=(0.25, 0.14, 0.06), sleeves=True),
    "Dawson": dict(skin=(0.95, 0.8, 0.68), shirt=(0.35, 0.45, 0.2), pants=(0.4, 0.28, 0.18), hair="bald", hc=(0.82, 0.82, 0.82), sleeves=True),
    "Ben": dict(skin=YEL, shirt=(0.45, 0.7, 0.95), pants=(0.45, 0.7, 0.95), hair="messy", hc=(0.95, 0.4, 0.06), scale=0.8, sleeves=True),
}
KIDC = [(0.9, 0.3, 0.3), (0.3, 0.5, 0.95), (0.95, 0.75, 0.2), (0.6, 0.35, 0.85), (0.25, 0.75, 0.6), (0.95, 0.5, 0.7), (0.4, 0.8, 0.3), (0.95, 0.6, 0.2)]
KIDH = [(0.12, 0.07, 0.04), (0.9, 0.75, 0.3), (0.05, 0.05, 0.05), (0.5, 0.25, 0.1)]
KIDS = [(0.96, 0.78, 0.22), (0.58, 0.38, 0.24), (0.93, 0.74, 0.58), (0.4, 0.25, 0.15)]
for k in range(10):
    LOOKS["Kid%d" % k] = dict(skin=KIDS[k % 4], shirt=KIDC[k % 8], pants=KIDC[(k + 3) % 8], hair=["short", "long", "messy", "short"][k % 4], hc=KIDH[k % 4], scale=0.85)
LOOKS.update(PLAN.get("looks", {}))
FACES = ["smile", "happy", "shock", "scared", "sad", "determined", "sleep"] + PLAN.get("faces", [])
CH = {}
def hair(name, style, hc, head, pinv):
    if PLAN.get("hair2"): return hair2(name, style, hc, head, pinv)   # bs/look_hair2.py
    hm = mat(hc, rough=0.7)
    B = lambda n, *a, **k: box(name + "_h" + n, *a, hm, parent=head, pinv=pinv, **k)
    if style != "bald": B("top", -0.68, 0.68, -0.7, 0.62, 5.02, 5.36)
    if style == "bun": obj("sph", name + "_hbun", (0, -0.42, 5.5), (0.42, 0.42, 0.36), hm, parent=head, pinv=pinv)
    B("back", -0.68, 0.68, -0.72, -0.48, 3.95 if style != "long" else 3.2, 5.25)
    for s in (-1, 1):
        x0, x1 = (0.58, 0.7) if s > 0 else (-0.7, -0.58)
        B("side%d" % s, x0, x1, -0.7, 0.3 if style != "bald" else -0.1, 4.35 if style != "long" else 3.4, 5.2)
    if style in ("messy", "short"):
        for k, x in enumerate((-0.38, 0.02, 0.4)):
            B("fr%d" % k, x - 0.24, x + 0.24, 0.5, 0.72, 4.95 if style == "messy" else 5.0, 5.3, rot=(0, random.uniform(-14, 14), 0))
    if style == "messy":
        for k in range(6):
            x, y = random.uniform(-0.45, 0.45), random.uniform(-0.5, 0.35)
            B("sp%d" % k, x - 0.18, x + 0.18, y - 0.18, y + 0.18, 5.2, 5.6, rot=(random.uniform(-30, 30), random.uniform(-30, 30), random.uniform(0, 90)))
# ---------------- modeled 3D faces (opt-in: plan "face3d": true; additive, decals stay the default) ----------------
# One joined mesh per expression (so shot "f" / ext "f2" toggles keep working): raised glossy eyes with a highlight, extruded brows,
# an extruded curved mouth, blush / tears / lids. Face frame: u = viewer's right (-X), v = up from the head centre (z 4.5), out of the face = +Y.
FACE3D = bool(PLAN.get("face3d", False))
F3 = {   # eyes, brows (kind, tilt deg: + = inner end up), mouth, extras
    "smile": dict(eyes="oval", brows=("flat", 4), mouth="smile"),
    "happy": dict(eyes="happy", brows=("flat", 8), mouth="grin", blush=1),
    "grin": dict(eyes="oval", brows=("flat", 6), mouth="grin"),
    "shock": dict(eyes="big", brows=("high", 14), mouth="o"),
    "scared": dict(eyes="big", brows=("high", 24), mouth="wavy", sweat=1),
    "sad": dict(eyes="oval", brows=("flat", 26), mouth="frown", tears=1),
    "worry": dict(eyes="oval", brows=("flat", 22), mouth="small"),
    "determined": dict(eyes="oval", brows=("low", -20), mouth="flat"),
    "grump": dict(eyes="half", brows=("low", -24), mouth="frown"),
    "strain": dict(eyes="tight", brows=("low", -18), mouth="teeth"),
    "sleep": dict(eyes="closed", brows=("flat", 0), mouth="small", blush=1),
    "tired": dict(eyes="half", brows=("tired", 14), mouth="flat", bags=1),
    "sus": dict(eyes="half", brows=("flat", -10), mouth="smirk"),
    "weak": dict(eyes="half", brows=("flat", 18), mouth="small"),
    "yell": dict(eyes="oval", brows=("low", -22), mouth="yell"),
}
F3.update(PLAN.get("faces3d", {}))
F3M = {}
def _f3mats(name, skin):
    if name in F3M: return F3M[name]
    sk = tuple(skin); blush = tuple(0.55 * c + 0.45 * p for c, p in zip(sk, (1.0, 0.32, 0.42)))
    F3M[name] = [mat((0.025, 0.022, 0.03), rough=0.22, name="f3dark"), mat((1, 1, 1), emit=2.5, rough=0.2, name="f3hl"), mat((0.97, 0.97, 0.96), rough=0.3, name="f3white"),
                 mat(blush, rough=0.6, name="f3blush_" + name), mat((0.35, 0.7, 1.0), emit=0.4, rough=0.1, name="f3tear"), mat(sk, rough=0.5, name="f3lid_" + name),
                 mat((0.45, 0.06, 0.08), rough=0.4, name="f3mouth"), mat(tuple(c * 0.78 for c in sk), rough=0.6, name="f3bag_" + name)]
    return F3M[name]
def face3d(name, fz, skin, head, pinv, sp=None):
    if PLAN.get("face2"): return face2(name, fz, skin, head, pinv, sp)   # bs/look_face2.py
    sp = sp or F3.get(fz)
    if sp is None: return None
    import bmesh
    bm = bmesh.new(); Y0 = 0.597
    def P(u, v, w): return Vector((-u, Y0 + w, 4.5 + v))
    def ell(cu, cv, ru, rv, d, mi, w0=0.0, clip=None):     # flattened ellipsoid, protrudes d (clip: squash everything below v=clip to the cut)
        r = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
        for vt in r["verts"]:
            x, y, z = vt.co; u_, v_ = cu + x * ru, cv + z * rv
            if clip is not None and v_ < clip: v_ = clip
            vt.co = P(u_, v_, w0 + max(0.0, y) * d - 0.004)
        for f in {f for vt in r["verts"] for f in vt.link_faces}: f.material_index = mi; f.smooth = True
    def tube(pts, t, d, mi, caps=True):                 # extruded stroke along 2D points: width t, raised d, rounded ends
        n = len(pts); L_, R_ = [], []
        for k, (u, v) in enumerate(pts):
            a, b = pts[max(0, k - 1)], pts[min(n - 1, k + 1)]; du, dv = b[0] - a[0], b[1] - a[1]; ln = math.hypot(du, dv) or 1.0; nu, nv = -dv / ln, du / ln
            L_.append((u + nu * t / 2, v + nv * t / 2)); R_.append((u - nu * t / 2, v - nv * t / 2))
        rows = [[bm.verts.new(P(p[0], p[1], ww)) for p in side] for side in (L_, R_) for ww in (-0.004, d)]   # L back, L front, R back, R front
        fs = []
        for k in range(n - 1):
            for q in ((rows[1][k], rows[1][k + 1], rows[3][k + 1], rows[3][k]), (rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]), (rows[2][k + 1], rows[2][k], rows[3][k], rows[3][k + 1])):
                fs.append(bm.faces.new(q))
        for f in fs: f.material_index = mi
        if caps:
            for (u, v) in (pts[0], pts[-1]): ell(u, v, t / 2, t / 2, d, mi)
    def poly(pts, d, mi, w0=0.0):                        # extruded convex outline
        fr = [bm.verts.new(P(u, v, w0 + d)) for u, v in pts]; bk = [bm.verts.new(P(u, v, w0 - 0.004)) for u, v in pts]
        fs = [bm.faces.new(fr), bm.faces.new(list(reversed(bk)))]
        for k in range(len(pts)): fs.append(bm.faces.new((bk[k], bk[(k + 1) % len(pts)], fr[(k + 1) % len(pts)], fr[k])))
        for f in fs: f.material_index = mi
    def arc(cu, cv, r, a0, a1, n=14, ry=None): return [(cu + r * math.cos(R(a0 + (a1 - a0) * k / (n - 1))), cv + (ry or r) * math.sin(R(a0 + (a1 - a0) * k / (n - 1)))) for k in range(n)]
    DK, HL, WH, BL, TR, LID, MO, BAG = range(8)
    EY = 0.085; ex = 0.165
    for s in (-1, 1):
        cu = s * ex; e = sp["eyes"]
        if e in ("oval", "half"):
            ell(cu, EY, 0.056, 0.098, 0.04, DK); ell(cu - 0.018, EY + 0.04, 0.019, 0.024, 0.046, HL)
            if e == "half":
                ell(cu, EY + 0.004, 0.064, 0.106, 0.05, LID, clip=EY + 0.002); tube([(cu - 0.06, EY + 0.004), (cu + 0.06, EY + 0.004)], 0.018, 0.052, DK)
        elif e == "big":
            ell(cu, EY + 0.01, 0.098, 0.125, 0.03, DK); ell(cu, EY + 0.01, 0.084, 0.11, 0.04, WH)
            ell(cu, EY - 0.004, 0.042, 0.054, 0.05, DK); ell(cu - 0.014, EY + 0.02, 0.014, 0.017, 0.058, HL)
        elif e == "happy": tube(arc(cu, EY - 0.04, 0.072, 18, 162), 0.04, 0.035, DK)
        elif e == "closed": tube(arc(cu, EY + 0.04, 0.07, 200, 340), 0.036, 0.032, DK)
        elif e == "blink": tube([(cu - 0.06, EY - 0.005), (cu + 0.06, EY - 0.005)], 0.03, 0.034, DK)
        elif e == "tight": tube([(cu - s * 0.065, EY + 0.05), (cu + s * 0.045, EY), (cu - s * 0.065, EY - 0.05)], 0.036, 0.034, DK)
        kind, tilt = sp.get("brows") or ("none", 0)
        if kind != "none":
            bv = {"flat": 0.245, "high": 0.29, "low": 0.215, "tired": 0.225}[kind]; ang = R(tilt) * (-s); h = 0.075
            bu, bvv = cu + s * 0.005, bv
            tube([(bu - h * math.cos(ang), bvv - h * math.sin(ang)), (bu + h * math.cos(ang), bvv + h * math.sin(ang))], 0.042, 0.036, DK)
        if sp.get("blush"): ell(s * 0.3, -0.08, 0.075, 0.042, 0.012, BL)
        if sp.get("tears"): ell(s * 0.2, -0.04, 0.026, 0.05, 0.03, TR); ell(s * 0.205, -0.13, 0.02, 0.035, 0.028, TR)
        if sp.get("bags"): tube(arc(cu, EY - 0.03, 0.06, 215, 325, 8), 0.022, 0.018, BAG, caps=False)
    if sp.get("sweat"): ell(0.36, 0.2, 0.025, 0.045, 0.03, TR)
    m = sp["mouth"]; MV = -0.175
    if m == "smile": tube(arc(0, MV + 0.17, 0.2, 218, 322), 0.046, 0.04, DK)
    elif m == "small": tube(arc(0, MV + 0.05, 0.1, 235, 305, 8), 0.042, 0.038, DK)
    elif m == "frown": tube(arc(0, MV - 0.16, 0.17, 45, 135), 0.046, 0.04, DK)
    elif m == "flat": tube([(-0.11, MV - 0.02), (0.11, MV - 0.02)], 0.044, 0.04, DK)
    elif m == "smirk": tube([(-0.1, MV - 0.025), (0.04, MV - 0.02), (0.11, MV + 0.02)], 0.044, 0.04, DK)
    elif m == "wavy": tube([(-0.15 + 0.3 * k / 16, MV - 0.03 + 0.025 * math.sin(k * math.pi / 4)) for k in range(17)], 0.04, 0.038, DK)
    elif m in ("grin", "yell", "talk"):
        top = MV + 0.055; ru, rv = {"grin": (0.2, 0.16), "yell": (0.13, 0.2), "talk": (0.13, 0.12)}[m]
        out = [(ru * math.cos(R(a)), top + rv * math.sin(R(a))) for a in range(180, 361, 12)]
        poly(out, 0.03, DK); poly([(x * 0.86, top + (y - top) * 0.82) for x, y in out], 0.034, MO)
        if m != "talk": poly([(-ru * 0.8, top - 0.012), (ru * 0.8, top - 0.012), (ru * 0.74, top - 0.055), (-ru * 0.74, top - 0.055)], 0.038, WH)
    elif m == "o": poly([(0.07 * math.cos(R(a)), MV - 0.04 + 0.095 * math.sin(R(a))) for a in range(0, 360, 20)], 0.03, DK); \
                   poly([(0.05 * math.cos(R(a)), MV - 0.06 + 0.06 * math.sin(R(a))) for a in range(0, 360, 20)], 0.034, MO)
    elif m == "teeth":
        poly([(-0.15, MV + 0.01), (0.15, MV + 0.01), (0.15, MV - 0.1), (-0.15, MV - 0.1)], 0.03, DK)
        poly([(-0.128, MV - 0.008), (0.128, MV - 0.008), (0.128, MV - 0.082), (-0.128, MV - 0.082)], 0.036, WH)
        tube([(-0.128, MV - 0.045), (0.128, MV - 0.045)], 0.012, 0.04, DK, caps=False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("f3_%s_%s" % (name, fz)); bm.to_mesh(me); bm.free()
    for m_ in _f3mats(name, skin): me.materials.append(m_)
    o = bpy.data.objects.new(name + "_face_" + fz, me); COL.objects.link(o); o.parent = head; o.matrix_parent_inverse = pinv
    try: o.visible_shadow = False
    except Exception: pass
    return o
def make_char(name):
    L = LOOKS[name]; root = empty(name); root.location = (0, 0, -1000)
    sk, sh, pa = mat(L["skin"], name="skin_" + name), mat(L["shirt"], name="shirt_" + name), mat(L["pants"], name="pants_" + name)
    parts = {}
    for p in PARTS:
        me = RIGO[p].data.copy(); me.materials.clear(); me.materials.append(sk if p == "Head" else sh if (p == "Torso" or ("Arm" in p and L.get("sleeves"))) else pa if "Leg" in p else sk)
        o = bpy.data.objects.new(name + "_" + p, me); COL.objects.link(o); o.parent = root; o.matrix_basis = REST[p]; o.rotation_mode = "QUATERNION"
        parts[p] = o
    inv = {p: REST[p].inverted() for p in PARTS}
    head = parts["Head"]
    if not L.get("sleeves"):
        for p, (x0, x1) in (("Right Arm", (0.97, 2.03)), ("Left Arm", (-2.03, -0.97))):
            box(name + "_slv" + p, x0, x1, -0.53, 0.53, 3.25, 4.03, sh, parent=parts[p], pinv=inv[p])
    hair(name, L["hair"], L["hc"], head, inv["Head"])
    fobj = {}
    for fz in FACES:
        f = face3d(name, fz, L["skin"], head, inv["Head"]) if FACE3D else None   # modeled face (plan "face3d": true); unknown names fall back to the decal
        if f is None:
            f = obj("plane", name + "_face_" + fz, (0, 0.607, 4.5), (0.47, 0.47, 1), img_mat("face_%s_%s" % (name, fz), os.path.join(TEX, "face_%s.png" % fz), base=L["skin"]),
                    rot=(90, 0, 180), parent=head, pinv=inv["Head"])
        fobj[fz] = f
    if FACE3D and name in PLAN.get("mouthflap", []):   # open-mouth twin of every closed-mouth expression ("<face>~o"), keyed by the ext's word-timed flap
        for fz in FACES:
            sp = F3.get(fz)
            if sp and sp["mouth"] not in ("o", "yell"): fobj[fz + "~o"] = face3d(name, fz + "~o", L["skin"], head, inv["Head"], sp=dict(sp, mouth="talk"))
    if FACE3D and name in PLAN.get("blink", []):   # eyes-shut twin of every open-eyed expression ("<face>~b"), keyed by the ext's blink timer
        for fz in FACES:
            sp = F3.get(fz)
            if sp and sp["eyes"] in ("oval", "big", "half"): fobj[fz + "~b"] = face3d(name, fz + "~b", L["skin"], head, inv["Head"], sp=dict(sp, eyes="blink"))
    white = mat((0.97, 0.97, 0.97), rough=0.8)
    for side, p, (x0, x1) in (("L", "Left Arm", (-2.1, -0.9)), ("R", "Right Arm", (0.9, 2.1))):
        c = box(name + "_cast" + side, x0, x1, -0.6, 0.6, 1.95, 3.25, white, parent=parts[p], pinv=inv[p])
        toggle(name + ".cast" + side, [c], side in L.get("casts", []))
    tor, ti = parts["Torso"], inv["Torso"]
    if L.get("coat"):   # long coat: skirt to the knees + belt + white collar
        cm = mat(tuple(L["coat"]), rough=0.75)
        box(name + "_skirt", -1.07, 1.07, -0.57, 0.57, 0.7, 2.05, cm, parent=tor, pinv=ti)
        box(name + "_belt", -1.09, 1.09, -0.59, 0.59, 1.95, 2.2, mat(tuple(x * 0.55 for x in L["coat"])), parent=tor, pinv=ti)
        box(name + "_collar", -1.03, 1.03, -0.56, 0.56, 3.82, 4.08, mat((0.96, 0.93, 0.88), rough=0.9), parent=tor, pinv=ti)
    if L.get("hood"):   # hoodie: hood on the back, strings, pocket
        dk = mat(tuple(x * 0.72 for x in L["shirt"]), rough=0.8)
        box(name + "_hood", -0.72, 0.72, -0.86, -0.5, 3.25, 4.35, dk, parent=tor, pinv=ti)
        box(name + "_pocket", -0.62, 0.62, 0.49, 0.56, 2.2, 2.8, dk, parent=tor, pinv=ti)
        for sx in (-0.28, 0.28): box(name + "_str", sx - 0.04, sx + 0.04, 0.5, 0.57, 3.15, 3.85, mat((0.95, 0.95, 0.95)), parent=tor, pinv=ti)
    if L.get("heart"):  # glowing heart through the chest: two lobes + a diamond, emission + a light keyed per shot (cast "hg")
        hmz = mat(tuple(x * 0.25 for x in L["heart"]), emit=4.0, rough=0.4, name="heart_" + name); hx = -0.12; k = L.get("hs", 1.0)
        hmz.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*L["heart"], 1)
        for sx in (-1, 1): obj("sph", name + "_hlobe", (hx + sx * 0.2 * k, 0.56, 3.45 + 0.11 * k), (0.25 * k, 0.05, 0.25 * k), hmz, parent=tor, pinv=ti)
        obj("cube", name + "_hdia", (hx, 0.56, 3.45 - 0.09 * k), (0.245 * k, 0.05, 0.245 * k), hmz, rot=(0, 45, 0), parent=tor, pinv=ti)
        hl = light("POINT", name + "_hlight", (hx, 1.3, 3.4), 10, tuple(L["heart"]), size=0.3, dist=14, parent=tor); hl.matrix_parent_inverse = ti; hl.data.use_shadow = False
        ANCH[name + ".heart"] = (tor, ti @ Vector((hx, 0.56, 3.4)), root)
    ANCH[name + ".head"] = (head, inv["Head"] @ Vector((0, 0, 4.5)), root)
    ANCH[name + ".chest"] = (parts["Torso"], inv["Torso"] @ Vector((0, 0, 3.4)), root)
    ANCH[name + ".body"] = (parts["Torso"], inv["Torso"] @ Vector((0, 0, 2.6)), root)
    ANCH[name + ".hand"] = (parts["Right Arm"], inv["Right Arm"] @ Vector((1.5, 0, 2.1)), root)
    CH[name] = dict(root=root, parts=parts, faces=fobj, scale=L.get("scale", 1.0))
    if L.get("heart"): CH[name]["heart"] = (hmz, hl)
    return CH[name]

# ---------------- sets ----------------
SETS = {"street": (0, 0), "bath": (300, 0), "bed": (600, 0), "busin": (900, 0), "insert": (1200, 0), "lib": (1500, 0), "living": (1800, 0), "vault": (2100, 0), "frost": (2400, 0)}
BOUNDS = {}
LAMPS = []      # (bulb material, light) per street lamp (shot "lamps": 1 / 0 / "pop")
GLOWM = {}      # shared keyable materials: frosted windows ("frostwin")
FIRE = []       # fireplace lights (flicker keyed on their set's shots)
def house(x, y, face, col, roofc, porch=None, ox=0, oy=0, snow=False, gold=False):
    """face=-1: front faces -Y (north row); +1 faces +Y"""
    W, D, H = 16, 12, 10
    wall = mat(col, rough=0.8); roof = mat(roofc, rough=0.7); trim = mat((0.95, 0.95, 0.92)); win = mat((1.0, 0.78, 0.4), emit=3.0)
    if snow:
        win = GLOWM.setdefault("frostwin", mat((0.55, 0.78, 1.0), emit=1.6, name="frostwin"))
    if gold:
        wall = mat((1.0, 0.6, 0.18), emit=0.12, rough=0.8, name="goldwall"); win = mat((1.0, 0.55, 0.15), emit=2.0, name="goldwin")
    X, Y = ox + x, oy + y
    box("hs", X - W / 2, X + W / 2, Y - D / 2, Y + D / 2, 0, H, wall)
    s = D / (2 * math.sqrt(2)) * 1.12
    obj("cube", "roof", (X, Y, H), (W / 2 + 0.6, s, s), roof, rot=(45, 0, 0))
    fy = Y + face * D / 2
    box("door", X - 1.4, X + 1.4, fy - 0.15, fy + 0.15, 0, 6, mat((1.0, 0.55, 0.2), emit=0.8) if gold else mat((0.45, 0.25, 0.12)))
    if snow and not gold:
        ice = mat((0.85, 0.95, 1.0), rough=0.15, name="icicle")
        for k in range(9): obj("cone", "icicle", (X - 7 + k * 1.75, fy + face * 0.25, H - 0.55 - 0.25 * (k % 3)), (0.16, 0.16, 0.42 + 0.18 * (k % 3)), ice, rot=(180, 0, 0))
    if gold:
        light("POINT", "goldl", (X, fy + face * 5, 4.5), 1400, (1.0, 0.62, 0.25), size=3, dist=45)
        light("POINT", "goldl2", (X, fy + face * 1.5, 11.5), 250, (1.0, 0.65, 0.3), size=2, dist=30)
    for wx in (-5, 5):
        box("win", X + wx - 1.6, X + wx + 1.6, fy - 0.12, fy + 0.12, 4.0, 7.5, win)
        box("wtr", X + wx - 1.9, X + wx + 1.9, fy - 0.08, fy + 0.08, 3.7, 7.8, trim)
    box("chim", X + 4, X + 6, Y - 1, Y + 1, H, H + 6, mat((0.6, 0.25, 0.2)))
    if porch:
        wood = mat((0.62, 0.42, 0.25)); py0, py1 = (fy - 6, fy) if face < 0 else (fy, fy + 6); edge = py0 if face < 0 else py1
        if porch == "gone":
            box("dirt", X - 5, X + 5, py0, py1, 0, 0.08, mat((0.3, 0.2, 0.12), rough=0.95))
            for sx in (-4.5, 4.5): box("stump", X + sx - 0.3, X + sx + 0.3, edge - 0.3, edge + 0.3, 0, 0.6, wood, rot=(0, 0, 20))
        else:
            box("deck", X - 5, X + 5, py0, py1, 0, 1.2, wood)
            for sx in (-4.6, 4.6): box("post", X + sx - 0.25, X + sx + 0.25, edge - 0.25, edge + 0.25, 1.2, 8, trim)
            box("proof", X - 5.5, X + 5.5, py0 - 0.3, py1 + 0.3, 8, 8.5, roof)
            for sx in (-1, 1): box("rail", X + sx * 3.2 - 1.6, X + sx * 3.2 + 1.6, edge - 0.12, edge + 0.12, 3.5, 3.8, trim)
            for k in range(8):
                rx = X - 4.6 + k * 1.3 if k < 4 else X + 0.7 + (k - 4) * 1.3
                box("bal", rx - 0.08, rx + 0.08, edge - 0.08, edge + 0.08, 1.2, 3.5, trim)
            box("step", X - 1.6, X + 1.6, edge - (0.9 if face < 0 else -0.9) - 0.9, edge - (0.9 if face < 0 else -0.9) + 0.9, 0, 0.6, wood)
            light("POINT", "porchlamp", (X, (py0 + py1) / 2, 7.5), 250, (1.0, 0.75, 0.4), dist=30)
def lamp(x, y, col=(1.0, 0.72, 0.38), own=False):
    pole = mat((0.15, 0.15, 0.17), metal=0.6, rough=0.4)
    obj("cyl", "pole", (x, y, 5.5), (0.18, 0.18, 5.5), pole)
    box("arm", x - 0.15, x + 0.15, y - 1.4 * (1 if y > 0 else -1) - 0.15, y + 0.15, 10.8, 11.1, pole)
    bm_ = mat(col, emit=25, name="bulb%d" % len(LAMPS) if own else None)
    obj("sph", "bulb", (x, y - 1.3 * (1 if y > 0 else -1), 10.6), (0.45, 0.45, 0.45), bm_)
    lo = light("POINT", "lamp", (x, y - 1.3 * (1 if y > 0 else -1), 10.0), 900, col, size=0.5, dist=40)
    if own: lo.data.use_shadow = False   # 24 shadowed lamps made wide street frames 20x slower
    if own: LAMPS.append((bm_, lo, x))
def ptree(x, y, snow=False):
    obj("cyl", "trunk", (x, y, 2.5), (0.5, 0.5, 2.5), mat((0.4, 0.25, 0.12)))
    g = mat((0.1, 0.34, 0.24) if snow else (0.18, 0.5, 0.2), rough=0.8)
    obj("ico", "leaf", (x, y, 7.0), (3.2, 3.2, 3.0), g); obj("ico", "leaf2", (x + 0.8, y - 0.5, 9.0), (2.2, 2.2, 2.0), g)
    if snow:
        sn = mat((0.9, 0.94, 1.0), rough=0.9, name="snowcap")
        obj("ico", "cap", (x + 0.8, y - 0.5, 10.4), (1.7, 1.7, 0.9), sn); obj("ico", "cap2", (x, y, 9.2), (2.6, 2.6, 0.8), sn)
def build_street(opt):
    ox, oy = SETS["street"]; sn = opt.get("snow")
    box("ground", ox - 250, ox + 250, oy - 250, oy + 250, -0.5, 0, mat((0.74, 0.82, 0.97) if sn else (0.2, 0.5, 0.22), rough=0.9))
    box("road", ox - 250, ox + 250, oy - 6, oy + 6, 0, 0.04, mat((0.5, 0.56, 0.7) if sn else (0.16, 0.16, 0.18), rough=0.9))
    for k in range(-25, 25):
        if not sn: box("dash", ox + k * 10, ox + k * 10 + 4, oy - 0.2, oy + 0.2, 0.04, 0.06, mat((0.95, 0.8, 0.2)))
    for s in (-1, 1):
        box("walk", ox - 250, ox + 250, oy + s * 6 if s > 0 else oy - 10, oy + 10 if s > 0 else oy - 6, 0, 0.06, mat((0.66, 0.73, 0.88) if sn else (0.62, 0.62, 0.65), rough=0.9))
    cols = [(0.55, 0.75, 0.95), (0.98, 0.85, 0.45), (0.95, 0.6, 0.65), (0.6, 0.88, 0.7), (0.85, 0.7, 0.95), (0.95, 0.72, 0.5)]
    roofs = [(0.55, 0.2, 0.18), (0.25, 0.3, 0.45), (0.35, 0.22, 0.15)]
    if sn:  # frosted blue street: pale blue walls, snow roofs
        cols = [(0.52, 0.68, 0.92), (0.62, 0.76, 0.96), (0.46, 0.6, 0.86), (0.7, 0.8, 0.96), (0.55, 0.64, 0.9), (0.64, 0.72, 0.93)]
        roofs = [(0.9, 0.94, 1.0), (0.86, 0.9, 0.98), (0.92, 0.95, 1.0)]
        drift = mat((0.86, 0.9, 1.0), rough=0.9, name="drift")
        for k in range(-12, 12):
            for yy in (13.5, -13.5): obj("sph", "drift", (ox + k * 20 + 7, oy + yy + random.uniform(-1, 1), 0), (random.uniform(3, 5), random.uniform(1.5, 2.5), random.uniform(0.6, 1.0)), drift)
    special = opt.get("houses", {})
    for k, x in enumerate((-90, -60, -30, 0, 30, 60, 90)):
        sp = special.get(str(x), {})
        house(x, 24, -1, tuple(sp.get("col", cols[k % 6])), roofs[k % 3], sp.get("porch"), ox, oy, snow=sn, gold=sp.get("gold"))
    for k, x in enumerate((-75, -45, -15, 15, 45, 75)):
        if x in opt.get("skip", []): continue
        house(x, -24, 1, cols[(k + 3) % 6], roofs[(k + 1) % 3], None, ox, oy, snow=sn)
    vm = mat((1.0, 0.6, 0.18), emit=2.2, name="veinm")
    for vi, (vx, vz) in enumerate(opt.get("veins", [])):   # glowing veins spreading from palm points on the front wall of the north house at x=0
        vs = [obj("sph", "vspot", (ox + vx, oy + 17.93, vz), (0.55, 0.04, 0.55), vm)]
        for k in range(8):
            a = k * 45 + 20 * (vi % 2) + random.uniform(-12, 12); ln = random.uniform(1.6, 3.6); ar = R(a)
            vs.append(obj("cube", "vein", (ox + vx + math.cos(ar) * ln / 2, oy + 17.92, vz + math.sin(ar) * ln / 2), (ln / 2, 0.03, 0.055), vm, rot=(0, -a, 0)))
        toggle("veins_out", vs)
    if opt.get("school"):
        br = mat((0.62, 0.3, 0.22), rough=0.85); wn = mat((1.0, 0.78, 0.4), emit=3.0); tr = mat((0.92, 0.9, 0.85))
        box("sch", ox - 19, ox + 19, oy - 31, oy - 17, 0, 14, br); box("schroof", ox - 20, ox + 20, oy - 32, oy - 16, 14, 15, mat((0.25, 0.25, 0.3)))
        box("schtw", ox - 4, ox + 4, oy - 28, oy - 20, 15, 24, br); obj("cone", "schtop", (ox, oy - 24, 27), (6, 6, 3.2), mat((0.25, 0.25, 0.3)))
        obj("sph", "schbell", (ox, oy - 17.6, 20), (1.2, 0.8, 1.2), mat((1.0, 0.8, 0.2), emit=3, metal=0.5))
        box("schdoor", ox - 2.6, ox + 2.6, oy - 17.1, oy - 16.9, 0, 7.5, mat((1.0, 0.8, 0.4), emit=3.5))
        for r_ in (3.5, 9.5):
            for k in range(-4, 5):
                if r_ == 3.5 and abs(k) < 1: continue
                box("schw", ox + k * 4.2 - 1.1, ox + k * 4.2 + 1.1, oy - 17.1, oy - 16.9, r_, r_ + 3.0, wn)
        text("schtx", "SCHOOL", (ox, oy - 16.6, 12.4), 1.3, mat((0.95, 0.95, 0.9)), rot=(90, 0, 180))
        light("POINT", "schl", (ox, oy - 10, 6), 2500, (1.0, 0.75, 0.4), dist=40)
    lc = tuple(opt.get("lampcol", (1.0, 0.72, 0.38)))
    for x in (-65, -40, -15, 10, 35, 60):
        lamp(ox + x, oy + 8.8, lc, bool(sn)); lamp(ox + x + 12, oy - 8.8, lc, bool(sn))
    for x in (-82, -47, -18, 18, 47, 82):
        ptree(ox + x, oy + 14.5, sn); ptree(ox + x + 6, oy - 14.5, sn)
    if opt.get("mug"):
        mx, my, mz = opt["mug"]
        mg = obj("cyl", "mug", (ox + mx, oy + my, mz + 0.45), (0.38, 0.38, 0.45), mat((0.95, 0.95, 0.95), rough=0.2))
        mh = obj("torus", "mugh", (ox + mx + 0.45, oy + my, mz + 0.45), (0.25, 0.25, 0.25), mat((0.95, 0.95, 0.95), rough=0.2), rot=(90, 0, 0))
        toggle("mug", [mg, mh], True); ANCH["mug"] = (mg, Vector((0, 0, 0)), mg)
    if opt.get("busstop"):
        x, y = ox + opt["busstop"][0], oy + opt["busstop"][1]
        obj("cyl", "bspole", (x, y, 4), (0.12, 0.12, 4), mat((0.6, 0.6, 0.65), metal=0.7))
        box("bssign", x - 1.4, x + 1.4, y - 0.08, y + 0.08, 6.6, 8.4, mat((0.95, 0.75, 0.05)))
        text("bstext", "BUS\nSTOP", (x, y - 0.12, 7.5), 0.6, mat((0.05, 0.05, 0.05)))
    if opt.get("doghouse"):
        x, y = ox + opt["doghouse"][0], oy + opt["doghouse"][1]
        box("dh", x - 2, x + 2, y - 2, y + 2, 0, 3, mat((0.75, 0.3, 0.2)))
        obj("cube", "dhroof", (x, y, 3), (2.3, 1.6, 1.6), mat((0.3, 0.2, 0.15)), rot=(0, 45, 0))
        box("dhhole", x - 0.8, x + 0.8, y + 1.95, y + 2.05, 0, 1.9, mat((0.03, 0.03, 0.03)))
        obj("cyl", "bowl", (x + 3, y + 2, 0.25), (0.6, 0.6, 0.25), mat((0.2, 0.4, 0.9)))
        text("dhname", opt.get("dogname", "REX"), (x, y + 2.06, 2.45), 0.5, mat((0.95, 0.95, 0.9)), rot=(90, 0, 180))
def room(name, x0, x1, y0, y1, h, wallc, floorc, ox, oy, lowc=None):
    w = mat(wallc, rough=0.85); fl = mat(floorc, rough=0.7)
    box(name + "fl", ox + x0 - 1, ox + x1 + 1, oy + y0 - 1, oy + y1 + 1, -0.5, 0, fl)
    box(name + "ce", ox + x0 - 1, ox + x1 + 1, oy + y0 - 1, oy + y1 + 1, h, h + 0.5, mat((0.9, 0.9, 0.88)))
    for (a0, a1, b0, b1) in ((x0 - 1, x0, y0, y1), (x1, x1 + 1, y0, y1)):
        box(name + "w", ox + a0, ox + a1, oy + b0, oy + b1, 0, h, w)
    box(name + "wb", ox + x0, ox + x1, oy + y0 - 1, oy + y0, 0, h, w)
    if lowc:
        lm = mat(lowc, rough=0.4)
        box(name + "tb", ox + x0, ox + x1, oy + y0, oy + y0 + 0.1, 0, h * 0.4, lm)
        box(name + "tl", ox + x0, ox + x0 + 0.1, oy + y0, oy + y1, 0, h * 0.4, lm); box(name + "tr", ox + x1 - 0.1, ox + x1, oy + y0, oy + y1, 0, h * 0.4, lm)
    BOUNDS[name] = (ox + x0 + 0.4, ox + x1 - 0.4, oy + y0 + 0.4, oy + y1 - 0.4, h - 0.4)
def build_bath(opt):
    ox, oy = SETS["bath"]
    room("bath", -14, 14, -12, 14, 20, (0.92, 0.88, 0.75), (0.82, 0.86, 0.9), ox, oy, lowc=(0.45, 0.75, 0.82))
    fw = mat((0.92, 0.88, 0.75), rough=0.85)
    box("bfw1", ox - 15, ox + 3.5, oy + 14, oy + 15, 0, 20, fw); box("bfw2", ox + 8.5, ox + 15, oy + 14, oy + 15, 0, 20, fw)
    box("bfw3", ox + 3.5, ox + 8.5, oy + 14, oy + 15, 11, 20, fw)
    box("hall", ox - 5, ox + 20, oy + 15, oy + 25, -0.5, 0, mat((0.3, 0.3, 0.4)))
    light("POINT", "hall_l", (ox + 6, oy + 19, 8), 1500, (0.45, 0.6, 1.0), size=2, dist=30)
    tub = mat((0.97, 0.97, 0.97), rough=0.25); x0, x1, y0, y1 = ox - 2.7, ox + 2.7, oy - 12, oy - 3
    box("tubb", x0, x1, y0, y1, 0, 0.5, tub)
    for a in ((x0, x0 + 0.5, y0, y1), (x1 - 0.5, x1, y0, y1), (x0, x1, y1 - 0.5, y1), (x0, x1, y0, y0 + 0.5)):
        box("tubw", *a, 0, 2.5, tub)
    box("tubwater", x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, 0.5, 0.6, mat((0.75, 0.9, 1.0), rough=0.1))
    obj("cyl", "faucet", (ox, oy - 11.6, 3.3), (0.15, 0.15, 0.8), mat((0.8, 0.8, 0.85), metal=1, rough=0.2))
    box("shcur", ox - 2.8, ox + 2.8, oy - 3.2, oy - 3.0, 16.5, 16.7, mat((0.8, 0.8, 0.85), metal=1))
    box("sink", ox - 13.9, ox - 11.5, oy + 0, oy + 4, 4.0, 5.0, tub); box("sinkp", ox - 13.6, ox - 12.6, oy + 1.5, oy + 2.5, 0, 4, tub)
    box("mirror", ox - 13.95, ox - 13.8, oy - 0.5, oy + 4.5, 6.5, 11, mat((0.75, 0.85, 0.95), metal=1, rough=0.05))
    box("towel", ox + 13.6, ox + 13.95, oy - 2, oy + 2, 6, 9.5, mat((0.95, 0.5, 0.55), rough=0.95))
    box("bwin", ox - 3, ox + 3, oy - 11.95, oy - 11.85, 12, 16, mat((0.2, 0.35, 0.8), emit=1.5))
    obj("cyl", "plant", (ox + 11, oy - 9, 1.2), (0.9, 0.9, 1.2), mat((0.8, 0.45, 0.3))); obj("ico", "plantl", (ox + 11, oy - 9, 3.2), (1.6, 1.6, 1.6), mat((0.2, 0.6, 0.25)))
    box("rug", ox - 4, ox + 4, oy - 2.5, oy + 1.5, 0, 0.05, mat((0.3, 0.55, 0.85), rough=0.95))
    light("POINT", "bath_ceil", (ox, oy, 18.5), 6000, (1.0, 0.8, 0.55), size=2, dist=45)
    obj("sph", "ceilbulb", (ox, oy, 19.6), (1.0, 1.0, 0.5), mat((1, 0.85, 0.6), emit=12))
    light("POINT", "bath_lamp", (ox - 12, oy + 2, 11.5), 800, (1.0, 0.75, 0.45), dist=25)
    hinge = empty("door_hinge", (ox + 3.5, oy + 14.5, 0)); dm = mat((0.55, 0.32, 0.16))
    box("doorpanel", 0, 5, -0.2, 0.2, 0, 11, dm, parent=hinge)
    obj("sph", "knob", (4.4, -0.35, 5.5), (0.22, 0.22, 0.22), mat((0.9, 0.75, 0.3), metal=1, rough=0.3), parent=hinge)
    bm_ = mat((0.7, 0.5, 0.28))
    b1 = box("board1", ox + 2.5, ox + 9.5, oy + 13.4, oy + 13.7, 6.6, 7.4, bm_, rot=(0, 18, 0)); b2 = box("board2", ox + 2.5, ox + 9.5, oy + 13.4, oy + 13.7, 3.6, 4.4, bm_, rot=(0, -14, 0))
    toggle("boards", [b1, b2])
def build_bed(opt):
    ox, oy = SETS["bed"]
    wc = tuple(opt.get("wall", (0.4, 0.5, 0.78)))
    room("bed", -12, 12, -10, 12, 11, wc, (0.55, 0.38, 0.22), ox, oy)
    box("bedfw", ox - 13, ox + 13, oy + 12, oy + 13, 0, 11, mat(wc, rough=0.85))
    if opt.get("warm"):   # toasty room: warm glow + gold veins in the back wall (toggle "veins_in") + blizzard outside the window
        light("POINT", "bed_warm", (ox, oy - 2, 8), opt["warm"], (1.0, 0.6, 0.3), size=3, dist=40)
        vm = mat((1.0, 0.6, 0.18), emit=2.2, name="veinin"); vs = []
        for (vx, vz) in ((-3.9, 5.2), (3.9, 6.4), (-3.6, 9.5), (3.4, 9.8), (-8.5, 6.2), (8.5, 6.0)):
            vs.append(obj("sph", "vspot", (ox + vx, oy - 9.88, vz), (0.45, 0.04, 0.45), vm))
            for k in range(7):
                a = k * 51 + random.uniform(-15, 15); ln = random.uniform(1.4, 3.2); ar = R(a)
                vs.append(obj("cube", "vein", (ox + vx + math.cos(ar) * ln / 2, oy - 9.89, vz + math.sin(ar) * ln / 2), (ln / 2, 0.03, 0.05), vm, rot=(0, -a, 0)))
        vs.append(light("POINT", "vein_l", (ox, oy - 7.5, 7), 700, (1.0, 0.65, 0.3), size=2, dist=20))
        toggle("veins_in", vs)
        st = mat((1, 1, 1), emit=2.5, name="stormflake")
        toggle("storm", [obj("sph", "flake", (ox + random.uniform(-2.4, 2.4), oy - 9.86, random.uniform(4.6, 8.9)), (0.09, 0.09, 0.09), st) for _ in range(40)], True)
    for bx, bc in ((-6.5, (0.9, 0.3, 0.3)), (6.5, (0.3, 0.55, 0.95))):
        box("bedf", ox + bx - 2.6, ox + bx + 2.6, oy - 9.8, oy - 1.0, 0, 1.6, mat((0.45, 0.3, 0.18)))
        box("blanket", ox + bx - 2.5, ox + bx + 2.5, oy - 7.0, oy - 1.0, 1.6, 2.2, mat(bc, rough=0.9))
        box("pillow", ox + bx - 1.8, ox + bx + 1.8, oy - 9.5, oy - 7.5, 1.6, 2.4, mat((0.95, 0.95, 0.95), rough=0.9))
        box("headb", ox + bx - 2.6, ox + bx + 2.6, oy - 10, oy - 9.6, 0, 4, mat((0.45, 0.3, 0.18)))
    box("winsky", ox - 2.5, ox + 2.5, oy - 9.95, oy - 9.9, 4.5, 9, mat((0.12, 0.2, 0.55), emit=2.0))
    wt = mat((0.95, 0.95, 0.92))
    for a in ((-2.8, -2.5), (2.5, 2.8)): box("winf", ox + a[0], ox + a[1], oy - 9.95, oy - 9.6, 4.5, 9, wt)
    box("winb", ox - 2.8, ox + 2.8, oy - 9.95, oy - 9.6, 4.2, 4.5, wt); box("wint", ox - 2.8, ox + 2.8, oy - 9.95, oy - 9.6, 9, 9.3, wt)
    box("curtL", ox - 4.2, ox - 2.8, oy - 9.7, oy - 9.3, 4, 9.6, mat((0.95, 0.85, 0.4), rough=0.95), rot=(0, 0, -8))
    box("curtR", ox + 2.8, ox + 4.2, oy - 9.7, oy - 9.3, 4, 9.6, mat((0.95, 0.85, 0.4), rough=0.95), rot=(0, 0, 8))
    box("stand", ox - 1.2, ox + 1.2, oy - 9.5, oy - 7.5, 0, 2.2, mat((0.5, 0.35, 0.2)))
    obj("sph", "nightlight", (ox, oy - 8.5, 2.6), (0.4, 0.4, 0.4), mat((1, 0.7, 0.3), emit=15))
    light("POINT", "nl", (ox, oy - 7.5, 3.5), 350, (1, 0.65, 0.3), dist=25)
    light("POINT", "moon_in", (ox, oy - 7.5, 7.5), 400, (0.45, 0.6, 1.0), dist=25)
    box("rug", ox - 5, ox + 5, oy - 1, oy + 5, 0, 0.05, mat((0.9, 0.55, 0.2), rough=0.95))
    box("poster", ox - 11.95, ox - 11.85, oy - 3, oy + 2, 4.5, 8.5, mat((0.95, 0.4, 0.2)), rot=(0, 0, 0))
    box("toybox", ox + 9, ox + 11.5, oy + 2, oy + 5, 0, 2, mat((0.3, 0.7, 0.4)))
    light("POINT", "bed_fill", (ox, oy + 6, 10), 900, (0.55, 0.65, 1.0), size=3, dist=30)
def build_busin(opt):
    ox, oy = SETS["busin"]
    room("busin", -4.4, 4.4, -14, 14, 7.2, (0.95, 0.88, 0.6), (0.3, 0.3, 0.32), ox, oy)
    box("busfw", ox - 5.4, ox + 5.4, oy + 14, oy + 15, 0, 7.2, mat((0.95, 0.88, 0.6), rough=0.85))
    seat = mat((0.15, 0.42, 0.25), rough=0.8); fog = mat((0.25, 0.35, 0.6), emit=1.2, rough=0.2)
    hand = img_mat("hand_in", os.path.join(TEX, "hand.png"), emit=2.0, alpha=True)
    for k in range(9):
        y = -12 + k * 3.0
        for s in (-1, 1):
            x0, x1 = (1.2, 4.4) if s > 0 else (-4.4, -1.2)
            box("seat", ox + x0, ox + x1, oy + y - 1.2, oy + y + 0.3, 0, 1.0, seat)
            box("seatb", ox + x0, ox + x1, oy + y - 1.4, oy + y - 1.0, 0, 3.2, seat)
            box("winin", ox + s * 4.35 - 0.05, ox + s * 4.35 + 0.05, oy + y - 1.1, oy + y + 1.1, 3.6, 6.0, fog)
            if (k + s) % 3 == 0:
                obj("plane", "hp", (ox + s * 4.28, oy + y + random.uniform(-0.6, 0.6), 4.8), (0.28, 0.28, 1), hand, rot=(90, 0, -90 * s))
    for k in range(5):
        y = -11 + k * 5.5
        obj("cube", "clight", (ox, oy + y, 7.1), (0.4, 1.2, 0.08), mat((1, 0.85, 0.5), emit=10))
        light("POINT", "busl", (ox, oy + y, 6.4), 220, (1, 0.78, 0.4), dist=14)
    box("driver", ox - 4.4, ox - 1.2, oy + 12, oy + 13.5, 0, 3.4, mat((0.2, 0.2, 0.22)))
    obj("torus", "wheel", (ox - 2.8, oy + 13.0, 4.0), (0.9, 0.9, 0.9), mat((0.1, 0.1, 0.1)), rot=(70, 0, 0))
    box("windsh", ox - 4.4, ox + 4.4, oy + 13.95, oy + 14.0, 3.4, 6.6, mat((0.1, 0.15, 0.4), emit=1.0))
def build_insert(opt):
    ox, oy = SETS["insert"]
    box("table", ox - 40, ox + 40, oy - 4, oy + 3, 0, 3, mat((0.55, 0.36, 0.2), rough=0.6))
    box("iwall", ox - 40, ox + 40, oy - 9, oy - 8, 0, 20, mat((0.32, 0.38, 0.62), rough=0.9))
    for it in opt.get("clocks", []):
        x = ox + it["x"]; body = mat(tuple(it.get("col", (0.85, 0.15, 0.15))), rough=0.35)
        obj("cyl", "clk", (x, oy, 5.1), (1.8, 1.8, 0.7), body, rot=(90, 0, 0))
        obj("cyl", "clkface", (x, oy + 0.45, 5.1), (1.5, 1.5, 0.3), mat((0.03, 0.03, 0.04), rough=0.3), rot=(90, 0, 0))
        text("clktxt", it["text"], (x, oy + 0.78, 5.1), 1.05 if len(it["text"]) > 4 else 1.25, mat((1.0, 0.25, 0.1), emit=14), rot=(90, 0, 180))
        for s in (-1, 1):
            obj("sph", "bell", (x + s * 1.1, oy - 0.1, 6.9), (0.75, 0.75, 0.55), mat((0.85, 0.75, 0.3), metal=1, rough=0.3))
            obj("cyl", "leg", (x + s * 1.1, oy, 3.25), (0.15, 0.15, 0.3), mat((0.2, 0.2, 0.2)))
        light("POINT", "clkglow", (x, oy + 2.5, 5.2), 40, (1, 0.3, 0.15), dist=8)
    for it in opt.get("lamps", [0]):
        light("POINT", "ilamp", (ox + it + 4, oy + 3, 9), 900, (1.0, 0.78, 0.5), size=2, dist=30)
    box("iwin", ox - 40, ox + 40, oy - 7.95, oy - 7.85, 8, 15, mat((0.15, 0.25, 0.65), emit=1.2))
def build_lib(opt):
    nm = opt.get("name", "lib"); ox, oy = SETS[nm]
    room(nm, -12, 12, -10, 12, 11, tuple(opt.get("wall", (0.55, 0.4, 0.28))), tuple(opt.get("floor", (0.4, 0.28, 0.18))), ox, oy)
    box(nm + "fw", ox - 13, ox + 13, oy + 12, oy + 13, 0, 11, mat(tuple(opt.get("wall", (0.55, 0.4, 0.28))), rough=0.85))
    if nm == "lib":
        for sx in (-11.2, 11.2):
            box("shelf", ox + sx - 0.5, ox + sx + 0.5, oy - 9, oy + 11, 0, 9.5, mat((0.35, 0.22, 0.12)))
            for k in range(60):
                z = 0.6 + (k // 12) * 1.7; y = oy - 8.6 + (k % 12) * 1.6; xx = ox + sx + (-0.55 if sx > 0 else 0.55)
                box("bk", xx - 0.35, xx + 0.35, y, y + 1.2, z, z + random.uniform(1.0, 1.5), mat(tuple(random.choice(KIDC)), rough=0.8))
        box("shelfb", ox - 10, ox + 10, oy - 9.9, oy - 9.5, 0, 8, mat((0.35, 0.22, 0.12)))
        for k in range(36):
            z = 0.6 + (k // 12) * 2.4; x = ox - 9.4 + (k % 12) * 1.6
            box("bk", x, x + 1.2, oy - 9.5, oy - 9.0, z, z + random.uniform(1.4, 2.0), mat(tuple(random.choice(KIDC)), rough=0.8))
        box("table", ox - 3.5, ox + 3.5, oy + 0.5, oy + 5.5, 2.6, 3.0, mat((0.6, 0.42, 0.25)))
        for sx, sy in ((-3, 1), (3, 1), (-3, 5), (3, 5)): box("tl", ox + sx - 0.2, ox + sx + 0.2, oy + sy - 0.2, oy + sy + 0.2, 0, 2.6, mat((0.45, 0.3, 0.18)))
        box("chair", ox - 1.6, ox + 1.6, oy - 3.4, oy - 0.4, 1.3, 1.6, mat((0.45, 0.3, 0.18))); box("chairb", ox - 1.6, ox + 1.6, oy - 3.4, oy - 3.1, 1.6, 4.0, mat((0.45, 0.3, 0.18)))
        for sx, sy in ((-1.3, -3.1), (1.3, -3.1), (-1.3, -0.7), (1.3, -0.7)): box("cl", ox + sx - 0.15, ox + sx + 0.15, oy + sy - 0.15, oy + sy + 0.15, 0, 1.3, mat((0.45, 0.3, 0.18)))
        box("libwin", ox - 3, ox + 3, oy - 9.95, oy - 9.85, 5, 9.5, mat((0.1, 0.18, 0.55), emit=1.6))
    else:
        cc = tuple(opt.get("sofa", (0.75, 0.35, 0.3)))
        box("sofa", ox - 8, ox - 2, oy - 9.5, oy - 6.0, 0, 2.2, mat(cc)); box("sofab", ox - 8, ox - 2, oy - 9.9, oy - 9.3, 2.2, 4.4, mat(cc))
        fp = opt.get("fireplace")
        if not fp: box("arm", ox + 3, ox + 6.5, oy - 9.5, oy - 6.5, 0, 2.0, mat((0.4, 0.45, 0.3))); box("armb", ox + 3, ox + 6.5, oy - 9.9, oy - 9.3, 2.0, 4.6, mat((0.4, 0.45, 0.3)))
        box("rug", ox - 6, ox + 6, oy - 4, oy + 5, 0, 0.05, mat(tuple(opt.get("rug", (0.85, 0.5, 0.25))), rough=0.95))
        box("stand", ox + 7.5, ox + 10, oy - 9, oy - 6.5, 0, 3.0, mat((0.45, 0.3, 0.18)))
        if not fp: box("pic", ox - 3, ox + 3, oy - 9.95, oy - 9.8, 5.5, 9, mat((0.9, 0.7, 0.4)))
        if fp:   # brick fireplace on the back wall with a fire (light keyed with a flicker on this set's shots)
            fx = ox + fp[0]; br = mat((0.6, 0.26, 0.18), rough=0.9)
            box("fpl", fx - 2.8, fx + 2.8, oy - 10, oy - 8.7, 0, 5.4, br); box("fpm", fx - 3.2, fx + 3.2, oy - 10, oy - 8.4, 5.4, 5.8, mat((0.45, 0.3, 0.18)))
            box("fpo", fx - 1.8, fx + 1.8, oy - 8.74, oy - 8.68, 0.3, 3.5, mat((0.05, 0.03, 0.03)))
            box("fph", fx - 2.2, fx + 2.2, oy - 8.7, oy - 7.6, 0, 0.3, br)
            for k in (-1, 1): obj("cyl", "log", (fx + k * 0.6, oy - 8.4, 0.6), (0.3, 0.3, 1.0), mat((0.35, 0.2, 0.1)), rot=(0, 90, 20 * k))
            fm = mat((1.0, 0.45, 0.08), emit=14, name="fire")
            for k, (dx, h) in enumerate(((-0.7, 0.9), (0, 1.3), (0.7, 0.8))): obj("cone", "flame", (fx + dx, oy - 8.3, 0.9 + h * 0.8), (0.42, 0.42, h), fm)
            FIRE.append(light("POINT", "firel", (fx, oy - 6.8, 2.2), 1600, (1.0, 0.55, 0.2), size=1.0, dist=40))
        if opt.get("table"):
            tx, ty = ox + opt["table"][0], oy + opt["table"][1]; wd = mat((0.6, 0.38, 0.2)); tb = []
            tb.append(box("tabt", tx - 2.4, tx + 2.4, ty - 1.6, ty + 1.6, 2.6, 2.9, wd))
            for sx in (-2, 2):
                for sy in (-1.2, 1.2): tb.append(box("tabl", tx + sx - 0.15, tx + sx + 0.15, ty + sy - 0.15, ty + sy + 0.15, 0, 2.6, wd))
            for sx in (-1.2, 1.2):
                tb.append(obj("cyl", "plate", (tx + sx, ty, 2.95), (0.75, 0.75, 0.05), mat((0.96, 0.96, 0.96), rough=0.3)))
                tb.append(obj("sph", "bowl", (tx + sx, ty, 3.1), (0.5, 0.5, 0.22), mat((0.95, 0.6, 0.2), rough=0.3)))
                tb.append(obj("sph", "steam", (tx + sx, ty, 3.7), (0.18, 0.18, 0.35), mat((1, 1, 1), emit=1.2)))
            for cx in opt.get("chairs", []):
                cxx, cyy = ox + cx[0], oy + cx[1]
                tb.append(box("chs", cxx - 0.9, cxx + 0.9, cyy - 0.9, cyy + 0.9, 0.85, 1.05, wd)); tb.append(box("chb", cxx - 0.9, cxx + 0.9, cyy - 1.05, cyy - 0.85, 1.05, 3.4, wd))
                for sx in (-0.75, 0.75):
                    for sy in (-0.75, 0.75): tb.append(box("chl", cxx + sx - 0.1, cxx + sx + 0.1, cyy + sy - 0.1, cyy + sy + 0.1, 0, 0.85, wd))
            toggle("table", tb)
        if opt.get("blanket"):
            bx, by, bw, bd, bz0, bz1 = opt["blanket"]; bm2 = mat((0.85, 0.25, 0.3), rough=0.95)
            bl = [box("blank", ox + bx - bw / 2, ox + bx + bw / 2, oy + by - bd / 2, oy + by + bd / 2, bz0, bz1, bm2)]
            for k in range(-2, 3): bl.append(box("bstripe", ox + bx + k * bw / 5.5 - 0.12, ox + bx + k * bw / 5.5 + 0.12, oy + by - bd / 2 - 0.02, oy + by + bd / 2 + 0.02, bz0 - 0.01, bz1 + 0.01, mat((0.98, 0.9, 0.7), rough=0.95)))
            toggle("blanket", bl)
        if opt.get("frost"):   # frost flowers on the walls
            fr = mat((0.88, 0.96, 1.0), emit=0.6, rough=0.2, name="frostm")
            spots = [(x, -9.86, z, 0) for x, z in ((-10, 8.5), (-6, 9.8), (-1.5, 9.2), (4, 9.9), (9.5, 8.8), (10.5, 3.5), (-10.5, 2.5), (0.5, 1.5))]
            spots += [(-11.86, y, z, 90) for y, z in ((-6, 8.5), (-1, 6), (4, 9))] + [(11.86, y, z, 90) for y, z in ((-5, 7.5), (2, 9.5))]
            for (x, y, z, yw) in spots:
                for k in range(4):
                    ln = random.uniform(1.4, 2.6)
                    obj("cube", "frost", (ox + x, oy + y, z), (ln / 2, 0.03, 0.05) if yw == 0 else (0.03, ln / 2, 0.05), fr, rot=(0, -k * 45, 0) if yw == 0 else (k * 45, 0, 0))
            box("frostband", ox - 12, ox + 12, oy - 9.9, oy - 9.82, 0, 0.9, fr)
        box("livwin", ox + 8.5, ox + 11.5, oy - 9.95, oy - 9.85, 4.5, 9, mat(tuple(opt.get("sky", (0.15, 0.22, 0.6))), emit=opt.get("skyE", 1.6)))
        obj("cyl", "plant", (ox - 10, oy - 8, 1.2), (0.9, 0.9, 1.2), mat((0.8, 0.45, 0.3))); obj("ico", "plantl", (ox - 10, oy - 8, 3.4), (1.6, 1.6, 1.8), mat((0.2, 0.6, 0.25)))
    lcol = tuple(opt.get("lc", (1.0, 0.8, 0.55)))
    light("POINT", nm + "_c", (ox, oy + 1, 9.5), opt.get("ce", 4500), lcol, size=2, dist=45)
    light("POINT", nm + "_l", (ox - 6, oy - 4, 6), 900, tuple(opt.get("lc", (1.0, 0.72, 0.4))), dist=25)
    obj("sph", nm + "_bulb", (ox, oy + 1, 10.4), (0.7, 0.7, 0.4), mat((1, 0.85, 0.6), emit=12))
def build_vault(opt):
    ox, oy = SETS["vault"]
    rk = mat((0.14, 0.1, 0.16), rough=0.95); gold = mat((1.0, 0.72, 0.15), emit=0.7, rough=0.3, metal=1.0, name="gold")
    box("vfl", ox - 70, ox + 70, oy - 40, oy + 60, -0.5, 0, rk)
    for k in range(14):
        a = k * 2 * math.pi / 14 + 0.2; obj("ico", "vrock", (ox + 48 * math.cos(a), oy + 10 + 38 * math.sin(a), 8), (random.uniform(9, 14), random.uniform(9, 14), random.uniform(14, 24)), rk)
    mx, my = opt.get("mtn", [-10, 6])
    obj("cone", "mtn", (ox + mx, oy + my, 5.5), (13, 13, 5.5), gold)
    for k in range(240):
        a = random.uniform(0, 6.283); rr = 13 * math.sqrt(random.random()); z = 11 - rr * 0.85 + random.uniform(0, 0.4)
        obj("cyl", "coin", (ox + mx + rr * math.cos(a), oy + my + rr * math.sin(a), max(z, 0.3)), (0.7, 0.7, 0.08), gold, rot=(random.uniform(-60, 60), random.uniform(-60, 60), 0))
    for k in range(10):
        a = random.uniform(0, 6.283); rr = random.uniform(6, 12)
        box("lunch", ox + mx + rr * math.cos(a) - 0.9, ox + mx + rr * math.cos(a) + 0.9, oy + my + rr * math.sin(a) - 0.6, oy + my + rr * math.sin(a) + 0.6, 4.5 - rr * 0.2, 5.6 - rr * 0.2, mat(KIDC[k % 8]), rot=(0, 0, random.uniform(0, 90)))
    obj("cyl", "trump", (ox + mx + 3, oy + my - 3, 10.2), (0.18, 0.18, 1.6), gold, rot=(0, 80, 20)); obj("cone", "trumpb", (ox + mx + 4.8, oy + my - 3.4, 10.4), (0.7, 0.7, 0.5), gold, rot=(0, 80, 20))
    for k in range(40):
        obj("cyl", "coin2", (ox + random.uniform(-30, 30), oy + random.uniform(-20, 40), 0.1), (0.7, 0.7, 0.08), gold)
    for (x, y, e) in ((-24, 20, 6000), (22, 30, 6000), (0, -10, 4000), (mx + 4, my + 4, 5000)):
        light("POINT", "vl", (ox + x, oy + y, 11), e, (1.0, 0.65, 0.3), size=2, dist=60)
    light("POINT", "vl2", (ox + 12, oy + 14, 12), 3000, (0.5, 0.4, 1.0), size=2, dist=60)
BUILD = {"lib": lambda o: build_lib(dict(o, name="lib")), "living": lambda o: build_lib(dict(o, name="living")), "frost": lambda o: build_lib(dict(o, name="frost")), "vault": build_vault, "street": build_street, "bath": build_bath, "bed": build_bed, "busin": build_busin, "insert": build_insert}
SETS.update(EXT.get("sets", {})); BUILD.update(EXT.get("build", {}))
for k in sorted({s["set"] for s in SH}):
    BUILD[k](PLAN.get(k, {}))
print("sets", round(time.time() - T0, 1), "s")

# ---------------- props on people / creatures ----------------
def props():
    if "Max" in CH:
        p = CH["Max"]["parts"]["Right Arm"]; inv = REST["Right Arm"].inverted()
        g = obj("cyl", "glue", (1.5, 0.55, 2.1), (0.3, 0.3, 0.75), mat((0.97, 0.97, 0.97), rough=0.3), rot=(90, 0, 0), parent=p, pinv=inv)
        cap = obj("cone", "gluecap", (1.5, 1.55, 2.1), (0.22, 0.22, 0.3), mat((0.9, 0.1, 0.1)), rot=(-90, 0, 0), parent=p, pinv=inv)
        lab = box("gluelab", 1.18, 1.82, 0.2, 0.95, 1.85, 2.42, mat((0.95, 0.75, 0.1)), parent=p, pinv=inv)
        tx = text("gluetx", "GLUE", (1.5, 0.58, 2.45), 0.26, mat((0.9, 0.1, 0.1)), rot=(90, 0, 90), extrude=0.01); tx.parent = p; tx.matrix_parent_inverse = inv
        toggle("glue", [g, cap, lab, tx]); ANCH["Max.glue"] = (g, Vector((0, 0, 0)), CH["Max"]["root"])

    if "Dad" in CH:
        p = CH["Dad"]["parts"]["Right Arm"]; inv = REST["Right Arm"].inverted()
        g = obj("cyl", "flash", (1.5, 0.9, 2.1), (0.3, 0.3, 0.75), mat((0.1, 0.1, 0.12)), rot=(90, 0, 0), parent=p, pinv=inv)
        h = obj("cone", "flashh", (1.5, 1.9, 2.1), (0.5, 0.5, 0.35), mat((1, 0.95, 0.7), emit=25), rot=(-90, 0, 0), parent=p, pinv=inv)
        l = light("POINT", "flashl", (1.5, 3.0, 2.1), 600, (1, 0.92, 0.7), size=0.3, dist=25, parent=p); l.matrix_parent_inverse = inv
        toggle("flash", [g, h, l])

# ---------------- the Mender (porcelain doll, ~3x human height) ----------------
MEN = {}
SHOE0 = []
def build_mender():
    root = empty("mender", (0, 0, -1000)); body = empty("m_body", parent=root)
    por = bpy.data.materials.new("porcelain"); por.use_nodes = True; nt = por.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    def math_(op, a, bb):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for k, v in enumerate((a, bb)):
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: nt.links.new(v, n.inputs[k])
        return n.outputs[0]
    u = math_("SUBTRACT", 0.5, math_("DIVIDE", sep.outputs["X"], 1.6)); v = math_("ADD", 0.5, math_("DIVIDE", sep.outputs["Z"], 1.6))
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u, cmb.inputs[0]); nt.links.new(v, cmb.inputs[1])
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(TEX, "face_doll.png")); im.extension = "CLIP"
    nt.links.new(cmb.outputs[0], im.inputs[0])
    msk = math_("MULTIPLY", im.outputs["Alpha"], math_("GREATER_THAN", sep.outputs["Y"], 0.0))
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(msk, mx.inputs[0]); mx.inputs[6].default_value = (0.96, 0.94, 0.9, 1)
    nt.links.new(im.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    plain = mat((0.96, 0.94, 0.9), rough=0.18, name="porcelain_plain")
    dress = mat((0.42, 0.55, 0.85), rough=0.75); lace = mat((0.98, 0.97, 0.95), rough=0.8); hairm = mat((0.22, 0.12, 0.07), rough=0.6)
    obj("cone", "m_dress", (0, 0, 4.4), (4.3, 4.3, 4.4), dress, parent=body)
    obj("torus", "m_hem", (0, 0, 0.35), (4.2, 4.2, 1.2), lace, parent=body)
    obj("cyl", "m_bodice", (0, 0, 9.9), (1.75, 1.45, 1.6), dress, parent=body)
    obj("torus", "m_sash", (0, 0, 8.6), (1.75, 1.5, 1.4), mat((0.95, 0.5, 0.65)), parent=body)
    obj("torus", "m_collar", (0, 0, 11.45), (1.5, 1.5, 1.6), lace, parent=body)
    obj("cyl", "m_neck", (0, 0, 11.9), (0.6, 0.6, 0.6), plain, parent=body)
    shoes = []
    for s in (-1, 1):
        shoes.append(box("m_shoe%d" % s, s * 1.1 - 0.6, s * 1.1 + 0.6, 3.4, 5.6, 0, 0.8, mat((0.1, 0.08, 0.1), rough=0.3), parent=body))
    hp = empty("m_headpiv", (0, 0, 12.1), parent=body)
    head = obj("sph", "m_head", (0, 0, 2.1), (2.2, 2.2, 2.35), por, parent=hp)
    obj("sph", "m_hair", (0, -0.4, 2.55), (2.42, 2.42, 2.5), hairm, parent=hp)
    for s in (-1, 1):
        for k in range(3):
            obj("cyl", "m_curl", (s * (2.0 + 0.1 * k), -0.6 - 0.6 * k, 0.9), (0.42, 0.42, 1.3), hairm, parent=hp)
        obj("cone", "m_bow", (s * 0.9, -0.6, 4.8), (0.7, 0.7, 0.6), mat((0.95, 0.45, 0.6)), rot=(0, s * 90, 0), parent=hp)
    eye = mat((0.55, 0.85, 1.0), emit=14, name="m_eye")
    for s in (-1, 1):
        obj("sph", "m_eye%d" % s, (s * 0.55, 1.98, 2.47), (0.3, 0.2, 0.3), eye, parent=hp)
    crack = mat((0.08, 0.06, 0.06), rough=0.4, name="m_crack")
    pts = [(-0.85, 2.25), (-1.0, 1.85), (-0.9, 1.5), (-1.1, 1.15), (-0.98, 0.8), (-1.08, 0.5)]
    for k, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
        mxp, mzp = (x0 + x1) / 2, (z0 + z1) / 2
        zl = (mzp - 2.1) / 2.35
        y = 2.2 * math.sqrt(max(0.0, 1 - (mxp / 2.2) ** 2 - zl ** 2)) + 0.01
        ln = math.hypot(x1 - x0, z1 - z0); ang = math.degrees(math.atan2(x1 - x0, z1 - z0))
        obj("cube", "m_crack%d" % k, (mxp, y, mzp), (0.05, 0.06, ln / 2 + 0.03), crack, rot=(0, ang, -mxp * 22), parent=hp)
    glow = light("POINT", "m_glow", (0, 4.5, 2.5), 60, (0.55, 0.8, 1.0), size=0.5, dist=30, parent=hp)
    arms = {}
    for s, nm in ((1, "R"), (-1, "L")):
        sh = empty("m_sh" + nm, (s * 2.15, 0, 10.9), parent=body)
        obj("sph", "m_puff" + nm, (0, 0, 0), (1.0, 1.0, 0.95), dress, parent=sh)
        obj("cyl", "m_arm" + nm, (0, 0, -2.6), (0.45, 0.45, 2.6), plain, parent=sh)
        hand = obj("sph", "m_hand" + nm, (0, 0, -5.4), (0.6, 0.6, 0.7), plain, parent=sh)
        arms[nm] = (sh, hand)
    rh = arms["R"][1]
    chair = empty("m_chair", (0, 1.2, -0.3), parent=rh); wd = mat((0.62, 0.42, 0.25))
    box("ch_seat", -1.2, 1.2, -1.2, 1.2, -0.2, 0.2, wd, parent=chair); box("ch_back", -1.2, 1.2, -1.2, -0.9, 0.2, 2.8, wd, parent=chair)
    for x in (-1, 1):
        for y in (-1, 1): box("ch_leg", x * 1.0 - 0.15, x * 1.0 + 0.15, y * 1.0 - 0.15, y * 1.0 + 0.15, -2.4, -0.2, wd, parent=chair)
    toggle("chair", tree(chair)[1:])
    soup = empty("m_soup", (0, 1.0, -0.6), parent=rh)
    obj("sph", "soupbowl", (0, 0, 0), (1.1, 1.1, 0.55), mat((0.95, 0.95, 0.95), rough=0.2), parent=soup)
    obj("cyl", "souptop", (0, 0, 0.2), (0.95, 0.95, 0.05), mat((0.95, 0.65, 0.2), rough=0.3), parent=soup)
    for k in range(3): obj("sph", "steam", (k * 0.4 - 0.4, 0, 1.0 + k * 0.4), (0.25, 0.25, 0.4), mat((1, 1, 1), emit=1.5), parent=soup)
    toggle("soup", tree(soup)[1:])
    SHOE0.extend(tuple(o.location) for o in shoes)
    MEN.update(root=root, body=body, hp=hp, arms=arms, shoes=shoes, eye=eye, glow=glow, crack=crack)
    ANCH["mender.head"] = (head, Vector((0, 0, 0.1)), root)
    ANCH["mender.face"] = (head, Vector((-0.4, 1.0, 0.0)), root)
    ANCH["mender.body"] = (body, Vector((0, 0, 7.5)), root)
    ANCH["mender.chest"] = (body, Vector((0, 0, 10.5)), root)
    ANCH["mender.feet"] = (body, Vector((0, 4.6, 0.6)), root)
    ANCH["mender.hand"] = (rh, Vector((0, 0, 0)), root)
def mender_frame(m, t, dur):
    """returns (root dz, roll, body z, bend, head (rx,ry), armR (rx, rz), armL, shoe offsets)"""
    a = m.get("a", "idle"); ph = 2 * PI * t
    out = dict(dz=0, roll=0, bz=m.get("z", 0.0), bend=m.get("bend", 0.0), hx=0, hy=6 * S(ph * 0.25), aR=(6, 0), aL=(6, 0), sh=(0, 0, 0, 0))
    if a == "walk":
        s = S(ph * 0.9)
        out.update(dz=0.18 * abs(s), roll=3 * s, hy=10 * S(ph * 0.3), aR=(10 * s + 6, 0), aL=(-10 * s + 6, 0), sh=(0.6 * s, 0.4 * max(0, s), -0.6 * s, 0.4 * max(0, -s)))
    elif a == "reach":
        k = sm(t, 0.0, 0.8); out.update(aR=(6 + 72 * k, -6 * k), hy=14 * k, hx=-8 * k)
    elif a == "tilt":
        k = sm(t, 0.0, 1.0); out.update(hy=22 * k + 3 * S(ph * 0.5), hx=-6 * k)
    elif a == "touch":
        k = sm(t, 0.0, 0.8); out.update(aL=(6 + 140 * k, 35 * k), hy=-14 * k, hx=-10 * k)
    elif a == "pat":
        out.update(aR=(55 + 8 * S(ph * 2.2), 0), hx=-20, hy=10)
    elif a == "carry":
        out.update(aR=(62, 0), aL=(62, 0), dz=0.1 * abs(S(ph * 0.9)), roll=2 * S(ph * 0.9), sh=(0.4 * S(ph * 0.9), 0.3 * max(0, S(ph * 0.9)), -0.4 * S(ph * 0.9), 0.3 * max(0, -S(ph * 0.9))))
    elif a == "kneel":
        k = sm(t, 0.0, 0.7); out.update(bz=m.get("z", 0.0) - 5.0 * k, bend=m.get("bend", 0) + 12 * k, hx=-14 * k, hy=12 * k)
    elif a == "soft":
        out.update(hy=16 + 4 * S(ph * 0.4), hx=-10, aL=(120, 30))
    elif a == "soup":
        out.update(aR=(70, -10), hx=-12, hy=12 + 3 * S(ph * 0.5))
    if m.get("knelt"): out["bz"] -= 6.5; out["bend"] += 3
    return out

# ---------------- the Night Bus ----------------
BUS = {}
def build_bus():
    root = empty("bus", (0, 0, -1000)); body = empty("b_body", parent=root)
    yel = mat((1.0, 0.68, 0.02), rough=0.45); blk = mat((0.05, 0.05, 0.05), rough=0.6)
    fog = mat((1.0, 0.82, 0.45), emit=0.7, rough=0.3, name="b_fog"); hand = img_mat("hand_out", os.path.join(TEX, "hand.png"), emit=1.2, alpha=True)
    box("b_main", -4.25, 4.25, -13, 12, 1.4, 8.6, yel, parent=body)
    box("b_roof", -4.0, 4.0, -12.8, 11.8, 8.6, 9.1, yel, parent=body)
    box("b_hood", -3.6, 3.6, 12, 16, 1.4, 5.0, yel, parent=body)
    box("b_grill", -1.8, 1.8, 15.95, 16.1, 2.0, 4.4, blk, parent=body)
    box("b_bump", -4.3, 4.3, 15.9, 16.7, 1.0, 2.0, blk, parent=body); box("b_bumpr", -4.3, 4.3, -13.6, -12.9, 1.0, 2.0, blk, parent=body)
    for s in (-1, 1):
        for z in (4.2, 5.2): box("b_stripe", s * 4.25 - 0.06, s * 4.25 + 0.06, -13, 12, z, z + 0.25, blk, parent=body)
        for k in range(8):
            y = -11.5 + k * 2.9
            box("b_win", s * 4.25 - 0.07, s * 4.25 + 0.07, y - 1.15, y + 1.15, 5.8, 8.0, fog, parent=body)
            if (k * 3 + (s > 0)) % 4 != 1:
                for j in range(1 + (k % 2)):
                    obj("plane", "b_hand", (s * 4.34, y + random.uniform(-0.6, 0.6), random.uniform(6.4, 7.5)), (0.42, 0.42, 1), hand,
                        rot=(90, random.uniform(-25, 25), 90 * s), parent=body)
        for y in (-8.5, 10.0):
            obj("cyl", "b_wheel", (s * 3.9, y, 1.5), (1.5, 1.5, 0.5), blk, rot=(0, 90, 0), parent=body)
            obj("cyl", "b_hub", (s * 4.4, y, 1.5), (0.6, 0.6, 0.05), mat((0.7, 0.7, 0.72), metal=1, rough=0.3), rot=(0, 90, 0), parent=body)
        obj("sph", "b_head", (s * 2.8, 16.05, 3.6), (0.75, 0.3, 0.75), mat((1.0, 0.95, 0.75), emit=10, name="b_headlamp"), parent=body)
        light("SPOT", "b_beam%d" % s, (s * 2.8, 16.6, 3.6), 500, (1, 0.92, 0.7), size=0.6, dist=80, rot=(82, 0, 0), parent=body, spot=55)
        obj("sph", "b_red", (s * 3.2, 11.9, 8.9), (0.35, 0.15, 0.35), mat((1, 0.15, 0.05), emit=20), parent=body)
    box("b_wind", -3.9, 3.9, 12.0, 12.12, 5.2, 8.2, mat((0.95, 0.8, 0.45), emit=0.5), parent=body)
    box("b_sign", -3.0, 3.0, 12.1, 12.2, 8.25, 8.95, blk, parent=body)
    tx = text("b_signtx", "SCHOOL BUS", (0, 12.25, 8.6), 0.55, mat((1, 0.75, 0.05), emit=2), rot=(90, 0, 180)); tx.parent = body
    obj("oct", "b_stop", (-4.6, 7.0, 6.0), (0.9, 0.06, 0.9), mat((0.85, 0.05, 0.05)), rot=(90, 0, 0), parent=body)
    doors = []
    for k in range(2):
        hg = empty("b_hinge%d" % k, (4.4, 10.6 if k == 0 else 8.0, 1.4), parent=body)
        box("b_door", -0.08, 0.08, -1.3 if k == 0 else 0, 0 if k == 0 else 1.3, 0, 6.8, mat((0.95, 0.75, 0.35), emit=0.4), parent=hg)
        doors.append(hg)
    box("b_doorway", 4.24, 4.3, 8.0, 10.6, 1.4, 8.2, mat((1.0, 0.85, 0.5), emit=1.2), parent=body)
    spill = light("POINT", "b_spill", (6.5, 9.3, 4.5), 0, (1.0, 0.8, 0.4), size=1, dist=30, parent=body)
    BUS.update(root=root, body=body, doors=doors, spill=spill)
    ANCH["bus.front"] = (body, Vector((0, 16.2, 4.2)), root)
    ANCH["bus.door"] = (body, Vector((4.3, 9.3, 4.6)), root)
    ANCH["bus.body"] = (body, Vector((0, 2, 5)), root)
    ANCH["bus.win"] = (body, Vector((4.3, 2.0, 6.9)), root)


# ---------------- generic creature (dragon / parrot / booth), facing +Y ----------------
CR = {}
def build_creature(kind):
    root = empty("cr", (0, 0, -1000)); body = empty("cr_body", parent=root); d = dict(kind=kind, root=root, body=body)
    if kind == "dragon":
        sk = mat((0.38, 0.14, 0.52), rough=0.5, name="d_skin"); bel = mat((0.95, 0.75, 0.3), rough=0.5, name="d_belly"); hn = mat((0.92, 0.86, 0.7), rough=0.4, name="d_horn")
        d["eye"] = mat((1.0, 0.72, 0.1), emit=14, name="d_eye"); wm = mat((0.55, 0.15, 0.3), rough=0.6, name="d_wing")
        obj("sph", "d_torso", (0, 0, 6.0), (4.2, 6.8, 4.2), sk, parent=body); obj("sph", "d_bel", (0, 1.2, 4.6), (3.4, 5.6, 3.4), bel, parent=body)
        obj("cyl", "d_neck", (0, 6.0, 8.8), (1.7, 1.7, 3.2), sk, rot=(-35, 0, 0), parent=body)
        for sx in (-1, 1):
            for sy in (-3.5, 3.5):
                obj("cyl", "d_leg", (sx * 3.0, sy, 2.0), (1.25, 1.25, 2.0), sk, parent=body); box("d_foot", sx * 3.0 - 1.2, sx * 3.0 + 1.2, sy - 1.0, sy + 2.0, 0, 0.8, sk, parent=body)
                for q in (-0.7, 0, 0.7): obj("cone", "d_claw", (sx * 3.0 + q, sy + 2.1, 0.5), (0.22, 0.22, 0.5), hn, rot=(-90, 0, 0), parent=body)
        for k in range(6): obj("cone", "d_spike", (0, 4.5 - k * 2.3, 10.0 - 0.15 * k), (0.55, 0.55, 1.0), hn, parent=body)
        tl = empty("d_tail", (0, -6, 5.0), parent=body); d["tail"] = tl
        for k, (y, r, z) in enumerate(((-2, 2.6, 0), (-5.5, 2.0, -0.9), (-8.5, 1.5, -1.6), (-11, 1.1, -2.0), (-13, 0.8, -2.2))):
            obj("sph", "d_t%d" % k, (0, y, z), (r, r * 1.2, r), sk, parent=tl)
        obj("cone", "d_tip", (0, -15, -2.3), (0.9, 0.9, 1.0), hn, rot=(90, 0, 0), parent=tl)
        d["wings"] = []
        for sx in (-1, 1):
            w = empty("d_w", (sx * 3.2, -1.0, 9.0), parent=body); d["wings"].append((w, sx))
            obj("cyl", "d_warm", (sx * 3.2, 0, 0), (0.35, 0.35, 3.2), sk, rot=(0, 90, 0), parent=w)
            obj("sph", "d_mem", (sx * 5.0, -2.0, 0.2), (5.0, 3.6, 0.15), wm, parent=w)
        hp = empty("d_head", (0, 8.0, 11.4), parent=body); d["hp"] = hp
        obj("sph", "d_skull", (0, 1.2, 0), (2.0, 2.6, 1.9), sk, parent=hp); box("d_snout", -1.0, 1.0, 2.4, 5.6, -0.7, 0.7, sk, parent=hp)
        obj("sph", "d_snt", (0, 5.6, 0), (1.0, 0.5, 0.7), sk, parent=hp)
        for sx in (-1, 1):
            obj("sph", "d_eye", (sx * 1.6, 2.0, 0.8), (0.6, 0.45, 0.6), d["eye"], parent=hp); box("d_slit", sx * 1.6 - 0.07, sx * 1.6 + 0.07, 2.4, 2.5, 0.35, 1.25, mat((0.02, 0.02, 0.02)), parent=hp)
            obj("cone", "d_horn", (sx * 1.1, 0, 1.7), (0.4, 0.4, 1.4), hn, rot=(30, 0, -sx * 10), parent=hp)
            for k in range(3): obj("cone", "d_tooth", (sx * 0.75, 3.0 + k * 0.9, -0.75), (0.16, 0.16, 0.4), hn, rot=(180, 0, 0), parent=hp)
        jp = empty("d_jaw", (0, 2.2, -0.7), parent=hp); d["jp"] = jp
        box("d_jawb", -0.9, 0.9, 0, 3.4, -0.45, 0.05, sk, parent=jp)
        for sx in (-1, 1):
            for k in range(3): obj("cone", "d_tooth2", (sx * 0.7, 1.2 + k * 0.9, 0.3), (0.14, 0.14, 0.4), hn, parent=jp)
        d["glow"] = light("POINT", "d_glow", (0, 6.5, 0.2), 400, (1.0, 0.6, 0.2), size=0.5, dist=30, parent=hp); d["glowE"] = 400
        ANCH.update({"cr.head": (hp, Vector((0, 2.0, 0)), root), "cr.face": (hp, Vector((0, 3.8, 0.3)), root), "cr.body": (body, Vector((0, 0, 6)), root),
                     "cr.eye": (hp, Vector((0, 3.0, 0.8)), root)})
    elif kind == "parrot":
        d["col"] = mat((0.1, 0.7, 0.3), rough=0.6, name="p_col"); wc = mat((0.2, 0.4, 0.9), rough=0.6, name="p_wing"); bl = mat((0.95, 0.8, 0.15), rough=0.6, name="p_belly")
        d["pal"] = [(d["col"], (0.1, 0.7, 0.3)), (wc, (0.2, 0.4, 0.9)), (bl, (0.95, 0.8, 0.15))]
        bk = mat((0.95, 0.5, 0.1), rough=0.4, name="p_beak"); d["eye"] = mat((0.05, 0.05, 0.05), emit=1.0, name="p_eye")
        wood = mat((0.5, 0.35, 0.2)); gm = mat((0.85, 0.75, 0.4), metal=1, rough=0.3)
        obj("cyl", "p_perch", (0, 0, 1.6), (0.14, 1.9, 0.14), wood, rot=(90, 0, 0), parent=body)
        obj("cyl", "p_stand", (0, 0, 0.8), (0.14, 0.14, 0.8), wood, parent=body)
        obj("sph", "p_body", (0, -0.2, 3.1), (0.85, 0.8, 1.4), d["col"], parent=body); obj("sph", "p_bel", (0, 0.35, 2.7), (0.7, 0.55, 1.0), bl, parent=body)
        obj("cyl", "p_tail", (0, -0.9, 1.7), (0.28, 0.12, 1.1), wc, rot=(25, 0, 0), parent=body)
        d["wings"] = []
        for sx in (-1, 1):
            w = empty("p_w", (sx * 0.8, -0.1, 3.7), parent=body); d["wings"].append((w, sx))
            obj("sph", "p_wing", (sx * 0.15, -0.2, -0.9), (0.28, 0.7, 1.3), wc, parent=w)
        for sx in (-1, 1): obj("cone", "p_foot", (sx * 0.35, 0, 1.75), (0.1, 0.1, 0.2), bk, parent=body)
        hp = empty("p_head", (0, 0.3, 4.3), parent=body); d["hp"] = hp
        obj("sph", "p_skull", (0, 0.2, 0), (0.75, 0.75, 0.75), d["col"], parent=hp)
        for sx in (-1, 1):
            obj("sph", "p_eyew", (sx * 0.5, 0.45, 0.15), (0.2, 0.2, 0.22), mat((0.97, 0.97, 0.97)), parent=hp); obj("sph", "p_eyep", (sx * 0.62, 0.5, 0.15), (0.11, 0.11, 0.13), d["eye"], parent=hp)
        obj("cone", "p_beak", (0, 0.95, 0.05), (0.38, 0.38, 0.5), bk, rot=(-90, 0, 0), parent=hp)
        jp = empty("p_jaw", (0, 0.8, -0.2), parent=hp); d["jp"] = jp
        obj("cone", "p_beak2", (0, 0.25, 0), (0.28, 0.28, 0.35), bk, rot=(-90, 0, 0), parent=jp)
        cg = []
        for k in range(14):
            a = k * 2 * math.pi / 14; cg.append(obj("cyl", "cage", (3.0 * math.cos(a), 3.0 * math.sin(a), 4.2), (0.06, 0.06, 4.4), gm, parent=body))
        for z in (0.2, 4.2, 8.4): cg.append(obj("torus", "cagering", (0, 0, z), (3.0, 3.0, 0.25), gm, parent=body))
        cg.append(obj("sph", "cagetop", (0, 0, 8.3), (3.0, 3.0, 1.0), gm, parent=body))
        toggle("cage", cg, True)
        ANCH.update({"cr.head": (hp, Vector((0, 0.5, 0)), root), "cr.face": (hp, Vector((0, 1.0, 0)), root), "cr.body": (body, Vector((0, 0, 3.2)), root), "cr.eye": (hp, Vector((0, 0.6, 0.15)), root)})
    elif kind == "booth":
        rd = mat((0.78, 0.08, 0.08), rough=0.35, name="b2_red"); gl = mat((0.6, 0.85, 1.0), emit=2.0, name="b2_glass"); d["eye"] = gl
        for sx in (-1, 1):
            for sy in (-1, 1): box("bo_post", sx * 2.0 - 0.2, sx * 2.0 + 0.2, sy * 2.0 - 0.2, sy * 2.0 + 0.2, 0, 8.6, rd, parent=body)
        box("bo_base", -2.2, 2.2, -2.2, 2.2, 0, 1.2, rd, parent=body); box("bo_roof", -2.4, 2.4, -2.4, 2.4, 8.6, 9.2, rd, parent=body)
        box("bo_top", -1.7, 1.7, -1.7, 1.7, 9.2, 9.7, rd, parent=body)
        box("bo_sign", -1.6, 1.6, 2.1, 2.25, 7.7, 8.5, mat((0.97, 0.97, 0.9), emit=3.0), parent=body)
        for sy in (-1, 1): box("bo_gl", -1.8, 1.8, sy * 2.0 - 0.04, sy * 2.0 + 0.04, 1.4, 8.4, gl, parent=body)
        for sx in (-1, 1): box("bo_gl", sx * 2.0 - 0.04, sx * 2.0 + 0.04, -1.8, 1.8, 1.4, 8.4, gl, parent=body)
        for z in (3.2, 5.2, 7.2):
            for sy in (-1, 1): box("bo_bar", -1.9, 1.9, sy * 2.0 - 0.1, sy * 2.0 + 0.1, z, z + 0.15, rd, parent=body)
        box("bo_box", -1.2, 1.2, -1.9, -1.4, 3.6, 5.8, mat((0.15, 0.15, 0.17)), parent=body)
        hs = empty("bo_hs", (1.0, -1.35, 5.4), parent=body); d["hs"] = hs
        box("bo_hsb", -0.18, 0.18, -0.2, 0.2, -1.0, 0.6, mat((0.05, 0.05, 0.05)), parent=hs)
        obj("sph", "bo_hse", (0, 0, 0.6), (0.4, 0.3, 0.3), mat((0.05, 0.05, 0.05)), parent=hs)
        d["glow"] = light("POINT", "bo_glow", (0, 0, 5.0), 300, (0.6, 0.85, 1.0), size=0.6, dist=30, parent=body); d["glowE"] = 300
        text("bo_tx", "TELEPHONE", (0, 2.3, 8.1), 0.45, mat((0.05, 0.05, 0.05)), rot=(90, 0, 180), parent=body)
        ANCH.update({"cr.head": (body, Vector((0, 0, 7.5)), root), "cr.face": (body, Vector((0, 2.2, 5.5)), root), "cr.body": (body, Vector((0, 0, 4.8)), root), "cr.eye": (body, Vector((0, 2.2, 6.0)), root)})
    CR.update(d)
def cr_state(kind, a, t, pal=1.0):
    ph = 2 * PI * t; b = S(ph * 0.4)
    st = dict(bob=0.1 * b, hx=0.0, hz=6 * S(ph * 0.15), jaw=2.0, wing=55 + 3 * b, tail=10 * S(ph * 0.3), eye=1.0, roll=0.0, hs=0.0, glow=1.0, pal=pal)
    if kind == "parrot": st.update(wing=8, hx=4 * S(ph * 0.9), hz=14 * S(ph * 0.5), jaw=0.0, bob=0)
    if kind == "booth": st.update(bob=0, hz=0, hx=0, jaw=0)
    if a == "roar": k = sm(t, 0.0, 0.4); st.update(hx=24 * k, jaw=40 * k * (0.85 + 0.15 * S(ph * 6)), wing=55 + 30 * k, eye=1.6, bob=0.2 * k)
    elif a == "sleep": st.update(hx=-28, eye=0.0, jaw=0.0, glow=0.0)
    elif a == "count": st.update(hx=-6 + 5 * S(ph * 1.2), jaw=12 + 8 * abs(S(ph * 1.5)), hz=10 * S(ph * 0.4))
    elif a == "loom": k = sm(t, 0.0, 1.0); st.update(hx=-14 + 6 * k, hz=8 * S(ph * 0.3), eye=1.3, wing=55 + 20 * k)
    elif a == "look": st.update(hx=-8, hz=28 * S(ph * 0.3), eye=1.2)
    elif a == "doze": k = sm(t, 0.0, 1.2); st.update(hx=-30 * k, eye=1 - k, glow=1 - k, jaw=0)
    elif a == "talk": st.update(jaw=22 * abs(S(ph * 3)), hx=6 * S(ph * 1.3), hz=8 * S(ph * 0.7))
    elif a == "flap": st.update(wing=40 + 40 * S(ph * 4), bob=0.2 * abs(S(ph * 4)))
    elif a == "weak": st.update(hx=-26, eye=0.35, wing=-8, hz=4 * S(ph * 0.3))
    elif a == "close": k = sm(t, 0.0, 1.0); st.update(hx=-18 * k, eye=1 - k, wing=0)
    elif a == "ring":
        on = 1.0 if S(ph * 3.0) > 0 else 0.0
        st.update(roll=1.2 * S(ph * 14), hs=14 * S(ph * 16), glow=0.2 + 1.8 * on, eye=0.5 + 2.5 * on)
    elif a == "answer": k = sm(t, 0.0, 0.6); st.update(hs=-70 * k, glow=1.5, eye=1.5, roll=0.3 * S(ph * 8))
    elif a == "shake": st.update(roll=2.0 * S(ph * 18), hs=8 * S(ph * 18), glow=1.0 + S(ph * 5), eye=2.0)
    return st
def cr_apply(st, f):
    kd = CR["kind"]
    kloc(CR["body"], f, (0, 0, st["bob"]))
    if "hp" in CR: krot(CR["hp"], f, (R(st["hx"]), 0, R(st["hz"])))
    if "jp" in CR: krot(CR["jp"], f, (R(-st["jaw"]), 0, 0))
    if "tail" in CR: krot(CR["tail"], f, (0, 0, R(st["tail"])))
    for w, sx in CR.get("wings", []): krot(w, f, (0, R(-sx * st["wing"]), 0))
    bn = CR["eye"].node_tree.nodes["Principled BSDF"]; base = {"dragon": 14, "parrot": 1.0, "booth": 2.0}[kd]
    bn.inputs["Emission Strength"].default_value = base * st["eye"]; bn.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    if "glow" in CR: CR["glow"].data.energy = CR["glowE"] * st["glow"]; CR["glow"].data.keyframe_insert("energy", frame=f)
    if kd == "booth": krot(CR["body"], f, (0, 0, R(st["roll"]))); krot(CR["hs"], f, (R(st["hs"]), 0, 0))
    for m_, c_ in CR.get("pal", []):
        pb = m_.node_tree.nodes["Principled BSDF"]; k_ = st["pal"]
        pb.inputs["Base Color"].default_value = (*[0.78 + (c - 0.78) * k_ for c in c_], 1); pb.inputs["Base Color"].keyframe_insert("default_value", frame=f)

# ---------------- build cast ----------------
people = PLAN.get("people") or sorted({c["c"] for s in SH for c in s.get("cast", [])})
for n in people: make_char(n)
for o in ORIG: bpy.data.objects.remove(o)
props()
if "post_cast" in EXT: EXT["post_cast"]()
if any("mender" in s for s in SH): build_mender()
if any("bus" in s for s in SH): build_bus()
if any("cr" in s for s in SH): build_creature(PLAN["creature"])
ORBS = []; SPARK = {}
_nseg = max((len(s.get("stream", [])) for s in SH), default=0)
if _nseg:   # glow stream: 8 orbs per segment flowing p0 -> p1
    _om = mat((1.0, 0.62, 0.2), emit=4, name="orbm")
    ORBS = [obj("sph", "orb", (0, 0, -1000), (0.14, 0.14, 0.14), _om) for _ in range(_nseg * 8)]
if any("spark" in s for s in SH):   # one bright orb jumping p0 -> p1 (the match)
    SPARK["o"] = obj("sph", "spark", (0, 0, -1000), (0.3, 0.3, 0.3), mat((1.0, 0.8, 0.45), emit=12, name="sparkm"))
    light("POINT", "sparkl", (0, 0, 0), 250, (1.0, 0.7, 0.35), size=0.2, dist=20, parent=SPARK["o"])
snow = None
def particles(name, n, rgb, emit, rmin, rmax):
    import bmesh
    bm = bmesh.new()
    for k in range(n):
        z = -random.uniform(4.0, 18.0); hw = -z * 0.36; hh = -z * 0.62
        y = random.uniform(-hh - 3.0, hh + 10.0); x = random.uniform(-hw, hw); r = random.uniform(rmin, rmax) * (-z / 6.0) ** 0.5
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation((x, y, z)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat(rgb, emit=emit, name=name + "_m"))
    o = bpy.data.objects.new(name, me); COL.objects.link(o); return o
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); COL.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.clip_start = 0.1; cam.data.clip_end = 600; cam.rotation_mode = "QUATERNION"
key = light("AREA", "camkey", (1.2, 1.0, 0.4), 50, (1, 1, 1), size=2.5, dist=80, parent=cam)
rim = light("AREA", "camrim", (-2.5, 2.0, -9.0), 0, (0.5, 0.65, 1.0), size=4, dist=80, rot=(0, 180, 0), parent=cam)
TAGS = {}
for i, s in enumerate(SH):
    for j, c in enumerate(s.get("cast", [])):
        if c.get("n"):
            tm = mat((1.0, 0.25, 0.2) if c.get("lo") else (1.0, 0.85, 0.35), emit=7, name="tag_lo" if c.get("lo") else "tag")
            tg = text("tag%d_%d" % (i, j), str(c["n"]), (0, 0, c.get("tz", 7.0)), c.get("ts", 1.6), tm, rot=(0, 0, 0), parent=CH[c["c"]]["root"], extrude=0.12)
            cn_ = tg.constraints.new("TRACK_TO"); cn_.target = cam; cn_.track_axis = "TRACK_Z"; cn_.up_axis = "UP_Y"
            tg.hide_render = True; TAGS[(i, j)] = tg
snow = particles("snow", 1300, (1, 1, 1), 1.2, 0.011, 0.024); snow.parent = cam
dust = particles("dust", 500, (1.0, 0.85, 0.6), 3.0, 0.008, 0.016); dust.parent = cam
sun = light("SUN", "sun", (0, 0, 50), 1.0, (1, 1, 1), rot=(50, 0, 20))
sun.data.angle = R(3)
world = sc.world or bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True; bg = world.node_tree.nodes["Background"]
LIGHT = {
    "night": dict(world=(0.03, 0.06, 0.17), ws=1.0, sun=(0.5, 0.65, 1.0), se=1.4, key=(0.7, 0.8, 1.0), ke=2.4, rim=3.0, fx="snow"),
    "day": dict(world=(0.42, 0.62, 1.0), ws=0.55, sun=(1.0, 0.93, 0.8), se=2.2, key=(1, 0.97, 0.92), ke=0.35, rim=0.0, fx="dust"),
    "int": dict(world=(0.02, 0.03, 0.08), ws=1.0, sun=(1, 1, 1), se=0.0, key=(1.0, 0.84, 0.66), ke=2.4, rim=2.5, fx="dust"),
}
LIGHT.update(PLAN.get("lights", {}))
print("built", round(time.time() - T0, 1), "s")

# ---------------- keying per shot ----------------
def frames(s, step=2):
    fr = list(range(s["a"], s["b"], step))
    if fr[-1] != s["b"] - 1: fr.append(s["b"] - 1)
    return fr
def setpos(s, xy, z=0.0):
    ox, oy = SETS[s["set"]]; return Vector((ox + xy[0], oy + xy[1], z))
off = Vector((0, 0, -1000))
ALL_CH = list(CH.values())
for i, s in enumerate(SH):
    a, b = s["a"], s["b"]; used = set()
    for j, c in enumerate(s.get("cast", [])):
        ch = CH[c["c"]]; used.add(c["c"]); rt = ch["root"]
        p0 = setpos(s, c["p"], c.get("z", 0.0)); p1 = setpos(s, c.get("to", c["p"]), c.get("z", 0.0))
        rt.rotation_euler = (0, 0, R(c.get("yaw", 0))); sc_ = ch["scale"] * c.get("s", 1.0); rt.scale = (sc_, sc_, sc_)
        for f in (a, b - 1):
            u = (f - a) / max(1, b - 1 - a); kloc(rt, f, p0.lerp(p1, u)); rt.keyframe_insert("rotation_euler", frame=f); rt.keyframe_insert("scale", frame=f)
        prev = {}
        for f, mats in POSES[(i, j)]:
            for pn, M in mats.items():
                o = ch["parts"][pn]; l, q, _ = M.decompose()
                if pn in prev and prev[pn].dot(q) < 0: q = -q
                prev[pn] = q; o.location = l; o.rotation_quaternion = q
                o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        fz = c.get("f", "smile")
        for nm, fo in ch["faces"].items():
            fo.hide_render = nm != fz; fo.keyframe_insert("hide_render", frame=a)
        if "heart" in ch:   # hg: level or [from, to] ramped over hgu=[u0, u1]; hfl: flicker 0..1
            hmz, hl = ch["heart"]; hb = hmz.node_tree.nodes["Principled BSDF"]
            lv = c.get("hg", 1.0); l0, l1 = lv if isinstance(lv, list) else (lv, lv); u0, u1 = c.get("hgu", [0.0, 1.0]); fl = c.get("hfl", 0.0)
            for f in (frames(s, 2) if (fl or l0 != l1) else [a, b - 1]):
                u = (f - a) / max(1, b - 1 - a); t = (f - a) / RF; v = l0 + (l1 - l0) * sm(u, u0, u1)
                if fl: v *= 1 - fl * abs(S(2 * PI * 5.3 * t) * S(2 * PI * 2.1 * t + 0.7))
                hb.inputs["Emission Strength"].default_value = 4.0 * v; hb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
                hl.data.energy = 10 * v; hl.data.keyframe_insert("energy", frame=f)
    for j, c in enumerate(s.get("cast", [])):
        tg = TAGS.get((i, j))
        if tg:
            tg.hide_render = True; tg.keyframe_insert("hide_render", frame=0)
            tg.hide_render = False; tg.keyframe_insert("hide_render", frame=a)
            for f in frames(s, 4):
                k_ = 1 + 0.06 * S(2 * PI * 1.4 * (f - a) / RF); tg.scale = (k_, k_, k_); tg.keyframe_insert("scale", frame=f)
            tg.hide_render = True; tg.keyframe_insert("hide_render", frame=b)
    for n, ch in CH.items():
        if n not in used:
            for f in (a, b - 1): kloc(ch["root"], f, off)
    # mender
    m = s.get("mender")
    if MEN:
        rt = MEN["root"]
        if m:
            p0 = setpos(s, m["p"]); p1 = setpos(s, m.get("to", m["p"])); yaw = R(m.get("yaw", 0))
            for f in frames(s):
                t = (f - a) / RF; u = (f - a) / max(1, b - 1 - a); st = mender_frame(m, t, s["dur"])
                kloc(rt, f, p0.lerp(p1, u) + Vector((0, 0, st["dz"]))); krot(rt, f, (0, R(st["roll"]), yaw))
                kloc(MEN["body"], f, (0, 0, st["bz"])); krot(MEN["body"], f, (R(-st["bend"]), 0, 0))
                krot(MEN["hp"], f, (R(st["hx"]), R(st["hy"]), 0))
                for nm, (rx, rz) in (("R", st["aR"]), ("L", st["aL"])):
                    krot(MEN["arms"][nm][0], f, (R(rx), 0, R(rz) * (1 if nm == "R" else -1)))
                for k, shoe in enumerate(MEN["shoes"]):
                    kloc(shoe, f, (SHOE0[k][0], SHOE0[k][1] + st["sh"][2 * k], SHOE0[k][2] + st["sh"][2 * k + 1]))
        else:
            for f in (a, b - 1): kloc(rt, f, off)
        eyes = (m or {}).get("eyes", "cold")
        ec, es, gc = ((1.0, 0.62, 0.4), 10, (1.0, 0.65, 0.45)) if eyes == "soft" else ((0.55, 0.85, 1.0), 14, (0.55, 0.8, 1.0))
        bn = MEN["eye"].node_tree.nodes["Principled BSDF"]
        bn.inputs["Emission Color"].default_value = (*ec, 1); bn.inputs["Emission Strength"].default_value = es
        MEN["glow"].data.color = gc
        cn = MEN["crack"].node_tree.nodes["Principled BSDF"]
        gold = s.get("crack") == "gold"
        cn.inputs["Base Color"].default_value = (1.0, 0.75, 0.15, 1) if gold else (0.08, 0.06, 0.06, 1)
        cn.inputs["Emission Color"].default_value = (1.0, 0.7, 0.1, 1); cn.inputs["Emission Strength"].default_value = 6.0 if gold else 0.0
        cn.inputs["Metallic"].default_value = 1.0 if gold else 0.0
        for f in (a, b - 1):
            bn.inputs["Emission Color"].keyframe_insert("default_value", frame=f); bn.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
            MEN["glow"].data.keyframe_insert("color", frame=f)
            for k_ in ("Base Color", "Emission Strength", "Metallic"): cn.inputs[k_].keyframe_insert("default_value", frame=f)
    cr = s.get("cr")
    if CR:
        rt = CR["root"]
        if cr:
            p0 = setpos(s, cr["p"], cr.get("z", 0.0)); p1 = setpos(s, cr.get("to", cr["p"]), cr.get("z", 0.0)); yaw = R(cr.get("yaw", 0))
            rt.scale = (cr.get("s", 1.0),) * 3; rt.keyframe_insert("scale", frame=a); rt.keyframe_insert("scale", frame=b - 1)
            for f in frames(s):
                t = (f - a) / RF + cr.get("t0", 0.0); u = (f - a) / max(1, b - 1 - a); st = cr_state(CR["kind"], cr.get("a", "idle"), t, cr.get("pal", 1.0))
                kloc(rt, f, p0.lerp(p1, u)); krot(rt, f, (0, 0, yaw)); cr_apply(st, f)
        else:
            for f in (a, b - 1): kloc(rt, f, off)
    bs = s.get("bus")
    if BUS:
        rt = BUS["root"]
        if bs:
            p0 = setpos(s, bs["p"]); p1 = setpos(s, bs.get("to", bs["p"])); yaw = R(bs.get("yaw", 0))
            d0, d1 = bs.get("door", [0, 0]) if isinstance(bs.get("door"), list) else (bs.get("door", 0),) * 2
            for f in frames(s):
                t = (f - a) / RF; u = (f - a) / max(1, b - 1 - a); ue = u if bs.get("ease") is None else sm(u, 0, 1)
                kloc(rt, f, p0.lerp(p1, ue)); krot(rt, f, (0, 0, yaw))
                kloc(BUS["body"], f, (0, 0, 0.06 * S(2 * PI * 7 * t))); krot(BUS["body"], f, (R(0.4 * S(2 * PI * 1.3 * t)), R(0.5 * S(2 * PI * 0.9 * t)), 0))
                dv = d0 + (d1 - d0) * sm(u, 0, 0.6)
                for k, hg in enumerate(BUS["doors"]): krot(hg, f, (0, 0, R(80 * dv) * (1 if k == 0 else -1)))
                BUS["spill"].data.energy = 500 * dv; BUS["spill"].data.keyframe_insert("energy", frame=f)
        else:
            for f in (a, b - 1): kloc(rt, f, off)
    # toggles
    for name, (objs, dflt) in TOG.items():
        vis = (dflt and name not in s.get("hide", [])) or name in s.get("show", [])
        for o in objs: o.hide_render = not vis; o.keyframe_insert("hide_render", frame=a)
    if ORBS:
        segs = s.get("stream", [])
        for k, o in enumerate(ORBS):
            if k // 8 < len(segs):
                q0, q1 = segs[k // 8]; p0 = setpos(s, q0[:2], q0[2]); p1 = setpos(s, q1[:2], q1[2])
                for f in frames(s, 1):
                    u = ((k % 8) / 8 + 0.85 * (f - a) / RF) % 1.0
                    kloc(o, f, p0.lerp(p1, u) + Vector((0, 0, 0.3 * S(PI * u))))
            else:
                for f in (a, b - 1): kloc(o, f, off)
    if SPARK:
        o = SPARK["o"]; sp_ = s.get("spark")
        if sp_:
            p0 = setpos(s, sp_[0][:2], sp_[0][2]); p1 = setpos(s, sp_[1][:2], sp_[1][2])
            for f in frames(s, 1):
                u = (f - a) / max(1, b - 1 - a); k_ = sm(u, sp_[2], sp_[3])
                kloc(o, f, off if (u < sp_[2] or u > sp_[3] + 0.05) else p0.lerp(p1, k_) + Vector((0, 0, (sp_[4] if len(sp_) > 4 else 0.5) * S(PI * k_))))
        else:
            for f in (a, b - 1): kloc(o, f, off)
    if LAMPS:   # street lamps: 1 on, 0 off, "pop" = off one by one across the shot
        lm = s.get("lamps", 1); order = sorted(range(len(LAMPS)), key=lambda k: LAMPS[k][2])
        for r_, k in enumerate(order):
            bm_, lo, _ = LAMPS[k]; bsd = bm_.node_tree.nodes["Principled BSDF"]
            if lm == "pop":
                fo = a + int((0.12 + 0.6 * r_ / max(1, len(LAMPS) - 1)) * (b - a)); keys = [(a, 1), (fo - 1, 1), (fo, 0), (b - 1, 0)]
            else: keys = [(a, float(lm)), (b - 1, float(lm))]
            for f, v in keys:
                bsd.inputs["Emission Strength"].default_value = 25 * v; bsd.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
                lo.data.energy = 900 * v; lo.data.keyframe_insert("energy", frame=f)
    if "frostwin" in GLOWM:   # frosted windows: level, or "pop" = dark from mid-shot
        wb = GLOWM["frostwin"].node_tree.nodes["Principled BSDF"]; wl = s.get("wins", 1); fm_ = a + (b - a) // 2
        for f, v in ([(a, 1), (fm_, 1), (fm_ + 1, 0), (b - 1, 0)] if wl == "pop" else [(a, wl), (b - 1, wl)]):
            wb.inputs["Emission Strength"].default_value = 1.6 * v; wb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    ex0 = PLAN.get("exposure", 0.0) + s.get("ex", 0.0); ek = [(a, ex0), (b - 1, ex0)]
    if "flash" in s:
        fu = a + int(s["flash"] * (b - a)); ek = [(a, ex0), (fu - 1, ex0), (fu + 1, ex0 + 1.6), (min(b - 2, fu + 10), ex0), (b - 1, ex0)]
    for f, v in sorted(dict(ek).items()): sc.view_settings.exposure = v; sc.view_settings.keyframe_insert("exposure", frame=f)
    if FIRE and s["set"] == "living":
        for f in frames(s, 3):
            for fl_ in FIRE: fl_.data.energy = 1600 * (0.82 + 0.18 * S(2 * PI * 7.3 * f / RF) * S(2 * PI * 3.1 * f / RF + 1)); fl_.data.keyframe_insert("energy", frame=f)
    for an in s.get("anim", []):     # [object, path, index, from, to]
        o = bpy.data.objects[an[0]]
        for f, v in ((a, an[3]), (b - 1, an[4])):
            getattr(o, an[1])[an[2]] = R(v) if "rotation" in an[1] else v; o.keyframe_insert(an[1], index=an[2], frame=f)
    # light preset
    Lp = LIGHT[s.get("light", "night")]
    for f in (a, b - 1):
        bg.inputs[0].default_value = (*Lp["world"], 1); bg.inputs[1].default_value = Lp["ws"]
        bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
        sun.data.energy = Lp["se"]; sun.data.color = Lp["sun"]; sun.data.keyframe_insert("energy", frame=f); sun.data.keyframe_insert("color", frame=f)
    fx = s.get("fx", Lp["fx"])
    snow.hide_render = fx != "snow"; dust.hide_render = fx != "dust"
    snow.keyframe_insert("hide_render", frame=a); dust.keyframe_insert("hide_render", frame=a)
    ph = random.uniform(0, 3)
    for o, sp in ((snow, 1.6), (dust, 0.35)):
        for f in (a, b - 1): kloc(o, f, (0.15 * (f - a) / RF, -ph - sp * (f - a) / RF, 0))
    if "shot" in EXT: EXT["shot"](i, s)
print("keyed", round(time.time() - T0, 1), "s")

# ---------------- cameras ----------------
def anchor(s, at, f):
    if isinstance(at, list): return setpos(s, at[:2], at[2] if len(at) > 2 else 0.0), None
    o, loc, rt = ANCH[at]; sc.frame_set(f)
    return o.matrix_world @ loc, rt.matrix_world.to_euler().z
MOVES = ["in", "orbit+", "out", "orbit-", "rise", "in", "orbit-", "in", "orbit+", "out"]
for i, s in enumerate(SH):
    a, b = s["a"], s["b"]; cs = s["cam"]; mid = (a + b) // 2
    tgt, ryaw = anchor(s, cs["at"], mid)
    tgt = tgt + Vector(cs.get("off", (0, 0, 0)))
    ref = math.degrees(ryaw) if (ryaw is not None and not cs.get("world")) else 0.0
    lens = cs.get("lens", 32); d = cs.get("fill", 4.0) * lens / 36.0
    az, el, roll = cs.get("az", 0), cs.get("el", 0), cs.get("roll", 0)
    mv = cs.get("move", MOVES[i % len(MOVES)]); amt = cs.get("amt", 1.0)
    cam.data.lens = lens
    for f in frames(s, 3):
        u = (f - a) / max(1, b - 1 - a)
        dd, aa, ee = d, az, el
        if mv == "in": dd = d * (1.14 - 0.24 * amt * u); aa = az + 4 * (u - 0.5)
        elif mv == "out": dd = d * (0.9 + 0.24 * amt * u); aa = az - 4 * (u - 0.5)
        elif mv == "orbit+": aa = az + 16 * amt * (u - 0.5); dd = d * (1.06 - 0.1 * u)
        elif mv == "orbit-": aa = az - 16 * amt * (u - 0.5); dd = d * (1.06 - 0.1 * u)
        elif mv == "rise": ee = el - 6 * amt + 12 * amt * u; dd = d * (1.08 - 0.12 * u)
        elif mv == "track": aa = az; dd = d
        A = R(ref + aa); E = R(ee)
        dirv = Vector((-math.sin(A) * math.cos(E), math.cos(A) * math.cos(E), math.sin(E)))
        pos = tgt + dirv * dd
        if mv == "track":
            tv = Vector(cs.get("tv", (0, 0, 0))) * (u - 0.5); pos = pos + tv
        pos.z = max(pos.z, cs.get("zmin", 0.35))
        bd = BOUNDS.get(s["set"])
        if bd:
            k = 1.0
            for ax, lo, hi in ((0, bd[0], bd[1]), (1, bd[2], bd[3]), (2, 0.3, bd[4])):
                dv = pos[ax] - tgt[ax]
                if pos[ax] > hi and dv > 0: k = min(k, (hi - tgt[ax]) / dv)
                if pos[ax] < lo and dv < 0: k = min(k, (lo - tgt[ax]) / dv)
            pos = tgt + (pos - tgt) * max(0.05, k)
        look = tgt + (Vector(cs.get("tv", (0, 0, 0))) * (u - 0.5) if mv == "track" and cs.get("follow") else Vector())
        q = (look - pos).to_track_quat("-Z", "Y")
        if roll: q = q @ Quaternion((0, 0, 1), R(roll))
        cam.location = pos; cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    if mv == "spiral":   # (additive, user opener spec v4 12-05, preview/spiral_opener.html path()): ONE smooth move over the whole shot, s = 0.5-0.5cos(pi t/T)
        # orbit angle -90 + turns*s around `center` (open ground) in the frame P/B (B = from the shot target toward the centre, P = Z x B; mirror flips P);
        # radii R0 -> rx1 (P) and R0 -> rz1 (B), drifting `drift`*s away from the target; height above `ground` h = hb + (h0-hb)(1-s)^3 + hr s^4;
        # look from the ground straight below to the shot target (s^lookp); camera up = orbit tangent blended to world up by s^1.5; lens0 -> lens.
        # tv moves everything with a moving subject. Every frame is checked (camera inside a mesh, view ray blocked); failures shrink the orbit /
        # rotate the frame / try `cands` centres until 0 blocked frames.
        G = cs.get("ground", 0.0); h0, hb, hr = cs.get("h0", 30.0), cs.get("hb", 2.6), cs.get("hr", 1.4); T_ = max(1e-3, (b - 1 - a) / RF)
        tvs = Vector(cs.get("tv", (0, 0, 0))); L2 = tgt.copy(); lens0 = cs.get("lens0", lens)
        def _path(cxy, sc_, dph):
            C0 = setpos(s, cxy, 0.0); B_ = Vector((C0.x - L2.x, C0.y - L2.y, 0.0)); B_ = B_.normalized() if B_.length > 1e-6 else Vector((0, -1, 0))
            B_ = Matrix.Rotation(R(dph), 3, "Z") @ B_; P_ = Vector((0, 0, 1)).cross(B_) * (-1 if cs.get("mirror") else 1)
            R0, rx1, rz1 = cs.get("R0", 6.0) * sc_, cs.get("rx1", 2.2) * sc_, cs.get("rz1", 4.5) * sc_; trn = cs.get("turns", 270.0)
            Lh = Vector((L2.x - C0.x, L2.y - C0.y, 0.0)); out = []
            for f in frames(s, 1):
                t = (f - a) / RF; s_ = 0.5 - 0.5 * math.cos(math.pi * min(t / T_, 1.0)); ang = R(-90.0 + trn * s_); us = (f - a) / max(1, b - 1 - a)
                h = hb + (h0 - hb) * (1 - s_) ** 3 + hr * s_ ** 4; rx = R0 - (R0 - rx1) * s_; rz = R0 - (R0 - rz1) * s_; mvv = tvs * (us - 0.5)
                p_ = C0 + P_ * (math.cos(ang) * rx) + B_ * (math.sin(ang) * rz + cs.get("drift", 2.5) * s_) + mvv; p_.z = G + h
                gl = Vector((p_.x, p_.y, G)).lerp(L2 + mvv, s_ ** cs.get("lookp", 0.8))   # straight down at frame 0, easing onto the shot target
                tn = P_ * (-math.sin(ang)) + B_ * math.cos(ang); bl = s_ ** 1.5
                upv = (tn * (1 - bl) + Vector((0, 0, 1)) * bl).normalized()
                out.append((f, p_, gl, lens0 + (lens - lens0) * s_, upv))
            return out
        SUBJ = set()
        for ch_ in CH.values(): SUBJ.update(o.name for o in tree(ch_["root"]))
        for reg in ("HORSES", "DOGS"):
            for d_ in globals().get(reg, {}).values(): SUBJ.update(o.name for o in tree(d_["root"]))
        SKIP = ("dome", "sky", "cloud", "star", "sun", "moon", "rain6", "snow", "dust", "flood7", "ember", "orb", "spark", "tag", "ring6", "phone6")
        def _wbb(o):
            cs_ = [o.matrix_world @ Vector(c) for c in o.bound_box]; return [min(v[i] for v in cs_) for i in range(3)], [max(v[i] for v in cs_) for i in range(3)]
        def _anim(o):
            while o is not None:
                if o.animation_data and o.animation_data.action: return True
                o = o.parent
            return False
        def _check(path):
            sc.frame_set(path[len(path) // 2][0])
            lo = [min(e_[1][i] for e_ in path) - 1.0 for i in range(3)]; hi = [max(e_[1][i] for e_ in path) + 1.0 for i in range(3)]
            near = []
            for o in bpy.data.objects:
                if o.type != "MESH" or o.name in SUBJ or o.name.startswith(SKIP) or o.parent is cam: continue
                if _anim(o): near.append(o); continue
                mn, mx = _wbb(o)
                if all(mn[i] < hi[i] and mx[i] > lo[i] for i in range(3)): near.append(o)
            bad = []
            for f, p_, lk, *_ in path:
                sc.frame_set(f); why = None
                for o in near:
                    if o.hide_render: continue
                    lp = o.matrix_world.inverted_safe() @ p_; bb = o.bound_box
                    if all(min(v[i] for v in bb) - 0.05 < lp[i] < max(v[i] for v in bb) + 0.05 for i in range(3)): why = "inside " + o.name; break
                if why is None:
                    dg = bpy.context.evaluated_depsgraph_get(); dv = lk - p_; left = dv.length; dv.normalize(); org = p_.copy()
                    for _ in range(40):
                        hit, loc, nor, idx, ob, mw = sc.ray_cast(dg, org, dv, distance=left)
                        if not hit: break
                        ob = getattr(ob, "original", ob)
                        if ob.hide_render or ob.name in SUBJ or ob.name.startswith(SKIP) or ob.parent is cam or (loc - lk).length < 1.0:
                            stp = (loc - org).length + 0.02; org = loc + dv * 0.02; left -= stp
                            if left <= 0: break
                            continue
                        why = "view blocked by " + ob.name; break
                if why: bad.append((f, why))
            return bad
        cands = [tuple(cs.get("center", (tgt.x - SETS[s["set"]][0], tgt.y - SETS[s["set"]][1])))] + [tuple(c) for c in cs.get("cands", [])]
        tries = [(c, k_, d_) for c in cands for k_ in (1.0, 0.85, 0.7, 0.55) for d_ in (0, 30, -30, 60, -60)]
        best = None
        for n_, (c, k_, d_) in enumerate(tries):
            path = _path(c, k_, d_); bad = _check(path)
            if best is None or len(bad) < len(best[1]): best = (path, bad, n_, c, k_, d_)
            if not bad: break
        path, bad, n_, c, k_, d_ = best
        print("SPIRAL %s clear: %d frames, %d blocked (try %d: centre %s, radius x%.2f, phase %+d)%s" % (s["id"], len(path), len(bad), n_ + 1, c, k_, d_,
              (" first: f%d %s" % bad[0]) if bad else ""), flush=True)
        qprev = None
        for f, p_, lk, ln, upv in path:
            fwd = (lk - p_).normalized(); rv = fwd.cross(upv)
            if rv.length < 1e-4: rv = fwd.cross(Vector((0, 1, 0)))
            rv.normalize(); up = rv.cross(fwd).normalized()
            q = Matrix((rv, up, -fwd)).transposed().to_quaternion()
            if qprev is not None and qprev.dot(q) < 0: q = -q
            qprev = q; cam.location = p_; cam.rotation_quaternion = q; cam.data.lens = ln
            cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.keyframe_insert("lens", frame=f)
        pos = path[-1][1]; tgt = path[-1][2]
    Lp = LIGHT[s.get("light", "night")]
    dist = (pos - tgt).length
    key.data.energy = Lp["ke"] * max(4.0, dist) ** 2 * cs.get("key", 1.0); key.data.color = Lp["key"]
    rim.data.energy = Lp["rim"] * max(4.0, dist) ** 2; rim.location = (-2.5, 2.0, -(dist + 3.0))
    for f in (a, b - 1):
        rim.keyframe_insert("location", frame=f)
        key.data.keyframe_insert("energy", frame=f); key.data.keyframe_insert("color", frame=f); rim.data.keyframe_insert("energy", frame=f)
print("cams", round(time.time() - T0, 1), "s")
if PLAN.get("open2"): exec(open(os.path.join(AW, "bs", "look_open2.py"), encoding="utf-8").read())   # opt-in opener v5 (research/open_upgrade/NOTES.md); plans without "open2" never load it
if PLAN.get("map2"): exec(open(os.path.join(AW, "bs", "look_map2.py"), encoding="utf-8").read())   # opt-in macro map / sky / landmark (research/map_upgrade/NOTES.md); plans without "map2" never load it

# ---------------- render settings ----------------
r = sc.render
try: r.engine = "BLENDER_EEVEE_NEXT"     # Blender 4.2-4.5
except TypeError: r.engine = "BLENDER_EEVEE"   # Blender 5.x
sc.eevee.taa_render_samples = SAMPLES
r.resolution_x, r.resolution_y = RES; r.resolution_percentage = 100; r.fps = RF; sc.frame_start, sc.frame_end = 0, NF - 1
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 92
try: sc.eevee.use_shadows = True
except Exception: pass
try: sc.eevee.shadow_pool_size = os.environ.get("BS_SHPOOL", "1024")
except Exception: pass
if hasattr(sc, "node_tree"):   # Blender 4.x compositor
    sc.use_nodes = True; nt = sc.node_tree
    rl = next((n for n in nt.nodes if n.type == "R_LAYERS"), None) or nt.nodes.new("CompositorNodeRLayers")
    co = next((n for n in nt.nodes if n.type == "COMPOSITE"), None) or nt.nodes.new("CompositorNodeComposite")
    gl = nt.nodes.new("CompositorNodeGlare")
    for k, v in (("glare_type", "BLOOM"), ("quality", "MEDIUM"), ("threshold", 0.9), ("size", 7)):
        try: setattr(gl, k, v)
        except Exception:
            try: gl.inputs[k.capitalize()].default_value = v
            except Exception: pass
    try: gl.inputs["Strength"].default_value = 0.6
    except Exception: pass
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], co.inputs["Image"])
else:                          # Blender 5.x: compositor = node group on the scene
    nt = bpy.data.node_groups.new("comp", "CompositorNodeTree"); nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = nt.nodes.new("CompositorNodeRLayers"); co = nt.nodes.new("NodeGroupOutput"); gl = nt.nodes.new("CompositorNodeGlare")
    for k, v in (("Type", "Bloom"), ("Quality", "Medium"), ("Threshold", 0.9), ("Size", PLAN.get("bloom_size", 0.35)), ("Strength", 0.8)): gl.inputs[k].default_value = v
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], co.inputs[0]); sc.compositing_node_group = nt
if PLAN.get("set2"): exec(open(os.path.join(AW, "bs", "look_set2.py"), encoding="utf-8").read())   # opt-in set dressing (research/set_upgrade/NOTES.md); plans without "set2" never load it
if PLAN.get("vfx2"): exec(open(os.path.join(AW, "bs", "look_vfx2.py"), encoding="utf-8").read())   # opt-in VFX / hero objects / transitions (research/vfx_upgrade/NOTES.md); plans without "vfx2" never load it
if "pre_render" in EXT: EXT["pre_render"]()
if MODE == "probe":
    sc.frame_set(int(argv[4])); cp = cam.matrix_world.translation
    for o in bpy.data.objects:
        if o.type in ("MESH", "FONT") and not o.hide_render:
            d = (o.matrix_world.translation - cp).length
            if d < float(argv[5]): print("NEAR", o.name, round(d, 1), tuple(round(x, 1) for x in o.matrix_world.translation))
    sys.exit(0)
if MODE == "save":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(VD, "bshort.blend")); sys.exit(0)
if MODE == "preview":
    od = os.path.join(VD, "bprev"); os.makedirs(od, exist_ok=True)
    only = set(argv[4].split(",")) if len(argv) > 4 else None
    for s in SH:
        if only and s["id"] not in only: continue
        sc.frame_set((s["a"] + s["b"]) // 2); r.filepath = os.path.join(od, s["id"] + ".jpg"); bpy.ops.render.render(write_still=True)
        print("prev", s["id"], round(time.time() - T0, 1))
elif MODE == "bench":
    od = os.path.join(VD, "bbench"); os.makedirs(od, exist_ok=True)
    f0 = SH[len(SH) // 2]["a"]
    for k in range(10):
        t = time.time(); sc.frame_set(f0 + k); r.filepath = os.path.join(od, "b%02d.jpg" % k); bpy.ops.render.render(write_still=True)
        print("bench", k, round(time.time() - t, 2))
else:
    od = os.path.join(VD, "bframes"); os.makedirs(od, exist_ok=True)
    r.use_overwrite = False; r.use_placeholder = True; r.filepath = os.path.join(od, "f_")
    sc.frame_step = int(os.environ.get("BS_STEP", "1"))   # 2 = render every other frame (fill the gaps before assembly)
    bpy.ops.render.render(animation=True)
print("done", round(time.time() - T0, 1), "s")
