# 212t/213t/214t "In this town" extension for anim_work/bshort.py: exec'd in bshort's globals by the EXT hook (bplan "ext": ["ext212t.py"]).
# Adds: clips (*_t: armsout, present, point, flex (huss), think, feel, beckon, cheer, bellpull, dance, slump, tired, facepalm, cut, lookupt, climb, vote, keyhold, sigh, rant),
#       looks (sash "<gold sash>", cap), set "town" (main street along X, plaza at the centre, rows of houses at y = +-26 with name plates / mailboxes / porch lights,
#       streetlights, flat glowing ground text (plan town.ground), billboards (town.boards), builds that rise or pop (shot "grow": [[tag, u0, u1, "z"|"s"]]),
#       houses: shot "lit" (lit windows), "paint" (rainbow walls), "porch"; lamps: shot "lamps" 0 | 1 | "pop" (on one by one) ; bell swing (shot "bell"), tumbleweed ("weed"),
#       cat ("cat": {p, to, yaw}), sky domes ("sky": night | dawn | day), camera shake ("shake"), plan "hero" spiral in-frame check),
#       set "studio" (214t: a film-set town front with props behind, a warehouse with nested sets, a ladder, the viewer's giant hand + phone).
import bmesh

# ---------------- clips ----------------
@clip("armsout_t", 2.0, True)          # both arms out wide: "all of this"
def _ao(t): return P(torso=(4, 0, 0), head=(8 + 2 * S(2 * PI * 0.5 * t), 0, 0), RA=(96 + 4 * S(2 * PI * 0.5 * t), 70, 0), LA=(96 + 4 * S(2 * PI * 0.5 * t + 1), 70, 0))
@clip("present_t", 2.0, True)          # right arm sweeping out to the side, presenting
def _pr(t): return P(torso=(0, 0, -6), head=(4, 0, -16 + 3 * S(2 * PI * 0.4 * t)), RA=(84 + 3 * S(2 * PI * 0.5 * t), 58, 0), LA=(12, 8, 0))
@clip("point_t", 2.0, True)            # pointing ahead (at the viewer / the house)
def _pt(t): return P(torso=(-2, 0, 0), head=(2 + 1.5 * S(2 * PI * 0.5 * t), 0, 0), RA=(94 + 2 * S(2 * PI * 0.7 * t), 2, 0), LA=(12, 8, 0))
@clip("flex_t", 0.46, True)            # HUSS: double biceps flex, bouncing on the beat
def _fx(t):
    ph = 2 * PI * t / 0.46; k = max(0.0, S(ph))
    return P(root=(0, 0, -0.12 * k, 0, 0, 0), torso=(4 - 6 * k, 0, 0), head=(6 - 8 * k, 0, 0), RA=(118 + 14 * k, 86, 0), LA=(118 + 14 * k, 86, 0))
@clip("think_t", 2.0, True)            # hand on the chin, looking up, thinking
def _th(t): return P(torso=(2, 0, 0), head=(16 + 2 * S(2 * PI * 0.4 * t), 0, 10), RA=(124, -48, 0), LA=(40, -40, 0))
@clip("feel_t", 1.6, True)             # groping in the dark: arms out front, slow shuffle
def _fe(t):
    p = dict(CLIPS["walk"][2]((t * 0.6) % 1.0)); ph = 2 * PI * t / 1.6
    p.update(RA=(92 + 6 * S(ph), 12 + 8 * S(ph * 2), 0), LA=(88 - 6 * S(ph), 12 - 8 * S(ph * 2), 0), head=(-4, 0, 16 * S(ph)), torso=(-6, 0, 0)); return p
@clip("beckon_t", 0.8, True)           # come here: right arm waving toward himself
def _bk(t):
    ph = 2 * PI * t / 0.8
    return P(torso=(-2, 0, 0), head=(4, 0, 0), RA=(100 + 34 * S(ph), -18, 0), LA=(14, 8, 0))
@clip("cheer_t", 0.6, True)            # both arms up, hopping
def _ch(t):
    ph = 2 * PI * t / 0.6; k = abs(S(ph))
    return P(root=(0, 0, 0.35 * k, 0, 0, 0), torso=(6, 0, 0), head=(14, 0, 0), RA=(160 + 10 * k, 20, 0), LA=(160 + 10 * k, 20, 0), RF=(0, 0, 0.1 * k, 0), LF=(0, 0, 0.1 * k, 0))
@clip("bellpull_t", 1.2, True)         # pulling a bell rope down with both hands
def _bp(t):
    ph = 2 * PI * t / 1.2; k = 0.5 + 0.5 * S(ph)
    return P(root=(0, 0, -0.25 * (1 - k), 0, 0, 0), torso=(8 - 10 * (1 - k), 0, 0), head=(20, 0, 0), RA=(110 + 60 * k, -10, 0), LA=(105 + 60 * k, -10, 0))
@clip("dance_t", 0.7, True)            # party dance
def _dn(t):
    ph = 2 * PI * t / 0.7
    return P(root=(0, 0, 0.12 * abs(S(ph)), 0, 0, 12 * S(ph)), torso=(0, 8 * S(ph), 0), head=(6, -8 * S(ph), 0), RA=(150 + 20 * S(ph), 30, 0), LA=(40 - 20 * S(ph), 30, 0))
@clip("slump_t", 3.0, True)            # lonely: shoulders down, head down
def _sl(t): return P(torso=(-8, 0, 0), head=(-20 + 2 * S(2 * PI * t / 3.0), 0, 6 * S(2 * PI * t / 6.0)), RA=(4, 4, 0), LA=(4, 4, 0))
@clip("tired_t", 3.0, True)            # tired actor: slouched, arms hanging, slow sway
def _ti(t): return P(root=(0, 0, -0.05, 0, 0, 2 * S(2 * PI * t / 3.0)), torso=(-10, 3 * S(2 * PI * t / 3.0), 0), head=(-12, 6, 0), RA=(2, 2, 0), LA=(2, 2, 0))
@clip("facepalm_t", 2.0, True)         # hand over the face
def _fp(t): return P(torso=(-6, 0, 0), head=(-16 + 2 * S(2 * PI * 0.4 * t), 0, 0), RA=(128, -52, 0), LA=(6, 6, 0))
@clip("cut_t", 0.9)                    # "CUT!": arms swing out to an X, then drop
def _ct(t): return seq(t, [(0, P(RA=(20, 8, 0), LA=(20, 8, 0))), (0.18, P(RA=(110, -46, 0), LA=(110, -46, 0), head=(8, 0, 0), torso=(4, 0, 0))),
                           (0.5, P(RA=(104, -40, 0), LA=(104, -40, 0), head=(6, 0, 0))), (0.9, P(RA=(70, 60, 0), LA=(70, 60, 0), head=(4, 0, 0)))])
@clip("rant_t", 1.2, True)             # annoyed talking with both hands
def _rn(t):
    ph = 2 * PI * t / 1.2
    return P(torso=(0, 0, 6 * S(ph * 0.5)), head=(4 + 4 * S(ph * 2), 0, 8 * S(ph)), RA=(70 + 25 * S(ph), 20, 0), LA=(66 + 25 * S(ph + 2), 20, 0))
@clip("lookupt_t", 2.0, True)          # looking up in awe
def _lu(t): return P(torso=(8, 0, 0), head=(30 + 2 * S(2 * PI * 0.4 * t), 0, 4 * S(2 * PI * 0.25 * t)), RA=(16, 10, 0), LA=(16, 10, 0))
@clip("climb_t", 1.0, True)            # climbing a ladder
def _cl(t):
    ph = 2 * PI * t
    return P(torso=(-4, 0, 0), head=(14, 0, 0), RA=(150 + 22 * S(ph), -10, 0), LA=(150 - 22 * S(ph), -10, 0), RF=(0, 0.3, 0.5 + 0.45 * S(ph), 0), LF=(0, 0.3, 0.5 - 0.45 * S(ph), 0))
@clip("vote_t", 1.4, True)             # dropping a ballot into a box
def _vt(t):
    k = 0.5 + 0.5 * S(2 * PI * t / 1.4)
    return P(torso=(-6, 0, 0), head=(-16, 0, 0), RA=(60 + 30 * k, -6, 0), LA=(10, 8, 0))
@clip("keyhold_t", 2.0, True)          # holding a key out to the viewer
def _kh(t): return P(torso=(-4, 0, 0), head=(-2, 0, 0), RA=(84 + 3 * S(2 * PI * 0.5 * t), -10, 0), LA=(12, 8, 0))
@clip("sigh_t", 2.4)                   # big sigh: shoulders up, then drop
def _sg(t): return seq(t, [(0, P(torso=(2, 0, 0), head=(8, 0, 0))), (0.6, P(root=(0, 0, 0.12, 0, 0, 0), torso=(6, 0, 0), head=(14, 0, 0), RA=(16, 14, 0), LA=(16, 14, 0))),
                           (1.3, P(root=(0, 0, -0.08, 0, 0, 0), torso=(-10, 0, 0), head=(-18, 0, 0), RA=(2, 2, 0), LA=(2, 2, 0))), (2.4, P(torso=(-8, 0, 0), head=(-14, 0, 0)))])
@clip("hold_t", 2.0, True)             # holding a phone up in front of the face (the viewer)
def _ho(t): return P(torso=(-2, 0, 0), head=(-10, 0, 0), RA=(78, -30, 0), LA=(30, 10, 0))

# ---------------- helpers ----------------
def _ns(o):
    try: o.visible_shadow = False
    except Exception: pass
    return o
def _vis(objs, f, v):
    for o in objs: o.hide_render = not v; o.keyframe_insert("hide_render", frame=f)
def _bar(name, p0, p1, r, m, parent=None, kind="cyl"):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L_ = d.length
    o = obj(kind, name, tuple((p0 + p1) / 2), (r, r, L_ / 2), m, parent=parent)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o
