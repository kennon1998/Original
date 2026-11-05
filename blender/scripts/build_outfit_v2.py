"""Second outfit pass against the Nov 4 sheet: every garment gets real structure instead of a shell offset from the body.
Hoodie: lofted body with rib hem and pockets, shaped sleeves with cuffs, a thick hood with separate lining, zip, plackets and drawstrings.
The hoodie still joins the Shirt mesh and texture regions, so Unity's material and rig setup carry over unchanged.
Run after build_faces.py on a file holding the Player_ objects. The meshes it replaces are stashed as orig_<name>, so it can rerun."""
import importlib.util, math, os
import bmesh, bpy
import numpy as np
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_s = importlib.util.spec_from_file_location("build_starter_clothes", os.path.join(ROOT, "blender", "scripts", "build_starter_clothes.py"))
clothes = importlib.util.module_from_spec(_s)
_s.loader.exec_module(clothes)
_s = importlib.util.spec_from_file_location("build_players", os.path.join(ROOT, "blender", "scripts", "build_players.py"))
players = importlib.util.module_from_spec(_s)
_s.loader.exec_module(players)
TORSO,SLEEVE_L, SLEEVE_R, HOOD = clothes.TORSO, clothes.SLEEVE_L, clothes.SLEEVE_R, clothes.HOOD
TAU = 2 * math.pi
RIPS = [(.40, .165, .010), (.62, .17, .008), (.30, .20, .006), (.72, .21, .007), (.12, .17, .009), (.88, .19, .007)]   # torso u, v, radius: small tears low on the hem only


