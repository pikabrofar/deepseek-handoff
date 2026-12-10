# Authoring kit for the pinned R6 V2.22 control rig. Run inside: blender --background --disable-autoexec anim_work/r6_work.blend --python <script>
import sys, math, json, os, bpy
from mathutils import Matrix, Euler, Vector, Quaternion
SK = r"<PROJECT_ROOT>\.claude\skills\animate-roblox-characters\scripts"
if SK not in sys.path: sys.path.insert(0, SK)
import authentic_rig as ar
OUT = r"<PROJECT_ROOT>\anim_work\out"
FPS = 30
ar.enable_bundled_addon(); _act = ar.activate_verified_r6_v222(); assert _act["ok"], _act
ARM = bpy.data.objects["__PrimaryArmature"]
bpy.context.scene.render.fps = FPS
BONES = {n: ARM.pose.bones[n] for n in ["MasterControl","LowerTorso-FK","Head","RightUpperArm","LeftUpperArm","LeftLeg-IK","RightLeg-IK"]}
REST = {n: ARM.data.bones[n].matrix_local.to_3x3() for n in BONES}
FOOT_REST = {n: ARM.data.bones[n].matrix_local.translation.copy() for n in ("LeftLeg-IK","RightLeg-IK")}
for pb in BONES.values(): pb.rotation_mode = "QUATERNION"
def _upd(): bpy.context.view_layer.update()
def _wrot(name, rx, ry, rz):
    """world-axis rotation (deg, X then Y then Z, +X char right, +Y forward, +Z up) -> bone-local quaternion"""
    R = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
    r = REST[name]
    return (r.inverted() @ R @ r).to_quaternion()
# arm: (el, az, tw) deg. el 0=hanging down, 90=horizontal, 180=straight up. az 0=forward, +out (away from body), -across the chest, 180=back. tw = roll about the arm.
def _arm_R(side, el, az, tw):
    s = 1 if side == "R" else -1
    Rz = lambda a: Euler((0,0,math.radians(a)),"XYZ").to_matrix()
    Rx = lambda a: Euler((math.radians(a),0,0),"XYZ").to_matrix()
    return Rz(-s*az) @ Rx(el) @ Rz(s*tw)
NEUTRAL = dict(root=(0,0,0,0,0,0), torso=(0,0,0), head=(0,0,0), RA=(0,0,0), LA=(0,0,0), LF=(0,0,0,0), RF=(0,0,0,0))
def _wrotM(name, R):
    r = REST[name]; return (r.inverted() @ R @ r).to_quaternion()
def pose(d):
    """root=(x,y,z,rx,ry,rz[,ax,ay,az]) world offset + rotation, optional fixed pivot point (default hip-ish);
    torso/head=(rx,ry,rz) (+rx leans/looks back, +ry rolls to char-right, +rz yaws to char-left); RA/LA=(el,az,tw);
    LF/RF=(dx,dy,dz,yaw) world foot offset from the rest stance"""
    p = dict(NEUTRAL); p.update(d)
    r = p["root"]; m = BONES["MasterControl"]
    R = Euler((math.radians(r[3]), math.radians(r[4]), math.radians(r[5])), "XYZ").to_matrix()
    M0 = (ARM.matrix_world @ ARM.data.bones["MasterControl"].head_local)
    t = Vector(r[:3])
    if len(r) >= 9:   # keep world point A fixed while rotating
        A = Vector(r[6:9]); t = t + (A - M0) - R @ (A - M0)
    m.rotation_quaternion = _wrotM("MasterControl", R)
    m.location = REST["MasterControl"].inverted() @ t
    BONES["LowerTorso-FK"].rotation_quaternion = _wrot("LowerTorso-FK", *p["torso"])
    BONES["Head"].rotation_quaternion = _wrot("Head", *p["head"])
    BONES["RightUpperArm"].rotation_quaternion = _wrotM("RightUpperArm", _arm_R("R", *p["RA"]))
    BONES["LeftUpperArm"].rotation_quaternion = _wrotM("LeftUpperArm", _arm_R("L", *p["LA"]))
    _upd()
    for nm, key in (("LeftLeg-IK","LF"),("RightLeg-IK","RF")):
        fo = p[key]; pb = BONES[nm]
        target = FOOT_REST[nm] + Vector(fo[:3])
        rot = Euler((0,0,math.radians(fo[3])),"XYZ").to_matrix() @ ARM.data.bones[nm].matrix_local.to_3x3()
        pb.matrix = Matrix.LocRotScale(target, rot.to_quaternion(), None)
        _upd()
CH = [("MasterControl",), ("LowerTorso-FK",), ("Head",), ("RightUpperArm",), ("LeftUpperArm",), ("LeftLeg-IK",), ("RightLeg-IK",)]
def key(frame):
    for n, pb in BONES.items():
        pb.keyframe_insert("rotation_quaternion", frame=frame, group=n)
        if n in ("MasterControl","LeftLeg-IK","RightLeg-IK"): pb.keyframe_insert("location", frame=frame, group=n)
def new_action(name):
    ARM.animation_data_create()
    for a in list(bpy.data.actions):
        if a.name == name: bpy.data.actions.remove(a)
    act = bpy.data.actions.new(name); ARM.animation_data.action = act
    return act
