# 214t_town3 extension (load after ext212t.py): build kinds skate (skate park), castle, beach (sand, sea, giant slide, umbrellas), stadium (tiered ring of seats,
# name plates on seats), path (a road strip to a friend's house; shot "xgrow": [[tag, u0, u1]] stretches it along +X), lot (a stake sign "YOUR HOUSE HERE").
def _skate3(e, spec):
    cc = mat((0.62, 0.62, 0.66), rough=0.8, name="skatec3"); rl = mat((0.85, 0.2, 0.2), metal=0.5, rough=0.3)
    B(e, "skpad3", -16, 16, -10, 10, 0, 0.3, cc)
    for sx in (-1, 1):   # quarter pipes: stacked slabs stepping up
        for k in range(6):
            x0 = sx * (16 - k * 0.9); B(e, "skqp3", min(x0, x0 - sx * 3.2), max(x0, x0 - sx * 3.2), -9, 9, 0.3, 0.3 + (k + 1) * 0.7 - (k * 0.12), cc)
        _bar("skcope3", (sx * 15.5, -9, 4.4), (sx * 15.5, 9, 4.4), 0.15, rl, parent=e)
    B(e, "skbox3", -3, 3, -2, 2, 0.3, 1.5, mat((0.3, 0.55, 0.95), rough=0.6)); _bar("skrail3", (-6, 5, 1.6), (6, 5, 1.6), 0.12, rl, parent=e)
    for sx in (-5, 5): _bar("skrl3", (sx, 5, 0.3), (sx, 5, 1.6), 0.1, rl, parent=e)
    text("sktx3", "SKATE PARK", (0, -10.3, 2.4), 1.4, mat((1.0, 0.85, 0.2), emit=1.0, name="sktx3"), rot=(90, 0, 0), parent=e, extrude=0.08)
def _castle3(e, spec):
    st = mat((0.78, 0.76, 0.72), rough=0.85, name="castle3"); rf = mat((0.35, 0.25, 0.65), rough=0.6, name="castler3")
    B(e, "cwall3", -12, 12, -1.0, 1.0, 0, 10, st); B(e, "cwall3", -12, 12, 15, 17, 0, 10, st)
    B(e, "cwall3", -13, -11, -1, 17, 0, 10, st); B(e, "cwall3", 11, 13, -1, 17, 0, 10, st)
    for x in range(-12, 13, 2): B(e, "ccren3", x - 0.5, x + 0.5, -1.2, -0.2, 10, 11.2, st)
    for sx in (-12, 12):
        for sy in (0, 16):
            O(e, "cyl", "ctow3", (sx, sy, 8), (2.6, 2.6, 8), st); O(e, "cone", "ctop3", (sx, sy, 18.5), (3.2, 3.2, 2.5), rf)
    O(e, "cyl", "ckeep3", (0, 8, 10), (4.5, 4.5, 10), st); O(e, "cone", "ckeept3", (0, 8, 23), (5.4, 5.4, 3.0), rf)
    B(e, "cgate3", -2.5, 2.5, -1.15, -0.9, 0, 6, mat((0.4, 0.25, 0.12), rough=0.7))
    _bar("cflagp3", (0, 8, 26), (0, 8, 31), 0.12, mat((0.3, 0.3, 0.3)), parent=e); B(e, "cflag3", 0.1, 3.6, 7.95, 8.05, 29, 31, mat((0.95, 0.2, 0.2), rough=0.6))
def _beach3(e, spec):
    sand = mat((0.98, 0.86, 0.6), rough=0.95, name="sand3"); sea = mat((0.12, 0.6, 0.95), emit=0.35, rough=0.06, name="sea3")
    B(e, "bsand3", -45, 45, -14, 14, 0, 0.25, sand); B(e, "bsea3", -80, 80, -80, -14, -0.2, 0.15, sea)
    tw = mat((0.95, 0.4, 0.3), rough=0.5); sl = mat((0.2, 0.75, 0.95), rough=0.3)
    for sx in (-2, 2):
        for sy in (-2, 2): _bar("bslleg3", (sx, 6 + sy, 0), (sx, 6 + sy, 16), 0.3, tw, parent=e)
    B(e, "bsltop3", -2.6, 2.6, 3.4, 8.6, 16, 16.5, tw)
    pts = [(0, 4 - k * 1.4, 16 - k * 0.95 + 0.25 * (k / 17) ** 2) for k in range(18)]
    for p0, p1 in zip(pts, pts[1:]): _bar("bslide3", p0, p1, 1.1, sl, parent=e)
    um = [mat(c, rough=0.5) for c in ((0.95, 0.25, 0.3), (1.0, 0.8, 0.2), (0.3, 0.7, 0.95))]
    for k, (x, y) in enumerate(((-20, 2), (-12, -5), (14, 3), (24, -4), (32, 4))):
        _bar("bupole3", (x, y, 0), (x, y, 5), 0.1, mat((0.9, 0.9, 0.9)), parent=e); O(e, "cone", "bumb3", (x, y, 5.3), (2.8, 2.8, 0.9), um[k % 3])
        B(e, "btowel3", x + 1, x + 3.5, y - 1, y + 1, 0.25, 0.3, um[(k + 1) % 3])
    text("btx3", "BEACH", (0, 14.2, 3.0), 2.2, mat((1, 1, 1), emit=1.0, name="btx3"), rot=(90, 0, 180), parent=e, extrude=0.1)