def sstep(a, b, v):
    t = np.clip((np.asarray(v, dtype=np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def stash(ob):
    name = "orig_" + ob.name
    if name not in bpy.data.meshes:
        m = ob.data.copy()
        m.name, m.use_fake_user = name, True
    ob.data = bpy.data.meshes[name].copy()
    ob.data.name = ob.name


def blur(a, sigma, axis, wrap):
    r = int(sigma * 3)
    k = np.exp(-.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    if wrap:
        pad = [(0, 0)] * a.ndim
        pad[axis] = (r, r)
        a2 = np.pad(a, pad, mode="wrap")
    else:
        pad = [(0, 0)] * a.ndim
        pad[axis] = (r, r)
        a2 = np.pad(a, pad, mode="edge")
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode="valid"), axis, a2)


def fill_gaps(a, wrap_axis_len):
    """Fills rays that missed from their neighbours around the ring."""
    idx = np.arange(wrap_axis_len)
    for i in range(a.shape[0]):
        ok = ~np.isnan(a[i])
        if ok.any():
            a[i] = np.interp(idx, idx[ok], a[i][ok], period=wrap_axis_len)
    return a


def polys_bvh(obs, keep):
    pts, polys = [], []
    for ob in obs:
        base = len(pts)
        co = [ob.matrix_world @ v.co for v in ob.data.vertices]
        pts += co
        for p in ob.data.polygons:
            if keep(ob, p, co):
                polys.append([base + i for i in p.vertices])
    return BVHTree.FromPolygons(pts, polys)


def tee_faces(ob):
    """The tee's faces use the left of the texture; the old hoodie, the right."""
    uv = ob.data.uv_layers.active.data
    out = set()
    for p in ob.data.polygons:
        if uv[p.loop_start].uv.x < TORSO[0] - .01:
            out.add(p.index)
    return out


def add_grid(bm, rows, wrap=True, closed_side=False):
    """Skins rows of equal-length point lists with quads. wrap joins each row's end to its start."""
    verts = [[bm.verts.new(p) for p in row] for row in rows]
    n = len(rows[0])
    for r in range(len(rows) - 1):
        for j in range(n if wrap else n - 1):
            k = (j + 1) % n
            bm.faces.new((verts[r][j], verts[r][k], verts[r + 1][k], verts[r + 1][j]))
    return verts


def tube(bm, path, radius, sides=8, cap=True):
    """A round strip along a path, used for plackets, zips and drawstrings. Returns its faces."""
    rows = []
    path = [Vector(p) for p in path]
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized()
        b = t.cross(a).normalized()
        rad = radius(i / (len(path) - 1)) if callable(radius) else radius
        rows.append([p + (a * math.cos(TAU * s / sides) + b * math.sin(TAU * s / sides)) * rad for s in range(sides)])
    before = set(bm.faces)
    verts = add_grid(bm, rows)
    if cap:
        bm.faces.new(verts[0][::-1])
        bm.faces.new(verts[-1])
    return [f for f in bm.faces if f not in before]


class Layout:
    def __init__(self, who):
        self.who = who
        self.rig = bpy.data.objects[f"Player_{who}_Rig"]
        self.body = bpy.data.objects[f"Player_{who}_Body"]
        self.shirt = bpy.data.objects[f"Player_{who}_Shirt"]
        b = lambda n: self.rig.data.bones["mixamorig:" + n].head_local.copy()
        self.b = b
        self.neck, self.arm, self.fore, self.hand = b("Neck"), b("LeftArm"), b("LeftForeArm"), b("LeftHand")
        self.chest = b("Spine2")


def build_hoodie(who, style):
    L = Layout(who)
    shirt, body = L.shirt, L.body
    rnd = np.random.default_rng(style["seed"])
    tee = tee_faces(shirt)
    co = np.array([v.co for v in shirt.data.vertices])
    tv = sorted({i for p in tee for i in shirt.data.polygons[p].vertices})
    tee_lo, tee_hi = co[tv, 2].min(), co[tv, 2].max()
    arm_x, hand_x = L.arm.x, L.hand.x
    half_x = arm_x + .045
    k_size = arm_x / .205     # the man the sizes below were drawn on
    ay, az = L.arm.y, L.arm.z
    axis_y = (L.chest.y + L.neck.y) * .5
    torso_uv = lambda c: (TORSO, .5 + math.atan2(c.x, -(c.y - axis_y)) / TAU, (c.z - tee_lo) / (tee_hi - tee_lo))

    def sleeve_uv(c):
        r = SLEEVE_L if c.x > 0 else SLEEVE_R
        return r, .5 + math.atan2(c.z - az, c.y - ay) / TAU, (abs(c.x) - arm_x) / (hand_x - arm_x)

    # ---- body of the hoodie: horizontal rings, each measured by rays coming in from outside
    trunk = polys_bvh([body, shirt], lambda ob, p, c: (p.index in tee) if ob is shirt else max(abs(c[i].x) for i in p.vertices) < arm_x + .035)
    N = 128
    hem_z = tee_lo + .034
    top_z = L.neck.z + .012
    M = int((top_z - hem_z) / .0085)
    zs = np.linspace(hem_z, top_z, M)
    th = np.linspace(-math.pi, math.pi, N, endpoint=False)
    R = np.full((M, N), np.nan)
    for i, z in enumerate(zs):
        for j, t in enumerate(th):
            d = Vector((math.sin(t), -math.cos(t), 0))
            hit = trunk.ray_cast(Vector((0, axis_y, z)) + d * .6, -d, .6)
            if hit[0]:
                R[i, j] = (hit[0] - Vector((0, axis_y, z))).length
    R = fill_gaps(R, N)
    R = np.minimum(R, half_x / np.maximum(np.abs(np.sin(th)), 1e-3))
    R = blur(blur(R, 3.0, 1, True), 2.0, 0, False)
    R = blur(np.maximum(R, blur(R, 14.0, 1, True)), 4.0, 1, True)     # cloth bridges the spine and the breastbone, it does not sink into them
    ic = int(np.searchsorted(zs, L.chest.z + .08))
    for i in range(ic - 1, -1, -1):
        R[i] = np.maximum(R[i], R[i + 1] * .9955)         # cloth hangs from the chest instead of following the waist
    for _ in range(6):        # hanging keeps any groove from above, so round the rings out once more
        R = np.maximum(R, blur(R, 5.0, 1, True))
    Zg, Tg = np.meshgrid(zs, th, indexing="ij")
    vv = (Zg - tee_lo) / (tee_hi - tee_lo)
    uu = .5 + Tg / TAU
    du = np.abs(uu - .5)
    band_top = tee_lo + .15 * (tee_hi - tee_lo)
    ease = .018 + .012 * sstep(L.chest.z, hem_z + .1, Zg)
    # Loose body gathered into the rib: a soft overhang above it, a tight band below
    R = R + ease
    overhang = np.exp(-((Zg - band_top - .028) / .03) ** 2) * .007
    in_band = sstep(band_top + .006, band_top - .006, Zg)
    R = R + overhang - in_band * .017
    # Restrained drape: long folds from chest to hem, and a few compression folds above the band
    phase = rnd.uniform(0, TAU, 8)
    drape = (np.sin(Tg * 9 + Zg * 3.5 + phase[0]) * .0026 + np.sin(Tg * 15 - Zg * 5 + phase[1]) * .0016 + np.sin(Tg * 5 + Zg * 8 + phase[2]) * .002) * sstep(L.neck.z - .05, L.chest.z - .02, Zg) * (1 - in_band)
    press = np.sin(Zg * 72 + np.sin(Tg * 3 + phase[3]) * 2.4) * .0012 * np.exp(-((Zg - band_top - .05) / .05) ** 2) * (1 - in_band)
    pull = np.sin((Zg - L.neck.z) * 40 + np.abs(np.sin(Tg)) * 14 + phase[4]) * .0007 * sstep(L.chest.z - .05, L.chest.z + .08, Zg) * sstep(.05, .2, np.abs(np.sin(Tg)))
    # Pockets sit on top of the cloth, matching the painted outlines
    v0, v1 = .17, .40
    t = np.clip((vv - v0) / (v1 - v0), 0, 1)
    edge = .012 + .135 * (1 - .55 * t)
    pocket = sstep(v0, v0 + .012, vv) * sstep(v1, v1 - .012, vv) * sstep(edge, edge - .009, du) * sstep(.012, .02, du)
    R = R + drape + press + pull + pocket * .0062
    # Rib texture cut into the band
    R = R + np.sin(Tg * 92) * .00045 * in_band
    pts = lambda i: [Vector((0, axis_y, zs[i])) + Vector((math.sin(th[j]), -math.cos(th[j]), 0)) * R[i, j] for j in range(N)]
    bm = bmesh.new()
    hem_in = [Vector((p.x * .955, axis_y + (p.y - axis_y) * .955, zs[0] + .013)) for p in pts(0)]    # the hem rolls under, so the cloth shows its thickness
    hem_roll = [Vector((p.x * .988, axis_y + (p.y - axis_y) * .988, zs[0] - .0035)) for p in pts(0)]
    add_grid(bm, [hem_in, hem_roll] + [pts(i) for i in range(M)])

    def r_at(z, t_):
        i = float(np.clip((z - zs[0]) / (zs[-1] - zs[0]) * (M - 1), 0, M - 1.001))
        j = ((t_ + math.pi) / TAU * N) % N
        i0, j0 = int(i), int(j) % N
        fi, fj = i - i0, j - int(j)
        j1 = (j0 + 1) % N
        return float((R[i0, j0] * (1 - fj) + R[i0, j1] * fj) * (1 - fi) + (R[i0 + 1, j0] * (1 - fj) + R[i0 + 1, j1] * fj) * fi)

    # The zipped front opens into a narrow V from the chest
    chest_z = L.chest.z + .135
    slope = .36
    for side in (1, -1):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((side * .006, 0, chest_z)), plane_no=Vector((side, 0, -slope)))
    gone = [f for f in bm.faces if (lambda c: c.y < axis_y and c.z > chest_z and abs(c.x) < .006 + (c.z - chest_z) * slope)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    torso_faces = set(bm.faces)

    def on_torso(z, x, lift=.002):
        t_ = math.asin(max(min(x / max(r_at(z, 0), .01), 1), -1))
        for _ in range(4):
            t_ = math.asin(max(min(x / r_at(z, t_), 1), -1))
        return Vector((x, axis_y - math.cos(t_) * (r_at(z, t_) + lift), z))

    # ---- sleeves: rings around the arm, so the fabric follows the bones
    arm_bvh = polys_bvh([body], lambda ob, p, c: min(abs(c[i].x) for i in p.vertices) > arm_x - .07)
    cut = hand_x - .01
    length = cut - arm_x
    NS = 32
    fs = np.concatenate((np.linspace(-.05, .86, 52), np.linspace(.865, 1., 12)))
    phi = np.linspace(-math.pi, math.pi, NS, endpoint=False)
    wrist = (L.b("LeftHand").z, L.b("LeftHand").y)
    sleeve_faces = {}
    for side in (1, -1):
        phase = rnd.uniform(0, TAU, 6)

        def centre(f):
            x = arm_x + f * length
            xs = (L.arm.x, L.fore.x, L.hand.x)
            return Vector((side * x, float(np.interp(x, xs, (L.arm.y, L.fore.y, L.hand.y))), float(np.interp(x, xs, (L.arm.z, L.fore.z, L.hand.z)))))
        A = np.full((len(fs), NS), np.nan)
        for i, f in enumerate(fs):
            c = centre(f)
            for j, p in enumerate(phi):
                d = Vector((0, math.cos(p), math.sin(p)))
                hit = arm_bvh.ray_cast(c + d * .25, -d, .25)
                if hit[0]:
                    A[i, j] = (hit[0] - c).length
        for j in range(NS):       # skin was removed under the tee, so fill along the arm first
            ok = ~np.isnan(A[:, j])
            if ok.any():
                A[:, j] = np.interp(fs, fs[ok], A[:, j][ok])
        A = fill_gaps(A, NS)
        A = np.minimum(A, .058 * k_size)
        A = blur(blur(A, 1.5, 1, True), 2.5, 0, False)
        Fg, Pg = np.meshgrid(fs, phi, indexing="ij")
        mean_wrist = float(A[np.searchsorted(fs, 1.) - 1].mean())
        loose = .012 + .007 * np.exp(-((Fg - .45) / .3) ** 2)
        cap = sstep(-.05, .13, Fg)       # domes in at the shoulder, so its end stays inside the body when the arm drops
        S = np.maximum(A + loose, .07 * k_size * sstep(.25, .02, Fg))
        S = .025 + (S - .025) * cap
        blouse = np.exp(-((Fg - .84) / .055) ** 2) * .009
        cuff = sstep(.885, .90, Fg)
        S = S + blouse
        S = S * (1 - cuff) + (mean_wrist + .0135 + np.sin(Pg * 28) * .0005) * cuff
        wr = (np.sin(Fg * 44 + np.sin(Pg + phase[0]) * 2.2 + phase[1]) * .0042 * np.exp(-((Fg - .78) / .14) ** 2)
              + np.sin(Fg * 26 + Pg * 2 + phase[2]) * .0042 * np.exp(-((Fg - .47) / .12) ** 2)
              + np.sin(Fg * 15 - Pg * 2 + phase[3]) * .0026 * sstep(.05, .2, Fg) * sstep(.75, .55, Fg)) * (1 - cuff)
        S = S + wr
        rows = []
        for i, f in enumerate(fs):
            c = centre(f)
            rows.append([c + Vector((0, math.cos(p), math.sin(p))) * S[i, j] for j, p in enumerate(phi)])
        c = centre(1.)
        rows.append([c + Vector((-side * .012, math.cos(p), math.sin(p))) * (mean_wrist + .004) for p in phi])    # rolled in at the wrist
        before = set(bm.faces)
        add_grid(bm, rows)
        sleeve_faces[side] = set(bm.faces) - before

    # ---- hood: a continuous ribbon from the lining, over a thick lip, down the outside to where it tucks on the back
    neck_bvh = polys_bvh([body], lambda ob, p, c: max(abs(c[i].x) for i in p.vertices) < .1)
    zn = L.neck.z + .03

    def neck_r(a):
        d = Vector((math.sin(a), math.cos(a), 0))
        hit = neck_bvh.ray_cast(Vector((0, axis_y, zn)) + d * .3, -d, .3)
        return (hit[0] - Vector((0, axis_y, zn))).length if hit[0] else .07
    A_MAX = math.radians(158)
    NA, NT = 72, 30
    angles = np.linspace(-A_MAX, A_MAX, NA)
    nr = blur(np.array([neck_r(a) for a in angles]), 2.0, 0, False)
    hp = rnd.uniform(0, TAU, 6)
    hood_rows, hood_lining = [], []
    for ia, a in enumerate(angles):
        d = abs(a)
        lobe = float(sstep(math.radians(122), 0, d))
        front = float(sstep(math.radians(92), A_MAX, d))
        B = (.02 + .07 * lobe) * k_size
        pile = float(sstep(math.radians(72), math.radians(8), d))     # only the back carries the hood's pile; the sides stay a collar, clear of the shoulders
        D = (.03 + .145 * pile + .02 * float(sstep(math.radians(30), 0, d))) * k_size
        z_rim = L.neck.z + .03 + .012 * lobe - .12 * front
        thick = 1 - .55 * front
        n0 = float(nr[ia])
        ctrl = [(n0 - .002, L.neck.z - .03 - .08 * front), (n0 + .006 * thick, z_rim - .02), (n0 + .016 * thick, z_rim + .004), (n0 + .03 * thick, z_rim - .004),
                (n0 + (.036 + B * .8) * thick, z_rim - D * .3), (n0 + (.036 + B) * thick, z_rim - D * .62), (n0 + (.036 + B * .8) * thick, z_rim - D * .9), (n0 + (.036 + B * .45) * thick, z_rim - D)]
        cp = np.array(ctrl)
        tt = np.linspace(0, len(cp) - 1, NT)
        # Catmull-Rom through the section
        row = []
        for t_ in tt:
            i = min(int(t_), len(cp) - 2)
            f = t_ - i
            p0, p1, p2, p3 = cp[max(i - 1, 0)], cp[i], cp[i + 1], cp[min(i + 2, len(cp) - 1)]
            q = .5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f * f * f)
            rho, z = float(q[0]), float(q[1])
            outer = float(sstep(2.2 / 7, 3.4 / 7, t_ / 7))
            # A centre crease, and soft folds running with the cloth; the outside must also clear the shoulders
            crease = math.exp(-(a / .2) ** 2) * .018 * float(sstep(3 / 7, 6 / 7, t_ / 7))
            fold = (math.sin(a * 7 + t_ * .9 + hp[0]) * .0072 + math.sin(a * 13 - t_ * 1.3 + hp[1]) * .0024) * outer * (1 - front)
            rho += (fold - crease) * outer
            if outer > .5:
                clear = r_at(max(z, zs[0]), (math.pi - a) if a > 0 else (-math.pi - a)) + .005 + .004 * outer
                rho += max(clear - rho, 0) * float(sstep(top_z, top_z - .03, z)) * float(sstep(0, .4, pile))
                rho -= .016 * float(sstep(6.2, 7., t_))      # the loose edge sinks into the cloth, so nothing lifts off the shoulders
            row.append(Vector((math.sin(a) * rho, axis_y + math.cos(a) * rho, z)))
        hood_rows.append(row)
    smooth = np.array([[tuple(p) for p in row] for row in hood_rows])
    smooth = blur(blur(smooth, 2.4, 0, False), .7, 1, False)
    hood_rows = [[Vector(p) for p in row] for row in smooth]
    before = set(bm.faces)
    add_grid(bm, hood_rows, wrap=False)
    hood_faces = set(bm.faces) - before
    hood_tv = {}
    for j, row in enumerate(hood_rows):
        for i, _ in enumerate(row):
            hood_tv[(round(_.x, 5), round(_.y, 5), round(_.z, 5))] = (j / (NA - 1), i / (NT - 1))

    # ---- zip, plackets and drawstrings
    zip_path = [on_torso(z, 0, .003) for z in np.linspace(hem_z - .002, chest_z + .004, 30)]
    before = set(bm.faces)
    tube(bm, zip_path, .0034, 6)
    zip_faces = set(bm.faces) - before
    trim = set()
    for side in (1, -1):
        zz = np.linspace(chest_z - .004, min(L.neck.z + .012, top_z), 26)
        path = [on_torso(z, side * (.006 + max(z - chest_z, 0) * slope), .003) for z in zz]
        before = set(bm.faces)
        tube(bm, path, .0072, 8)
        trim |= set(bm.faces) - before
        # zip tape beside the teeth
        path = [on_torso(z, side * .0088, .0016) for z in np.linspace(hem_z, chest_z, 24)]
        before = set(bm.faces)
        tube(bm, path, .0036, 6)
        trim |= set(bm.faces) - before
    string = set()
    for side, drop in ((1, .14), (-1, .115)):
        a0 = side * math.radians(146)
        start_i = int((a0 + A_MAX) / (2 * A_MAX) * (NA - 1))
        s = hood_rows[start_i][int(NT * .5)]
        path = []
        for k in range(18):
            f = k / 17
            z = s.z - drop * f
            x = s.x + side * (.006 + .012 * math.sin(f * 2.6)) - side * .018 * f
            y_base = on_torso(max(z, hem_z), x, .011).y if z < top_z else s.y
            path.append(Vector((x, min(y_base, s.y + .001), z)))
        before = set(bm.faces)
        tube(bm, path, lambda f: .0026 if f < .92 else .004, 6)
        string |= set(bm.faces) - before

    # ---- UVs from the same regions the painter uses
    layer = bm.loops.layers.uv.verify()

    def set_uv(faces, fn):
        for f in faces:
            vals = [fn(l.vert.co) for l in f.loops]
            us = [q[1] for q in vals]
            wrap = max(us) - min(us) > .5
            for l, (r, u, v) in zip(f.loops, vals):
                l[layer].uv = clothes.to_region(r, 1. if wrap and u < .5 else u, v)
    set_uv(torso_faces & set(bm.faces), torso_uv)
    for side in (1, -1):
        set_uv(sleeve_faces[side], sleeve_uv)
    for f in hood_faces:
        for l in f.loops:
            c = l.vert.co
            u, v = hood_tv[(round(c.x, 5), round(c.y, 5), round(c.z, 5))]
            l[layer].uv = clothes.to_region(HOOD, u, v)
    # Trim borrows painted areas: the dark rib for plackets, the zip line for teeth, plain tee for the strings
    tee_uv = None
    uvd = shirt.data.uv_layers.active.data
    for p in tee:
        tee_uv = uvd[shirt.data.polygons[p].loop_start].uv.copy()
        break
    rib_uv = clothes.to_region(TORSO, .3, .24)      # plain fleece, clear of the pockets
    zip_uv = clothes.to_region(TORSO, .5, .3)
    for faces, uv in ((trim, rib_uv), (zip_faces, zip_uv), (string, tee_uv)):
        for f in faces:
            for l in f.loops:
                l[layer].uv = uv

    hood_set = {v for f in hood_faces for v in f.verts}
    string_set = {v for f in string for v in f.verts}
    new_me = bpy.data.meshes.new("hoodie_v2")
    new_me.materials.append(shirt.data.materials[0])
    hood_marks = {}
    for i, v in enumerate(bm.verts):
        v.index = i
    for v in bm.verts:
        if v in hood_set:
            hood_marks[v.index] = "hood"
        elif v in string_set:
            hood_marks[v.index] = "string"
    # Unity culls back faces, so every piece must face out. The UV layer must share the Shirt's name, or the join splits it in two
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(new_me)
    bm.free()
    new_me.uv_layers.active.name = shirt.data.uv_layers.active.name

    # ---- weights: from the nearest vertices of the old hoodie's torso and sleeves, which already deform well
    old = shirt.data
    uvo = old.uv_layers.active.data
    src_idx = set()
    for p in old.polygons:
        u_, v_ = uvo[p.loop_start].uv
        if not (u_ > HOOD[0] and v_ < HOOD[3]):
            src_idx.update(p.vertices)
    kd = kdtree.KDTree(len(src_idx))
    for i in src_idx:
        kd.insert(old.vertices[i].co, i)
    kd.balance()
    names = [g.name for g in shirt.vertex_groups]
    ob = bpy.data.objects.new("hoodie_v2", new_me)
    shirt.users_collection[0].objects.link(ob)
    groups = {n: ob.vertex_groups.new(name=n) for n in names}
    neck_z = L.neck.z
    for v in new_me.vertices:
        mark = hood_marks.get(v.index)
        if mark == "hood":
            k = float(sstep(neck_z - .08, neck_z + .05, v.co.z))
            groups["mixamorig:Neck"].add([v.index], .15 + .45 * k, "REPLACE")
            groups["mixamorig:Spine2"].add([v.index], .85 - .45 * k, "REPLACE")
            continue
        if mark == "string":
            groups["mixamorig:Spine2"].add([v.index], 1., "REPLACE")
            continue
        total = {}
        for c, i, d in kd.find_n(v.co, 4):
            w = 1 / (d + .004)
            for g in old.vertices[i].groups:
                n = names[g.group]
                total[n] = total.get(n, 0) + g.weight * w
        top = sorted(total.items(), key=lambda kv: -kv[1])[:4]
        s = sum(x for _, x in top) or 1
        for n, x in top:
            groups[n].add([v.index], x / s, "REPLACE")
    for p in new_me.polygons:
        p.use_smooth = True

    # ---- only the tee stays from the old Shirt mesh
    bm = bmesh.new()
    bm.from_mesh(shirt.data)
    bm.faces.ensure_lookup_table()
    uv_ = bm.loops.layers.uv.active
    def tee_hidden(f):
        c = f.calc_center_median()
        return not (c.z < hem_z + .035 or (c.y < axis_y and c.z > chest_z - .06 and abs(c.x) < .035 + max(c.z - chest_z, 0) * slope))     # only what the opening and hem show; the rest could poke through
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.loops[0][uv_].uv.x >= TORSO[0] - .01 or tee_hidden(f)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for v in bm.verts:      # the tee's hem stays just under the rib, so it peeks out instead of flaring past it
        if v.co.z < hem_z + .05:
            t_ = math.atan2(v.co.x, -(v.co.y - axis_y))
            lim = r_at(hem_z + .01, t_) - .006
            rad = math.hypot(v.co.x, v.co.y - axis_y)
            if rad > lim:
                v.co.x *= lim / rad
                v.co.y = axis_y + (v.co.y - axis_y) * lim / rad
    bm.to_mesh(shirt.data)
    bm.free()
    with bpy.context.temp_override(active_object=shirt, object=shirt, selected_objects=[shirt, ob], selected_editable_objects=[shirt, ob]):
        bpy.ops.object.join()
    rips = [((TORSO, u, v), r) for u, v, r in RIPS]
    return rips, tee_uv


def split_hood(who, string_uv):
    """Moves the hood and drawstrings into their own mesh on the same rig and material, so uniforms can leave them off."""
    shirt = bpy.data.objects[f"Player_{who}_Shirt"]
    hood = shirt.copy()
    hood.data = shirt.data.copy()
    hood.name = hood.data.name = f"Player_{who}_Hood"
    shirt.users_collection[0].objects.link(hood)

    def is_hood(f, layer):
        uvs = [l[layer].uv for l in f.loops]
        in_region = all(HOOD[0] - .001 <= u.x <= HOOD[1] + .001 and HOOD[2] - .001 <= u.y <= HOOD[3] + .001 for u in uvs)
        return in_region or all(abs(u.x - string_uv.x) < 1e-4 and abs(u.y - string_uv.y) < 1e-4 for u in uvs)
    for ob, drop_hood in ((shirt, True), (hood, False)):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        layer = bm.loops.layers.uv.active
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if is_hood(f, layer) == drop_hood], context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()
    return len(hood.data.polygons)


