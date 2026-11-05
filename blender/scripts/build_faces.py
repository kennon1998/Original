"""Face pass for both players, fitted to the Nov 4 8-panel sheet and the head-detail panels behind it.
1. Moves the head mesh so its features land on the sheet's measured features.
2. Paints the sheet's face on by front projection, which now lines up with the mesh.
3. Replaces the hair with locks grown from the scalp: tousled short hair for him, swept hair and a full ponytail for her.
Run after the pristine characters load and before build_starter_clothes.py, which exports them."""
import math, os, random, shutil
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX = os.path.join(ROOT, "blender", "textures", "char")
CLEAN = os.path.join(ROOT, "blender", "textures", "char_clean")
REF = os.path.join(ROOT, "original Design", "character model")
UNITY_TEX = os.path.join(ROOT, "BigCity", "Assets", "GasStation", "Textures", "Char")

# Features in millimetres: half width from the centre line, and height from the eye line. (mesh x, mesh z), (sheet x, sheet z)
FEATURES = {
    "Male": dict(
        tag="m", file="ChatGPT Image Nov 2, 2026, 06_02_50 AM.png", centre=1071.0, eye_row=639.6, mm_per_px=1.0,
        ear=(-70, -30), iris=(.42, .27, .16), lid=(4.0, -5.0),
        opening=((19, 22, 26, 31, 36, 40, 44, 46.5), (-3.8, .8, 3, 4, 3.6, 2.4, .6, -1), (-3.8, -4.4, -4.8, -5, -4.8, -4, -2.6, -1.2)),
        crown_tuck=13,               # the skull sits lower under the hair, to leave room for its volume
        sculpt=[((61, -62, -84), 11, (2, 0, -2), None), ((52, -105, -58), 17, (-3.5, 0, 0), None), ((0, -128, -104), 16, (0, -3, 0), None), ((20, -125, -106), 10, (1, -1, -1), None)],
        undercut=(-112, -180, 12, 4),     # upper lid raised: the sheet's opening is 9 mm, the model's 7.25
        sheet={"eye distance": 64, "forehead": 68, "hair top": 125, "hair width": 84},
        track=[("eye outer corner, off centre", (46, 0), 0, 47.5), ("brow peak above eye line", (40, 25), 2, 20.6), ("nose base below eye line", (0, -48), 2, -44.5),
               ("mouth corner, off centre", (28, -72), 0, 30), ("mouth line below eye line", (0, -72), 2, -67.5), ("chin below eye line", (0, -110), 2, -113), ("jaw half width at -78", (58, -78), 0, 60)],
        points=[
            ((21.7, 0), (18, 0)), ((46, 0), (47.5, 0)),                       # eye corners
            ((13, 23), (12, 17.6)), ((40, 25), (39, 20.6)), ((57, 15), (57, 8.6)),   # brow
            ((20, -45), (19.5, -43.4)), ((0, -48), (0, -44.5)), ((0, -33), (0, -32)),   # nose
            ((28, -72), (30, -67)), ((0, -65), (0, -60)), ((0, -72), (0, -67.5)), ((0, -85), (0, -78)),   # mouth
            ((0, -110), (0, -114)), ((28, -104), (30, -107)), ((50, -92), (52, -95)), ((58, -78), (62, -80)), ((67, -60), (64, -60)),   # chiseled: a straight line from the jaw's angle to the chin
        ]),
    "Female": dict(
        tag="f", file="ChatGPT Image Nov 2, 2026, 06_09_00 AM.png", centre=913.3, eye_row=653.0, mm_per_px=1.016,
        ear=(-56, -22), iris=(.46, .29, .17), lid=(4.9, -5.2),
        opening=((18.5, 22, 26, 31, 36, 40, 43, 45.5), (-3.8, 1, 3.6, 4.9, 4, 2.2, .7, -.5), (-3.8, -4.7, -5.1, -5.2, -4.6, -3.4, -2, -.7)),
        crown_tuck=2,
        lash_limit=46,               # the sheet's lashes stop at the eye corner
        sculpt=[((30, -105, -95), 20, (-2, 1, 3), None), ((0, -108, -100), 22, (0, -2, 0), None), ((35, -85, -100), 16, (-1, 0, 2.5), None)],
        undercut=(-100, -165, 11, 3),      # the heavy jowl the base mesh has
        sheet={"eye distance": 61.6, "forehead": 68, "hair top": 122, "hair width": 81},
        track=[("eye outer corner, off centre", (43, 0), 0, 46.4), ("brow peak above eye line", (37, 21), 2, 23.4), ("nose base below eye line", (0, -44), 2, -42.7),
               ("mouth corner, off centre", (23, -62), 0, 24.9), ("mouth line below eye line", (0, -62), 2, -61.6), ("chin below eye line", (0, -102), 2, -100.6), ("jaw half width at -65", (60, -65), 0, 52.8)],
        points=[
            ((20, 0), (17, 0)), ((43, 0), (46.4, 0)),
            ((13, 16), (12.9, 14.2)), ((37, 21), (39.3, 23.4)), ((50, 15), (53.5, 15.2)),
            ((15, -40), (15.2, -40.6)), ((0, -44), (0, -42.7)), ((0, -32), (0, -30.5)),
            ((23, -62), (24.9, -61.6)), ((0, -55), (0, -55.5)), ((0, -62), (0, -61.6)), ((0, -72), (0, -74.2)),
            ((0, -102), (0, -100.6)), ((26, -94), (28, -94)), ((48, -84), (43, -84)), ((60, -65), (55, -65)), ((67, -49), (61, -49)),     # rounder than the sheet's reading, by request
        ]),
}
# Places that must stay put, so the skull, ears and neck don't drift: x, height from the eye line
FIXED = [(0, 125), (55, 105), (76, 60), (78, 10), (88, -10), (86, -45), (0, -185), (45, -180), (60, -165)]


# The sheet's face edge, half width by height from the eye line
JAW_OUTLINE = {"Male": ((-118, -112, -102, -90, -78, -60, 0), (6, 26, 44, 56, 60, 64, 70)), "Female": ((-103, -99, -92, -77, -57, -37, 0), (6, 10, 30, 49, 58, 61, 64))}


