"""Real-size store products using the 24 labels from the design folder's label sheet.
One shared material and atlas, merged per fixture. Run after build_structure.py and build_interior.py."""
import os
import numpy as np

ATLAS_N, CELL_PX = 8, 512
SWATCH_ROW = ATLAS_N - 1
SW_KEYS = ["silver", "white", "red", "blue", "black", "gold", "clear", "green"]
LABEL_SHEET = r"original Design\ChatGPT Image Nov 2, 2026, 05_23_23 AM.png"

# Crop boxes on the 1536 x 1024 label sheet, top-left origin: rows, then each row's columns
ROWS = [(6, 247), (261, 498), (511, 747), (759, 1010)]
COLS = [[(9, 287), (297, 536), (543, 767), (775, 1021), (1029, 1275), (1285, 1528)],
        [(9, 282), (292, 533), (543, 768), (778, 1021), (1032, 1275), (1286, 1527)],
        [(10, 280), (290, 532), (543, 768), (777, 1021), (1031, 1277), (1288, 1527)],
        [(10, 279), (290, 532), (543, 768), (778, 1021), (1031, 1277), (1287, 1527)]]

# In sheet order: name, shape, shelf category
SKUS = [
    ("milemunch", "bag_l", "chips"), ("twistytin", "bag_s", "snacks"), ("crumbcabin", "box_s", "cookies"),
    ("nibblet", "bag_l", "chips"), ("pebblepop", "bag_s", "snacks"), ("trailtally", "bag_j", "nuts"),
    ("lanternoats", "box_c", "cereal"), ("morningrail", "can_c", "pantry_top"), ("spoonfield", "can_s", "canned"),
    ("kettlepatch", "can_s", "canned"), ("pantryorbit", "box_s", "pasta"), ("bramblejar", "jar", "pantry_top"),
    ("duskfizz", "bottle", "soda"), ("orchardloop", "bottle", "soda"), ("pinewell", "water", "water"),
    ("milespark", "can_e", "energy"), ("meadowsip", "milk", "milk"), ("sunporch", "bottle", "soda"),
    ("cleancove", "squeeze", "clean"), ("softstack", "towel", "paper"), ("threadday", "jug", "laundry"),
    ("gearmile", "oil", "auto"), ("clearturn", "jug", "auto"), ("dustdown", "spray", "clean"),
]
SHAPE = {n: s for n, s, _ in SKUS}
CELL = {n: (i % ATLAS_N, i // ATLAS_N) for i, (n, _, _) in enumerate(SKUS)}
# Tickets and the job flyer keep their printed cells from the existing atlas
TICKET_CELLS = {"t_lucky": (0, 5), "t_rent": (1, 5), "t_oops": (2, 5), "t_teeth": (3, 5), "t_maybe": (4, 5), "flyer": (5, 5)}
CATEGORY_SKUS = {}
for _n, _s, _c in SKUS:
    CATEGORY_SKUS.setdefault(_c, []).append(_n)

# width, height, depth in metres
DIMS = {"bag_l": (.18, .29, .07), "bag_s": (.14, .2, .05), "bag_j": (.13, .19, .03), "box_c": (.19, .29, .06),
        "box_s": (.15, .21, .06), "can_s": (.076, .108, .076), "can_c": (.105, .15, .105), "can_e": (.066, .165, .066),
        "bottle": (.072, .23, .072), "water": (.066, .215, .066), "milk": (.155, .265, .155), "oil": (.105, .205, .065),
        "jug": (.17, .27, .095), "towel": (.11, .28, .11), "jar": (.075, .11, .075), "squeeze": (.075, .19, .05), "spray": (.095, .24, .055)}
WRAP = {"can_s", "can_c", "can_e", "bottle", "water", "towel", "jar"}


def _resize(a, h, w):
    ys = np.linspace(0, a.shape[0] - 1, h)
    xs = np.linspace(0, a.shape[1] - 1, w)
    y0, x0 = ys.astype(int), xs.astype(int)
    y1, x1 = np.minimum(y0 + 1, a.shape[0] - 1), np.minimum(x0 + 1, a.shape[1] - 1)
    fy, fx = (ys - y0)[:, None, None], (xs - x0)[None, :, None]
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx
    bot = a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx
    return top * (1 - fy) + bot * fy


def compose_atlas(project_root, atlas_path):
    """Crops the label sheet, fits each label to its product's proportions and keeps the ticket and swatch rows."""
    src = bpy.data.images.load(os.path.join(project_root, LABEL_SHEET), check_existing=True)
    W_, H_ = src.size
    px = np.empty(W_ * H_ * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    sheet = px.reshape(H_, W_, 4)[::-1]        # row 0 is now the top of the picture

    old = bpy.data.images.load(atlas_path, check_existing=True)
    old.reload()
    S = old.size[0]
    op = np.empty(S * S * 4, dtype=np.float32)
    old.pixels.foreach_get(op)
    atlas = op.reshape(S, S, 4).copy()         # row 0 is the bottom, matching UVs
    C = S // ATLAS_N
    atlas[:5 * C] = 0
    atlas[..., 3] = 1

    for i, (name, shape, _) in enumerate(SKUS):
        r, c_ = i // 6, i % 6
        y0, y1 = ROWS[r]
        x0, x1 = COLS[r][c_]
        lab = sheet[y0 + 3:y1 - 3, x0 + 3:x1 - 3, :3]
        lab = lab[::-1]                         # flip so array row 0 is the label's bottom
        w, h, d = DIMS[shape]
        col, row = CELL[name]
        cell = np.empty((C, C, 3), dtype=np.float32)
        if shape in WRAP:
            cell[:] = _resize(lab, C, C)
        elif h >= w:
            # Label keeps its shape across the width; panel above and below takes the label's edge colours
            lh = max(int(C * min(w / h, 1)), 8)
            vc = .54
            start = min(max(int(C * vc - lh / 2), 0), C - lh)
            res = _resize(lab, lh, C)
            cell[start:start + lh] = res
            cell[:start] = _soft_fill(res[:3].mean(0), start, C)
            cell[start + lh:] = _soft_fill(res[-3:].mean(0), C - start - lh, C)
        else:
            lw = max(int(C * h / w), 8)
            start = (C - lw) // 2
            res = _resize(lab, C, lw)
            cell[:, start:start + lw] = res
            cell[:, :start] = res[:, :2].mean(1, keepdims=True)
            cell[:, start + lw:] = res[:, -2:].mean(1, keepdims=True)
        atlas[row * C:(row + 1) * C, col * C:(col + 1) * C, :3] = cell

    out = bpy.data.images.get("GS_ProductAtlas") or bpy.data.images.new("GS_ProductAtlas", S, S, alpha=False)
    if tuple(out.size) != (S, S):
        out.scale(S, S)
    out.pixels.foreach_set(atlas.ravel())
    out.filepath_raw = atlas_path
    out.file_format = "PNG"
    out.save()
    if old.name != out.name:
        bpy.data.images.remove(old)
    return out


def _soft_fill(col, rows, width):
    """Edge colour with a little printed mottling so panels aren't flat."""
    if rows <= 0:
        return np.zeros((0, width, 3), dtype=np.float32)
    rng = np.random.default_rng(int(col.sum() * 1000) % 2**32)
    n = rng.normal(0, .012, (rows, width, 1)).astype(np.float32)
    return np.clip(col[None, None, :] + n, 0, 1)


class Proto:
    def __init__(self):
        self.v, self.uv, self.f, self.smooth = [], [], [], []
        self.w = self.d = self.h = 0.0
        self.stack = False


def cell_uv(cell, u, v):
    u, v = min(max(u, .006), .994), min(max(v, .006), .994)
    return ((cell[0] + u) / ATLAS_N, (cell[1] + v) / ATLAS_N)


def swatch(k):
    return ((SW_KEYS.index(k) + .5) / ATLAS_N, (SWATCH_ROW + .5) / ATLAS_N)


def add_face(P, pts, uvs, smooth=False):
    st = len(P.v)
    P.v += pts
    P.uv += uvs
    P.f.append(tuple(range(st, st + len(pts))))
    P.smooth.append(smooth)


def box(P, w, h, d, cell):
    fu = lambda y, z: cell_uv(cell, .5 + y / w, z / h)
    a, b = w / 2, d / 2
    add_face(P, [(b, -a, 0), (b, a, 0), (b, a, h), (b, -a, h)], [fu(-a, 0), fu(a, 0), fu(a, h), fu(-a, h)])
    add_face(P, [(-b, a, 0), (-b, -a, 0), (-b, -a, h), (-b, a, h)], [fu(-a, 0), fu(a, 0), fu(a, h), fu(-a, h)])
    for y, sgn in ((a, 1), (-a, -1)):
        pts = [(-b, y, 0), (b, y, 0), (b, y, h), (-b, y, h)] if sgn > 0 else [(b, y, 0), (-b, y, 0), (-b, y, h), (b, y, h)]
        add_face(P, pts, [cell_uv(cell, .04, .02 + .96 * (q[2] / h)) for q in pts])
    top = cell_uv(cell, .04, .98)
    add_face(P, [(-b, -a, h), (b, -a, h), (b, a, h), (-b, a, h)], [top] * 4)
    add_face(P, [(-b, a, 0), (b, a, 0), (b, -a, 0), (-b, -a, 0)], [top] * 4)


def bag(P, w, h, d, cell, crimp=.05):
    nu, nv = 8, 10
    for side in (1, -1):
        st = len(P.v)
        for j in range(nv + 1):
            vv = j / nv
            for i in range(nu + 1):
                uu = i / nu
                in_c = vv < crimp or vv > 1 - crimp
                vs = min(max((vv - crimp) / (1 - 2 * crimp), 0), 1)
                bulge = (math.sin(math.pi * vs) ** .6) * (math.sin(math.pi * uu) ** .45)
                wrin = .0022 * math.sin(uu * 37 + vv * 23) + .0015 * math.sin(uu * 71 - vv * 41)
                x = (.0012 * (-1) ** i if in_c else d / 2 * bulge + wrin * bulge) * side
                y = (uu - .5) * w * (1 - .035 * bulge) + wrin * .4
                P.v.append((x, y, vv * h + wrin * .5))
                P.uv.append(cell_uv(cell, uu, vv))
        for j in range(nv):
            for i in range(nu):
                a = st + j * (nu + 1) + i
                q = (a, a + 1, a + nu + 2, a + nu + 1)
                P.f.append(q if side > 0 else q[::-1])
                P.smooth.append(True)


def lathe(P, pts, tex, a=0.0, b=1.0, n=14):
    st = len(P.v)
    H = max(b - a, 1e-4)
    for r, z in pts:
        for k in range(n + 1):
            th = -math.pi + 2 * math.pi * k / n
            P.v.append((r * math.cos(th), r * math.sin(th), z))
            P.uv.append(swatch(tex) if isinstance(tex, str) else cell_uv(tex, .5 + (r * th) / H, (z - a) / H))
    for j in range(len(pts) - 1):
        for k in range(n):
            q0 = st + j * (n + 1) + k
            P.f.append((q0, q0 + 1, q0 + n + 2, q0 + n + 1))
            P.smooth.append(True)


def disc(P, r, z, sw, n=14):
    pts = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    add_face(P, pts, [swatch(sw)] * n, True)


def wrap_band(d, z0, z1):
    """Label height that keeps the whole label visible around a cylinder's front."""
    H = min(z1 - z0, math.pi * d * .46)
    mid = (z0 + z1) / 2
    return mid - H / 2, mid + H / 2


def can(P, d, h, cell, lid="silver"):
    r = d / 2
    a, b = wrap_band(d, .006, h - .006)
    lathe(P, [(r * .9, 0), (r * .97, .004)], "silver")
    lathe(P, [(r, .006), (r, h - .006)], cell, a, b)
    lathe(P, [(r, h - .006), (r * .88, h - .001), (r * .9, h), (r * .8, h - .004)], lid)
    disc(P, r * .8, h - .004, lid)


def bottle(P, d, h, cell, liquid, cap, shoulder=.62):
    r = d / 2
    la, lb = wrap_band(d, h * .2, h * .6)
    lathe(P, [(r * .75, 0), (r * .96, .006), (r, .02), (r, la)], liquid)
    lathe(P, [(r * 1.003, la), (r * 1.003, lb)], cell, la, lb)
    sz = h * shoulder
    lathe(P, [(r, lb), (r, sz), (r * .86, sz + h * .06), (r * .55, sz + h * .16), (r * .42, h * .9)], liquid)
    lathe(P, [(r * .46, h * .9), (r * .46, h), (r * .38, h)], cap)
    disc(P, r * .38, h, cap)


def loft_jug(P, w, d, h, cell, shoulder=.72, n=18, e=.34):
    rings = [(0, .9), (.012, 1), (h * shoulder, 1), (h * (shoulder + .1), .72), (h * (shoulder + .15), .34)]
    st = len(P.v)
    for z, q in rings:
        for k in range(n + 1):
            th = 2 * math.pi * k / n
            cx, cy = math.cos(th), math.sin(th)
            x = math.copysign(abs(cx) ** e, cx) * d / 2 * q
            y = math.copysign(abs(cy) ** e, cy) * w / 2 * q
            P.v.append((x, y, z))
            P.uv.append(cell_uv(cell, .5 + y / w, z / h))
    for j in range(len(rings) - 1):
        for k in range(n):
            a = st + j * (n + 1) + k
            P.f.append((a, a + 1, a + n + 2, a + n + 1))
            P.smooth.append(True)


def handle(P, y0, z0, z1, off, r, sw):
    n, prev = 7, None
    for t in range(9):
        u = t / 8
        cy = y0 + off * math.sin(u * math.pi) ** .6
        z = z0 + (z1 - z0) * u
        st = len(P.v)
        for k in range(n):
            th = 2 * math.pi * k / n
            P.v.append((r * math.cos(th), cy + r * math.sin(th) * .5, z))
            P.uv.append(swatch(sw))
        if prev is not None:
            for k in range(n):
                P.f.append((prev + k, prev + (k + 1) % n, st + (k + 1) % n, st + k))
                P.smooth.append(True)
        prev = st


def shift_y(P, start, dy):
    for i in range(start, len(P.v)):
        x, y, z = P.v[i]
        P.v[i] = (x, y + dy, z)


def make_proto(name):
    shape, cell = SHAPE[name], CELL[name]
    P = Proto()
    P.w, P.h, P.d = DIMS[shape]
    if shape.startswith("bag"):
        bag(P, P.w, P.h, P.d, cell)
    elif shape.startswith("box"):
        box(P, P.w, P.h, P.d, cell)
    elif shape.startswith("can"):
        can(P, P.w, P.h, cell, "black" if shape == "can_c" else "silver")
        P.stack = shape == "can_s"
    elif shape == "bottle":
        bottle(P, P.w, P.h, cell, {"duskfizz": "black", "orchardloop": "gold", "sunporch": "gold"}[name],
               {"duskfizz": "red", "orchardloop": "white", "sunporch": "green"}[name])
    elif shape == "water":
        bottle(P, P.w, P.h, cell, "clear", "blue", .68)
    elif shape == "jar":
        r = P.w / 2
        a, b = wrap_band(P.w, .012, P.h * .8)
        lathe(P, [(r * .85, 0), (r, .01), (r, a)], "red")
        lathe(P, [(r * 1.003, a), (r * 1.003, b)], cell, a, b)
        lathe(P, [(r, b), (r, P.h * .82), (r * .9, P.h * .88)], "red")
        lathe(P, [(r * .95, P.h * .88), (r * .95, P.h), (r * .8, P.h)], "gold")
        disc(P, r * .8, P.h, "gold")
    elif shape == "milk":
        loft_jug(P, P.w, P.d, P.h * .82, cell, .8)
        lathe(P, [(.024, P.h * .8), (.024, P.h)], "blue", n=10)
        disc(P, .024, P.h, "blue", n=10)
        handle(P, .03, P.h * .42, P.h * .78, .055, .012, "white")
    elif shape == "oil":
        loft_jug(P, P.w, P.d, P.h * .86, cell, .8)
        st = len(P.v)
        lathe(P, [(.016, P.h * .84), (.016, P.h)], "gold", n=10)
        shift_y(P, st, -.025)
    elif shape == "jug":
        loft_jug(P, P.w, P.d, P.h * .84, cell, .78)
        st = len(P.v)
        lathe(P, [(.024, P.h * .82), (.024, P.h)], "white", n=10)
        disc(P, .024, P.h, "white", n=10)
        shift_y(P, st, -.04)
        handle(P, .035, P.h * .42, P.h * .8, .045, .011, "white")
    elif shape == "squeeze":
        loft_jug(P, P.w, P.d, P.h * .84, cell, .78, e=.7)
        lathe(P, [(.014, P.h * .83), (.012, P.h)], "white", n=10)
        disc(P, .012, P.h, "white", n=10)
    elif shape == "spray":
        loft_jug(P, P.w, P.d, P.h * .68, cell, .8, e=.55)
        lathe(P, [(.016, P.h * .66), (.016, P.h * .78)], "white", n=10)
        add_b = Proto()
        box(add_b, .03, P.h * .1, .1, (0, SWATCH_ROW))   # trigger head in the green swatch column below
        off = len(P.v)
        gu = swatch("green")
        P.v += [(x + .02, y, z + P.h * .78) for x, y, z in add_b.v]
        P.uv += [gu] * len(add_b.v)
        P.f += [tuple(i + off for i in q) for q in add_b.f]
        P.smooth += add_b.smooth
        lathe(P, [(.009, P.h * .5), (.009, P.h * .78)], "green", n=6)
    elif shape == "towel":
        r = P.w / 2
        a, b = wrap_band(P.w, 0, P.h)
        lathe(P, [(r, 0), (r, P.h)], cell, a, b)
        disc(P, r, P.h, "white")
    return P


# (fixture, facing side) -> categories for the shelves, bottom to top
PLAN = {
    ("Shelf_Gondola_1", -1): ["chips", "snacks", "nuts"],
    ("Shelf_Gondola_1", 1): ["chips", "cookies", "nuts"],
    ("Shelf_Gondola_2", -1): ["cereal", "pasta", "pantry_top"],
    ("Shelf_Gondola_2", 1): ["canned", "canned", "pantry_top"],
    ("Shelf_Gondola_3", -1): ["paper", "laundry", "clean"],
    ("Shelf_Gondola_3", 1): ["auto", "auto", "clean"],
    ("Wall_Back_Shelf", 1): ["cookies", "nuts", "snacks", "pantry_top"],
}
COOLER_PLAN = [["milk", "water", "soda", "soda"], ["soda", "soda", "energy", "energy"], ["water", "soda", "energy", "energy"],
               ["soda", "water", "soda", "water"], ["energy", "soda", "water", "soda"], ["milk", "water", "water", "soda"],
               ["soda", "energy", "soda", "energy"], ["water", "soda", "soda", "energy"]]


class Merge:
    def __init__(self, name, collection):
        self.name, self.collection = name, collection
        self.v, self.uv, self.f, self.smooth = [], [], [], []

    def add(self, P, loc, yaw):
        c, s = math.cos(yaw), math.sin(yaw)
        off = len(self.v)
        for x, y, z in P.v:
            self.v.append((loc[0] + c * x - s * y, loc[1] + s * x + c * y, loc[2] + z))
        self.uv += P.uv
        self.f += [tuple(i + off for i in q) for q in P.f]
        self.smooth += P.smooth

    def done(self, material):
        if not self.f:
            return None
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        me.materials.append(material)
        uv = me.uv_layers.new(name="UVMap")
        lv = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get("vertex_index", lv)
        uv.uv.foreach_set("vector", np.array(self.uv, dtype=np.float32)[lv].ravel())
        me.polygons.foreach_set("use_smooth", np.array(self.smooth, dtype=bool))
        me.update()
        o = bpy.data.objects.new(self.name, me)
        self.collection.objects.link(o)
        return o


def fill(M, P_by, slot, cats, rows_max=2, sparse=.42):
    """Faces products in small groups with real gaps, so shelves look lived-in rather than packed."""
    start, along, front, L, depth, hmax, z = slot
    s = random.uniform(.01, .12)
    while s < L - .05:
        fit = [c for c in cats if P_by[c].h <= hmax]
        if not fit:
            return
        P = P_by[random.choice(fit)]
        for _ in range(random.randint(2, 4)):
            if s + P.w > L:
                return
            rows = max(1, min(rows_max, int(depth / P.d)))
            if random.random() < sparse * .6:
                rows = 1
            pull = random.uniform(0, .05) if rows_max > 1 else 0     # some items sit back from the shelf edge
            for r in range(rows):
                yaw = math.atan2(front[1], front[0]) + random.gauss(0, .05)
                dep = P.d / 2 + r * P.d + pull
                cx = start[0] + along[0] * (s + P.w / 2) - front[0] * dep
                cy = start[1] + along[1] * (s + P.w / 2) - front[1] * dep
                M.add(P, (cx, cy, z), yaw)
                if P.stack and P.h * 2 <= hmax and random.random() < .6:
                    M.add(P, (cx, cy, z + P.h), yaw + random.gauss(0, .06))
            s += P.w + random.uniform(.003, .012)
        if random.random() < sparse:
            s += random.uniform(.08, .42)


def build_products(project_root, atlas_path):
    img = compose_atlas(project_root, atlas_path)
    g = G("products")
    tex = g.t.nodes.new("ShaderNodeTexImage")
    tex.image = img
    g.l(tex.outputs[0], g.p.inputs["Base Color"])
    g.set(None, .42, 0)
    mat_ = g.m

    random.seed(9)
    protos = {n: make_proto(n) for n in SHAPE}
    c = coll("GS_Interior")
    merges = {}

    def M(name):
        if name not in merges:
            merges[name] = Merge("Products_" + name.replace("Shelf_", ""), c)
        return merges[name]

    cooler_rows = {}
    for fx, x0, x1, y0, y1, z, hmax, bot in SLOTS:
        if bot:
            cooler_rows.setdefault((round(y0, 2), round(z, 3)), []).append((x0, y0, y1, z, hmax))
            continue
        sgn = 1 if x1 > x0 else -1
        plan = PLAN.get((fx, sgn))
        if plan:
            lev = int(round((z - .3) / (.38 if fx.startswith("Shelf") else .45)))
            cats = CATEGORY_SKUS[plan[min(max(lev, 0), len(plan) - 1)]]
            fill(M(fx), protos, ((x1, y0), (0, 1), (sgn, 0), y1 - y0, abs(x1 - x0), hmax, z), cats)

    doors = sorted({k[0] for k in cooler_rows})
    zs = sorted({k[1] for k in cooler_rows})
    for (yk, zk), rows in cooler_rows.items():
        d_i, z_i = doors.index(yk), zs.index(zk)
        cats = CATEGORY_SKUS[COOLER_PLAN[d_i % len(COOLER_PLAN)][z_i]]
        st = random.getstate()
        for x0, y0, y1, z, hmax in sorted(rows)[:2]:
            random.seed(d_i * 100 + z_i * 10)
            fill(M("Coolers"), protos, ((x0, y1), (0, -1), (-1, 0), y1 - y0, .17, hmax, z), cats, rows_max=1, sparse=.2)
        random.setstate(st)

    for x0, x1, ya, yb, z in RACK_SLOTS:
        fill(M("Snack_Rack"), protos, ((x0, ya), (1, 0), (0, -1), x1 - x0, yb - ya, .21, z), CATEGORY_SKUS["nuts"], rows_max=1, sparse=.15)

    tk = M("Tickets_And_Flyer")
    tnames = ["t_lucky", "t_rent", "t_oops", "t_teeth", "t_maybe"]
    for a, b, c_, d_, which in TICKET_QUADS:
        cell = TICKET_CELLS["flyer"] if which == "flyer" else TICKET_CELLS[tnames[which]]
        Q = Proto()
        add_face(Q, [a, b, c_, d_], [cell_uv(cell, 0, 0), cell_uv(cell, 1, 0), cell_uv(cell, 1, 1), cell_uv(cell, 0, 1)])
        tk.add(Q, (0, 0, 0), 0)
    made = {}
    for m in merges.values():
        o = m.done(mat_)
        if o:
            made[o.name] = len(o.data.polygons)
    return made