def paint_uniform(job, tag, cloth, trim, trousers, seed, badge_top):
    """A clean work shirt and trousers on the same texture layout as the player's own clothes, into Resources/Uniforms."""
    out = os.path.join(clothes.UNITY, "Resources", "Uniforms")
    os.makedirs(out, exist_ok=True)
    style = dict(tag=tag, cloth=cloth, patch=cloth, seed=seed, clean=True, real_strings=True, hole_tone=(.5, .5, .5))
    a = clothes.paint_shirt(style, [], [])
    S = a.shape[0]

    def band(region, v0, v1):
        u0, va = clothes.to_region(region, 0, v0)
        u1, vb = clothes.to_region(region, 1, v1)
        xa, xb, ya, yb = int(u0 * S), int(u1 * S), int((1 - vb) * S), int((1 - va) * S)
        a[ya:yb, xa:xb, :3] = np.array(trim, dtype=np.float32) * (.86 + .14 * a[ya:yb, xa:xb, :3].mean(axis=2, keepdims=True) / max(float(np.mean(cloth)), .01))
    band(TORSO, .03, .15)
    for region in (SLEEVE_L, SLEEVE_R):
        band(region, .9, 1)
    u, v = clothes.to_region(TORSO, .585, .68)      # name badge on the chest
    x, y = int(u * S), int((1 - v) * S)
    a[y:y + 30, x:x + 66, :3] = (.93, .91, .85)
    a[y:y + 9, x:x + 66, :3] = badge_top
    clothes.paint.save(a, os.path.join(out, f"{job}_{tag}_shirt.png"))
    pants = paint_pants(dict(style, denim=trousers, patch=trousers))
    clothes.paint.save(pants, os.path.join(out, f"{job}_{tag}_pants.png"))
    return a, pants