def _stadium3(e, spec):
    gr = mat((0.22, 0.6, 0.25), rough=0.9); seat = [mat(c, rough=0.6) for c in ((0.9, 0.2, 0.2), (0.2, 0.4, 0.9), (1.0, 0.8, 0.2))]
    O(e, "cyl", "sfield3", (0, 0, 0.1), (26, 18, 0.1), gr)
    for k in range(5):
        rx, ry = 28 + k * 2.6, 20 + k * 2.6; z = 1.0 + k * 1.6; n = 40
        for j in range(n):
            a = 2 * PI * j / n; x, y = rx * math.cos(a), ry * math.sin(a)
            o = O(e, "cube", "sseat3", (x, y, z), (1.9, 1.2, 0.9 + k * 0.8), seat[(j + k) % 3]); o.rotation_euler = (0, 0, a); o.location.z = (0.9 + k * 0.8)
    for x in range(-15, 16, 10): B(e, "sline3", x - 0.15, x + 0.15, -18, 18, 0.2, 0.22, mat((1, 1, 1)))
    nms = spec.get("names", ["YOUR NAME", "YOU", "YOUR NAME", "YOU", "YOUR NAME"])
    for k, nm in enumerate(nms):   # name plates on the field side of the front row (read from the field)
        a = -PI / 2 + (k - (len(nms) - 1) / 2) * 0.1; x, y = 26.3 * math.cos(a), 18.35 * math.sin(a)
        text("snm3", nm, (x, y, 1.0), 0.7, mat((1, 1, 1), emit=1.5, name="snm3"), rot=(90, 0, math.degrees(a) - 90), parent=e, extrude=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _bar("slpole3", (sx * 38, sy * 28, 0), (sx * 38, sy * 28, 30), 0.5, mat((0.6, 0.6, 0.65), metal=0.6), parent=e)
            B(e, "sllamp3", sx * 38 - 2.5, sx * 38 + 2.5, sy * 28 - 0.5, sy * 28 + 0.5, 30, 33, mat((1, 0.97, 0.85), emit=6, name="sllamp3"))
    text("stx3", "STADIUM", (0, -24.4, 10.5), 3.0, mat((1.0, 0.85, 0.2), emit=1.5, name="stx3"), rot=(90, 0, 0), parent=e, extrude=0.15)
def _path3(e, spec):
    L_ = spec.get("len", 26.0); rd = mat((0.62, 0.58, 0.52), rough=0.9, name="path3")
    B(e, "pth3", 0, L_, -1.6, 1.6, 0, 0.14, rd)
    for x in range(0, int(L_), 2): B(e, "pthst3", x + 0.2, x + 1.2, -1.2, 1.2, 0.14, 0.18, mat((0.72, 0.68, 0.6), rough=0.9))
def _lot3(e, spec):
    wd = mat((0.62, 0.42, 0.24), rough=0.8)
    _bar("lotp3", (0, 0, 0), (0, 0, 3.2), 0.12, wd, parent=e); B(e, "lotb3", -1.6, 1.6, -0.08, 0.08, 2.4, 3.6, mat((0.96, 0.93, 0.85), rough=0.7))
    text("lottx3", spec.get("label", "YOUR HOUSE HERE"), (0, -0.1, 3.0), 0.26, mat((0.15, 0.1, 0.05)), rot=(90, 0, 0), parent=e, extrude=0.01)
    for sx in (-4, 4):
        for sy in (-4, 4): _bar("lotst3", (sx, sy, 0), (sx, sy, 0.9), 0.06, wd, parent=e)
BUILDS_X.update(skate=_skate3, castle=_castle3, beach=_beach3, stadium=_stadium3, path=_path3, lot=_lot3)
_old_shot3 = EXT["shot"]
def _shot3(i, s):
    _old_shot3(i, s)
    a, b = s["a"], s["b"]; n_ = max(1, b - 1 - a)
    for g in s.get("xgrow", []):
        e = TAGS_T.get(g[0])
        if e is None: continue
        _vis(TOG.get(g[0], ([], False))[0], a, True)
        for f in range(a, b, 2):
            q = min(1.0, max(0.0, ((f - a) / n_ - g[1]) / max(1e-3, g[2] - g[1]))); e.scale = (max(0.001, q * q * (3 - 2 * q)), 1, 1); e.keyframe_insert("scale", frame=f)
EXT["shot"] = _shot3