def sstep(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def thin_plate(src, dst):
    """Returns a smooth 2D warp through the point pairs."""
    def phi(r2):
        return .5 * r2 * np.log(np.maximum(r2, 1e-12))
    n = len(src)
    d2 = ((src[:, None] - src[None]) ** 2).sum(2)
    K = phi(d2)
    P = np.hstack([np.ones((n, 1)), src])
    A = np.zeros((n + 3, n + 3))
    A[:n, :n] = K + np.eye(n) * 1e-9
    A[:n, n:] = P
    A[n:, :n] = P.T
    b = np.zeros((n + 3, 2))
    b[:n] = dst - src
    w = np.linalg.solve(A, b)

    def warp(q):
        d = ((q[:, None] - src[None]) ** 2).sum(2)
        return q + phi(d) @ w[:n] + np.hstack([np.ones((len(q), 1)), q]) @ w[n:]
    return warp


def eye_opening(body, eyes, eye_z):
    """Height of the visible eye's top and bottom at each distance off the centre line, by rays from the front."""
    tb = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [p.vertices for p in body.data.polygons])
    te = BVHTree.FromPolygons([v.co.copy() for v in eyes.data.vertices], [p.vertices for p in eyes.data.polygons])
    ahead = Vector((0, 1, 0))
    xs, tops, bots = [], [], []
    for gx in np.arange(10, 60, 1.0):
        hits = []
        for gz in np.arange(-14, 14, .25):
            o = Vector((gx / 1000, -.4, eye_z + gz / 1000))
            hb, he = tb.ray_cast(o, ahead, 1), te.ray_cast(o, ahead, 1)
            if he[0] is not None and (hb[0] is None or he[3] < hb[3]):
                hits.append(gz)
        if hits:
            xs.append(gx)
            tops.append(max(hits))
            bots.append(min(hits))
    return np.array(xs), np.array(tops), np.array(bots)


def shape_opening(who, spec, eye_z):
    """Moves the lids so the eye's outline matches the sheet's."""
    body = bpy.data.objects[f"Player_{who}_Body"]
    eyes = bpy.data.objects[f"Player_{who}_Eyes"]
    lashes = bpy.data.objects.get(f"Player_{who}_Lashes")
    wx, wt, wb = spec["opening"]
    front = min(v.co.y for v in eyes.data.vertices) + .02
    for _ in range(3):
        xs, tops, bots = eye_opening(body, eyes, eye_z)
        d_top, d_bot = np.interp(xs, wx, wt) - tops, np.interp(xs, wx, wb) - bots
        for ob in filter(None, (body, lashes)):
            co = np.array([v.co for v in ob.data.vertices])
            a, R = np.abs(co[:, 0]) * 1000, (co[:, 2] - eye_z) * 1000
            top, bot = np.interp(a, xs, tops), np.interp(a, xs, bots)
            dt, db = np.interp(a, xs, d_top, left=0, right=0), np.interp(a, xs, d_bot, left=0, right=0)
            up = R >= (top + bot) / 2
            move = np.where(up, dt * sstep(9, 0, R - top), db * sstep(7, 0, bot - R)) * (co[:, 1] < front) * (a > 8) * (a < 58)
            co[:, 2] += move / 1000
            ob.data.vertices.foreach_set("co", co.ravel())
            ob.data.update()
    xs, tops, bots = eye_opening(body, eyes, eye_z)
    print(f"FACE {who} opening x {xs.min():.0f}..{xs.max():.0f}, top {tops.max():.1f}, bottom {bots.min():.1f}; at 31: {np.interp(31, xs, tops):.1f}/{np.interp(31, xs, bots):.1f}, at 40: {np.interp(40, xs, tops):.1f}/{np.interp(40, xs, bots):.1f}")


def head_weights(ob):
    gi = {g.name: g.index for g in ob.vertex_groups}
    wanted = {gi[n] for n in ("mixamorig:Head", "mixamorig:Jaw", "mixamorig:LeftEye", "mixamorig:RightEye") if n in gi}
    return np.array([sum(g.weight for g in v.groups if g.group in wanted) for v in ob.data.vertices])


def fit_mesh(who, spec):
    """Moves the face to the sheet's proportions, in the front view. Eyes keep their shape and only slide."""
    body = bpy.data.objects[f"Player_{who}_Body"]
    eyes = bpy.data.objects[f"Player_{who}_Eyes"]
    ev = np.array([v.co for v in eyes.data.vertices])
    eye_z = float(ev[:, 2].mean())
    src, dst = [], []
    for (mx, mz), (rx, rz) in spec["points"]:
        for s in ((1, -1) if mx > 0 else (1,)):
            src.append((s * mx, mz))
            dst.append((s * rx, rz))
    for x, z in FIXED:
        for s in ((1, -1) if x > 0 else (1,)):
            src.append((s * x, z))
            dst.append((s * x, z))
    warp = thin_plate(np.array(src, float), np.array(dst, float))

    def apply(ob, rigid_sides=False, smooth=0):
        co = np.array([v.co for v in ob.data.vertices])
        q = np.stack([co[:, 0] * 1000, (co[:, 2] - eye_z) * 1000], axis=1)
        delta = (warp(q) - q) / 1000
        w = sstep(.03, -.085, co[:, 1]) * sstep(-.2, -.12, co[:, 2] - eye_z)     # front of the head, above the neck
        if rigid_sides:
            for s in (1, -1):
                side = co[:, 0] * s > 0
                delta[side] = delta[side].mean(0)
            delta[:, 0] = 0
        delta = delta * w[:, None]
        if smooth:
            edges = np.array([e.vertices for e in ob.data.edges])
            count = np.zeros(len(co))
            np.add.at(count, edges.ravel(), 1)
            for _ in range(smooth):
                total = np.zeros_like(delta)
                np.add.at(total, edges[:, 0], delta[edges[:, 1]])
                np.add.at(total, edges[:, 1], delta[edges[:, 0]])
                delta = delta * .5 + total / np.maximum(count, 1)[:, None] * .5
        co[:, 0] += delta[:, 0]
        co[:, 2] += delta[:, 1]
        ob.data.vertices.foreach_set("co", co.ravel())
        ob.data.update()
    keep = head_weights(body) > .02
    co0 = np.array([v.co for v in body.data.vertices])
    apply(body, smooth=14)
    co1 = np.array([v.co for v in body.data.vertices])
    co1[~keep] = co0[~keep]
    x_, y_, r_ = np.abs(co1[:, 0]) * 1000, co1[:, 1] * 1000, (co1[:, 2] - eye_z) * 1000
    for (cx, cy, cr), radius, (dx, dy, dz), above in spec["sculpt"]:
        g = np.exp(-((x_ - cx) ** 2 + (y_ - cy) ** 2 + (r_ - cr) ** 2) / radius ** 2) * keep
        if above is not None:
            g = g * sstep(above, above + 2, r_)
        co1[:, 0] += np.sign(co1[:, 0]) * dx * g / 1000
        co1[:, 1] += dy * g / 1000
        co1[:, 2] += dz * g / 1000
    top_, bottom_, dy_, dz_ = spec["undercut"]
    g = sstep(58, 32, x_) * sstep(-40, -80, y_) * sstep(top_, top_ - 20, r_) * sstep(bottom_, bottom_ + 35, r_)
    co1[:, 1] += dy_ * g / 1000
    co1[:, 2] += dz_ * g / 1000
    co1[:, 2] -= spec["crown_tuck"] * sstep(72, 108, r_) * keep / 1000
    body.data.vertices.foreach_set("co", co1.ravel())
    body.data.update()
    apply(eyes, rigid_sides=True)
    lashes = bpy.data.objects.get(f"Player_{who}_Lashes")
    if lashes:
        apply(lashes)
        la = np.array([v.co for v in lashes.data.vertices])
        limit = spec["lash_limit"] / 1000
        far = np.abs(la[:, 0]) > limit
        la[far, 0] = np.sign(la[far, 0]) * (limit + (np.abs(la[far, 0]) - limit) * .25)
        lashes.data.vertices.foreach_set("co", la.ravel())
        lashes.data.update()
    shape_opening(who, spec, eye_z)
    return eye_z