def paint_hoodie(style, rips):
    a = clothes.paint_shirt(style, rips, [])
    S = a.shape[0]
    # The body wraps at centre back, so its two edges fade to one colour and leave no seam
    x0, x1 = int(TORSO[0] * S), int(TORSO[1] * S) - 1
    y0, y1 = int((1 - TORSO[3]) * S), int((1 - TORSO[2]) * S)
    W = 48
    edge = (a[y0:y1, x0:x0 + 1, :3] + a[y0:y1, x1:x1 + 1, :3]) * .5
    fade = (np.arange(W, dtype=np.float32) / W)[None, :, None]
    a[y0:y1, x0:x0 + W, :3] = a[y0:y1, x0:x0 + W, :3] * fade + edge * (1 - fade)
    a[y0:y1, x1 - W + 1:x1 + 1, :3] = a[y0:y1, x1 - W + 1:x1 + 1, :3] * fade[:, ::-1] + edge * (1 - fade[:, ::-1])
    # The hood.s inside (first third of its ribbon) sits in shadow, and its lip is worn pale
    xa, xb = int(HOOD[0] * S), int(HOOD[1] * S)
    y_of = lambda v: int((1 - clothes.to_region(HOOD, 0, v)[1]) * S)
    ramp_y0, ramp_y1 = y_of(.42), y_of(0.)
    a[ramp_y0:ramp_y1, xa:xb, :3] *= np.linspace(1, .46, ramp_y1 - ramp_y0, dtype=np.float32)[:, None, None]
    lip0, lip1 = y_of(.38), y_of(.30)
    a[lip0:lip1, xa:xb, :3] *= .84
    return a