def _gradmat(name, z0, z1, stops, emit=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = z0; mr.inputs["From Max"].default_value = z1; nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(mr.outputs["Result"], cr.inputs[0]); el = cr.color_ramp.elements
    el[0].position = stops[0][0]; el[0].color = (*stops[0][1], 1); el[1].position = stops[-1][0]; el[1].color = (*stops[-1][1], 1)
    for pos, col in stops[1:-1]: el.new(pos).color = (*col, 1)
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = emit
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m
def _own(rgb, emit=0.0, rough=0.6, name="m"):
    """a material of its own (keyable), not shared through mat()'s cache"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def _txt(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.06):
    o = text(name, body, loc, size, m, rot=rot, parent=parent, extrude=extrude); return o
def _key(m, f, emit=None, col=None):
    b = m.node_tree.nodes["Principled BSDF"]
    if emit is not None: b.inputs["Emission Strength"].default_value = emit; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    if col is not None:
        b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Base Color"].keyframe_insert("default_value", frame=f)
BUILDS_X = {}   # extra build kinds from later exts: kind -> fn(root empty, spec)
TAGS_T = {}     # grow tag -> root empty (scaled by shot "grow")
def _tag(name, root, objs, default=False):
    TAGS_T[name] = root; toggle(name, objs, default)

# ---------------- looks: mayor sash, cap ----------------
def _post_cast_t():
    for name, ch in CH.items():
        L = LOOKS[name]; parts = ch["parts"]; tor, ti = parts["Torso"], REST["Torso"].inverted(); head, hi = parts["Head"], REST["Head"].inverted()
        if L.get("sash"):
            sm_ = mat(tuple(L["sash"]), emit=0.25, rough=0.35, metal=0.3, name="sash_" + name)
            for yy in (0.55, -0.55):
                o = box(name + "_sash", -0.22, 0.22, yy - 0.04, yy + 0.04, 1.8, 4.3, sm_, parent=tor, pinv=ti); o.rotation_euler = (0, R(-38), 0)
                o.location = (0, yy, 3.05)
            obj("cyl", name + "_badge", (0.42, 0.6, 3.45), (0.2, 0.2, 0.04), mat((1.0, 0.75, 0.15), emit=0.6, metal=0.8, rough=0.25, name="badge_t"), rot=(90, 0, 0), parent=tor, pinv=ti)
        if L.get("keyprop"):   # big gold key in the right hand (toggle "<name>.key")
            pa, pi = parts["Right Arm"], REST["Right Arm"].inverted(); gd = mat((1.0, 0.75, 0.2), metal=1.0, rough=0.22, emit=0.35, name="keygold_t")
            ks = [obj("torus", name + "_keyr", (1.5, 0, 1.5), (0.5, 0.5, 0.7), gd, rot=(90, 0, 0), parent=pa, pinv=pi),
                  box(name + "_keys", 1.42, 1.58, -0.08, 0.08, -0.4, 1.05, gd, parent=pa, pinv=pi), box(name + "_keyt", 1.58, 1.92, -0.08, 0.08, -0.4, -0.15, gd, parent=pa, pinv=pi),
                  box(name + "_keyt2", 1.58, 1.85, -0.08, 0.08, 0.05, 0.28, gd, parent=pa, pinv=pi)]
            toggle(name + ".key", ks, False)
        if L.get("tophat"):   # mayor's top hat: crown + brim + band
            tm_ = mat(tuple(L["tophat"]), rough=0.45, name="tophat_" + name)
            _ns(obj("cyl", name + "_thc", (0, 0, 5.62), (0.56, 0.56, 0.52), tm_, parent=head, pinv=hi))   # no shadow: the brim cut a hard stripe down the face
            _ns(obj("cyl", name + "_thb", (0, 0, 5.12), (0.95, 0.95, 0.06), tm_, parent=head, pinv=hi))
            obj("cyl", name + "_thband", (0, 0, 5.38), (0.575, 0.575, 0.16), mat((1.0, 0.75, 0.2), metal=0.6, rough=0.3, name="thband_t"), parent=head, pinv=hi)
        if L.get("capback"):   # backwards cap
            cm = mat(tuple(L["capback"]), rough=0.6, name="capb_" + name)
            obj("sph", name + "_capbt", (0, 0.02, 5.08), (0.72, 0.74, 0.42), cm, parent=head, pinv=hi)
            box(name + "_capbb", -0.5, 0.5, -1.25, -0.4, 4.98, 5.08, cm, parent=head, pinv=hi)
        if L.get("shirtlogo"):   # big shirt graphic: a contrasting disc + star-ish cross
            lg = mat(tuple(L["shirtlogo"]), rough=0.5, name="logo_" + name)
            obj("cyl", name + "_logo", (0, 0.53, 3.1), (0.55, 0.55, 0.03), lg, rot=(90, 0, 0), parent=tor, pinv=ti)
            obj("cyl", name + "_logoi", (0, 0.555, 3.1), (0.3, 0.3, 0.03), mat((1, 1, 1), rough=0.5), rot=(90, 0, 0), parent=tor, pinv=ti)
        if L.get("cap"):
            cm = mat(tuple(L["cap"]), rough=0.6, name="cap_" + name)
            obj("sph", name + "_capt", (0, -0.02, 5.08), (0.72, 0.74, 0.42), cm, parent=head, pinv=hi)
            box(name + "_capb", -0.5, 0.5, 0.4, 1.25, 4.98, 5.08, cm, parent=head, pinv=hi)
    if L2:
        sh_ = mat((0.12, 0.1, 0.1), rough=0.5, name="shoe2_t"); bl_ = mat((0.15, 0.12, 0.1), rough=0.5, name="belt2_t")
        for name, ch in CH.items():
            parts = ch["parts"]
            for p_, (x0, x1) in (("Right Leg", (-0.04, 1.04)), ("Left Leg", (-1.04, 0.04))):
                box(name + "_shoe2", x0, x1, -0.56, 0.62, -0.02, 0.45, sh_, parent=parts[p_], pinv=REST[p_].inverted())
                box(name + "_sole2", x0, x1, -0.58, 0.66, -0.04, 0.08, mat((0.95, 0.95, 0.95), rough=0.6, name="sole2_t"), parent=parts[p_], pinv=REST[p_].inverted())
            box(name + "_belt2", -1.02, 1.02, -0.52, 0.52, 1.95, 2.2, bl_, parent=parts["Torso"], pinv=REST["Torso"].inverted())
            for o in parts["Head"].children:   # hair / hats: no cast shadow (the side hair cut a hard stripe down the face in sun close-ups)
                if o.name.startswith(name + "_h") or o.name.startswith(name + "_th") or o.name.startswith(name + "_cap"): _ns(o)
    _build_crowd(PLAN.get("crowd_n", 0)); _build_fx2()
    if "post_cast2" in EXT: EXT["post_cast2"]()
EXT["post_cast"] = _post_cast_t

# ---------------- the town ----------------
TW = dict(houses=[], lamps=[], domes={})
RAINBOW = [(0.95, 0.25, 0.25), (1.0, 0.6, 0.15), (1.0, 0.88, 0.2), (0.35, 0.8, 0.35), (0.25, 0.6, 1.0), (0.55, 0.35, 0.95), (0.95, 0.45, 0.75), (0.2, 0.8, 0.8)]
PASTEL = [(0.62, 0.74, 0.92), (0.95, 0.85, 0.55), (0.92, 0.62, 0.62), (0.62, 0.86, 0.68), (0.82, 0.7, 0.94), (0.95, 0.74, 0.52)]
def _house_t(k, X, Y, face, col, opt):
    """a house centred at (X, Y); face = -1: front faces -Y (north row), +1 faces +Y"""
    W, D, H = 12.0, 10.0, 8.6; fy = Y + face * D / 2
    wall = _own(col, rough=0.8, name="hwall_t%d" % k); win = _own((1.0, 0.76, 0.42), emit=0.0, rough=0.4, name="hwin_t%d" % k)
    win.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.06, 0.1, 1)
    trim = mat((0.95, 0.95, 0.92), rough=0.7, name="trim_t"); roof = mat(opt.get("roofc", [(0.55, 0.2, 0.18), (0.25, 0.3, 0.45), (0.35, 0.22, 0.15)][k % 3]), rough=0.7)
    s2 = D / (2 * math.sqrt(2)) * 1.14
    if k in opt.get("facades", []):   # film-set house: the front wall stands alone on struts; the rest of the house is tag "hbody<k>" (grows back in z)
        box("hbf_t", X - W / 2, X + W / 2, min(fy, fy - face * 0.35), max(fy, fy - face * 0.35), 0, H, wall)
        be = empty("hbody_t%d" % k, (X, Y, 0)); bo = [box("hb_t", -W / 2, W / 2, -D / 2, D / 2, 0, H - 0.02, wall, parent=be),
                                                      obj("cube", "hroof_t", (0, 0, H), (W / 2 + 0.6, s2, s2), roof, rot=(45, 0, 0), parent=be),
                                                      box("hchim_t", 3, 4.6, -1, 1, H, H + 4.6, mat((0.6, 0.25, 0.2)), parent=be)]
        _tag("hbody%d" % k, be, bo, True)
        wd = mat((0.66, 0.5, 0.32), rough=0.8, name="strut_t"); st = []
        for sx in (-4.8, 0.0, 4.8):
            st.append(_bar("hstrut_t", (X + sx, fy - face * 0.4, H - 0.6), (X + sx, fy - face * 6.5, 0.05), 0.2, wd))
            st.append(_bar("hstrutv_t", (X + sx, fy - face * 0.45, 0.0), (X + sx, fy - face * 0.45, H - 0.2), 0.16, wd))
            st.append(obj("sph", "hsand_t", (X + sx, fy - face * 6.6, 0.35), (0.7, 0.5, 0.35), mat((0.6, 0.55, 0.4), rough=0.95)))
        st.append(_bar("hstruth_t", (X - 5.4, fy - face * 0.45, 3.2), (X + 5.4, fy - face * 0.45, 3.2), 0.14, wd))
        toggle("struts", st, False)
    else:
        box("hb_t", X - W / 2, X + W / 2, Y - D / 2, Y + D / 2, 0, H, wall)
        obj("cube", "hroof_t", (X, Y, H), (W / 2 + 0.6, s2, s2), roof, rot=(45, 0, 0))
        box("hchim_t", X + 3, X + 4.6, Y - 1, Y + 1, H, H + 4.6, mat((0.6, 0.25, 0.2)))
    dm = mat((0.45, 0.26, 0.14), rough=0.6, name="door_t")
    hg = empty("hdoorhg_t%d" % k, (X - 1.3, fy + face * 0.05, 0))
    box("hdoor_t", 0, 2.6, -0.12, 0.12, 0, 6.0, dm, parent=hg)
    obj("sph", "hknob_t", (2.2, face * 0.2, 3.0), (0.16,) * 3, mat((0.95, 0.75, 0.3), metal=1, rough=0.3), parent=hg)
    box("hdoorfr_t", X - 1.6, X + 1.6, fy - 0.1, fy + 0.1, 0, 6.3, trim)
    box("hdoorin_t", X - 1.3, X + 1.3, fy - 0.15 * face - 0.05, fy - 0.15 * face + 0.05, 0, 6.0, mat((1.0, 0.75, 0.4), emit=2.5, name="doorlight_t"))
    for wx in (-3.6, 3.6):
        box("hwin_t", X + wx - 1.3, X + wx + 1.3, fy - 0.12, fy + 0.12, 3.0, 6.0, win)
        box("hwfr_t", X + wx - 1.55, X + wx + 1.55, fy - 0.07, fy + 0.07, 2.75, 6.25, trim)
        box("hwx_t", X + wx - 0.07, X + wx + 0.07, fy - 0.16, fy + 0.16, 3.0, 6.0, trim); box("hwy_t", X + wx - 1.3, X + wx + 1.3, fy - 0.16, fy + 0.16, 4.43, 4.57, trim)
    # name plate over the door: board (keyable glow) + the name (toggle "name<k>", grow tag "name<k>")
    pm = _own((0.95, 0.8, 0.42), emit=0.0, rough=0.35, name="plate_t%d" % k)
    box("hplate_t", X - 1.6, X + 1.6, fy + face * 0.16 - 0.06, fy + face * 0.16 + 0.06, 6.45, 7.35, pm)
    box("hplatefr_t", X - 1.72, X + 1.72, fy + face * 0.1 - 0.05, fy + face * 0.1 + 0.05, 6.35, 7.45, mat((0.78, 0.55, 0.15), metal=0.7, rough=0.3, name="platefr_t"))
    nm_ = opt.get("names", {}).get(str(k))
    rec = dict(k=k, X=X, Y=Y, face=face, fy=fy, wall=wall, win=win, plate=pm, door=hg, col=col)
    if nm_:
        e = empty("hname_t%d" % k, (X, fy + face * 0.24, 6.9))
        t = _txt("hnametx_t%d" % k, nm_, (0, 0, 0), 0.5 if len(nm_) < 9 else 0.36, mat((0.08, 0.05, 0.03), rough=0.5, name="nameink_t"), rot=(90, 0, 180 if face > 0 else 0), parent=e, extrude=0.03)
        _tag("name%d" % k, e, [t], False); rec["name"] = e
    # porch light, mailbox (with the name on it when named)
    pb = _own((1.0, 0.8, 0.45), emit=0.0, name="porchb_t%d" % k); obj("sph", "hporchb_t", (X + 2.3, fy + face * 0.35, 6.2), (0.26,) * 3, pb)
    pl = light("POINT", "hporchl_t%d" % k, (X + 2.3, fy + face * 1.6, 6.0), 0, (1.0, 0.75, 0.42), size=0.4, dist=22); pl.data.use_shadow = False
    rec.update(porchb=pb, porchl=pl)
    my = fy + face * 6.5; mx_ = X + 4.2
    obj("cyl", "hmpost_t", (mx_, my, 1.4), (0.14, 0.14, 1.4), mat((0.4, 0.28, 0.16)))
    mbm = mat((0.2, 0.35, 0.75) if k % 2 else (0.75, 0.2, 0.2), rough=0.4)
    box("hmbox_t", mx_ - 0.5, mx_ + 0.5, my - 0.8, my + 0.8, 2.8, 3.7, mbm); obj("cyl", "hmtop_t", (mx_, my, 3.7), (0.5, 0.5, 0.8), mbm, rot=(90, 0, 0))
    box("hmflag_t", mx_ + 0.5, mx_ + 0.6, my - 0.2, my + 0.1, 3.5, 4.4, mat((0.95, 0.15, 0.1)))
    if nm_ and opt.get("mailnames", 1):
        e2 = empty("hmname_t%d" % k, (mx_ - 0.56, my, 3.25))
        t2 = _txt("hmnametx_t%d" % k, nm_, (0, 0, 0), 0.28 if len(nm_) < 6 else 0.2, mat((1, 1, 1), rough=0.5), rot=(90, 0, -90), parent=e2, extrude=0.02)
        _tag("mail%d" % k, e2, [t2], False)
    # path + yard
    box("hpath_t", X - 1.2, X + 1.2, min(fy, fy + face * 10.5), max(fy, fy + face * 10.5), 0, 0.06, mat((0.7, 0.66, 0.6), rough=0.9))
    for bx in (-5.0, 5.0): obj("ico", "hbush_t", (X + bx, fy + face * 1.4, 0.7), (1.2, 0.9, 1.0), mat((0.16, 0.45, 0.2), rough=0.85))
    # rooftop pool (grow tag "pools", built per house when opt pools lists it)
    if k in opt.get("pools", []):
        pe = empty("hpool_t%d" % k, (X, Y, H + s2 * 1.41 - 0.2)); pr = []
        pr.append(box("hpoolw_t", -3.6, 3.6, -2.2, 2.2, 0, 1.6, mat((0.95, 0.95, 0.97), rough=0.4), parent=pe))
        pr.append(box("hpoolwa_t", -3.3, 3.3, -1.9, 1.9, 1.0, 1.65, mat((0.15, 0.6, 1.0), emit=1.6, rough=0.05, name="poolwater_t"), parent=pe))
        for sx in (-3.7, 3.7): pr.append(box("hpoolleg_t", sx - 0.15, sx + 0.15, -0.15, 0.15, -1.6, 0.0, trim, parent=pe))
        pr.append(obj("torus", "hpoolring_t", (2.0, 0.6, 1.75), (0.6, 0.6, 0.6), mat((1.0, 0.35, 0.3), rough=0.4), parent=pe))
        rec["pool"] = pe; TW.setdefault("pools", []).append((pe, pr))
    TW["houses"].append(rec)
def _lamp_t(x, y, side):
    pole = mat((0.16, 0.17, 0.2), metal=0.6, rough=0.4, name="lpole_t")
    obj("cyl", "lpole_t", (x, y, 5.2), (0.17, 0.17, 5.2), pole)
    box("larm_t", x - 0.12, x + 0.12, min(y, y - side * 1.6), max(y, y - side * 1.6), 10.2, 10.45, pole)
    bm_ = _own((1.0, 0.82, 0.5), emit=0.0, rough=0.3, name="bulb_t%d" % len(TW["lamps"]))
    bm_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.33, 0.3, 1)
    bo_ = obj("sph", "lbulb_t", (x, y - side * 1.5, 10.0), (0.42, 0.42, 0.34), bm_)
    box("lshade_t", x - 0.55, x + 0.55, y - side * 1.5 - 0.55, y - side * 1.5 + 0.55, 10.25, 10.4, pole)
    lo = light("POINT", "llamp_t", (x, y - side * 1.5, 9.4), 0, (1.0, 0.78, 0.45), size=0.6, dist=34); lo.data.use_shadow = False
    pm_ = _own((1.0, 0.75, 0.4), emit=0.0, rough=0.9, name="lpoolm_t%d" % len(TW["lamps"])); FIXP = PLAN.get("lampfix")   # 213t+: lamp ground pools fade out when the lamp is off (212t rendered with the old opaque pools)
    if FIXP:
        pm_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.0
        try: pm_.surface_render_method = "BLENDED"
        except Exception: pm_.blend_method = "BLEND"
    pool = _ns(obj("cyl", "lpool_t", (x, y - side * 1.5, 0.07), (4.5, 4.5, 0.01), pm_))
    TW["lamps"].append(dict(x=x, y=y, b=bm_, l=lo, pool=pool.active_material, bo=bo_))
def _board_t(name, spec, ox, oy):
    """billboard / sign: {"p": [x, y], "yaw": deg, "lines": [[text, size, [r,g,b], emit], ...], "w", "h", "z", "post": 1, "bg": [r,g,b], "ground": 1, "grow": "s"|"z"}"""
    x, y = spec["p"]; yaw = spec.get("yaw", 0); e = empty("board_t_" + name, (ox + x, oy + y, spec.get("z", 0.0))); e.rotation_euler = (0, 0, R(yaw)); objs = []
    if spec.get("ground"):   # flat glowing letters on the ground, reading toward +Y in the board frame
        zz = 0.08
        for k, ln in enumerate(spec["lines"]):
            tx, sz, col, em = ln[0], ln[1], ln[2], ln[3] if len(ln) > 3 else 6.0; dy = ln[4] if len(ln) > 4 else -k * sz * 1.1; ex = ln[5] if len(ln) > 5 else 0.04
            o = _txt("bground_t_%s%d" % (name, k), tx, (0, dy, zz + ex), sz, mat(tuple(col), emit=em, rough=0.35, name="gtext_t_%s%d" % (name, k)), rot=(0, 0, 0), parent=e, extrude=ex)
            objs.append(o if ex > 0.1 else _ns(o))
            if ex > 0.1 and spec.get("outline"):   # dark offset copy = drop shadow / outline for the giant letters
                o2 = _txt("bgroundo_t_%s%d" % (name, k), tx, (0.25, dy - 0.3, 0.05), sz, mat((0.06, 0.05, 0.1), rough=0.6, name="gtexto_t"), rot=(0, 0, 0), parent=e, extrude=0.04)
                o2.data.offset = spec["outline"]; objs.append(o2)
        if spec.get("glow"):
            gl = light("POINT", "bgroundl_t_" + name, (0, -spec.get("gy", 2.0), 3.0), spec["glow"], tuple(spec["lines"][0][2]), size=2.0, dist=40, parent=e); gl.data.use_shadow = False; objs.append(gl)
    else:
        w, h, z0 = spec.get("w", 10), spec.get("h", 5), spec.get("bz", 6.0); bg = mat(tuple(spec.get("bg", (0.08, 0.1, 0.2))), emit=spec.get("bge", 0.3), rough=0.5)
        objs.append(box("bboard_t", -w / 2, w / 2, -0.3, 0.3, z0, z0 + h, bg, parent=e))
        fr = mat(tuple(spec.get("fr", (0.95, 0.75, 0.15))), emit=spec.get("fre", 1.5), rough=0.3, name="bframe_t")
        for (a0, a1, b0, b1) in ((-w / 2 - 0.3, w / 2 + 0.3, z0 - 0.3, z0), (-w / 2 - 0.3, w / 2 + 0.3, z0 + h, z0 + h + 0.3), (-w / 2 - 0.3, -w / 2, z0, z0 + h), (w / 2, w / 2 + 0.3, z0, z0 + h)):
            objs.append(box("bfr_t", a0, a1, -0.35, 0.35, b0, b1, fr, parent=e))
        if spec.get("post", 1):
            for sx in (-w / 3, w / 3): objs.append(box("bpost_t", sx - 0.25, sx + 0.25, -0.25, 0.25, 0, z0, mat((0.3, 0.3, 0.33), metal=0.5), parent=e))
        n = len(spec["lines"]); tot = sum(ln[1] * 1.15 for ln in spec["lines"]); zc = z0 + h / 2 + tot / 2
        for k, ln in enumerate(spec["lines"]):
            tx, sz, col, em = ln[0], ln[1], ln[2], ln[3] if len(ln) > 3 else 4.0; zc -= sz * 1.15 / 2
            objs.append(_txt("btx_t_%s%d" % (name, k), tx, (0, -0.36, zc), sz, mat(tuple(col), emit=em, rough=0.4, name="btxm_t_%s%d" % (name, k)), rot=(90, 0, 0), parent=e, extrude=0.08))
            if spec.get("back", 1): objs.append(_txt("btxb_t_%s%d" % (name, k), tx, (0, 0.36, zc), sz, mat(tuple(col), emit=em, rough=0.4, name="btxm_t_%s%d" % (name, k)), rot=(90, 0, 180), parent=e, extrude=0.08))
            zc -= sz * 1.15 / 2
        if spec.get("glow"):
            gl = light("POINT", "bglow_t_" + name, (0, -4.0, z0 + h / 2), spec["glow"], tuple(spec["lines"][0][2]), size=2.0, dist=30, parent=e); gl.data.use_shadow = False; objs.append(gl)
    _tag("board." + name, e, [o for o in tree(e) if o is not e], spec.get("on", False))
    return e
def _grp(tag, X, Y, yaw=0, z=0.0, default=False):
    e = empty("grp_t_" + tag, (X, Y, z)); e.rotation_euler = (0, 0, R(yaw)); return e
def _fin(tag, e, default=False): _tag(tag, e, [o for o in tree(e) if o is not e], default)
def B(e, name, *a, **k): return box(name, *a, parent=e, **k)
def O(e, kind, name, loc, scale, m, rot=(0, 0, 0)): return obj(kind, name, loc, scale, m, rot, parent=e)
# ---- builds (local coords: origin at the base centre, front faces -Y) ----
def _coaster(e):
    red = mat((0.92, 0.12, 0.12), rough=0.35, name="coasterred_t"); wh = mat((0.95, 0.95, 0.95), rough=0.4); yl = mat((1.0, 0.8, 0.1), rough=0.4)
    path = [(-30, 1.2), (-26, 2.0), (-14, 20.0), (-11, 21.0), (-8, 19.0), (2, 1.6), (6, 1.2)]
    for sy in (-0.9, 0.9):
        for (x0, z0), (x1, z1) in zip(path, path[1:]): _bar("cst_t", (x0, sy, z0), (x1, sy, z1), 0.22, red, parent=e)
        _bar("cst_t", (22, sy, 1.2), (34, sy, 1.2), 0.22, red, parent=e)
    for sy in (-0.9, 0.9):
        pts = [(14 + 8.0 * math.sin(2 * PI * k / 28), sy + 1.6 * k / 28 * (1 if sy > 0 else 1), 9.2 - 8.0 * math.cos(2 * PI * k / 28)) for k in range(29)]
        for p0, p1 in zip(pts, pts[1:]): _bar("cloop_t", p0, p1, 0.24, red, parent=e)
        _bar("cst_t", (6, sy, 1.2), (14, sy, 1.2), 0.22, red, parent=e); _bar("cst_t", (14, sy + 1.6, 1.2), (22, sy, 1.2), 0.22, red, parent=e)
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        for q in (0.25, 0.75):
            x, z = x0 + (x1 - x0) * q, z0 + (z1 - z0) * q
            if z > 3: _bar("csup_t", (x, 0, 0), (x, 0, z - 0.2), 0.3, wh, parent=e)
    for x in (8, 20): _bar("csup_t", (x, 0, 0), (x, 0, 4.2), 0.35, wh, parent=e)
    cart = empty("ccart_t", (-12.5, 0, 21.6), parent=e); cart.rotation_euler = (0, R(-14), 0)
    box("ccartb_t", -2.0, 2.0, -1.3, 1.3, 0, 1.6, yl, parent=cart); box("ccartf_t", 1.6, 2.3, -1.3, 1.3, 0, 2.2, red, parent=cart)
    for sy in (-0.7, 0.7): obj("sph", "ccarth_t", (-0.6, sy, 1.9), (0.4,) * 3, mat((0.96, 0.78, 0.22)), parent=cart)
    for k in range(12):
        a = 2 * PI * k / 12; obj("sph", "cbulb_t", (14 + 8.0 * math.cos(a), -0.6, 9.2 + 8.0 * math.sin(a)), (0.3,) * 3, mat((1, 0.9, 0.5), emit=8, name="cbulbm_t"), parent=e)
def _statue(e):
    g = mat((1.0, 0.72, 0.18), emit=0.25, rough=0.25, metal=1.0, name="gold_t"); st = mat((0.75, 0.75, 0.78), rough=0.8)
    B(e, "sped_t", -3.5, 3.5, -3.5, 3.5, 0, 3.0, st); B(e, "sped2_t", -2.8, 2.8, -2.8, 2.8, 3.0, 3.6, st)
    k = 3.2; z0 = 3.6
    B(e, "sleg_t", -1.0 * k, -0.02 * k, -0.5 * k, 0.5 * k, z0, z0 + 2.0 * k, g); B(e, "sleg2_t", 0.02 * k, 1.0 * k, -0.5 * k, 0.5 * k, z0, z0 + 2.0 * k, g)
    B(e, "stor_t", -1.0 * k, 1.0 * k, -0.5 * k, 0.5 * k, z0 + 2.0 * k, z0 + 4.0 * k, g)
    B(e, "sarmL_t", -2.0 * k, -1.0 * k, -0.5 * k, 0.5 * k, z0 + 2.0 * k, z0 + 4.0 * k, g)
    a = empty("sarmR_t", (1.5 * k, 0, z0 + 3.6 * k), parent=e); a.rotation_euler = (0, R(-150), 0); box("sarmRb_t", -0.5 * k, 0.5 * k, -0.5 * k, 0.5 * k, -2.0 * k, 0.0, g, parent=a)
    O(e, "cyl", "shead_t", (0, 0, z0 + 4.6 * k), (0.62 * k, 0.62 * k, 0.6 * k), g)
    B(e, "shair_t", -0.68 * k, 0.68 * k, -0.7 * k, 0.4 * k, z0 + 5.0 * k, z0 + 5.4 * k, g)
    for sx in (-0.17, 0.17): O(e, "sph", "seye_t", (sx * k, -0.6 * k, z0 + 4.7 * k), (0.06 * k, 0.03 * k, 0.1 * k), mat((0.3, 0.2, 0.05), metal=1, rough=0.3))
    _bar("smouth_t", (-0.15 * k, -0.6 * k, z0 + 4.35 * k), (0.15 * k, -0.6 * k, z0 + 4.35 * k), 0.025 * k, mat((0.3, 0.2, 0.05), metal=1, rough=0.3), parent=e)
    light("POINT", "sglow_t", (0, -8, 6), 150, (1.0, 0.8, 0.45), size=2, dist=40, parent=e).data.use_shadow = False
def _gym(e):
    w = mat((0.3, 0.36, 0.5), rough=0.7); dk = mat((0.12, 0.12, 0.14), rough=0.5, metal=0.4); wn = mat((1.0, 0.82, 0.5), emit=2.2)
    B(e, "gymb_t", -12, 12, -8, 8, 0, 11, w); B(e, "gymr_t", -12.5, 12.5, -8.5, 8.5, 11, 11.8, dk)
    for x in (-8, -3, 3, 8): B(e, "gymw_t", x - 1.8, x + 1.8, -8.15, -7.9, 2.5, 8.0, wn)
    B(e, "gymd_t", -1.8, 1.8, -8.2, -7.9, 0, 6, mat((0.85, 0.85, 0.9), metal=0.6, rough=0.3))
    _bar("gymbar_t", (-9, 0, 14.5), (9, 0, 14.5), 0.45, dk, parent=e)
    for sx in (-1, 1):
        for d_ in (0, 1.4): O(e, "cyl", "gymplate_t", (sx * (6.5 + d_), 0, 14.5), (3.4 - d_ * 0.6, 3.4 - d_ * 0.6, 0.5), mat((0.9, 0.15, 0.12), rough=0.4), rot=(0, 90, 0))
        _bar("gympost_t", (sx * 3.0, 0, 11.8), (sx * 3.0, 0, 14.2), 0.3, dk, parent=e)
    _txt("gymtx_t", "GYM", (0, -8.6, 9.2), 3.4, mat((1.0, 0.2, 0.15), emit=2.5 if PLAN.get("lampfix") else 6, name="gymtx_t"), parent=e, extrude=0.25)
    light("POINT", "gymglow_t", (0, -14, 7), 500 if PLAN.get("lampfix") else 1600, (1.0, 0.45, 0.3), size=2, dist=40, parent=e).data.use_shadow = False
def _city(e):
    rr = random.Random(5)
    cols = [(0.18, 0.22, 0.36), (0.22, 0.2, 0.32), (0.16, 0.26, 0.34), (0.26, 0.26, 0.34)]
    wl = mat((1.0, 0.82, 0.45), emit=3.0, name="citywin_t"); wb = mat((0.55, 0.8, 1.0), emit=2.5, name="citywin2_t")
    for k in range(34):
        x = -230 + k * 14 + rr.uniform(-4, 4); y = rr.uniform(0, 60); h = rr.uniform(35, 110); w = rr.uniform(9, 14)
        B(e, "ctow_t", x - w / 2, x + w / 2, y - w / 2, y + w / 2, 0, h, mat(cols[k % 4], rough=0.6))
        m_ = wl if k % 3 else wb
        for z in range(8, int(h) - 4, 7):
            B(e, "cwin_t", x - w / 2 + 1.2, x + w / 2 - 1.2, y - w / 2 - 0.15, y - w / 2 + 0.1, z, z + 2.2, m_)
        if k % 5 == 0: O(e, "sph", "cred_t", (x, y, h + 1.0), (0.6,) * 3, mat((1, 0.1, 0.05), emit=8, name="cityred_t"))
def _streetsign(e, names):
    p = mat((0.25, 0.27, 0.3), metal=0.6, rough=0.4)
    O(e, "cyl", "ssp_t", (0, 0, 5.0), (0.18, 0.18, 5.0), p)
    for k, nm_ in enumerate(names):
        z = 9.6 - k * 1.5; yaw = 0 if k % 2 == 0 else 90; s_ = empty("ssb_t%d" % k, (0, 0, z), parent=e); s_.rotation_euler = (0, 0, R(yaw))
        box("ssboard_t", -3.6, 3.6, -0.08, 0.08, -0.55, 0.55, mat((0.08, 0.5, 0.2), rough=0.4, name="ssgreen_t"), parent=s_)
        for sy in (-1, 1): _txt("sstx_t", nm_, (0, sy * 0.1, 0), 0.62, mat((1, 1, 1), emit=1.2, rough=0.4, name="sstxm_t"), rot=(90, 0, 0 if sy < 0 else 180), parent=s_, extrude=0.02)
def _hall(e):
    st = mat((0.92, 0.9, 0.84), rough=0.7); rf = mat((0.35, 0.4, 0.5), rough=0.6); gd = mat((1.0, 0.75, 0.2), metal=1, rough=0.3, emit=0.3, name="hallgold_t")
    B(e, "hallb_t", -14, 14, -7, 7, 1.6, 14, st)
    for k in range(4): B(e, "hallstep_t", -10 - 0.6 * k, 10 + 0.6 * k, -9 - 0.8 * k, -7, 0, 1.6 - 0.4 * k, st)
    for x in (-8, -4, 4, 8): O(e, "cyl", "hallcol_t", (x, -8.0, 7.8), (0.75, 0.75, 6.2), st)
    for k_, (hw, z0, z1) in enumerate(((11.0, 14.0, 15.4), (7.5, 15.4, 16.6), (4.0, 16.6, 17.6))): B(e, "hallped_t", -hw, hw, -8.6, -6.0, z0, z1, rf)
    B(e, "hallroof_t", -14.5, 14.5, -9, 7.5, 14, 14.8, rf)
    B(e, "halld_t", -2.2, 2.2, -7.15, -6.9, 1.6, 8.6, mat((0.45, 0.25, 0.12)))
    for x in (-11, 11):
        for z in (4, 9): B(e, "hallw_t", x - 1.2, x + 1.2, -7.15, -6.9, z, z + 3, mat((1.0, 0.8, 0.5), emit=0.0, name="hallwin_t"))
    B(e, "halltw_t", -3.2, 3.2, -3.2, 3.2, 14.8, 25, st); O(e, "cone", "halltop_t", (0, 0, 27.4), (4.4, 4.4, 2.6), rf)
    for sx in (-3.25, 3.25): B(e, "hallarch_t", sx - 0.1, sx + 0.1, -2, 2, 18.5, 23.5, mat((0.08, 0.08, 0.1)))
    B(e, "hallarch2_t", -2, 2, -3.3, -3.1, 18.5, 23.5, mat((0.08, 0.08, 0.1)))
    bp = empty("bellpiv_t", (0, 0, 23.2), parent=e); TW["bell"] = bp
    obj("cone", "bell_t", (0, 0, -1.6), (1.6, 1.6, 1.6), gd, rot=(180, 0, 0), parent=bp); obj("sph", "bellc_t", (0, 0, -3.2), (0.4,) * 3, gd, parent=bp)
    TW["rope"] = _bar("bellrope_t", (0.6, -8.6, 4.2), (0.6, -8.6, 14.0), 0.1, mat((0.8, 0.65, 0.4), rough=0.9), parent=e)
    _txt("halltx_t", "TOWN HALL", (0, -7.8, 12.2), 1.5, mat((0.1, 0.12, 0.2), rough=0.5), parent=e, extrude=0.08)
def _fire(e):
    rd = mat((0.82, 0.1, 0.08), rough=0.5); wt = mat((0.95, 0.95, 0.92), rough=0.6)
    B(e, "fireb_t", -11, 11, -7, 7, 0, 12, rd); B(e, "firer_t", -11.5, 11.5, -7.5, 7.5, 12, 12.8, wt)
    for x in (-5.5, 5.5): B(e, "fireg_t", x - 4.2, x + 4.2, -7.15, -6.9, 0, 7.5, wt)
    for x in (-5.5, 5.5):
        for z in (1.6, 3.4, 5.2): B(e, "firegl_t", x - 4.2, x + 4.2, -7.25, -7.1, z, z + 0.15, mat((0.6, 0.6, 0.62)))
    _txt("firetx_t", "FIRE STATION", (0, -7.3, 9.8), 1.5, wt, parent=e, extrude=0.08)
    O(e, "sph", "firesir_t", (0, -6, 13.4), (0.6,) * 3, mat((1, 0.15, 0.05), emit=6, name="siren_t"))
def _school(e):
    br = mat((0.72, 0.4, 0.28), rough=0.85); wn = mat((0.95, 0.85, 0.5), emit=0.0, name="schwin_t"); tr = mat((0.95, 0.92, 0.85), rough=0.7)
    B(e, "schb_t", -16, 16, -7, 7, 0, 12, br); B(e, "schr_t", -16.5, 16.5, -7.5, 7.5, 12, 12.8, mat((0.25, 0.25, 0.3)))
    for z in (2.5, 7.2):
        for x in range(-13, 14, 4):
            if abs(x) < 3 and z < 5: continue
            B(e, "schw_t", x - 1.2, x + 1.2, -7.15, -6.9, z, z + 2.8, wn)
    B(e, "schd_t", -2, 2, -7.15, -6.9, 0, 5.5, mat((0.3, 0.5, 0.85)))
    _txt("schtx_t", "SCHOOL", (0, -7.3, 10.6), 1.6, tr, parent=e, extrude=0.08)
    O(e, "cyl", "schflag_t", (18, -6, 9), (0.15, 0.15, 9), mat((0.8, 0.8, 0.82), metal=0.8)); B(e, "schflg_t", 18.1, 22.5, -6.05, -5.95, 15.3, 17.8, mat((0.2, 0.45, 0.95)))
def _waterpark(e):
    wa = mat((0.2, 0.7, 1.0), emit=0.9, rough=0.05, name="wpwater_t"); cols = [(0.95, 0.3, 0.2), (1.0, 0.8, 0.15), (0.3, 0.8, 0.4)]
    B(e, "wppool_t", -14, 14, -10, 6, 0, 0.8, mat((0.95, 0.95, 0.97))); B(e, "wpwat_t", -13.2, 13.2, -9.2, 5.2, 0.7, 0.85, wa)
    B(e, "wptower_t", -3, 3, 3, 9, 0, 18, mat((0.95, 0.75, 0.3), rough=0.6)); B(e, "wptop_t", -3.6, 3.6, 2.4, 9.6, 18, 18.6, mat((0.9, 0.2, 0.2)))
    for k in range(3):
        c = mat(cols[k], rough=0.3, name="wpslide_t%d" % k); r0 = 6 + 2.5 * k; pts = []
        for j in range(25):
            a = R(-90 + 40 * k + j * 22); z = 17.5 - j * 0.68 - 0.6 * k; pts.append((r0 * math.cos(a) * (0.6 + 0.4 * j / 24), 6 + r0 * math.sin(a) * (0.6 + 0.4 * j / 24), max(1.2, z)))
        for p0, p1 in zip(pts, pts[1:]): _bar("wps_t", p0, p1, 0.85, c, parent=e)
    for k in range(5): O(e, "torus", "wpring_t", (-9 + k * 4.5, -4 + (k % 2) * 3, 0.95), (1.0, 1.0, 1.0), mat(cols[k % 3], rough=0.4))
    _txt("wptx_t", "WATER PARK", (0, 2.9, 15.5), 1.3, mat((1, 1, 1), emit=1.5, name="wptxm_t"), parent=e, extrude=0.08)
def _pizza(e):
    w = mat((0.95, 0.9, 0.8), rough=0.7); aw = mat((0.85, 0.12, 0.1), rough=0.6)
    B(e, "pzb_t", -9, 9, -7, 7, 0, 9, w); B(e, "pzr_t", -9.4, 9.4, -7.4, 7.4, 9, 9.6, aw)
    for k in range(9): B(e, "pzaw_t", -9 + k * 2, -8 + k * 2, -8.6, -7.0, 6.2, 7.0, aw if k % 2 == 0 else w)
    B(e, "pzw_t", -7, -1.5, -7.15, -6.9, 1.5, 5.6, mat((1.0, 0.8, 0.45), emit=2.0)); B(e, "pzd_t", 1.5, 4.5, -7.15, -6.9, 0, 5.6, mat((0.45, 0.25, 0.12)))
    pz = empty("pzsign_t", (0, -2, 15.5), parent=e); pz.rotation_euler = (R(-90), 0, 0)
    obj("cyl", "pzcrust_t", (0, 0, 0), (5.2, 5.2, 0.5), mat((0.85, 0.55, 0.2), rough=0.6), parent=pz)
    obj("cyl", "pzcheese_t", (0, 0, -0.32), (4.6, 4.6, 0.3), mat((1.0, 0.82, 0.25), emit=0.5, rough=0.5), parent=pz)
    for k in range(7):
        a = 2 * PI * k / 7; rr_ = 2.6 if k else 0.0
        obj("cyl", "pzpep_t", (rr_ * math.cos(a), rr_ * math.sin(a), -0.6), (0.8, 0.8, 0.12), mat((0.75, 0.1, 0.08), rough=0.5), parent=pz)
    B(e, "pzpole_t", -0.3, 0.3, -2.3, -1.7, 9.6, 10.6, mat((0.3, 0.3, 0.33)))
    _txt("pztx_t", "PIZZA", (0, -7.5, 7.8), 1.6, mat((1, 1, 1), emit=2, name="pztxm_t"), parent=e, extrude=0.1)
def _party(e, span):
    cols = RAINBOW; x0, x1 = span
    for row, y in enumerate((-9.0, 9.0)):
        for k in range(int((x1 - x0) / 1.6)):
            x = x0 + k * 1.6; sag = 1.6 * math.sin(PI * ((x - x0) % 20) / 20)
            _ns(O(e, "sph", "pbulb_t", (x, y, 9.6 - sag), (0.26,) * 3, mat(cols[k % len(cols)], emit=7, name="pbulbm_t%d" % (k % len(cols)))))
        for x in range(int(x0), int(x1) + 1, 20): O(e, "cyl", "ppole_t", (x, y, 5.0), (0.15, 0.15, 5.0), mat((0.3, 0.3, 0.33)))
    rr = random.Random(3)
    for k in range(26):
        x = rr.uniform(x0, x1); y = rr.choice((-1, 1)) * rr.uniform(7, 12); z = rr.uniform(9, 14); c = cols[k % len(cols)]
        O(e, "sph", "pball_t", (x, y, z), (0.9, 0.9, 1.1), mat(c, rough=0.25, emit=0.3, name="pballm_t%d" % (k % len(cols))))
        _bar("pstring_t", (x, y, z - 1.1), (x + rr.uniform(-0.5, 0.5), y, z - 4.0), 0.03, mat((0.95, 0.95, 0.95)), parent=e)
    ban = empty("pban_t", (0, 0, 11.0), parent=e)
    box("pbanb_t", -12, 12, -0.1, 0.1, -1.4, 1.4, mat((0.95, 0.2, 0.5), rough=0.5), parent=ban)
    for sy in (-1, 1): _txt("pbantx_t", "BLOCK PARTY!", (0, sy * 0.15, 0), 1.6, mat((1, 1, 1), emit=1.5, name="pbantxm_t"), rot=(90, 0, 0 if sy < 0 else 180), parent=ban, extrude=0.03)
    for sx in (-12, 12): _bar("pbanp_t", (sx, 0, 0), (sx, 0, 12.4), 0.2, mat((0.3, 0.3, 0.33)), parent=e)
def _vote(e):
    bx = mat((0.95, 0.95, 0.97), rough=0.4); bl = mat((0.15, 0.3, 0.8), rough=0.4)
    B(e, "vtable_t", -3, 3, -1.5, 1.5, 2.6, 3.0, mat((0.6, 0.4, 0.22)))
    for sx in (-2.6, 2.6): B(e, "vleg_t", sx - 0.15, sx + 0.15, -0.15, 0.15, 0, 2.6, mat((0.6, 0.4, 0.22)))
    B(e, "vbox_t", -1.4, 1.4, -1.2, 1.2, 3.0, 5.6, bx); B(e, "vslot_t", -0.8, 0.8, -0.15, 0.15, 5.6, 5.65, mat((0.05, 0.05, 0.05)))
    B(e, "vstripe_t", -1.42, 1.42, -1.22, 1.22, 4.6, 5.0, bl)
    _txt("vtx_t", "VOTE", (0, -1.25, 3.85), 0.75, bl, parent=e, extrude=0.04)
    for k in range(3):
        p = empty("vpaper_t%d" % k, (-0.3 + 0.3 * k, 0, 5.7 + 0.3 * k), parent=e); box("vpp_t", -0.5, 0.5, -0.02, 0.02, 0, 0.8, mat((0.98, 0.98, 0.95)), parent=p)
    ms = empty("vsign_t", (0, 0, 0), parent=e)
    box("vsb_t", -5.5, 5.5, 3.0, 3.3, 7.0, 10.0, mat((0.12, 0.2, 0.5), emit=0.2), parent=ms)
    _txt("vstx_t", "NEXT MAYOR?", (0, 2.95, 8.5), 1.2, mat((1, 0.85, 0.3), emit=3, name="vstxm_t"), parent=ms, extrude=0.06)
    for sx in (-4.5, 4.5): B(e, "vsp_t", sx - 0.2, sx + 0.2, 3.0, 3.3, 0, 7.0, mat((0.3, 0.3, 0.33)))
def _keys(e):
    wd = mat((0.55, 0.36, 0.2), rough=0.6); gd = mat((1.0, 0.75, 0.2), metal=1.0, rough=0.22, emit=0.35, name="keygold_t")
    B(e, "ktable_t", -3.2, 3.2, -2.0, 2.0, 2.7, 3.1, wd)
    for sx in (-2.8, 2.8):
        for sy in (-1.6, 1.6): B(e, "kleg_t", sx - 0.15, sx + 0.15, sy - 0.15, sy + 0.15, 0, 2.7, wd)
    B(e, "kcloth_t", -3.25, 3.25, -2.05, 2.05, 3.1, 3.14, mat((0.85, 0.15, 0.2), rough=0.9))
    for k, (x, rot) in enumerate(((-1.4, 20), (0.4, -10), (2.0, 35))):
        kp = empty("key_t%d" % k, (x, -0.3 + 0.4 * (k % 2), 3.22), parent=e); kp.rotation_euler = (0, 0, R(rot))
        obj("torus", "kring_t", (0, 0.8, 0), (0.45, 0.45, 0.6), gd, parent=kp); box("kshaft_t", -0.1, 0.1, -1.2, 0.4, -0.06, 0.06, gd, parent=kp)
        for j in range(2): box("ktooth_t", 0.1, 0.38, -1.15 + 0.4 * j, -0.95 + 0.4 * j, -0.06, 0.06, gd, parent=kp)
    tg = empty("ktag_t", (0.4, 0.9, 3.3), parent=e); tg.rotation_euler = (R(-70), 0, 0)
    box("ktagb_t", -0.9, 0.9, -0.02, 0.02, -0.4, 0.4, mat((0.98, 0.95, 0.85), rough=0.6), parent=tg)
    _txt("ktagtx_t", "YOURS", (0, -0.04, 0), 0.36, mat((0.6, 0.08, 0.08)), rot=(90, 0, 0), parent=tg, extrude=0.01)
    light("POINT", "kglow_t", (0, -3, 7), 300, (1.0, 0.85, 0.6), size=1.0, dist=20, parent=e).data.use_shadow = False
def _weed(e):
    m_ = mat((0.55, 0.42, 0.25), rough=0.9)
    for k in range(10):
        a, b_ = random.uniform(0, 360), random.uniform(0, 360)
        o = O(e, "torus", "weed_t", (0, 0, 0), (1.3, 1.3, 1.3), m_, rot=(a, b_, 0)); o.scale = (1.2, 1.2, 0.5)
def _cat(e):
    f = mat((0.95, 0.55, 0.2), rough=0.7); wt = mat((0.98, 0.95, 0.9), rough=0.7); dk = mat((0.05, 0.05, 0.05), rough=0.3)
    B(e, "catb_t", -0.55, 0.55, -1.2, 1.2, 0.8, 1.8, f)
    h = empty("cathead_t", (0, 1.4, 2.0), parent=e)
    box("cath_t", -0.6, 0.6, -0.5, 0.5, -0.5, 0.5, f, parent=h)
    for sx in (-1, 1):
        obj("cone", "catear_t", (sx * 0.35, 0, 0.6), (0.22, 0.12, 0.3), f, parent=h)
        obj("sph", "cateye_t", (sx * 0.25, 0.5, 0.1), (0.09, 0.03, 0.12), dk, parent=h)
    box("catmz_t", -0.25, 0.25, 0.45, 0.55, -0.35, -0.05, wt, parent=h)
    legs = []
    for sx in (-0.35, 0.35):
        for sy in (-0.9, 0.9):
            lg = empty("catlegp_t", (sx, sy, 0.9), parent=e); box("catleg_t", -0.15, 0.15, -0.15, 0.15, -0.9, 0, f, parent=lg); legs.append((lg, sx * sy))
    tl = empty("cattailp_t", (0, -1.2, 1.6), parent=e); _bar("cattail_t", (0, 0, 0), (0, -0.5, 1.6), 0.12, f, parent=tl)
    TW["cat"] = dict(root=e, legs=legs, tail=tl, head=h)
L3 = bool(PLAN.get("look3"))   # 12-07 night: rack focus, bulb flare, dust puffs on reveals, breathing idle, horizon-scan GI, more street props
L2 = bool(PLAN.get("look2")) or L3   # 213t+ look upgrade (opt-in): porches, fences, trims, flower boxes, round trees, street props, shoes, blinks, DOF, confetti, sparkles
def _house_extras(k, X, Y, face, opt):
    W, D, H = 12.0, 10.0, 8.6; fy = Y + face * D / 2; tr = mat((0.97, 0.96, 0.93), rough=0.6, name="trim2_t")
    rf = mat(opt.get("roofc2", [(0.55, 0.2, 0.18), (0.25, 0.3, 0.45), (0.35, 0.22, 0.15)][k % 3]), rough=0.7)
    # porch: little roof over the door on two posts + a step
    box("hporchr2_t", X - 2.6, X + 2.6, min(fy, fy + face * 2.6), max(fy, fy + face * 2.6), 6.05, 6.3, rf)   # under the name plate (6.35+)
    for sx in (-2.3, 2.3): box("hporchp2_t", X + sx - 0.14, X + sx + 0.14, fy + face * 2.4 - 0.14, fy + face * 2.4 + 0.14, 0, 6.05, tr)
    box("hstep2_t", X - 1.8, X + 1.8, min(fy, fy + face * 1.2), max(fy, fy + face * 1.2), 0, 0.3, mat((0.6, 0.58, 0.55), rough=0.9))
    # eave trim + corner boards
    box("hfascia2_t", X - W / 2 - 0.65, X + W / 2 + 0.65, fy - 0.12 + face * 0.15, fy + 0.12 + face * 0.15, H - 0.25, H + 0.1, tr)
    for sx in (-W / 2, W / 2): box("hcorner2_t", X + sx - 0.18, X + sx + 0.18, fy - 0.08 + face * 0.08, fy + 0.08 + face * 0.08, 0, H - 0.2, tr)
    # flower boxes under the windows
    fl = [(0.95, 0.3, 0.35), (1.0, 0.8, 0.2), (0.7, 0.4, 0.95), (1.0, 0.55, 0.75)]
    for j, wx in enumerate((-3.6, 3.6)):
        box("hflbox2_t", X + wx - 1.5, X + wx + 1.5, min(fy, fy + face * 0.7), max(fy, fy + face * 0.7), 2.3, 2.75, mat((0.45, 0.28, 0.15), rough=0.8))
        for q in range(4): obj("sph", "hflower2_t", (X + wx - 1.1 + q * 0.75, fy + face * 0.35, 2.95), (0.3,) * 3, mat(fl[(k + j + q) % 4], rough=0.6))
    # white picket fence along the front yard (gap for the path)
    py = fy + face * 9.6; pf = mat((0.97, 0.97, 0.95), rough=0.6, name="picket2_t")
    for x0, x1 in ((X - 6.2, X - 1.4), (X + 1.4, X + 6.2)):
        box("hrail2_t", x0, x1, py - 0.06, py + 0.06, 0.9, 1.1, pf); box("hrail2_t", x0, x1, py - 0.06, py + 0.06, 0.35, 0.5, pf)
        n_ = int((x1 - x0) / 0.6)
        for q in range(n_ + 1): box("hpick2_t", x0 + q * (x1 - x0) / n_ - 0.09, x0 + q * (x1 - x0) / n_ + 0.09, py - 0.05, py + 0.05, 0, 1.45, pf)
def _tree2(x, y, k=0, s=1.0):
    rr = random.Random(k); g = [(0.22, 0.55, 0.22), (0.3, 0.62, 0.25), (0.18, 0.48, 0.28), (0.4, 0.65, 0.2)]
    obj("cyl", "trunk2_t", (x, y, 2.6 * s), (0.45 * s, 0.45 * s, 2.6 * s), mat((0.42, 0.27, 0.15), rough=0.8))
    for q in range(4):
        r_ = rr.uniform(1.8, 2.8) * s; o = obj("sph", "leaf2_t", (x + rr.uniform(-1.4, 1.4) * s, y + rr.uniform(-1.4, 1.4) * s, (6.0 + rr.uniform(0, 2.4)) * s), (r_, r_, r_ * 0.9), mat(g[(k + q) % 4], rough=0.75))
def _props2(ox, oy, opt):
    wd = mat((0.55, 0.36, 0.2), rough=0.7); ir = mat((0.15, 0.15, 0.17), metal=0.6, rough=0.4); rd = mat((0.85, 0.12, 0.1), rough=0.4)
    for bx, by, yw in ((-12, -15.5, 0), (12, -15.5, 0), (-12, 15.5, 180), (12, 15.5, 180)):
        e = empty("bench2_t", (ox + bx, oy + by, 0)); e.rotation_euler = (0, 0, R(yw))
        box("bseat2_t", -2.2, 2.2, -0.6, 0.6, 1.2, 1.45, wd, parent=e); box("bback2_t", -2.2, 2.2, 0.55, 0.75, 1.45, 2.7, wd, parent=e)
        for sx in (-1.9, 1.9): box("bleg2_t", sx - 0.1, sx + 0.1, -0.5, 0.6, 0, 1.2, ir, parent=e)
    for x in range(-120, 121, 40):
        for y in (8.2, -8.2):
            obj("cyl", "hyd2_t", (ox + x + 5, oy + y, 0.75), (0.35, 0.35, 0.75), rd); obj("sph", "hydt2_t", (ox + x + 5, oy + y, 1.5), (0.38, 0.38, 0.3), rd)
            obj("cyl", "hydn2_t", (ox + x + 5, oy + y, 1.0), (0.14, 0.14, 0.55), rd, rot=(90, 0, 0))
    cb = mat((0.72, 0.72, 0.74), rough=0.9, name="curb2_t")
    for s_ in (-1, 1): box("curb2_t", ox - 420, ox + 420, oy + s_ * 6.0 - 0.2, oy + s_ * 6.0 + 0.2, 0, 0.2, cb)
def build_town(opt):
    ox, oy = SETS["town"]
    gm = mat(tuple(opt.get("grass", (0.16, 0.36, 0.17))), rough=0.95, name="grass_t")
    box("tground_t", ox - 420, ox + 420, oy - 420, oy + 420, -0.5, 0, gm)
    road = mat((0.13, 0.13, 0.15), rough=0.9, name="road_t"); side = mat((0.5, 0.5, 0.53), rough=0.9, name="side_t"); dash = mat((0.95, 0.8, 0.2), rough=0.6, name="dash_t")
    box("troad_t", ox - 420, ox + 420, oy - 6, oy + 6, 0, 0.04, road)
    for k in range(-26, 27):
        if abs(k * 8) > 20: box("tdash_t", ox + k * 8 - 1.8, ox + k * 8 + 1.8, oy - 0.18, oy + 0.18, 0.04, 0.06, dash)
    for s_ in (-1, 1): box("tside_t", ox - 420, ox + 420, oy + s_ * 6 - (0 if s_ > 0 else 4.5), oy + s_ * 6 + (4.5 if s_ > 0 else 0), 0, 0.12, side)
    pz = opt.get("plaza", [-18, 18, -17, 17])
    if not opt.get("noplaza"): box("tplaza_t", ox + pz[0], ox + pz[1], oy + pz[2], oy + pz[3], 0, 0.1, mat(tuple(opt.get("plazac", (0.42, 0.4, 0.44))), rough=0.85, name="plaza_t"))
    for x in (pz[0], pz[1]) if not opt.get("noplaza") else ():
        for y in (pz[2], pz[3]): obj("cyl", "tplanter_t", (ox + x, oy + y, 0.6), (1.4, 1.4, 0.6), mat((0.55, 0.55, 0.58))); obj("ico", "tplant_t", (ox + x, oy + y, 1.9), (1.3, 1.3, 1.1), mat((0.2, 0.5, 0.22), rough=0.8))
    # houses: north row (y = +26, face -Y) and south row (y = -26, face +Y)
    xs = opt.get("xs", [-130, -104, -78, -52, -26, 26, 52, 78, 104, 130]); cols = opt.get("cols")
    k = 0
    for row, (Y, face) in enumerate(((26.0, -1), (-26.0, 1))):
        for x in xs:
            if [row, x] in opt.get("skip", []): k += 1; continue
            col = tuple(cols[k % len(cols)]) if cols else PASTEL[k % len(PASTEL)]
            before = set(COL.objects); _house_t(k, ox + x, oy + Y, face, col, opt)
            if L2: _house_extras(k, ox + x, oy + Y, face, opt)
            if opt.get("housegrp"):   # every house in its own group "house<k>" (grow tag; hidden at start when listed in opt "hidden")
                he = empty("house_t%d" % k, (ox + x, oy + Y, 0.0)); hi_ = Matrix.Translation((-(ox + x), -(oy + Y), 0.0)); new = [o for o in COL.objects if o not in before and o is not he]
                for o in new:
                    if o.parent is None: o.parent = he; o.matrix_parent_inverse = hi_
                pool_ = {id(o) for pe, pr in TW.get("pools", []) for o in [pe] + pr}
                for tg_ in ("name%d" % k, "mail%d" % k): pool_ |= {id(o) for o in TOG.get(tg_, ([], False))[0]}   # name plates keep their own toggle
                _tag("house%d" % k, he, [o for o in tree(he) if o is not he and id(o) not in pool_], k not in opt.get("hidden", []))
            k += 1
    for x in range(-100, 101, 20):
        if abs(x) < 10: continue
        _lamp_t(ox + x, oy + 9.0, 1); _lamp_t(ox + x + 10, oy - 9.0, -1)
    for x in (-140, -115, -90, -64, -38, 38, 64, 90, 115, 140):
        for y in (42.0, -42.0) if not opt.get("notrees") else (): (_tree2(ox + x, oy + y, k=int(x + y)) if L2 else ptree(ox + x, oy + y))
    if L2 and not opt.get("noprops"): _props2(ox, oy, opt)
    if L3 and not opt.get("noprops"): _props3(ox, oy)
    for tx, ty in opt.get("trees", []): _tree2(ox + tx, oy + ty, k=int(tx * 7 + ty), s=opt.get("treescale", 1.0))
    for nm, spec in opt.get("boards", {}).items(): _board_t(nm, spec, ox, oy)
    for tag, spec in opt.get("builds", {}).items():
        kind = spec.get("kind", tag); e = _grp(tag, ox + spec["p"][0], oy + spec["p"][1], spec.get("yaw", 0), spec.get("z", 0.0))
        if kind == "coaster": _coaster(e)
        elif kind == "statue": _statue(e)
        elif kind == "gym": _gym(e)
        elif kind == "city": _city(e)
        elif kind == "streetsign": _streetsign(e, spec.get("names", ["YOUR NAME ST", "YOUR NAME AVE"]))
        elif kind == "hall": _hall(e)
        elif kind == "fire": _fire(e)
        elif kind == "school": _school(e)
        elif kind == "waterpark": _waterpark(e)
        elif kind == "pizza": _pizza(e)
        elif kind == "party": _party(e, spec.get("span", (-60, 60)))
        elif kind == "vote": _vote(e)
        elif kind == "keys": _keys(e)
        elif kind == "weed": _weed(e)
        elif kind == "cat": _cat(e)
        elif kind in BUILDS_X: BUILDS_X[kind](e, spec)
        _fin(tag, e, spec.get("on", False))
    _tag("pools", [pe for pe, pr in TW.get("pools", [])], [o for pe, pr in TW.get("pools", []) for o in pr], False)
    TW["pz"] = pz; _domes_t(ox, oy)
def _domes_t(ox, oy, R_=380):
    D = TW["domes"]
    def dome(nm, stops, e=1.0):
        o = _ns(obj("sph", "dome_t_" + nm, (ox, oy, -40), (R_, R_, R_), _gradmat("sky_t_%s" % nm, 0.0, 280.0, stops, e))); D.setdefault(nm, []).append(o); return o
    dome("night", [(0.0, (0.1, 0.13, 0.34)), (0.07, (0.06, 0.08, 0.26)), (0.3, (0.025, 0.035, 0.13)), (1.0, (0.008, 0.01, 0.05))])
    dome("dawn", [(0.0, (1.0, 0.62, 0.35)), (0.06, (0.95, 0.5, 0.42)), (0.18, (0.45, 0.42, 0.7)), (0.45, (0.16, 0.24, 0.55)), (1.0, (0.06, 0.1, 0.32))])
    dome("day", [(0.0, (0.66, 0.84, 1.0)), (0.1, (0.4, 0.66, 1.0)), (0.35, (0.2, 0.46, 0.98)), (1.0, (0.08, 0.26, 0.86))], 0.95)
    st = mat((1, 1, 1), emit=3.0, name="star_t"); rr = random.Random(11)
    for k in range(150):
        a_ = rr.uniform(0, 6.283); el = rr.uniform(0.15, 1.35); p_ = (ox + (R_ - 6) * math.cos(el) * math.cos(a_), oy + (R_ - 6) * math.cos(el) * math.sin(a_), (R_ - 6) * math.sin(el) - 40)
        o = _ns(obj("sph", "star_t", p_, (0.5,) * 3, st)); D["night"].append(o)
        if k % 4 == 0: D["dawn"].append(o)
    D["night"].append(_ns(obj("sph", "moon_t", (ox + 90, oy + 330, 120), (14, 14, 14), mat((0.96, 0.97, 1.0), emit=3.0, name="moon_t"))))
    cm = mat((1.0, 0.99, 0.97), emit=1.0, name="cloud_t")
    for k in range(12):
        a_ = R(k * 30 + rr.uniform(-10, 10)); r_ = rr.uniform(260, 320)
        D["day"].append(_ns(obj("sph", "cloud_t", (ox + r_ * math.cos(a_), oy + r_ * math.sin(a_), rr.uniform(70, 110)), (rr.uniform(20, 34), rr.uniform(10, 14), rr.uniform(6, 9)), cm, rot=(0, 0, math.degrees(a_) + 90))))
EXT.setdefault("sets", {})["town"] = (20000, 0)
EXT.setdefault("build", {})["town"] = build_town

# ---------------- per-shot keys ----------------
def _sel(v, n):
    if v in (None, 0, False): return set()
    if v in ("all", 1, True): return set(range(n))
    return set(v)
def _grow(i, s):
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a); fu = lambda u: a + int(round(u * n_))
    for g in s.get("grow", []):
        tag, u0, u1 = g[0], g[1], g[2]; mode = g[3] if len(g) > 3 else "s"; e = TAGS_T.get(tag)
        objs = TOG.get(tag, ([], False))[0]
        _vis(objs, a, True)
        if e is None: continue
        f0, f1 = fu(u0), max(fu(u0) + 2, fu(u1))
        for j_, e_ in enumerate(e if isinstance(e, list) else [e]):
            dl = int(j_ * (g[4] if len(g) > 4 else 0) * RF)
            for f in range(a, b, 1):
                q = min(1.0, max(0.0, (f - f0 - dl) / (f1 - f0))); ov = 1 + 0.36 * math.sin(PI * q) * (1 - q) if q < 1 else 1.0
                k_ = max(0.001, q * q * (3 - 2 * q) * ov)
                e_.scale = (1, 1, k_) if mode == "z" else (k_, k_, k_); e_.keyframe_insert("scale", frame=f)
                if f > f1 + dl + 2: break
            e_.scale = (1, 1, 1); e_.keyframe_insert("scale", frame=b - 1)
    for tag, e in TAGS_T.items():   # tags not grown in this shot hold full size
        if e is not None and tag not in [g[0] for g in s.get("grow", [])]:
            for e_ in (e if isinstance(e, list) else [e]): e_.scale = (1, 1, 1); e_.keyframe_insert("scale", frame=a)
def _town_shot(i, s):
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a); fu = lambda u: a + int(round(u * n_)); H = TW["houses"]
    lit = _sel(s.get("lit"), 99); paint = s.get("paint"); porch = _sel(s.get("porch"), 99); plates = _sel(s.get("glowplate"), 99)
    for h in H:
        k = h["k"]
        lv = 2.6 if k in lit else 0.0; _key(h["win"], a, emit=lv)
        h["win"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1.0, 0.76, 0.42, 1) if k in lit else (0.05, 0.06, 0.1, 1)
        h["win"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].keyframe_insert("default_value", frame=a)
        pv = 6.0 if k in porch else 0.0; _key(h["porchb"], a, emit=pv); h["porchl"].data.energy = 260 if k in porch else 0; h["porchl"].data.keyframe_insert("energy", frame=a)
        pe = 0.5 if k in plates else 0.0
        if isinstance(s.get("plateu"), list) and s["plateu"][0] == k:   # plate lights up mid-shot
            _key(h["plate"], a, emit=0.0); _key(h["plate"], fu(s["plateu"][1]), emit=0.0); _key(h["plate"], min(b - 1, fu(s["plateu"][1]) + 6), emit=0.5)
        else: _key(h["plate"], a, emit=pe)
        if paint is not None:   # {"n": count of rainbow houses, "order": [k...], "u": [k, u] one house changes mid-shot}
            order = paint.get("order", [x["k"] for x in H]); cnt = paint.get("n", 0)
            def colk(kk, c_): return RAINBOW[order.index(kk) % len(RAINBOW)] if (kk in order and order.index(kk) < c_) else tuple(paint.get("blank", (0.86, 0.86, 0.84)))
            pu = paint.get("u"); wv = paint.get("wave")
            if wv and k in order and order.index(k) < cnt:   # houses change one after another between wave u0..u1
                fk = fu(wv[0] + (wv[1] - wv[0]) * order.index(k) / max(1, cnt - 1))
                _key(h["wall"], a, col=tuple(paint.get("blank", (0.86, 0.86, 0.84)))); _key(h["wall"], fk, col=tuple(paint.get("blank", (0.86, 0.86, 0.84)))); _key(h["wall"], min(b - 1, fk + 5), col=colk(k, cnt))
            elif pu and pu[0] == k:
                _key(h["wall"], a, col=colk(k, cnt - 1)); _key(h["wall"], fu(pu[1]), col=colk(k, cnt - 1)); _key(h["wall"], min(b - 1, fu(pu[1]) + 8), col=colk(k, cnt))
            else: _key(h["wall"], a, col=colk(k, cnt))
        if s.get("dooropen") is not None and s["dooropen"][0] == k:
            u0 = s["dooropen"][1]; h["door"].rotation_euler = (0, 0, 0); h["door"].keyframe_insert("rotation_euler", frame=a); h["door"].keyframe_insert("rotation_euler", frame=fu(u0))
            h["door"].rotation_euler = (0, 0, R(-80 * h["face"])); h["door"].keyframe_insert("rotation_euler", frame=min(b - 1, fu(u0) + 30))
        else: h["door"].rotation_euler = (0, 0, 0); h["door"].keyframe_insert("rotation_euler", frame=a)
    lm = s.get("lamps", 0); L_ = TW["lamps"]; org = s.get("lampfrom", [0, 0])
    order = sorted(range(len(L_)), key=lambda k: math.hypot(L_[k]["x"] - SETS["town"][0] - org[0], L_[k]["y"] - SETS["town"][1] - org[1]))
    for r_, k in enumerate(order):
        d = L_[k]
        if lm == "pop":
            u0, u1 = s.get("lampu", [0.08, 0.85]); fo = fu(u0 + (u1 - u0) * r_ / max(1, len(L_) - 1)); keys = [(a, 0), (fo, 0), (fo + 3, 1.25), (fo + 8, 1)]
        else: keys = [(a, float(lm))]
        for f, v in keys:
            if f >= b: continue
            if L3 and lm == "pop" and v > 1.0:   # look3: the bulb flares as it pops on
                for ff, sc3 in ((f - 3, 1.0), (f, 2.2), (f + 6, 1.0)):
                    if a <= ff < b: d["bo"].scale = (0.42 * sc3, 0.42 * sc3, 0.34 * sc3); d["bo"].keyframe_insert("scale", frame=ff)
            _key(d["b"], f, emit=18 * v); d["l"].data.energy = 1500 * v; d["l"].data.keyframe_insert("energy", frame=f); _key(d["pool"], f, emit=0.5 * v)
            if PLAN.get("lampfix"): d["pool"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35 * v; d["pool"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].keyframe_insert("default_value", frame=f)
            d["b"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1.0, 0.82, 0.5, 1) if v > 0 else (0.35, 0.33, 0.3, 1)
            d["b"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].keyframe_insert("default_value", frame=f)
    bp = TW.get("bell")
    if bp:
        amp = s.get("bell", 0)
        for f in (range(a, b, 2) if amp else (a,)):
            t = (f - a) / RF; bp.rotation_euler = (R(amp * math.sin(2 * PI * t / 1.2)), 0, 0); bp.keyframe_insert("rotation_euler", frame=f)
    wd = s.get("weed"); we = TAGS_T.get("weed")
    if we is not None and wd:
        p0 = setpos(s, wd[0][:2], 1.3); p1 = setpos(s, wd[1][:2], 1.3)
        for f in range(a, b, 2):
            u = (f - a) / n_; we.location = p0.lerp(p1, u) + Vector((0, 0, 0.5 * abs(math.sin(PI * u * 4)))); we.rotation_euler = (0, R(-720 * u), 0)
            we.keyframe_insert("location", frame=f); we.keyframe_insert("rotation_euler", frame=f)
    ct = s.get("cat"); C_ = TW.get("cat")
    if C_ and ct:
        p0 = setpos(s, ct["p"], 0.0); p1 = setpos(s, ct.get("to", ct["p"]), 0.0); yaw = R(ct.get("yaw", 0)); u0 = ct.get("u0", 0.0)
        for f in range(a, b, 2):
            u = (f - a) / n_; q = max(0.0, (u - u0) / max(1e-3, 1 - u0)); t = (f - a) / RF
            C_["root"].location = p0.lerp(p1, q); C_["root"].rotation_euler = (0, 0, yaw if q > 0 or not ct.get("turn") else yaw + R(180)); C_["root"].keyframe_insert("location", frame=f); C_["root"].keyframe_insert("rotation_euler", frame=f)
            wv = math.sin(2 * PI * t * 2.2) * (1 if q > 0 else 0)
            for lg, sgn in C_["legs"]: lg.rotation_euler = (R(28 * wv * (1 if sgn > 0 else -1)), 0, 0); lg.keyframe_insert("rotation_euler", frame=f)
            C_["tail"].rotation_euler = (R(10 * math.sin(2 * PI * t * 0.8)), R(14 * math.sin(2 * PI * t * 1.1)), 0); C_["tail"].keyframe_insert("rotation_euler", frame=f)
            C_["head"].rotation_euler = (0, 0, R(ct.get("look", 0) * (1 - q))); C_["head"].keyframe_insert("rotation_euler", frame=f)
WF = [(round(w[1] * RF), round(w[2] * RF)) for w in WORDS]
def _faces_t(s, c, ch):
    """expression timeline (f, then "f2": [face, u] or "fseq": [[u, face], ...]) + word-timed mouth flap (plan "mouthflap" names; cast "talk": 0 mutes)"""
    a, b = s["a"], s["b"]; F = ch["faces"]
    tl = [(a, c.get("f", "smile"))]
    if "f2" in c: tl.append((a + int(c["f2"][1] * (b - a)), c["f2"][0]))
    tl += [(a + int(u * (b - a)), fz) for u, fz in c.get("fseq", [])]
    tl.sort(key=lambda x: x[0])
    talk = c.get("talk", 1) and c["c"] in PLAN.get("mouthflap", [])
    blink = c["c"] in PLAN.get("blink", []); bph = (sum(map(ord, c["c"])) % 97) * 1.7
    if len(tl) == 1 and not talk and not blink: return
    prev = None
    for f in range(a, b):
        base = [fz for f0, fz in tl if f0 <= f][-1]; nm = base
        if blink and (f + bph) % 166 < 6 and base + "~b" in F: nm = base + "~b"
        elif talk:
            for w0, w1 in WF:
                if w0 <= f < w1 - 1:
                    if ((f - w0) // 5) % 2 == 0 and base + "~o" in F: nm = base + "~o"
                    break
        if nm != prev:
            for k_, fo in F.items(): fo.hide_render = k_ != nm; fo.keyframe_insert("hide_render", frame=f)
            prev = nm

# ---------------- crowd: cheap R6 figures (shared meshes), recoloured, posed by a few keyed pivots ----------------
CROWD = []
def _build_crowd(n):
    if not n or "Mayor" not in CH: return
    src = CH["Mayor"]["parts"]; rr = random.Random(21)
    skins = [(0.96, 0.78, 0.22), (0.58, 0.38, 0.24), (0.93, 0.74, 0.58), (0.4, 0.25, 0.15)]
    shirts = RAINBOW + [(0.95, 0.95, 0.95), (0.15, 0.15, 0.18)]; pants = [(0.15, 0.2, 0.45), (0.2, 0.2, 0.24), (0.35, 0.25, 0.18), (0.3, 0.3, 0.35), (0.1, 0.35, 0.3)]
    hairs = [(0.08, 0.05, 0.03), (0.9, 0.72, 0.3), (0.35, 0.18, 0.08), (0.05, 0.05, 0.05), (0.95, 0.4, 0.06)]
    face = CH["Mayor"]["faces"].get("happy") or CH["Mayor"]["faces"]["smile"]
    PIV = {"Right Arm": Vector((1.5, 0, 3.75)), "Left Arm": Vector((-1.5, 0, 3.75)), "Right Leg": Vector((0.5, 0, 2.0)), "Left Leg": Vector((-0.5, 0, 2.0))}
    for k in range(n):
        root = empty("crowd_t%d" % k, (0, 0, -1000)); sk = mat(rr.choice(skins), name="cskin"); shm = mat(rr.choice(shirts), rough=0.6, name="cshirt"); pm = mat(rr.choice(pants), name="cpants")
        hm = mat(rr.choice(hairs), rough=0.7, name="chair"); fig = dict(root=root, piv={}, ph=rr.uniform(0, 1), sp=rr.uniform(0.9, 1.15))
        for p in PARTS:
            if p in PIV:
                pv = empty("cpiv_t", PIV[p], parent=root); o = bpy.data.objects.new("cpart_t", src[p].data); COL.objects.link(o)
                o.parent = pv; o.matrix_parent_inverse = Matrix.Translation(-PIV[p]); o.matrix_basis = REST[p]; fig["piv"][p] = pv
                if L2 and "Leg" in p:
                    x0, x1 = (-0.04, 1.04) if p == "Right Leg" else (-1.04, 0.04)
                    box("cshoe2_t", x0, x1, -0.56, 0.62, -0.02, 0.45, mat((0.12, 0.1, 0.1), rough=0.5, name="shoe2_t"), parent=pv, pinv=Matrix.Translation(-PIV[p]))
            else:
                o = bpy.data.objects.new("cpart_t", src[p].data); COL.objects.link(o); o.parent = root; o.matrix_basis = REST[p]
                if p == "Head":
                    fo = bpy.data.objects.new("cface_t", face.data); COL.objects.link(fo); fo.parent = o; fo.matrix_parent_inverse = REST["Head"].inverted()
                    hb = box("chairb_t", -0.64, 0.64, -0.64, 0.42, 5.06, 5.42, hm, parent=o, pinv=REST["Head"].inverted())
                    if k % 3 == 0: box("chairbk_t", -0.66, 0.66, -0.68, -0.45, 3.9, 5.3, hm, parent=o, pinv=REST["Head"].inverted())
            o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = sk if p == "Head" else shm if p in ("Torso", "Right Arm", "Left Arm") else pm
        CROWD.append(fig)
def _crowd_pose(fig, mode, t):
    """-> (root dz, root yaw add, {pivot: (rx, ry)}) in degrees"""
    ph = 2 * PI * (t * fig["sp"] + fig["ph"])
    if mode == "cheer":
        k = abs(math.sin(ph * 0.9)); return 0.45 * k, 0, {"Right Arm": (165 + 10 * k, -12), "Left Arm": (165 + 10 * k, 12), "Right Leg": (0, 0), "Left Leg": (0, 0)}
    if mode == "wave":
        return 0, 0, {"Right Arm": (160, -20 + 18 * math.sin(ph * 2.2)), "Left Arm": (6, 0), "Right Leg": (0, 0), "Left Leg": (0, 0)}
    if mode == "walk":
        s_ = math.sin(ph * 1.6); return 0.1 * abs(s_), 0, {"Right Arm": (-30 * s_, 0), "Left Arm": (30 * s_, 0), "Right Leg": (30 * s_, 0), "Left Leg": (-30 * s_, 0)}
    if mode == "dance":
        s_ = math.sin(ph * 1.5); return 0.15 * abs(s_), 14 * s_, {"Right Arm": (150 + 25 * s_, -20), "Left Arm": (40 - 25 * s_, 20), "Right Leg": (10 * s_, 0), "Left Leg": (-10 * s_, 0)}
    if mode == "flex":
        k = max(0.0, math.sin(ph * 2.2)); return -0.1 * k, 0, {"Right Arm": (0, -(110 + 20 * k)), "Left Arm": (0, 110 + 20 * k), "Right Leg": (0, 0), "Left Leg": (0, 0)}
    return 0.0, 3 * math.sin(ph * 0.3), {"Right Arm": (4 + 3 * math.sin(ph), 0), "Left Arm": (4 + 3 * math.sin(ph + 1), 0), "Right Leg": (0, 0), "Left Leg": (0, 0)}
def _crowd_shot(i, s):
    if not CROWD: return
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a); cw = s.get("crowd")
    if not cw:
        for fig in CROWD:
            for f in (a, b - 1): kloc(fig["root"], f, off)
        return
    x0, x1, y0, y1 = cw.get("area", (0, 1, 0, 1)); n = min(cw.get("n", len(CROWD)), len(CROWD)); rr = random.Random(cw.get("seed", 1))
    cols = max(1, int(round(math.sqrt(n * (x1 - x0) / max(0.1, y1 - y0))))); rows = int(math.ceil(n / cols))
    mv = Vector((cw.get("to", (0, 0))[0], cw.get("to", (0, 0))[1], 0)); mode = cw.get("a", "cheer")
    for k, fig in enumerate(CROWD):
        rt = fig["root"]
        if k >= n:
            for f in (a, b - 1): kloc(rt, f, off)
            continue
        cx = x0 + (x1 - x0) * ((k % cols) + 0.5 + rr.uniform(-0.3, 0.3)) / cols; cy = y0 + (y1 - y0) * ((k // cols) + 0.5 + rr.uniform(-0.3, 0.3)) / rows
        if "pts" in cw: cx, cy = cw["pts"][k % len(cw["pts"])][:2]
        p0 = setpos(s, (cx, cy), 0.0); sc_ = cw.get("s", 0.85) * rr.uniform(0.92, 1.08)
        if "face" in cw: fx, fy = cw["face"]; yaw = math.degrees(math.atan2(-(fx - cx), fy - cy))
        else: yaw = cw.get("yaw", 0) + rr.uniform(-12, 12)
        md = mode if not isinstance(mode, list) else mode[k % len(mode)]
        for f in range(a, b, 3) if True else ():
            t = (f - a) / RF + rr.random() * 0; u = (f - a) / n_
            dz, dy_, pv = _crowd_pose(fig, md, t)
            rt.location = p0 + mv * u + Vector((0, 0, dz)); rt.rotation_euler = (0, 0, R(yaw + dy_)); rt.scale = (sc_,) * 3
            rt.keyframe_insert("location", frame=f); rt.keyframe_insert("rotation_euler", frame=f); rt.keyframe_insert("scale", frame=f)
            for p, (rx, ry) in pv.items():
                o = fig["piv"][p]; o.rotation_euler = (R(rx), R(ry), 0); o.keyframe_insert("rotation_euler", frame=f)
        rt.keyframe_insert("location", frame=b - 1)

# ---------------- look2 VFX: confetti at milestones, sparkle burst on reveals ----------------
FX2 = {}
def _build_fx2():
    if not L2: return
    if any(s.get("confetti") for s in SH):
        ms = [mat(c, emit=0.4, rough=0.5, name="conf2_t%d" % k) for k, c in enumerate(RAINBOW)]
        FX2["conf"] = [_ns(obj("cube", "conf2_t", (0, 0, -1000), (0.22, 0.13, 0.02), ms[k % len(ms)])) for k in range(140)]
    if L3 and PLAN.get("dust"):   # opt-in: the 12-07 test read as soap bubbles, not dust (research/look_upgrade/look3_dust_flare_test.jpg)
        dm = bpy.data.materials.new("dust3_t"); dm.use_nodes = True; bd = dm.node_tree.nodes["Principled BSDF"]
        bd.inputs["Base Color"].default_value = (0.86, 0.8, 0.7, 1); bd.inputs["Alpha"].default_value = 0.45; bd.inputs["Roughness"].default_value = 1.0
        try: dm.surface_render_method = "BLENDED"
        except Exception: dm.blend_method = "BLEND"
        FX2["dust"] = [_ns(obj("sph", "dust3_t", (0, 0, -1000), (1, 1, 1), dm)) for k in range(14)]
    sm_ = mat((1.0, 0.9, 0.5), emit=9.0, name="spark2_t")
    FX2["spark"] = [_ns(obj("ico", "spark2_t", (0, 0, -1000), (0.22,) * 3, sm_)) for k in range(22)]
def _fx2_shot(i, s):
    if not FX2: return
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a)
    cf = s.get("confetti"); C_ = FX2.get("conf", [])
    for k, o in enumerate(C_):
        if not cf:
            for f in (a, b - 1): kloc(o, f, off)
            continue
        rr = random.Random(k * 31 + i); c0 = setpos(s, cf[:2], 0.0); u0 = cf[2] if len(cf) > 2 else 0.0; sp = cf[3] if len(cf) > 3 else 14.0
        p0 = c0 + Vector((rr.uniform(-sp, sp), rr.uniform(-sp * 0.6, sp * 0.6), rr.uniform(14, 26))); vz = rr.uniform(4.5, 7.5); ph = rr.uniform(0, 6.28)
        for f in range(a, b, 2):
            t = max(0.0, (f - a) / RF - u0 * (b - a) / RF)
            o.location = p0 + Vector((0.8 * math.sin(2.2 * t + ph), 0.6 * math.cos(1.7 * t + ph), -vz * t)) if t > 0 or u0 == 0 else off
            o.rotation_euler = (3.1 * t + ph, 2.3 * t, 1.3 * t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    gr = [g for g in s.get("grow", []) if TAGS_T.get(g[0]) is not None][:1]
    for k, o in enumerate(FX2.get("spark", [])):
        if not gr:
            for f in (a, b - 1): kloc(o, f, off)
            continue
        g = gr[0]; e = TAGS_T[g[0]]; e = e[0] if isinstance(e, list) else e
        small = g[0].startswith(("name", "mail")); rad = 2.0 if small else 9.0; ctr = e.matrix_world.translation + Vector((0, 0, 0.3 if small else 4.0))
        if small: ctr = ctr + Vector((0, -0.5 if "name" in g[0] else 0, 0))
        f0 = a + int(g[1] * n_); dur = int(0.7 * RF); th = 2 * PI * k / 22; el = (k % 5 - 2) * 0.35
        dv = Vector((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el) + 0.3))
        for f in range(a, b, 2):
            q = (f - f0) / dur
            if q < 0 or q > 1: kloc(o, f, off); continue
            o.location = ctr + dv * rad * (1 - (1 - q) ** 2); z_ = (0.12 if small else 1.0) * (1 - q); o.scale = (max(0.01, z_) * 0.6,) * 3
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
def _dust3_shot(i, s):
    D_ = FX2.get("dust", [])
    if not D_: return
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a)
    gz = [g for g in s.get("grow", []) if (len(g) > 3 and g[3] == "z") and TAGS_T.get(g[0]) is not None][:1]
    for k, o in enumerate(D_):
        if not gz:
            for f in (a, b - 1): kloc(o, f, off)
            continue
        e = TAGS_T[gz[0][0]]; e = e[0] if isinstance(e, list) else e; ctr = e.matrix_world.translation.copy()
        f0 = a + int(gz[0][1] * n_); dur = int(1.0 * RF); th = 2 * PI * k / len(D_); rad = 9.0
        for f in range(a, b, 2):
            q = (f - f0) / dur
            if q < 0 or q > 1: kloc(o, f, off); continue
            o.location = ctr + Vector((math.cos(th) * rad * (0.6 + 0.6 * q), math.sin(th) * rad * (0.6 + 0.6 * q), 0.6 + 1.6 * q)); z_ = 1.6 * (0.4 + q) * (1 - q) ** 0.7
            o.scale = (max(0.01, z_),) * 3; o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
def _props3(ox, oy):
    cn = mat((0.25, 0.45, 0.3), rough=0.5); lid = mat((0.2, 0.35, 0.25), rough=0.5); pl = mat((0.62, 0.42, 0.3), rough=0.8); jt = mat((0.44, 0.44, 0.47), rough=0.9)
    for x in range(-110, 111, 44):
        for y in (8.6, -8.6):
            obj("cyl", "trash3_t", (ox + x - 4, oy + y, 0.9), (0.6, 0.6, 0.9), cn); obj("cyl", "trashl3_t", (ox + x - 4, oy + y, 1.85), (0.66, 0.66, 0.08), lid)
            obj("cyl", "planter3_t", (ox + x + 14, oy + y, 0.5), (0.9, 0.9, 0.5), pl); obj("sph", "plantf3_t", (ox + x + 14, oy + y, 1.35), (0.9, 0.9, 0.6), mat((0.95, 0.45, 0.6), rough=0.7))
    for x in range(-200, 201, 4):   # sidewalk joints
        for y0, y1 in ((6.2, 10.5), (-10.5, -6.2)): box("sjoint3_t", ox + x - 0.05, ox + x + 0.05, oy + y0, oy + y1, 0.12, 0.125, jt)
def _dof2():
    if not L2: return
    cam.data.dof.use_dof = True
    for s in SH:
        a, b = s["a"], s["b"]; cs = s["cam"]; close = isinstance(cs.get("at"), str) and cs.get("fill", 9) <= 7.5
        for f in sorted({a, (a + b) // 2, b - 1}):
            tg, _ = anchor(s, cs["at"], f); tg = tg + Vector(cs.get("off", (0, 0, 0))); sc.frame_set(f)
            cam.data.dof.focus_distance = max(0.5, (cam.matrix_world.translation - tg).length); cam.data.dof.aperture_fstop = 2.0 if close else 40.0
            cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            if L3 and close and f == a and s.get("rack", 1):   # look3: rack focus from the background onto the face over the first 0.25 s
                d_ = cam.data.dof.focus_distance; cam.data.dof.focus_distance = d_ * 4.0; cam.data.dof.keyframe_insert("focus_distance", frame=a)
                cam.data.dof.focus_distance = d_; cam.data.dof.keyframe_insert("focus_distance", frame=min(b - 1, a + 15))

_first_t = [True]
def _shot_t(i, s):
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a)
    sky = s.get("sky", "night")
    for D in (TW.get("domes", {}), ST7.get("domes", {})):
        for nm, objs in D.items():
            for o in objs: o.hide_render = nm != sky; o.keyframe_insert("hide_render", frame=a)
    Lp = LIGHT[s.get("light", "night_t")]
    sun.rotation_euler = tuple(R(x) for x in Lp.get("srot", (50, 0, 20)))
    for f in (a, b - 1): sun.keyframe_insert("rotation_euler", frame=f)
    rim.data.color = tuple(Lp.get("rimc", (0.5, 0.65, 1.0)))
    for f in (a, b - 1): rim.data.keyframe_insert("color", frame=f)
    if TW["houses"]: _town_shot(i, s)
    if "studio_shot" in EXT: EXT["studio_shot"](i, s)
    _grow(i, s); _crowd_shot(i, s); _fx2_shot(i, s); _dust3_shot(i, s)
    for j, c in enumerate(s.get("cast", [])):
        ch = CH[c["c"]]; rt = ch["root"]
        _faces_t(s, c, ch)
        if "to" in c or "z1" in c or "arc" in c:
            p0 = setpos(s, c["p"], c.get("z", 0.0)); p1 = setpos(s, c.get("to", c["p"]), c.get("z1", c.get("z", 0.0))); arc = c.get("arc", 0.0); mu0, mu1 = c.get("mu", [0.0, 1.0])
            for f in frames(s, 2):
                v = min(1.0, max(0.0, ((f - a) / n_ - mu0) / max(1e-6, mu1 - mu0))); um = v * v * (3 - 2 * v) if c.get("ease", 1) else v
                kloc(rt, f, p0 + (p1 - p0) * um + Vector((0, 0, arc * math.sin(math.pi * um))))
EXT["shot"] = _shot_t
ST7 = {}

def _hero_check_t():
    from bpy_extras.object_utils import world_to_camera_view
    s = SH[0]; hero = PLAN.get("hero")
    if not hero or hero not in CH or s["cam"].get("move") != "spiral": return
    parts = list(CH[hero]["parts"].values()); ok = 0; worst = (9, None); n = 0; bad = []
    for f in range(s["a"], s["b"]):
        sc.frame_set(f); n += 1; mn = 9.0
        for o in parts:
            for c_ in o.bound_box:
                v = world_to_camera_view(sc, cam, o.matrix_world @ Vector(c_)); mn = min(mn, v.x, v.y, 1 - v.x, 1 - v.y)
        if mn >= 0.0: ok += 1
        else: bad.append(f)
        if mn < worst[0]: worst = (mn, f)
    print("HERO %s in frame: %d/%d frames (tightest margin %.3f at f%d)%s" % (hero, ok, n, worst[0], worst[1], (" out f%d-f%d" % (bad[0], bad[-1])) if bad else ""), flush=True)
def _shake_t():
    for s in SH:
        sk = s.get("shake")
        if not sk: continue
        a, b = s["a"], s["b"]; f0 = a + int(sk[0] * (b - 1 - a)); f1 = min(b - 1, f0 + int(sk[1] * RF)); base = {}
        for f in range(f0, f1 + 1): sc.frame_set(f); base[f] = cam.location.copy()
        for f in range(f0, f1 + 1):
            q = (f - f0) / max(1, f1 - f0); amp = sk[2] * (1 - q) ** 2
            cam.location = base[f] + Vector((amp * math.sin(f * 2.7), amp * 0.6 * math.cos(f * 3.3), amp * math.sin(f * 4.1))); cam.keyframe_insert("location", frame=f)
def _pre_t():
    try: sun.data.specular_factor = 0.4
    except Exception as e: print("pre_t:", e)
    _shake_t(); _hero_check_t(); _dof2()
    if L2:   # richer grade: AgX with punchy contrast (fallback Filmic), a touch under
        if L3:
            try: sc.eevee.use_fast_gi = True; sc.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"; sc.eevee.fast_gi_distance = 6.0
            except Exception as e: print("look3 gi:", e)
        pass   # AgX / Filmic tested 12-07: greyer than Standard + the ffmpeg grade, so the Standard view stays
        for k_, v_ in (("use_gtao", True), ("gtao_distance", 3.0), ("use_shadows", True)):
            try: setattr(sc.eevee, k_, v_)
            except Exception: pass
    fl = os.environ.get("BS_FRAMES")
    if fl:
        od = os.path.join(VD, "bprev"); os.makedirs(od, exist_ok=True)
        for f in [int(x) for x in fl.split(",")]:
            sc.frame_set(f); sc.render.filepath = os.path.join(od, "f_%04d.jpg" % f); bpy.ops.render.render(write_still=True); print("frame", f, flush=True)
        if os.environ.get("BS_FRAMES_ONLY"): sys.exit(0)
EXT["pre_render"] = _pre_t

if L3 and PLAN.get("breath", 1):   # look3 idle life: slow breathing in the chest and shoulders on every clip (poses are precomputed after the exts load)
    def _breathe(fn):
        def g(t):
            p = dict(fn(t)); k = math.sin(2 * PI * 0.28 * t)
            for key, d in (("torso", (1.2 * k, 0, 0)), ("RA", (1.5 * k, 1.0 * k, 0)), ("LA", (1.5 * k, 1.0 * k, 0))):
                a_ = p.get(key, NEUTRAL[key]); p[key] = tuple(x + y for x, y in zip(a_, d)) + tuple(a_[len(d):])
            return p
        return g
    for nm_, (L_, hz_, fn_) in list(CLIPS.items()): CLIPS[nm_] = (L_, hz_, _breathe(fn_))