def build(name, keys, loop=False):
    """keys: list of (time_s, pose-dict, [interp]); first at 0. Keys at 30fps frames; Bezier."""
    for pb in BONES.values():
        pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0)
    act = new_action(name)
    last = 0
    for t, d, *_ in keys:
        f = round(t*FPS); last = max(last, f)
        bpy.context.scene.frame_set(f); pose(d); key(f)
    bpy.context.scene.frame_start = 0; bpy.context.scene.frame_end = last
    try:
        fcs = act.fcurves
    except AttributeError:
        fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    return act, last
def export(name, last):
    r = ar.export_rbxanim(os.path.join(OUT, name + ".rbxanim"), "InternalArmature" if False else ARM.name, name, 0, last)
    return r

# ---- direct R6 Motor6D export (stock CastLibrary R6: RootJoint/Neck/shoulders/hips) ----
IA = bpy.data.objects["InternalArmature"]
PARTS = ["HumanoidRootPart","Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]
def _M(rows): return Matrix(rows)
def _cf(px,py,pz,r): # roblox components -> 4x4 (r row-major 9)
    return Matrix(((r[0],r[1],r[2],px),(r[3],r[4],r[5],py),(r[6],r[7],r[8],pz),(0,0,0,1)))
Rm = Matrix(((1,0,0),(0,0,1),(0,-1,0))).to_4x4()          # blender -> roblox rotation (x,z,-y)
C = Matrix.Translation((0,-3,0)) @ Rm                       # blender world -> roblox (torso center at origin)
Ci = C.inverted()
REST_RBX = {"HumanoidRootPart":(0,0,0),"Torso":(0,0,0),"Head":(0,1.5,0),"Right Arm":(1.5,0,0),"Left Arm":(-1.5,0,0),"Right Leg":(0.5,-2,0),"Left Leg":(-0.5,-2,0)}
REST_RBX = {k: Matrix.Translation(v) for k, v in REST_RBX.items()}
# Motor6D C0/C1 of the stock R6 rig: name -> (part0, part1, C0, C1)
_I=(1,0,0,0,1,0,0,0,1)
_RS=(0,0,1,0,1,0,-1,0,0); _LS=(0,0,-1,0,1,0,1,0,0); _N=(-1,0,0,0,0,1,0,1,0); _RJ=_N
JOINTS = [
 ("HumanoidRootPart","Torso",_cf(0,0,0,_RJ),_cf(0,0,0,_RJ)),
 ("Torso","Head",_cf(0,1,0,_N),_cf(0,-0.5,0,_N)),
 ("Torso","Right Arm",_cf(1,0.5,0,_RS),_cf(-0.5,0.5,0,_RS)),
 ("Torso","Left Arm",_cf(-1,0.5,0,_LS),_cf(0.5,0.5,0,_LS)),
 ("Torso","Right Leg",_cf(1,-1,0,_RS),_cf(0.5,1,0,_RS)),
 ("Torso","Left Leg",_cf(-1,-1,0,_LS),_cf(-0.5,1,0,_LS)),
]
def _part_world():
    _upd(); return {n: (IA.matrix_world @ IA.pose.bones[n].matrix).copy() for n in PARTS}
def _flat(m): return [round(x,4) for x in (m[0][3],m[1][3],m[2][3],*m[0][:3],*m[1][:3],*m[2][:3])]
def dump(name, last, store):
    """sample every frame, convert to Motor6D Transforms, append clip to dict store"""
    sc = bpy.context.scene
    for pb in BONES.values():
        pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0)
    saved = ARM.animation_data.action; ARM.animation_data.action = None; _upd()
    rest = _part_world(); ARM.animation_data.action = saved
    frames = []
    for f in range(0, last+1):
        sc.frame_set(f); _upd(); cur = _part_world()
        P = {}
        for n in PARTS:
            Dw = cur[n] @ rest[n].inverted()
            P[n] = C @ Dw @ Ci @ REST_RBX[n]
        tr = {}
        for p0,p1,c0,c1 in JOINTS:
            T = c0.inverted() @ (P[p0].inverted() @ P[p1]) @ c1
            tr[p1] = _flat(T)
        frames.append([round(f/FPS,4), tr])
    store[name] = {"len": round(last/FPS,4), "fps": FPS, "frames": frames}
def save(store, path):
    p = os.path.join(OUT, path); json.dump(store, open(p,"w"), separators=(",",":")); return p
# ---- preview contact sheet (workbench) ----
def render_frames(name, frames, size=256):
    sc=bpy.context.scene; sc.render.engine="BLENDER_WORKBENCH"; sc.render.resolution_x=size; sc.render.resolution_y=size
    sc.display.shading.light="STUDIO"; sc.display.shading.color_type="MATERIAL"
    sc.render.image_settings.file_format="PNG"; sc.render.film_transparent=False
    cam = bpy.data.objects.get("RevCam")
    if cam is None:
        cd = bpy.data.cameras.new("RevCam"); cd.type="ORTHO"; cam=bpy.data.objects.new("RevCam",cd); bpy.context.scene.collection.objects.link(cam)
    cam.data.ortho_scale = 9.5
    cam.location = (7.5, 9.5, 5.0); d = Vector((0,0.2,2.9)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z","Y").to_euler(); sc.camera = cam
    paths=[]
    for f in frames:
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"_{name}_{f:03d}.png"); bpy.ops.render.render(write_still=True); paths.append(sc.render.filepath)
    return paths