# ---------- cargo trousers ----------
POCKET, FLAP, KNEE = (.84, .98, .34, .62), (.84, .98, .66, .78), (.84, .98, .10, .28)     # unused corners of the pants texture, painted as swatches


def nearest_weights(ob, src):
    """Gives every vertex of ob the blended weights of the closest vertices on src."""
    me = src.data
    kd = kdtree.KDTree(len(me.vertices))
    for v in me.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    names = [g.name for g in src.vertex_groups]
    groups = {n: ob.vertex_groups.new(name=n) for n in names}
    for v in ob.data.vertices:
        total = {}
        for c, i, d in kd.find_n(v.co, 3):
            w = 1 / (d + .004)
            for g in me.vertices[i].groups:
                n = names[g.group]
                total[n] = total.get(n, 0) + g.weight * w
        top = sorted(total.items(), key=lambda kv: -kv[1])[:4]
        s = sum(x for _, x in top) or 1
        for n, x in top:
            groups[n].add([v.index], x / s, "REPLACE")


def shape_pants(who, style):
    """Straight relaxed legs that hang from the thigh and break over the shoes, in place of the leg-hugging tube."""
    L = Layout(who)
    pants = bpy.data.objects[f"Player_{who}_Pants"]
    stash(pants)
    players.subdivide_keep_weights(pants, 1)
    hip, knee = L.b("LeftUpLeg"), L.b("LeftLeg")
    axis_x, axis_y = hip.x, hip.y
    me = pants.data
    co = np.array([v.co for v in me.vertices])
    side = np.sign(co[:, 0])
    X = np.abs(co[:, 0]) - axis_x
    Y = co[:, 1] - axis_y
    Z = co[:, 2].copy()
    low = sstep(hip.z - .12, hip.z - .32, Z)     # 0 at the seat, 1 from mid thigh down
    zlo = Z.min()
    ax = np.interp(Z, (zlo, knee.z, hip.z - .2), (axis_x * .86, axis_x * .82, axis_x * .8))
    ay = np.interp(Z, (zlo, knee.z, hip.z - .2), (axis_x * .95, axis_x * .86, axis_x * .86))
    # Current half widths, measured in slices, so each slice keeps its own rounded section
    bins = np.clip(((Z - zlo) / .02).astype(int), 0, 200)
    hx, hy = np.zeros(201), np.zeros(201)
    for b in np.unique(bins):
        m = (bins == b) & (Z < hip.z - .05)
        if m.any():
            hx[b], hy[b] = np.abs(X[m]).max(), np.abs(Y[m]).max()
    sx = np.maximum(ax / np.maximum(hx[bins], .02), 1) * low + (1 - low)
    sy = np.maximum(ay / np.maximum(hy[bins], .02), 1) * low + (1 - low)
    X, Y = X * sx, Y * sy
    # Length: the hem falls to the shoe, lower at the heel than over the laces
    hem_target = .094 + np.clip(-Y * .32, -.012, .04)
    Z = Z - (zlo - hem_target) * sstep(knee.z - .05, zlo, Z)
    th = np.arctan2(Y, X)
    rnd = np.random.default_rng(style["seed"] + 40)
    ph = rnd.uniform(0, TAU, (2, 6))
    d = np.zeros_like(X)
    for k, s in enumerate((1, -1)):
        m = side == s
        p = ph[k]
        d[m] = ((np.sin(Z[m] * 88 + 2.2 * np.sin(th[m] * 2 + p[0]) + p[1]) * .0058 + np.sin(Z[m] * 41 + th[m] * 2 + p[2]) * .0042) * sstep(.34, .15, Z[m]) * sstep(hem_target[m] - .004, hem_target[m] + .03, Z[m])
                + np.sin(Z[m] * 58 + th[m] * 3 + p[3]) * .0034 * np.exp(-((Z[m] - knee.z) / .07) ** 2)
                + np.sin(th[m] * 5 + Z[m] * 7 + p[4]) * .0026 * sstep(hip.z - .16, hip.z - .3, Z[m]) * sstep(.1, .25, Z[m]))
    X, Y = X + np.cos(th) * d, Y + np.sin(th) * d
    co[:, 0] = side * (X + axis_x)
    co[:, 1] = Y + axis_y
    co[:, 2] = Z
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    return pants, knee, axis_x, axis_y