def load_image(name):
    im = bpy.data.images.get(name)
    if im is None:
        im = bpy.data.images.load(os.path.join(TEX, name))
    return im


def pixels(im):
    W, H = im.size
    return np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)


def source(name):
    """The untouched texture, saved aside the first time this pass runs."""
    os.makedirs(CLEAN, exist_ok=True)
    keep = os.path.join(CLEAN, name)
    if not os.path.exists(keep):
        shutil.copy(os.path.join(TEX, name), keep)
    im = bpy.data.images.load(keep, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    a = pixels(im)
    bpy.data.images.remove(im)
    return a


def write(name, a):
    h, w = a.shape[:2]
    path = os.path.join(TEX, name)
    tmp = bpy.data.images.new("write_" + name, w, h, alpha=True)
    tmp.colorspace_settings.name = "Non-Color"
    tmp.pixels.foreach_set(a.astype(np.float32).ravel())
    tmp.filepath_raw = path
    tmp.file_format = "PNG"
    tmp.save()
    bpy.data.images.remove(tmp)
    im = bpy.data.images.get(name)
    if im:
        im.reload()
    if not os.environ.get("FACE_PREVIEW"):
        os.makedirs(UNITY_TEX, exist_ok=True)
        shutil.copy(path, os.path.join(UNITY_TEX, name))


def to_linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 1e-6, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def box_blur(a, r):
    out = a
    for axis in (0, 1):
        c = np.cumsum(np.concatenate([np.take(out, [0] * (r + 1), axis=axis), out, np.take(out, [-1] * r, axis=axis)], axis=axis), axis=axis)
        n = out.shape[axis]
        out = (np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), axis=axis) - np.take(c, np.arange(0, n), axis=axis)) / (2 * r + 1)
    return out