def add_cargo_details(pants, knee, axis_x, axis_y):
    """Real pieces sewn on the legs: a cargo pocket and flap on each thigh, and one knee patch, on the leg the sheet has it on."""
    bvh = polys_bvh([pants], lambda ob, p, c: True)
    grids = []

    def patch(side, phi_c, phi_w, z0, z1, region, puff, base, nu=14, nv=14):
        """A grid wrapped on the leg, rays finding the cloth, domed so its edges sink into the fabric."""
        rows, uvs = [], []
        for iv in range(nv + 1):
            v = iv / nv
            z = z0 + (z1 - z0) * v
            row, urow = [], []
            for iu in range(nu + 1):
                u = iu / nu
                phi = phi_c + (u - .5) * phi_w
                d = Vector((side * math.cos(phi), math.sin(phi), 0))
                c = Vector((side * axis_x, axis_y, z))
                hit = bvh.ray_cast(c + d * .4, -d, .4)
                rho = (hit[0] - c).length if hit[0] else axis_x * .85
                dome = (math.sin(u * math.pi) ** .3) * (math.sin(v * math.pi) ** .3)
                row.append(c + d * (rho + base + puff * dome - .0025 * (iu in (0, nu) or iv in (0, nv))))
                urow.append((region[0] + (region[1] - region[0]) * u, region[2] + (region[3] - region[2]) * v))
            rows.append(row)
            uvs.append(urow)
        grids.append((rows, uvs))
    for side in (1, -1):
        z0, z1 = knee.z + .075, knee.z + .225
        patch(side, -.38, 1.4, z0, z1, POCKET, .0105, .0015)
        patch(side, -.38, 1.47, z1 - .03, z1 + .022, FLAP, .005, .0125, 14, 6)
    # The sheet has the patch on the knee at the viewer's left
    patch(-1, -1.45, 1.25, knee.z - .075, knee.z + .075, KNEE, .0018, .0032)
    bm = bmesh.new()
    layer = bm.loops.layers.uv.verify()
    for rows, uvs in grids:
        vs = [[bm.verts.new(p) for p in r] for r in rows]
        for i in range(len(rows) - 1):
            for j in range(len(rows[0]) - 1):
                f = bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
                for l, q in zip(f.loops, (uvs[i][j], uvs[i][j + 1], uvs[i + 1][j + 1], uvs[i + 1][j])):
                    l[layer].uv = q
    # Each grid faces away from its own leg's axis
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        out = Vector((c.x - math.copysign(axis_x, c.x), c.y - axis_y, 0))
        if f.normal.dot(out) < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("cargo")
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.active.name = pants.data.uv_layers.active.name
    me.materials.append(pants.data.materials[0])
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("cargo", me)
    pants.users_collection[0].objects.link(ob)
    nearest_weights(ob, pants)
    with bpy.context.temp_override(active_object=pants, object=pants, selected_objects=[pants, ob], selected_editable_objects=[pants, ob]):
        bpy.ops.object.join()


def paint_pants(style):
    a = clothes.paint.load(os.path.join(clothes.paint.CLEAN, f"{style['tag']}_pants.png"))
    rng = np.random.default_rng(style["seed"] + 100)
    island = clothes.paint.island_mask(a, .12)
    S = a.shape[0]
    tone = np.array(style["denim"], dtype=np.float32)
    lum = a[..., :3].mean(axis=2, keepdims=True)
    gain = float(tone.mean() / max(lum[island].mean(), .01))
    a[..., :3] = np.where(island[..., None], lum * gain * (tone / tone.mean()), a[..., :3])
    if not style.get("clean"):       # uniforms and customers' clothes stay unworn
        a = clothes.paint.wear(a, rng, [], radius=1, island=island, fray_w=.4, grime=.55)
        a = clothes.paint.ragged_hem(a, rng, island, 50, .22)

    def swatch(region, colour, stitch):
        x0, x1, y0, y1 = int(region[0] * S), int(region[1] * S), int((1 - region[3]) * S), int((1 - region[2]) * S)
        h, w = y1 - y0, x1 - x0
        n = .84 + .24 * clothes.paint.smooth_noise(rng, h, w, 30)[..., None] + .08 * rng.random((h, w, 1), dtype=np.float32)
        a[y0:y1, x0:x1, :3] = np.array(colour, dtype=np.float32) * n
        a[y0:y1, x0:x1, 3] = 1
        band = max(5, h // 40)
        for e in (a[y0:y0 + band, x0:x1], a[y1 - band:y1, x0:x1], a[y0:y1, x0:x0 + band], a[y0:y1, x1 - band:x1]):
            e[..., :3] *= .6
        gap = max(9, w // 22)
        ins = band + 8
        for x in range(x0 + ins, x1 - ins, gap):
            for yy in (y0 + ins, y1 - ins - 4):
                a[yy:yy + 4, x:x + gap // 2, :3] = stitch
        for y in range(y0 + ins, y1 - ins, gap):
            for xx in (x0 + ins, x1 - ins - 4):
                a[y:y + gap // 2, xx:xx + 4, :3] = stitch
    pale = np.array((.62, .6, .52), dtype=np.float32)
    worn = a[island][:, :3].mean(axis=0)      # pieces match the cloth after its wear, not the tone before it
    swatch(POCKET, worn * 1.14, pale)
    swatch(FLAP, worn * 1.04, pale)
    if style.get("clean"):       # the knee piece reads as plain cloth, with no patch to show
        x0, x1, y0, y1 = int(KNEE[0] * S), int(KNEE[1] * S), int((1 - KNEE[3]) * S), int((1 - KNEE[2]) * S)
        a[y0:y1, x0:x1, :3] = worn
    else:
        swatch(KNEE, np.array(style["patch"], dtype=np.float32), pale)
    return a


# ---------- sneakers ----------
WIDTH = ((0, .1), (.03, .6), (.12, .84), (.36, .74), (.62, 1.), (.8, .96), (.93, .72), (.985, .36), (1, .06))
TOP = ((0, .092), (.1, .108), (.24, .118), (.36, .118), (.47, .094), (.6, .074), (.78, .056), (.92, .048), (1, .03))


def build_shoes(who):
    shoes = bpy.data.objects[f"Player_{who}_Shoes"]
    stash(shoes)
    co = np.array([v.co for v in shoes.data.vertices])
    left = co[co[:, 0] > 0]
    y_heel, y_toe = float(left[:, 1].max()) + .004, float(left[:, 1].min()) - .004
    cx = float((left[:, 0].max() + left[:, 0].min()) / 2)
    half = float(left[:, 0].max() - left[:, 0].min()) / 2 * 1.22
    length = y_heel - y_toe
    scale = length / .285          # the heights were drawn for a men's shoe
    w_at = lambda s: float(np.interp(s, *zip(*WIDTH))) * half
    top_at = lambda s: float(np.interp(s, *zip(*TOP))) * scale
    bm = bmesh.new()
    layer = bm.loops.layers.uv.verify()
    marks, uppers = {}, {}
    NS, NA = 54, 26
    ss = (1 - np.cos(np.linspace(0, math.pi, NS))) / 2
    spring = lambda s: .013 * scale * float(sstep(.8, 1., s)) ** 1.6
    sole_h = lambda s: (.031 - .009 * float(sstep(.3, .9, s))) * scale
    for side in (1, -1):
        foot, toe = (f"mixamorig:{'Left' if side > 0 else 'Right'}{b}" for b in ("Foot", "ToeBase"))
        x0 = side * cx
        y = lambda s: y_heel + (y_toe - y_heel) * s
        # Sole: the outline as rings, from the tread up to a slightly proud rim
        ring_s = np.concatenate((ss, ss[-2:0:-1]))
        ring_sign = np.concatenate((np.ones(NS), -np.ones(NS - 2)))
        levels = ((0., .93), (.1, .985), (.55, 1.03), (.9, 1.045), (1., 1.0), (1.02, .9))
        rows, row_uv = [], []
        for lv, (k, g) in enumerate(levels):
            row, ur = [], []
            for i, (s, sgn) in enumerate(zip(ring_s, ring_sign)):
                row.append(Vector((x0 + w_at(s) * g * sgn, y(s) + (.5 - s) * (g - 1) * .08, spring(s) + sole_h(s) * k)))
                ur.append((.5 + .5 * i / len(ring_s), .05 + .9 * lv / (len(levels) - 1)))
            rows.append(row)
            row_uv.append(ur)
        before = set(bm.faces)
        vs = add_grid(bm, rows)
        new = set(bm.faces) - before
        new.add(bm.faces.new(vs[0][::-1]))
        vmap = {vs[l][i]: row_uv[l][i] for l in range(len(rows)) for i in range(len(ring_s))}
        for f in new:
            for l in f.loops:
                l[layer].uv = vmap[l.vert]
            f.material_index = 1
        for v in vmap:
            marks[v] = (foot, toe)
        # Upper: a cross section for every station from heel to toe
        rows, ruv = [], []
        for s in ss:
            w = w_at(s) * .985
            z0 = spring(s) + sole_h(s) * .98
            h = max(top_at(s) + spring(s) - z0, .004)
            row, ur = [], []
            for j in range(NA):
                a = j / (NA - 1)
                ca, sa = math.cos(math.pi * a), math.sin(math.pi * a)
                row.append(Vector((x0 + math.copysign(abs(ca) ** .62, ca) * w - side * .006 * abs(sa), y(s), z0 + h * abs(sa) ** .78)))    # the crown leans to the inner side
                ur.append((.01 + .47 * a, .01 + .98 * float(s)))
            rows.append(row)
            ruv.append(ur)
        before = set(bm.faces)
        vs = add_grid(bm, rows, wrap=False)
        vmap = {vs[i][j]: ruv[i][j] for i in range(NS) for j in range(NA)}
        for f in set(bm.faces) - before:
            for l in f.loops:
                l[layer].uv = vmap[l.vert]
            uppers[f] = (x0, (y_heel - f.calc_center_median().y) / length)
        for v in vmap:
            marks[v] = (foot, toe)

        def on_upper(s, a, lift=.0015):
            i = min(int(np.searchsorted(ss, s)), NS - 1)
            j = int(a * (NA - 1))
            f = min(a * (NA - 1) - j, 1)
            p = rows[i][j] * (1 - f) + rows[i][min(j + 1, NA - 1)] * f
            c = Vector((x0, p.y, spring(s) + sole_h(s)))
            return p + (p - c).normalized() * lift
        lace_uv, tape_uv = (.76, .02), (.2, .36)

        def add_trim(path, radius, uv, sides=6):
            before = set(bm.faces)
            tube(bm, path, radius, sides)
            for f in set(bm.faces) - before:
                for l in f.loops:
                    l[layer].uv = uv
                    marks[l.vert] = (foot, toe)
        # Laces: crossed bars over a raised eyestay, then the toe cap and heel counter seams
        for a in (.34, .66):
            add_trim([on_upper(float(s), a, .0012) for s in np.linspace(.34, .64, 14)], .0042, tape_uv, 5)
        for k in range(6):
            s0 = .365 + k * .05
            add_trim([on_upper(s0, a) for a in np.linspace(.32, .68, 9)], .0027, lace_uv)
        add_trim([on_upper(.79 + .03 * (a - .5) ** 2, a, .0007) for a in np.linspace(.02, .98, 24)], .0024, tape_uv, 5)
        add_trim([on_upper(.125, a, .0007) for a in np.linspace(.02, .98, 18)], .0024, tape_uv, 5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    for f, (fx, fs) in uppers.items():     # the uppers are open surfaces, which recalculating can leave inside out
        c = f.calc_center_median()
        if f.normal.dot(c - Vector((fx, c.y, spring(fs) + sole_h(fs)))) < 0:
            f.normal_flip()
    me = bpy.data.meshes.new(shoes.name)
    me.materials.append(shoes.data.materials[0])
    me.materials.append(shoes.data.materials[1])
    bm.verts.index_update()
    weight = {}
    for v, (foot, toe) in marks.items():
        k = float(sstep(.58, .72, (y_heel - v.co.y) / length))
        weight[v.index] = (foot, toe, k)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.active.name = "UVMap"
    shoes.data = me
    for p in me.polygons:
        p.use_smooth = True
    for g in list(shoes.vertex_groups):
        shoes.vertex_groups.remove(g)
    for i, (foot, toe, k) in weight.items():
        for name, w in ((foot, 1 - k), (toe, k)):
            if w > 0:
                g = shoes.vertex_groups.get(name) or shoes.vertex_groups.new(name=name)
                g.add([i], w, "REPLACE")


def paint_shoes(style):
    rng = np.random.default_rng(style["seed"] + 200)
    S = 1024
    n = clothes.paint.smooth_noise
    a = np.ones((S, S, 4), dtype=np.float32)
    mott = (.82 + .3 * n(rng, S, S, 90) + .2 * n(rng, S, S, 12) + .07 * rng.random((S, S), dtype=np.float32))[..., None]
    a[..., :3] = np.array(style["shoe"], dtype=np.float32) * mott * .8
    v = np.linspace(1, 0, S, dtype=np.float32)[:, None]    # v runs heel to toe up the image
    u = np.linspace(0, 1, S, dtype=np.float32)[None, :]
    # Toe cap and heel counter a shade darker, with dust near the sole on both sides and at the toe
    cap = sstep(.78, .80, v) + sstep(.13, .11, v)
    a[..., :3] *= (1 - .2 * np.clip(cap, 0, 1))[..., None]
    low = np.exp(-((u - .01) / .09) ** 2) + np.exp(-((u - .49) / .09) ** 2)
    dust = np.clip(low * (.08 + .5 * n(rng, S, S, 30)) + sstep(.9, 1., v) * .4 * n(rng, S, S, 20), 0, .5)[..., None]
    a[..., :3] = a[..., :3] * (1 - dust) + np.array((.56, .5, .41), dtype=np.float32) * dust
    a[:, S // 2:, :3] = np.array((.74, .7, .6), dtype=np.float32) * (.92 + .1 * rng.random((S, S - S // 2, 1), dtype=np.float32))     # lace tile
    h, w = 256, 512
    sole = np.ones((h, w, 4), dtype=np.float32)
    sole[..., :3] = np.array((.74, .68, .55), dtype=np.float32) * (.88 + .16 * n(rng, h, w, 40) + .05 * rng.random((h, w), dtype=np.float32))[..., None]
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]        # top of image = top of sole
    grime = np.clip(sstep(.45, 1, yy) * (.5 + .8 * n(rng, h, w, 60)) + .26 * n(rng, h, w, 12), 0, .8)[..., None]
    sole[..., :3] = sole[..., :3] * (1 - grime) + np.array((.3, .25, .2), dtype=np.float32) * grime
    sole[int(h * .3):int(h * .34), :, :3] *= .55        # the groove round the sidewall
    return a, sole


STYLES = {
    "Male": dict(clothes.STYLE["Male"], real_strings=True, cloth=(.40, .215, .225), patch=(.36, .37, .26), stitch=(.6, .57, .46), hole_tone=(.26, .2, .17), denim=(.30, .31, .35), shoe=(.34, .27, .2)),
    "Female": dict(clothes.STYLE["Female"], real_strings=True, cloth=(.34, .36, .24), patch=(.43, .30, .2), stitch=(.62, .56, .44), hole_tone=(.24, .22, .17), denim=(.30, .31, .35), shoe=(.34, .27, .2)),
}


def save_tex(name, a):
    path = os.path.join(clothes.TEX, name + ".png")
    clothes.paint.save(a, path)
    for im in bpy.data.images:
        if im.name == name + ".png":
            im.reload()
    return path


def calm_normal(name, keep=.3):
    """The source normal map is fine fur-like noise at full strength. Pulled most of the way to flat, it reads as cloth."""
    path = os.path.join(clothes.TEX, name + ".png")
    a = clothes.paint.load(path)
    a[..., :3] = a[..., :3] * keep + np.array((.5, .5, 1.), dtype=np.float32) * (1 - keep)
    clothes.paint.save(a, path)


def soften_fold_normals(who, iterations=14):
    """The head folds steeply into the eye sockets, nostrils and lips. Those walls keep their shape, but take the normal of the smoothed head,
    so game lighting reads them as skin instead of a hard band. Unity must import these normals rather than recalculate them."""
    body = bpy.data.objects[f"Player_{who}_Body"]
    me = body.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    eyes = np.array([v.co for v in bpy.data.objects[f"Player_{who}_Eyes"].data.vertices])
    head = co[:, 2] > eyes[:, 2].mean() - .15      # above the chin
    e = np.empty(len(me.edges) * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    count = np.zeros(n)
    np.add.at(count, e[:, 0], 1)
    np.add.at(count, e[:, 1], 1)
    p = co.copy()
    for _ in range(iterations):
        s = np.zeros_like(p)
        np.add.at(s, e[:, 0], p[e[:, 1]])
        np.add.at(s, e[:, 1], p[e[:, 0]])
        q = s / np.maximum(count, 1)[:, None]
        p[head] = (p * .4 + q * .6)[head]
    tmp = me.copy()
    tmp.vertices.foreach_set("co", p.ravel())
    tmp.update()
    soft = np.array([v.vector for v in tmp.vertex_normals])
    bpy.data.meshes.remove(tmp)
    sharp = np.array([v.vector for v in me.vertex_normals])
    # 1 where the surface turns well away from the smoothed head, 0 on open skin
    k = sstep(.82, .45, (sharp * soft).sum(axis=1))[:, None] * head[:, None]
    out = sharp * (1 - k) + soft * k
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
    me.normals_split_custom_set_from_vertices([tuple(v) for v in out])
    print("OUTFIT", who, "fold normals softened on", int((k[:, 0] > .05).sum()), "of", n)


def build_all():
    for who, style in STYLES.items():
        tag = style["tag"]
        stash(bpy.data.objects[f"Player_{who}_Shirt"])
        rips, string_uv = build_hoodie(who, style)
        split_hood(who, string_uv)
        save_tex(f"{tag}_shirt", paint_hoodie(style, rips))
        pants, knee, ax, ay = shape_pants(who, style)
        add_cargo_details(pants, knee, ax, ay)
        save_tex(f"{tag}_pants", paint_pants(style))
        calm_normal(f"{tag}_pants_n")
        build_shoes(who)
        upper, sole = paint_shoes(style)
        save_tex(f"{tag}_sole", sole)
        players.height_normal(save_tex(f"{tag}_shoes", upper), os.path.join(clothes.TEX, f"{tag}_shoes_n.png"), 2.5, 4)
        soften_fold_normals(who)
        station_shirt, station_pants = paint_uniform("station", tag, (.075, .23, .25), (.06, .17, .18), (.46, .4, .3), style["seed"], (.56, .16, .13))
        paint_uniform("fib", tag, (.33, .1, .2), (.93, .55, .17), (.14, .14, .16), style["seed"], (.93, .55, .17))
        if tag == "m":       # the shift manager wears the same
            manager = os.path.join(clothes.UNITY, "Resources", "Manager")
            clothes.paint.save(station_shirt, os.path.join(manager, "shirt.png"))
            clothes.paint.save(station_pants, os.path.join(manager, "pants.png"))
        print("OUTFIT", who, {k: len(bpy.data.objects[f"Player_{who}_{k}"].data.polygons) for k in ("Shirt", "Hood", "Pants", "Shoes")})


if __name__ == "__main__":
    build_all()