def paint_face(who, spec, eye_z):
    """Front-projects the sheet's face onto the fitted head, carries its skin tone over the whole body, and shades in stubble and the hairline."""
    body = bpy.data.objects[f"Player_{who}_Body"]
    tag = spec["tag"]
    tex = source(f"{tag}_skin.png")
    S = tex.shape[0]
    rgb = to_linear(tex[..., :3])
    im = bpy.data.images.load(os.path.join(REF, spec["file"]), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    ref = to_linear(pixels(im)[::-1][..., :3])
    bpy.data.images.remove(im)
    k = spec["mm_per_px"]
    cx_px, ey_px = spec["centre"], spec["eye_row"]
    me = body.data
    me.update()
    head = head_weights(body)
    uv = me.uv_layers.active.data
    wt = np.zeros((S, S), np.float32)
    col = np.zeros((S, S, 3), np.float32)
    hair = np.zeros((S, S), np.float32)         # how far a texel is into the hairline, for the scalp shading
    stub = np.zeros((S, S), np.float32)
    female = who == "Female"
    verts = np.array([v.co for v in me.vertices])
    norms = np.array([v.normal for v in me.vertices])
    me.calc_loop_triangles()
    for tri in me.loop_triangles:
        vi = tri.vertices
        if head[list(vi)].max() < .05:
            continue
        ls = tri.loops
        uvs = np.array([uv[l].uv for l in ls]) * S
        x0, y0 = np.floor(uvs.min(0)).astype(int)
        x1, y1 = np.ceil(uvs.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, S), min(y1, S)
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        (ax, ay), (bx, by), (cx, cy) = uvs
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-6:
            continue
        l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        l3 = 1 - l1 - l2
        ins = (l1 > -.02) & (l2 > -.02) & (l3 > -.02)
        if not ins.any():
            continue
        p = verts[list(vi)]
        n = norms[list(vi)]
        X = (l1 * p[0, 0] + l2 * p[1, 0] + l3 * p[2, 0]) * 1000
        Y = (l1 * p[0, 1] + l2 * p[1, 1] + l3 * p[2, 1]) * 1000
        Z = ((l1 * p[0, 2] + l2 * p[1, 2] + l3 * p[2, 2]) - eye_z) * 1000
        ny = -(l1 * n[0, 1] + l2 * n[1, 1] + l3 * n[2, 1])
        nz = l1 * n[0, 2] + l2 * n[1, 2] + l3 * n[2, 2]
        ax_ = np.abs(X)

        def read(xv):
            ix = np.clip(cx_px + xv / k, 0, ref.shape[1] - 2)
            iy = np.clip(ey_px - Z / k, 0, ref.shape[0] - 2)
            i0, j0 = ix.astype(int), iy.astype(int)
            fx, fy = (ix - i0)[..., None], (iy - j0)[..., None]
            return (ref[j0, i0] * (1 - fx) + ref[j0, i0 + 1] * fx) * (1 - fy) + (ref[j0 + 1, i0] * (1 - fx) + ref[j0 + 1, i0 + 1] * fx) * fy

        sample = read(X)
        if female:        # the sheet's loose strands cross her left temple, so the upper face comes from the clean side
            m_ = (sstep(-12, 6, Z) * (X < 0))[..., None]
            sample = sample * (1 - m_) + read(-X) * m_
        w = sstep(.22, .55, ny) * (Y < -30) * np.maximum(sstep(-.5, -.15, nz), sstep(-70, -55, Z))
        limit = (np.interp(ax_, (0, 31, 44, 52, 60, 70), (66, 51, 37, 20, 2, -6)) + 4) if female else (72 - 3.4e-6 * ax_ ** 4)
        w = w * sstep(limit, limit - 10, Z)
        side = 50 if female else 60
        w = w * sstep(side + 14, side, ax_ + np.maximum(Z, 0) * (.25 if female else .05))
        w = w * sstep(-122, -106, Z) if not female else w * sstep(-108, -94, Z)
        outline = np.interp(Z, *JAW_OUTLINE[who])
        w = w * sstep(outline - 5, outline - 20, ax_)
        w = np.where(ins, w, 0)
        better = w > wt[y0:y1, x0:x1]
        wt[y0:y1, x0:x1][better] = w[better]
        col[y0:y1, x0:x1][better] = sample[better]
        # Scalp shading: dark where the hair grows, fading out at the hairline
        line = hair_line(who, ax_, Y)
        fade = sstep(-120, -95, Y) * (0 if female else 1)
        scalp = sstep(line - 3 - 9 * fade, line + 5 + 13 * fade, Z)
        if not female:
            taper = np.clip((Z - line + 4) / (np.maximum(male_top_starts(Y) - line + 4, 26) * .42), 0, 1) ** .7     # a short even ramp: the sides are dark, and only the last stretch fades to skin
            scalp = scalp * (1 - fade) + taper * fade
        scalp = scalp * (1 - sstep(80, 86, ax_) * (Y > spec["ear"][0]) * (Y < spec["ear"][1]) * sstep(18, 12, Z))
        scalp = np.where(ins, scalp, 0)
        hair[y0:y1, x0:x1] = np.maximum(hair[y0:y1, x0:x1], scalp)
        if not female:     # stubble wraps the jaw past the edge of the painted face
            sb = sstep(-50, -70, Z) * sstep(-122, -106, Z) * sstep(30, 50, ax_) * sstep(-20, -55, Y)
            stub[y0:y1, x0:x1] = np.maximum(stub[y0:y1, x0:x1], np.where(ins, sb, 0))
    mask = wt > .7
    # Bring back the bite that resampling takes out of the brows, lids and lip lines
    broad = box_blur(col, 7)
    col = col * np.clip(col / np.maximum(broad, 1e-4), .5, 1.5) ** .15
    target = np.median(col[mask], axis=0)
    gain = np.median(rgb[mask], axis=0) / np.maximum(target, 1e-3)
    body_rgb = rgb / gain                       # the whole body takes the sheet's skin tone
    grain = body_rgb / np.maximum(box_blur(body_rgb, 6), 1e-3)
    soft = box_blur(wt[..., None], 9)
    merged = body_rgb * (1 - soft) + col * np.clip(grain, .95, 1.05) * soft
    rng = np.random.default_rng(4)
    speck = box_blur(rng.random((S, S, 1)).astype(np.float32), 1)
    speck = np.clip((speck - .5) * 7 + .5, 0, 1)
    if not female:
        amount = box_blur(stub[..., None], 4) * (1 - soft * .9)
        merged = merged * (1 - amount * (.2 + .12 * speck))
    scalp_soft = box_blur(hair[..., None], 9) if female else np.maximum(box_blur(hair[..., None], 7), hair[..., None])     # blurring into the empty space past a UV seam must not pale the seam
    dark = np.array((.012, .008, .006), np.float32)
    cover = np.clip(scalp_soft ** .55 * ((.82 + .36 * speck) if female else (.97 + .1 * speck)), 0, 1) * (.96 if female else .985)
    merged = merged * (1 - cover) + dark * cover
    tex[..., :3] = to_srgb(merged)
    write(f"{tag}_skin.png", tex)
    paint_eyes(who, spec, eye_z)
    print("FACE", who, "painted texels", int(mask.sum()), "gain", np.round(gain, 2))


def paint_eyes(who, spec, eye_z):
    """Repaints each iris in zones like the sheet's: pupil edge, warm inner ring, fibres, darker outer band and rim, a small highlight, and lid shadow across the top."""
    ob = bpy.data.objects[f"Player_{who}_Eyes"]
    me = ob.data
    co = np.array([v.co for v in me.vertices])
    n = len(me.loops)
    vi = np.zeros(n, np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uvs = np.zeros(n * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uvs)
    uvs = uvs.reshape(n, 2)
    eyes = source(f"{spec['tag']}_eyes.png")
    H = eyes.shape[0]
    yy, xx = np.mgrid[0:H, 0:H].astype(np.float32)
    dark = eyes[..., :3].mean(2) < .22
    irises = [dark & (xx > H / 2), dark & (xx <= H / 2)]
    rgb = eyes[..., :3] * np.array((.85, .83, .81), np.float32)
    rng = np.random.default_rng(2)
    amber = np.array(spec["iris"], np.float32)
    deep = np.array((.085, .055, .04), np.float32)
    top, bottom = spec["lid"]
    for s in (1, -1):
        # How texture pixels map to millimetres on the eye's front, so paint can follow the real eye
        side = co[:, 0] * s > 0
        front = side & (co[:, 1] > co[side, 1].min() + .002) & (co[:, 1] < co[side, 1].min() + .007)
        l = front[vi] & ~((uvs[:, 0] > .9) & (uvs[:, 1] < .1))
        A = np.c_[uvs[l] * H, np.ones(l.sum())]
        B = np.c_[co[vi[l], 0], co[vi[l], 2] - eye_z] * 1000
        M = np.linalg.lstsq(A, B, rcond=None)[0]
        to_x = lambda u, v: M[0, 0] * u + M[1, 0] * v + M[2, 0]
        to_r = lambda u, v: M[0, 1] * u + M[1, 1] * v + M[2, 1]
        target = co[vi[l], 0].mean() * 1000
        m = min(irises, key=lambda q: abs(to_x(xx[q].mean(), yy[q].mean()) - target))
        cx, cy = xx[m].mean(), yy[m].mean()
        size = math.sqrt(m.sum() / math.pi) * .93       # 12 mm across, as on the sheet
        mm = math.sqrt(abs(np.linalg.det(M[:2, :2]))) * size      # iris radius in millimetres
        r = np.hypot(xx - cx, yy - cy) / size
        ang = np.arctan2(yy - cy, xx - cx)
        patch = r < 2.4
        dx, dz = to_x(xx, yy) - to_x(cx, cy), to_r(xx, yy)
        dz_iris = dz - to_r(cx, cy)
        # Fibres: fine radial lines that wander with distance, plus darker gaps
        bins = rng.random(720).astype(np.float32)
        fine = np.convolve(np.r_[bins, bins, bins], np.ones(3) / 3, "same")[720:1440]
        broad = np.convolve(np.r_[bins, bins, bins], np.ones(23) / 23, "same")[720:1440]
        grid = np.linspace(-math.pi, math.pi, 720)
        a = ang
        fibre = (np.interp(a, grid, fine) - .5) * 1.5 + (np.interp(a, grid, broad) - .5) * 4
        fibre = fibre.astype(np.float32)[..., None]
        # Dark at the top, fading down to amber; fibres and rim stay faint
        fall = sstep(-.55 * mm, .6 * mm, dz_iris)[..., None]
        iris = amber * (1 - fall) + deep * fall
        iris = iris * np.clip(1 + fibre * .4 * sstep(.3, .45, r)[..., None] * sstep(1, .8, r)[..., None], .6, 1.4)
        iris = iris * (1 - .55 * sstep(.8, 1, r)[..., None])
        pupil = sstep(.4, .3, r)[..., None]
        iris = iris * (1 - pupil) + np.array((.012, .01, .009), np.float32) * pupil
        inside = sstep(1.03, .99, r)[..., None] * patch[..., None]
        rgb = rgb * (1 - inside) + iris * inside
        # The eye's depth: shadow under the upper lid, a dark line right at its edge, a little under the lower, and darker corners
        span = 1 - np.minimum((dx / 17) ** 2, 1)
        top_at, bottom_at = top * span, bottom * span
        depth = 1 - .62 * sstep(top_at - 3.2, top_at - .2, dz) - .33 * sstep(top_at - .8, top_at, dz)
        depth = depth - .28 * sstep(bottom_at + 1.4, bottom_at, dz) - .3 * sstep(10, 16, np.abs(dx))
        rgb = rgb * (1 + (np.clip(depth, .05, 1)[..., None] - 1) * patch[..., None])
        # A small sharp highlight, up and to the same side on both eyes, as on the sheet
        glint = sstep(.75, .35, np.hypot(dx + .9, dz_iris - 2.4))[..., None] * patch[..., None]
        rgb = rgb * (1 - glint) + np.array((.97, .96, .94), np.float32) * glint
    eyes[..., :3] = rgb
    write(f"{spec['tag']}_eyes.png", eyes)
    # A broad mirror on the eye would hide the painted detail
    node = next(x for x in ob.data.materials[0].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    node.inputs["Roughness"].default_value = .42
    node.inputs["Specular IOR Level"].default_value = .25
    print("FACE", who, f"iris diameter {mm * 2:.1f} mm")


# ---------- Hair

OPAQUE_U = .3         # the texture's left part is solid hair for the scalp layer; the rest is strips of see-through strands
CARD_COLUMNS = 6
CARD_U0 = .36
WISP_COLUMN = CARD_COLUMNS - 1     # sparse strands, for fine fly-aways


def hair_line(who, a, Y):
    """Height from the eye line where hair starts, for a point a mm off the centre line and Y mm along the head. Shared by the scalp paint and the hair."""
    if who == "Male":
        front = 69 - 3.4e-6 * a ** 4        # square, with corners at the temples
        side = sum(np.interp(Y + dy, (-105, -92, -86, -68, -62, -34, -5, 25), (32, 26, -20, -20, 3, 3, -50, -62)) for dy in (-12, -6, 0, 6, 12)) / 5     # temple, sideburn, over the ear, down to the nape; averaged so the line has no kinks
        side = side + .006 * a * a * sstep(-10, 20, Y)     # the nape narrows toward its bottom
        return front + (side - front) * sstep(-130, -100, Y)
    front = np.interp(a, (0, 31, 44, 52, 60, 70), (66, 51, 37, 20, 2, -6))     # traced off the head panel
    side = np.interp(Y, (-85, -65, -50, -28, -5, 25), (2, -6, -2, -2, -40, -48))
    return front + (side - front) * sstep(-125, -80, Y)


def male_top_starts(Y):
    """The height from the eye line where his long top begins. Below it is the taper: skin-tight, fading out to the hairline."""
    return np.interp(Y, (-90, -30, 15, 45), (50, 48, 16, 6))


def hair_texture(tag, curl):
    """Laid out in UV order. Solid streaks on the left; on the right, columns of tapered strands gathering into a lock, with soft roots and clear gaps."""
    size = 1024
    rng = np.random.default_rng(11)
    streak = np.zeros(size, np.float32)
    for width, amount in ((1, .5), (3, .45), (9, .35), (31, .3)):
        line = box_blur(rng.random((size, 1)).astype(np.float32) - .5, width)[:, 0] * math.sqrt(width) * 3.4
        streak += line * amount
    streak = np.clip(.5 + streak, 0, 1)
    v = np.linspace(0, 1, size)[:, None, None]
    root = np.array((.012, .008, .006), np.float32)
    mid = np.array((.026, .016, .012), np.float32)
    tip = np.array((.058, .035, .024), np.float32)
    root, mid, tip = root * (1 + .35 * (1 - curl)), mid * (1 + .5 * (1 - curl)), tip * (.75 + .95 * (1 - curl))
    colour = root * (1 - np.clip(v * 2, 0, 1)) + mid * np.clip(v * 2, 0, 1) + (tip - mid) * np.clip(v * 2 - 1, 0, 1)
    rgb = colour * (.55 + 1.05 * streak[None, :, None])
    alpha = np.ones((size, size), np.float32)
    x0 = int(CARD_U0 * size)
    span = (size - x0) // CARD_COLUMNS
    alpha[:, int(OPAQUE_U * size):] = 0
    rgb[:, int(OPAQUE_U * size):] = mid
    for col in range(CARD_COLUMNS):
        left = x0 + col * span
        middle = left + span * .5
        for s in range(9 if col == WISP_COLUMN else 80):
            cx = float(np.clip(middle + rng.normal(0, span * .24), left + 4, left + span - 4)) if col != WISP_COLUMN else left + 5 + rng.random() * (span - 10)
            start = int(size * rng.uniform(0, .12))
            end = int(size * rng.uniform(.6, 1.0))
            wob, phase = rng.uniform(.5, 1 + 5 * curl), rng.uniform(0, 6.28)
            w0 = rng.uniform(.8, 2.0)
            shade = rng.uniform(.55, 1.45)
            rows = np.arange(start, end)
            t = rows / size
            xs = cx + (middle - cx) * .4 * t ** 1.5 + wob * np.sin(t * (9 + 10 * curl) + phase)
            ws = w0 * (1 - t ** 3 * .85)
            for r, x_, w_ in zip(rows, xs, ws):
                a_, b_ = int(max(x_ - w_, left)), int(min(x_ + w_ + 1, left + span))
                if b_ > a_:
                    alpha[r, a_:b_] = 1
                    rgb[r, a_:b_] = colour[r, 0, :] * shade
    a = np.ones((size, size, 4), np.float32)
    a[..., :3] = to_srgb(rgb)
    a[..., 3] = alpha
    write(f"{tag}_hair.png", a)


class Locks:
    def __init__(self, seed):
        self.v, self.f, self.uv = [], [], []
        self.rnd = random.Random(seed)

    def shell(self, who, height, uv_at, keep):
        """The hair's main body: the scalp raised by height(point), in millimetres, on the faces where keep(point) holds. It stops short of the hairline, so the mesh's stepped edge stays hidden under the strips."""
        body = bpy.data.objects[f"Player_{who}_Body"]
        me = body.data
        me.update()
        heights = {v.index: height(v.co) if keep(v.co) else None for v in me.vertices}
        idx = {}
        keep_head = head_weights(body) > .05
        for p in me.polygons:
            if not all(keep_head[i] and heights[i] is not None for i in p.vertices):
                continue
            f = []
            for i in p.vertices:
                if i not in idx:
                    co = me.vertices[i].co
                    idx[i] = len(self.v)
                    self.v.append(tuple(co + me.vertices[i].normal * heights[i] / 1000))
                    self.uv.append(uv_at(co, heights[i]))
                f.append(idx[i])
            self.f.append(tuple(f))

    def card(self, pts, normals, widths, twist=0, wisp=False):
        """A strip of see-through strands along the points, slightly rounded across. A twist turns its end toward edge-on views, so the outline breaks up."""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        col = WISP_COLUMN if wisp else self.rnd.randrange(WISP_COLUMN)
        span = (1 - CARD_U0) / CARD_COLUMNS
        u0, u1 = CARD_U0 + col * span + .002, CARD_U0 + (col + 1) * span - .002
        base = len(self.v)
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            nrm = Vector(normals[i])
            side = t.cross(nrm).normalized()
            turn = twist * (i / (n - 1)) ** 1.5
            side, nrm = side * math.cos(turn) + nrm * math.sin(turn), nrm * math.cos(turn) - side * math.sin(turn)
            w = widths[i]
            for k, (a, lift) in enumerate(((-1, -.25), (0, .1), (1, -.25))):
                self.v.append(tuple(p + side * a * w + nrm * lift * w))
                self.uv.append((u0 + (u1 - u0) * k / 2, .01 + .98 * i / (n - 1)))
        for i in range(n - 1):
            for k in range(2):
                a = base + i * 3 + k
                self.f.append((a, a + 1, a + 4, a + 3))

    def lock(self, pts, widths, sides=6, flat=.8):
        """A solid piece, for the ponytail's core and the tie."""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        base = len(self.v)
        ref_side = (pts[-1] - pts[0]).orthogonal().normalized()
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            ref_side = (ref_side - t * ref_side.dot(t)).normalized()
            up = t.cross(ref_side)
            for k in range(sides):
                a = 2 * math.pi * k / sides
                self.v.append(tuple(p + (ref_side * math.cos(a) + up * math.sin(a) * flat) * widths[i]))
                self.uv.append((.02 + .2 * k / sides, .1 + .85 * i / (n - 1)))
        for i in range(n - 1):
            for k in range(sides):
                j = (k + 1) % sides
                a, b = base + i * sides + k, base + i * sides + j
                self.f.append((a, b, b + sides, a + sides))
        self.f.append(tuple(base + (n - 1) * sides + k for k in range(sides)))
        self.f.append(tuple(base + k for k in reversed(range(sides))))


def apply_hair(who, locks):
    ob = bpy.data.objects[f"Player_{who}_Hair"]
    me = bpy.data.meshes.new(ob.data.name + "_cards")
    me.from_pydata(locks.v, [], locks.f)
    for m in ob.data.materials:
        me.materials.append(m)
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        uv.data[loop.index].uv = locks.uv[loop.vertex_index]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    ob.data = me
    ob.vertex_groups.clear()
    g = ob.vertex_groups.new(name="mixamorig:Head")
    g.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    print("FACE", who, "hair faces", len(me.polygons))
    return ob


def scalp_tree(who):
    body = bpy.data.objects[f"Player_{who}_Body"]
    me = body.data
    keep = head_weights(body) > .3
    idx = {}
    verts, faces = [], []
    for p in me.polygons:
        if all(keep[i] for i in p.vertices):
            f = []
            for i in p.vertices:
                if i not in idx:
                    idx[i] = len(verts)
                    verts.append(me.vertices[i].co.copy())
                f.append(idx[i])
            faces.append(f)
    return BVHTree.FromPolygons(verts, faces)


def surface(tree, centre, direction):
    """Where a ray from inside the skull comes out of the head."""
    d = Vector(direction).normalized()
    hit = tree.ray_cast(centre + d * .4, -d, .45)
    if hit[0] is None:
        return centre + d * .1, d
    return hit[0], hit[1]


class Clumps:
    """Soft random mounds over the head, giving the hair body its tousled shape."""
    def __init__(self, seed, count, centre, reach=.11, size=(.011, .024)):
        r = random.Random(seed)
        self.items = []
        for _ in range(count):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.4, 1))).normalized()
            self.items.append((centre + d * reach, r.uniform(*size), r.choice((-1, 1, 1)) * r.uniform(.5, 1)))

    def at(self, p):
        return sum(a * math.exp(-(p - c).length_squared / (s * s)) for c, s, a in self.items)


def grow(L, tree, c, height, p, n, flow, ln, w, wave, sink=.9, rise=.004, arch=0, twist=0, steps=5):
    """One strip rooted at p on the scalp, lying along the flow on the hair body, arching off it and lifting at its tip. It ends where the hair ends."""
    side = n.cross(flow).normalized()
    pts, normals, widths = [], [], []
    phase = L.rnd.uniform(0, 6.28)
    for s in range(steps + 1):
        t = s / steps
        q = p + flow * ln * t + side * wave * math.sin(t * 3.4 + phase) * t
        sp, sn = surface(tree, c, q - c)
        h = height(sp)
        if h is None:
            break
        h = h / 1000
        pts.append(sp + sn * (h * sink + rise * t * t + arch * math.sin(t * math.pi * .8)))
        normals.append(sn)
        widths.append(w * (.55 + .45 * math.sin(min(t * 2, 1) * math.pi * .5)))
    if len(pts) >= 3:
        L.card(pts, normals, widths, twist)


def male_hair(tree, eye_z):
    """Faded sides, and a tousled top of short locks flowing out of the crown and across, breaking the outline as on the sheet."""
    L = Locks(5)
    rnd = L.rnd
    c = Vector((0, -.055, eye_z + .025))
    clumps = Clumps(3, 90, c)

    def edge(co):
        return (co.z - eye_z) * 1000 - hair_line("Male", abs(co.x) * 1000, co.y * 1000)

    def height(co):
        e = edge(co)
        if e <= 0:
            return None
        R = (co.z - eye_z) * 1000
        quiff = float(sstep(-60, -115, co.y * 1000)) * float(sstep(58, 85, R))
        full = float(sstep(male_top_starts(co.y * 1000) - 6, male_top_starts(co.y * 1000) + 10, R))
        return .35 + full * (2 + 8 * float(sstep(50, 95, R)) + 5 * quiff + 2.2 * clumps.at(co))

    def uv_at(co, h):
        return (((co.x * 3.1 + co.y * 1.1) % 1) * (OPAQUE_U - .02), .05 + min(h / 40, .3))
    L.shell("Male", height, uv_at, lambda co: edge(co) > 10 and (co.z - eye_z) * 1000 > male_top_starts(co.y * 1000) - 8)

    crown = Vector((-.006, .018, eye_z + .118))

    def flow_at(p, n):
        f = p - crown
        f = Vector((f.x + .028 * math.sin(p.y * 45 + 1), f.y, f.z * .25))
        if p.y < -.075:      # toward the front the flow turns aside and back up
            k = min((-.075 - p.y) / .05, 1)
            across = Vector((-.9 if p.x < .012 else .9, .35, .5))
            f = f.normalized() * (1 - k) + across * k
        return (f - n * n.dot(f)).normalized()
    # Each lock: a main strip and a smaller one beside it, turned off the general flow so neighbours cross
    for count, sink, ln0, ln1, w0, w1, rise, arch, twist in ((140, .85, .04, .058, .009, .012, .001, .002, .15), (150, 1.0, .03, .048, .0065, .0095, .003, .005, .5), (130, 1.12, .02, .036, .005, .0075, .005, .008, 1.0)):
        for _ in range(count):
            lon, lat = rnd.uniform(0, 2 * math.pi), math.asin(rnd.uniform(.12, 1))
            d = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)))
            p, n = surface(tree, c, d)
            if edge(p) < 9 or (p.z - eye_z) * 1000 < male_top_starts(p.y * 1000):
                continue
            flow = flow_at(p, n)
            turn = rnd.gauss(0, .45)
            top = float(sstep(55, 90, (p.z - eye_z) * 1000))      # lift and turn only on top; the sides lie close
            rise_, arch_, twist_ = rise * (.25 + .75 * top), arch * (.25 + .75 * top), twist * (.25 + .75 * top)
            flow = flow * math.cos(turn) + n.cross(flow) * math.sin(turn)
            ln, w = rnd.uniform(ln0, ln1), rnd.uniform(w0, w1)
            if flow.z < -.2:      # a lock heading down the side stops at one even line, so the fade below it stays clear
                room = (p.z - eye_z) - float(male_top_starts(p.y * 1000)) / 1000 + .005
                ln = min(ln, max(room / max(-flow.z, .3), .008))
            grow(L, tree, c, height, p, n, flow, ln, w, rnd.uniform(.006, .016) * (.4 + .6 * top), sink=sink, rise=rise_, arch=arch_, twist=rnd.choice((-1, 1)) * twist_, steps=4)
            if rnd.random() < .6:
                turn2 = rnd.uniform(-.5, .5)
                p2, n2 = surface(tree, c, p + n.cross(flow) * w * rnd.choice((-1, 1)) - c)
                grow(L, tree, c, height, p2, n2, flow * math.cos(turn2) + n.cross(flow) * math.sin(turn2), ln * .8, w * .7, .004, sink=sink * 1.05, rise=rise_, arch=arch_, twist=rnd.choice((-1, 1)) * twist_, steps=4)
    # Short strips hanging over where the top ends, so the shell's stepped edge melts into the fade
    for _ in range(280):
        lon = rnd.uniform(0, 2 * math.pi)
        p, n = None, None
        for k in range(50):
            q, m = surface(tree, c, Vector((math.cos(lon), math.sin(lon), -.5 + k * .03)))
            if (q.z - eye_z) * 1000 > male_top_starts(q.y * 1000) + rnd.uniform(0, 3):
                p, n = q, m
                break
        if p is None or edge(p) < 3:
            continue
        f = Vector((rnd.uniform(-.35, .35), rnd.uniform(-.1, .25), -1))
        f = (f - n * n.dot(f)).normalized()
        grow(L, tree, c, height, p, n, f, rnd.uniform(.009, .015), rnd.uniform(.0045, .007), .0015, sink=1.0, rise=.0003, arch=.0003, twist=rnd.uniform(-.25, .25), steps=4)
    # Strips rooted on the hairline hide the edge of the body, and the front ones lift up and aside
    for _ in range(60):
        x = rnd.uniform(-.058, .058)
        p, n = None, None
        for k in range(40):
            q, m = surface(tree, c, Vector((x, -.09, -.02 + k * .004)))
            if edge(q) > rnd.uniform(1, 4):
                p, n = q, m
                break
        if p is None:
            continue
        f = Vector((x * 8 + rnd.uniform(-.5, .5), .25, .6)).normalized()
        f = (f - n * n.dot(f)).normalized()
        grow(L, tree, c, height, p, n, f, rnd.uniform(.018, .03), rnd.uniform(.005, .008), .005, sink=1.0, rise=.005, arch=.002, twist=rnd.uniform(-.7, .7), steps=4)
    return apply_hair("Male", L)


def female_hair(tree, eye_z):
    """A soft volume parted off centre and drawn back to a tie, a full ponytail ending in several tips, and fine loose strands round the face."""
    L = Locks(9)
    rnd = L.rnd
    c = Vector((0, -.05, eye_z + .02))
    tie_on, tie_n = surface(tree, c, Vector((0, 1, -.02)))
    tie = tie_on + tie_n * .009
    tie.x, tie.z = 0, eye_z + .02
    clumps = Clumps(8, 50, c, size=(.016, .03))
    PART = .006     # the part sits off centre, as on the sheet
    BANGS_Z = (66, 58, 38, 14, -15, -50, -95)     # the curtain's path off the head panel: height from the eye line,
    BANGS_A = (5, 36, 50, 58, 65, 71, 75)         # and distance off the centre line

    def edge(co):
        return (co.z - eye_z) * 1000 - hair_line("Female", abs(co.x) * 1000, co.y * 1000)

    def height(co):
        e = edge(co)
        if e <= 0:
            return None
        Y = co.y * 1000
        rise = float(sstep(0, 18, e))
        near_tie = float(sstep(95, 40, (co - tie).length * 1000))
        part = math.exp(-((co.x - PART) * 1000 / 5) ** 2) * float(sstep(-30, -80, Y))
        corners = float(sstep(55, 92, (co.z - eye_z) * 1000)) * float(sstep(12, 48, abs(co.x) * 1000))     # fuller at the top corners, so the head isn't a dome
        return .8 + (7.5 - 4 * near_tie - 3 * part + 1.5 * corners) * rise + 3.2 * clumps.at(co) * rise

    def uv_at(co, h):
        return (((math.atan2(co.z - tie.z, co.x) * 1.4) % 1) * (OPAQUE_U - .02), .08 + min((co - tie).length * 1.6, .34))
    L.shell("Female", height, uv_at, lambda co: edge(co) > 13)

    def over(a, b, sink, steps=7):
        pts, normals = [], []
        for i in range(steps + 1):
            t = i / steps
            p, n = surface(tree, c, a.lerp(b, t) - c)
            h = height(p)
            h = (h if h is not None else 1.5) / 1000
            pts.append(p + n * (h * sink + .0015 * math.sin(t * math.pi)))
            normals.append(n)
        return pts, normals
    # Drawn-back strips, all flowing to the tie, in three layers from broad to fine
    for count, sink, w0, w1 in ((150, .85, .010, .015), (120, 1.05, .007, .011), (90, 1.32, .003, .0055)):
        for i in range(count):
            s_ = 1 if i % 2 else -1
            band = rnd.random()
            if band < .62:      # from the part and the front hairline
                a = rnd.uniform(.003, .06)
                x = PART + s_ * a if a < .03 else s_ * a
                start = Vector((x, -.125 + abs(x) * .6, eye_z + (float(hair_line("Female", abs(x) * 1000, -125)) + rnd.uniform(-1, 9)) / 1000))
            elif band < .88:    # from the temple, in front of and over the ear
                start = Vector((s_ * rnd.uniform(.06, .074), rnd.uniform(-.085, -.055), eye_z + rnd.uniform(.012, .036)))
            else:               # up from the nape
                start = Vector((s_ * rnd.uniform(0, .052), rnd.uniform(.01, .05), eye_z - rnd.uniform(.02, .04)))
            pts, normals = over(start, tie + Vector((rnd.uniform(-.009, .009), 0, rnd.uniform(-.009, .009))), sink)
            if max(abs(q.x) for q in pts) > .086:      # would run out along the ear
                continue
            w = rnd.uniform(w0, w1)
            L.card(pts, normals, [w * (.3 + .7 * math.sin(min(k / 3, 1) * math.pi * .5)) * (.75 + .25 * math.sin(k / 7 * math.pi)) for k in range(8)])
    # The tie
    pts = [tie + Vector((.0185 * math.cos(k * math.pi / 8), .002, .0185 * math.sin(k * math.pi / 8))) for k in range(17)]
    L.lock(pts, [.0052] * 17, sides=6, flat=1)

    # The ponytail: a hidden core, then locks of strips that swing out from the tie, hang to the shoulders, and part into separate tips
    def tail(t, length):
        return tie + Vector((.006 * math.sin(t * 5), .004 + .08 * math.sin(min(t * 1.5, 1) * math.pi * .5) - .045 * t * t, -length * t ** 1.15 + .014 * math.sin(t * math.pi)))
    span = .205
    radius = [.009, .024, .033, .036, .035, .032, .028, .023, .017, .01, .004]

    def radius_at(t):
        return float(np.interp(t, np.linspace(0, 1, 11), radius))
    L.lock([tail(i / 8 * .6, span) for i in range(9)], [radius_at(i / 8 * .6) * .6 for i in range(9)], sides=12, flat=.85)
    tips = [(.76, .4), (.92, 1.3), (1.0, 2.2), (1.1, 3.1), (.96, 4.0), (.84, 4.9), (1.04, 5.7)]
    waves = [(rnd.uniform(0, 6.28), rnd.uniform(.004, .009)) for _ in tips]
    for layer, count, k0, k1, w0, w1 in ((0, 90, .8, 1, .012, .018), (1, 90, .95, 1.14, .007, .012)):
        for i in range(count):
            reach, heading = tips[i % len(tips)]
            phase, amp = waves[i % len(tips)]
            ang = heading + rnd.gauss(0, .4)
            k = rnd.uniform(k0, k1)
            length = span * reach * rnd.uniform(.95, 1.03)
            start = rnd.uniform(0, .06)
            pts, normals, widths = [], [], []
            steps = 10
            for s_ in range(steps + 1):
                t = start + (1 - start) * s_ / steps
                out = Vector((math.cos(ang), .85 * math.sin(ang), 0)).normalized()
                spread = Vector((math.cos(heading), .85 * math.sin(heading), 0)) * .024 * t * t
                sway = Vector((amp * math.sin(t * 7 + phase), amp * .8 * math.cos(t * 6 + phase), 0)) * t
                pts.append(tail(t, length) + out * radius_at(t) * k + spread + sway)
                normals.append(out)
                u = s_ / steps
                widths.append((w0 + (w1 - w0) * rnd.random()) * (.6 + .4 * math.sin(min(u * 3, 1) * math.pi * .5)) * (1 - .6 * u * u))
            L.card(pts, normals, widths, twist=rnd.uniform(-.6, .6))
    # Fine strands escaping round the face and at the neck, with a soft bend
    for side in (-1, 1):
        # Broad sweeps ending by the temple, narrower ones by the cheek, and fly-aways to the jaw
        for count, end0, end1, w0, w1, wisp, lift in ((12, 6, 28, .004, .007, False, .0035), (5, -20, 4, .0035, .005, False, .007), (7, -95, -45, .007, .01, True, .011)):
            for i in range(count):
                out = rnd.uniform(0, 8)
                root = rnd.uniform(-3, 8)
                end = rnd.uniform(end0, end1)
                pts, normals, widths = [], [], []
                y_last = None
                steps = 8
                for k in range(steps + 1):
                    t = k / steps
                    z_ = BANGS_Z[0] + (end - BANGS_Z[0]) * t
                    a_ = float(np.interp(-z_, [-q for q in BANGS_Z], BANGS_A))
                    a_ += out * sstep(0, .35, t) + 2 * math.sin(t * 5 + i)
                    x_ = side * a_ / 1000 + PART * (1 - t)
                    z_w = eye_z + (z_ + root * (1 - t)) / 1000
                    hit = tree.ray_cast(Vector((x_, -.4, z_w)), Vector((0, 1, 0)), .8)
                    if hit[0] is not None and hit[0].y < -.03:
                        y_last = hit[0].y
                        pts.append(Vector((x_, hit[0].y - lift - .002 * math.sin(t * math.pi), z_w)))
                    else:
                        y_last = (y_last if y_last is not None else -.09) + .004
                        pts.append(Vector((x_, y_last - lift, z_w)))
                    normals.append((side * .25 * t, -1, .3 * (1 - t)))
                    widths.append((w0 + (w1 - w0) * (i / max(count - 1, 1))) * (.5 + .5 * math.sin(min(t * 3, 1) * math.pi * .5)) * (1 - .5 * t * t))
                L.card(pts, normals, widths, twist=rnd.uniform(-.4, .4), wisp=wisp)
        for i in range(6):
            p = Vector((side * rnd.uniform(.05, .068), rnd.uniform(-.01, .035), eye_z - rnd.uniform(.03, .05)))
            ln = rnd.uniform(.035, .07)
            pts = [p + Vector((side * .003 * s + .002 * math.sin(s * 1.6 + i), .0015 * s, -ln * s / 5)) for s in range(6)]
            L.card(pts, [(side, -.3, 0)] * 6, [.008] * 6, wisp=True)
    return apply_hair("Female", L)


def measure(who, spec, tracked, eye_z, hair):
    """Prints the model against the sheet, in millimetres, so each round can be judged by numbers as well as by eye."""
    body = bpy.data.objects[f"Player_{who}_Body"]
    eyes = np.array([v.co for v in bpy.data.objects[f"Player_{who}_Eyes"].data.vertices])
    co = np.array([v.co for v in body.data.vertices])
    h = np.array([v.co for v in hair.data.vertices])
    rows = []
    rows.append(("eye distance", float(eyes[eyes[:, 0] > 0][:, 0].mean() - eyes[eyes[:, 0] < 0][:, 0].mean()) * 1000, spec["sheet"]["eye distance"]))
    for label, vertex, axis, want in tracked:
        rows.append((label, float(abs(co[vertex][axis]) if axis == 0 else (co[vertex][2] - eye_z)) * 1000, want))
    front = h[(np.abs(h[:, 0]) < .012) & (h[:, 1] < -.1)]
    rows.append(("forehead, eye line to hairline", float(front[:, 2].min() - eye_z) * 1000 if len(front) else 0, spec["sheet"]["forehead"]))
    rows.append(("hair top above eye line", float(h[:, 2].max() - eye_z) * 1000, spec["sheet"]["hair top"]))
    band = h[np.abs(h[:, 2] - eye_z - .055) < .01]
    rows.append(("hair half width, 55 mm above eyes", float(np.abs(band[:, 0]).max()) * 1000 if len(band) else 0, spec["sheet"]["hair width"]))
    for label, got, want in rows:
        print(f"FACE MEASURE {who:6s} {label:36s} model {got:7.1f}  sheet {want:7.1f}  off {got - want:+6.1f}")


def build():
    for who, spec in FEATURES.items():
        body = bpy.data.objects[f"Player_{who}_Body"]
        eyes_co = np.array([v.co for v in bpy.data.objects[f"Player_{who}_Eyes"].data.vertices])
        z0 = float(eyes_co[:, 2].mean())
        co = np.array([v.co for v in body.data.vertices])
        tracked = []
        for label, (mx, mz), axis, want in spec["track"]:
            d = (co[:, 0] - mx / 1000) ** 2 + (co[:, 2] - z0 - mz / 1000) ** 2 + (co[:, 1] > -.05) * 9
            tracked.append((label, int(np.argmin(d)), axis, want))
        eye_z = fit_mesh(who, spec)
        paint_face(who, spec, eye_z)
        hair_texture(spec["tag"], 1 if who == "Male" else 0)
        tree = scalp_tree(who)
        hair = (male_hair if who == "Male" else female_hair)(tree, eye_z)
        measure(who, spec, tracked, eye_z, hair)
    print("FACE pass done")


build()
