"""Area 1 edge pass: swaps every old plank fence for the picket design (option A) and adds the visible locked border.
Run on a pristine town file; see build_starter_clothes.py for the matching character pass.
Geometry goes into existing objects where Unity's scene already holds a collider for them."""
import importlib.util, json, math, os, random, struct
import bmesh, bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UNITY = os.path.join(ROOT, "BigCity", "Assets", "GasStation")

# Must match Area1Border.cs
BORDER = dict(x0=-124.0, x1=49.0, y0=-46.0, y1=147.0)    # the whole neighbourhood, with its streets
# The fence itself, counter-clockwise, with a notch taking in Fries in Bag. Must match Area1Border.cs
BORDER_PATH = [(-124.0, -46.0), (-67.0, -46.0), (-67.0, -112.0), (-4.0, -112.0), (-4.0, -46.0), (49.0, -46.0), (49.0, 147.0), (-124.0, 147.0)]
WEST_FENCE_MAX_X = -26.0     # clears House_09's deck stairs, which reach x = -26.9
DITCH_CLEARANCE = 2.0
WEST_FENCE_Y = (-29.0, 41.0)
STAIR_CLEARANCE = .9


class Kit:
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, pts, faces, mat):
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        for f in faces:
            self.f.append([n + i for i in f])
            self.m.append(mat)

    def box(self, a, b, mat, caps=True):
        (x0, y0, z0), (x1, y1, z1) = a, b
        pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if caps:
            fs += [(3, 2, 1, 0), (4, 5, 6, 7)]
        self.add(pts, fs, mat)

    def along(self, p, d, s, z0, z1, off0, off1, half, mat, caps=True):
        """Box running s metres-wide-centred at p + d*s, between offsets from the line. d is the line direction."""
        n = Vector((-d.y, d.x, 0))
        c = [p + d * (s - half) + n * off0, p + d * (s + half) + n * off0, p + d * (s + half) + n * off1, p + d * (s - half) + n * off1]
        pts = [(q.x, q.y, z0) for q in c] + [(q.x, q.y, z1) for q in c]
        fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if caps:
            fs += [(3, 2, 1, 0), (4, 5, 6, 7)]
        self.add(pts, fs, mat)


class Ground:
    def __init__(self):
        dg = bpy.context.evaluated_depsgraph_get()
        self.trees = []
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith(("Terrain_Rough", "Sidewalks", "Roads", "Streets_", "Driveways_", "Lot_Asphalt", "Store_Pad", "Rear_Gravel")):
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                if me.polygons:
                    self.trees.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
                ev.to_mesh_clear()

    def z(self, x, y):
        hits = [t.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))[0] for t in self.trees]
        hits = [h.z for h in hits if h is not None]
        return max(hits) if hits else 0.0


def ditch_center(y):
    """Same curve as build_terrain.py, which carves the ditch."""
    return -24.5 + 1.3 * math.sin(y / 13.0) + .5 * math.sin(y / 4.7 + 1.0)


def west_fence_line():
    """Runs clear of both the stairs and the water, bending wherever the ditch wanders west."""
    points, y = [], WEST_FENCE_Y[0]
    while y < WEST_FENCE_Y[1]:
        points.append((min(WEST_FENCE_MAX_X, ditch_center(y) - DITCH_CLEARANCE), y))
        y += 4.2
    points.append((min(WEST_FENCE_MAX_X, ditch_center(WEST_FENCE_Y[1]) - DITCH_CLEARANCE), WEST_FENCE_Y[1]))
    return points


def pickets(k, a, b, g, rnd):
    """Option A from output/fencing: 0.09 m pointed pickets, 1 m tips, capped 0.1 m posts every 2.1 m, two rear rails."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    ln = (b - a).length
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0))
    bays = max(1, round(ln / 2.1))
    bay = ln / bays
    for i in range(bays + 1):
        p = a + d * (i * bay)
        z = g.z(p.x, p.y)
        k.along(a, d, i * bay, z - .3, z + 1.12, -.05, .05, .05, "GS_white")
        q = [p + d * sx * .07 + n * sy * .07 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        k.add([(c.x, c.y, z + 1.12) for c in q] + [(p.x, p.y, z + 1.2)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "GS_white")
    for i in range(bays):
        s0, s1 = i * bay + .05, (i + 1) * bay - .05
        mid = a + d * ((s0 + s1) / 2)
        z = g.z(mid.x, mid.y)
        lean = rnd.uniform(-.006, .006)
        for rz in (.26, .78):
            k.along(a, d, (s0 + s1) / 2, z + rz, z + rz + .07, .011, .035, (s1 - s0) / 2, "GS_white")
        count = int((s1 - s0) / .15)
        for j in range(count):
            s = s0 + (j + .5) * (s1 - s0) / count
            p = a + d * s
            gz = g.z(p.x, p.y)
            tip = gz + 1.0 + rnd.uniform(-.008, .008)
            sh, base = tip - .07, gz + .06
            prof = [(-.045, base), (.045, base), (.045, sh), (0, tip), (-.045, sh)]
            front = [p + d * o + n * (-.011 + lean) for o, _ in prof]
            back = [p + d * o + n * (.011 + lean) for o, _ in prof]
            pts = [(c.x, c.y, pz) for c, (_, pz) in zip(front, prof)] + [(c.x, c.y, pz) for c, (_, pz) in zip(back, prof)]
            k.add(pts, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], "GS_white")


def pour(ob, kit, keep=False):
    """Writes kit geometry (world space) into ob, keeping the object and its mesh so Unity's references survive."""
    me = ob.data
    inv = ob.matrix_world.inverted()
    bm = bmesh.new()
    if keep:
        bm.from_mesh(me)
    else:
        me.materials.clear()
    index = {m.name: i for i, m in enumerate(me.materials)}
    for name in sorted(set(kit.m)):
        if name not in index:
            me.materials.append(bpy.data.materials[name])
            index[name] = len(me.materials) - 1
    vs = [bm.verts.new(inv @ Vector(p)) for p in kit.v]
    for f, m in zip(kit.f, kit.m):
        bm.faces.new([vs[i] for i in f]).material_index = index[m]
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.update()


def take_out_old_fence(ob):
    """Removes plank panels and their short posts; returns each panel's world-space line. Utility poles stay."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, kill, lines = set(), [], []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, faces, verts = [f], [], set()
        seen.add(f.index)
        while stack:
            g = stack.pop()
            faces.append(g)
            for v in g.verts:
                verts.add(v)
                for h in v.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        w = [ob.matrix_world @ v.co for v in verts]
        xs, ys, zs = [p.x for p in w], [p.y for p in w], [p.z for p in w]
        mat = me.materials[f.material_index].name
        sx, sy = max(xs) - min(xs), max(ys) - min(ys)
        if mat == "GS_wood":
            kill += faces
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            lines.append(((cx, min(ys)), (cx, max(ys))) if sy > sx else ((min(xs), cy), (max(xs), cy)))
        elif mat == "GS_pole" and max(zs) < 2.4 and max(sx, sy) < .2:
            kill += faces
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()
    return lines


def clear_of_houses(line, boxes):
    """Slides a fence line straight back until it no longer crosses any house, deck or stair footprint."""
    (ax, ay), (bx, by) = line
    for _ in range(40):
        hit = None
        for x0, x1, y0, y1 in boxes:
            m = STAIR_CLEARANCE
            if min(ax, bx) < x1 + m and max(ax, bx) > x0 - m and min(ay, by) < y1 + m and max(ay, by) > y0 - m:
                hit = (x0, x1, y0, y1)
                break
        if hit is None:
            return (ax, ay), (bx, by)
        x0, x1, y0, y1 = hit
        if abs(ax - bx) < abs(ay - by):
            nx = x1 + STAIR_CLEARANCE + .05 if ax > (x0 + x1) / 2 else x0 - STAIR_CLEARANCE - .05
            ax = bx = nx
        else:
            ny = y1 + STAIR_CLEARANCE + .05 if ay > (y0 + y1) / 2 else y0 - STAIR_CLEARANCE - .05
            ay = by = ny
    raise RuntimeError(f"no clear line for fence {line}")


IMPACT = r"C:\Windows\Fonts\impact.ttf"


def text_mesh(k, body, size, origin, right, mat, font=None):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = body
    if font:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.resolution_u = 2
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    up = Vector((0, 0, 1))
    pts = [origin + right * v.co.x + up * v.co.y for v in me.vertices]
    k.add(pts, [tuple(p.vertices) for p in me.polygons], mat)
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)


def border(g):
    """Temporary steel site fencing on concrete feet, signed every sixth panel on the inward face."""
    k = Kit()
    panels = 0
    for a, b in zip(BORDER_PATH, BORDER_PATH[1:] + BORDER_PATH[:1]):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        ln = (b - a).length
        d = (b - a).normalized()
        n = Vector((-d.y, d.x, 0))
        inward = n      # the path runs counter-clockwise, so its left is always inside
        count = round(ln / 2.5)
        w = ln / count
        for i in range(count):
            c = a + d * ((i + .5) * w)
            z = g.z(c.x, c.y)
            h = 2.5
            half = w / 2 - .04
            s = (i + .5) * w
            for e in (-half, half):
                k.along(a, d, s + e, z + .05, z + h, -.022, .022, .022, "GS_steel")
                foot = a + d * (s + e)
                k.box((foot.x - .32, foot.y - .32, z - .08), (foot.x + .32, foot.y + .32, z + .13), "GS_concrete")
            for rz in (.14, h - .03):
                k.along(a, d, s, z + rz, z + rz + .035, -.016, .016, half, "GS_steel")
            bars = int(2 * half / .2)
            for j in range(1, bars):
                k.along(a, d, s - half + j * 2 * half / bars, z + .17, z + h - .03, -.006, .006, .006, "GS_steel", caps=False)
            for j in range(1, 8):
                bz = z + .17 + j * (h - .2) / 8
                k.along(a, d, s, bz, bz + .012, -.006, .006, half, "GS_steel", caps=False)
            if i % 6 == 2:
                c2 = c + inward * .03
                right = d if d.cross(inward).z < 0 else -d    # text reads left to right seen from inside
                bw, bz0, bz1 = .95, z + 1.0, z + 2.0
                pts = [c2 - right * bw + Vector((0, 0, bz0)), c2 + right * bw + Vector((0, 0, bz0)), c2 + right * bw + Vector((0, 0, bz1)), c2 - right * bw + Vector((0, 0, bz1))]
                k.add(pts, [(0, 1, 2, 3)], "GS_safety_yellow")
                k.add(pts, [(3, 2, 1, 0)], "GS_safety_yellow")
                strip = [c2 + inward * .004 - right * bw + Vector((0, 0, bz1 - .14)), c2 + inward * .004 + right * bw + Vector((0, 0, bz1 - .14)), c2 + inward * .004 + right * bw + Vector((0, 0, bz1)), c2 + inward * .004 - right * bw + Vector((0, 0, bz1))]
                k.add(strip, [(0, 1, 2, 3)], "GS_red")
                text_mesh(k, "AREA CLOSED", .27, c2 + inward * .008 + Vector((0, 0, z + 1.55)), right, "GS_dark")
                text_mesh(k, "WORK CLOTHES REQUIRED", .125, c2 + inward * .008 + Vector((0, 0, z + 1.22)), right, "GS_dark")
            panels += 1
    me = bpy.data.meshes.new("Area1_Border")
    ob = bpy.data.objects.new("Area1_Border", me)
    bpy.data.collections["GS_Site"].objects.link(ob)
    pour(ob, k)
    return panels, len(me.polygons)


def load_exporter():
    spec = importlib.util.spec_from_file_location("export_unity", os.path.join(ROOT, "blender", "scripts", "export_unity.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def export_world():
    """The world half of export_unity.run: refreshes GasStation.fbx alone, leaving foliage and placement data as they are."""
    ex = load_exporter()
    tmp = bpy.data.collections.new("GS_ExportTmp")
    bpy.context.scene.collection.children.link(tmp)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["GS_ExportTmp"]
    dg = bpy.context.evaluated_depsgraph_get()
    copies = []
    for cn in ex.COLS:
        for o in bpy.data.collections[cn].objects:
            if o.type != "MESH" or o.name in ex.SKIP:
                continue
            me = ex.world_copy(o, dg)
            if not me.polygons:
                bpy.data.meshes.remove(me)
                continue
            me.transform(o.matrix_world)
            if o.name == "Terrain_Rough":
                old = me
                me = ex.trim_terrain(old)
                bpy.data.meshes.remove(old)
            if not o.name.startswith(("Products_", "Props_")):
                ex.planar_uvs(me, top_down=o.name == "Terrain_Rough")
            if o.name.startswith("Block_Walls"):
                far = ex.flat_blocks(me, o.name + "_Far")
                ex.planar_uvs(far)
                ex.band_slots(far, o.name.endswith("Interior"))
                cf = bpy.data.objects.new(o.name + "_Far_X", far)
                tmp.objects.link(cf)
                copies.append(cf)
                ex.band_slots(me, o.name.endswith("Interior"))
            c = bpy.data.objects.new(o.name + "_X", me)
            tmp.objects.link(c)
            copies.append(c)
    bpy.context.view_layer.update()
    ex.export_selected(copies, os.path.join(UNITY, "Models", "GasStation.fbx"))
    for c in copies:
        me = c.data
        bpy.data.objects.remove(c)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)
    return len(copies)


class Local:
    """Places parts around a point: s runs forward, u to the right, v up."""
    def __init__(self, k, x, y, z, fwd, scale=(1, 1, 1)):
        self.k = k
        self.scale = scale
        self.base = Vector((x, y, z))
        self.fwd = Vector((fwd[0], fwd[1], 0))
        self.right = Vector((fwd[1], -fwd[0], 0))

    def at(self, s, u, v):
        return self.base + self.fwd * (s * self.scale[0]) + self.right * (u * self.scale[1]) + Vector((0, 0, v * self.scale[2]))

    def frustum(self, low, high, v0, v1, mat):
        """Solid from one (s0, s1, u0, u1) rectangle at height v0 to another at v1."""
        ring = lambda r, v: [self.at(r[0], r[2], v), self.at(r[1], r[2], v), self.at(r[1], r[3], v), self.at(r[0], r[3], v)]
        self.k.add(ring(low, v0) + ring(high, v1), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    def block(self, s0, s1, u0, u1, v0, v1, mat):
        self.frustum((s0, s1, u0, u1), (s0, s1, u0, u1), v0, v1, mat)


def dumpster(k, x, y, z, fwd, scale):
    """The Nov 4 "trashcans" sheet: tapered green body on a steel skirt, ribbed sides, two hinged lids sloping to the front."""
    p = Local(k, x, y, z, fwd, scale)
    green, steel, lid = "GS_dumpster", "GS_steel", "GS_slate"
    p.block(-.31, .31, -.51, .51, 0, .055, steel)
    for s in (-.31, .31):
        for u in (-.44, 0, .44):
            p.block(s - .008, s + .008, u - .012, u + .012, .018, .04, "GS_dark")
    b, t, top = (-.26, .26, -.46, .46), (-.32, .32, -.52, .52), .72
    p.frustum(b, t, .05, top, green)
    p.block(-.335, .335, -.535, .535, top - .02, top + .035, green)
    for side in (-1, 1):
        for u in (-.2, .2):       # ribs follow the taper on the front and rear faces
            s0, s1 = (.257, .275) if side > 0 else (-.275, -.257)
            s2, s3 = (.317, .335) if side > 0 else (-.335, -.317)
            p.frustum((s0, s1, u - .02, u + .02), (s2, s3, u - .02, u + .02), .05, top, green)
        for s in (-1, 1):         # corner posts
            u0, u1 = (.44, .475) if side > 0 else (-.475, -.44)
            u2, u3 = (.5, .535) if side > 0 else (-.535, -.5)
            a, c = (.235, .27) if s > 0 else (-.27, -.235)
            d, e = (.295, .33) if s > 0 else (-.33, -.295)
            p.frustum((a, c, u0, u1), (d, e, u2, u3), .05, top, green)
        sign = side
        u_in, u_out = sorted((sign * .49, sign * .535))
        p.block(-.11, .11, u_in, u_out, .36, .5, green)
        i0, i1 = sorted((sign * .53, sign * .538))
        p.block(-.08, .08, i0, i1, .39, .47, "GS_dark")
    front, rear = top + .05, top + .105
    for u0, u1 in ((-.55, -.006), (.006, .55)):
        pts = [p.at(-.355, u0, top + .035), p.at(.355, u0, top + .035), p.at(.355, u1, top + .035), p.at(-.355, u1, top + .035),
               p.at(-.355, u0, rear), p.at(.355, u0, front), p.at(.355, u1, front), p.at(-.355, u1, rear)]
        k.add(pts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], lid)
    p.block(-.378, -.36, -.47, .47, rear - .04, rear - .022, steel)
    for u in (-.42, -.16, .16, .42):
        p.block(-.385, -.34, u - .04, u + .04, rear - .06, rear - .004, steel)


CART_GREEN = "GS_cart_green"


def cart_material():
    """Darker than any existing green, to match the sheet. Unity's copy is Materials/GS_cart_green.mat."""
    if CART_GREEN not in bpy.data.materials:
        m = bpy.data.materials.new(CART_GREEN)
        m.use_nodes = True
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.03, .078, .033, 1)
        m.diffuse_color = (.03, .078, .033, 1)


def wheelie_bin(k, x, y, z, fwd):
    """The Nov 4 "neigbor hood trash cans" sheet: rolling cart with a hinged lid, rear handle and two wheels."""
    p = Local(k, x, y, z, fwd)
    green, rubber, hub = CART_GREEN, "GS_rubber", "GS_dark"
    top = .9
    p.frustum((-.235, .235, -.215, .215), (-.3, .3, -.28, .28), .075, top, green)
    p.block(-.235, -.03, -.215, -.09, 0, .08, green)       # front feet, with the notch between them
    p.block(-.235, -.03, .09, .215, 0, .08, green)
    p.frustum((.236, .25, -.1, .1), (.278, .292, -.13, .13), .15, .68, green)     # raised front panel
    for side in (-1, 1):
        a, b = (.216, .23) if side > 0 else (-.23, -.216)
        c, d = (.258, .272) if side > 0 else (-.272, -.258)
        p.frustum((-.13, .15, a, b), (-.16, .2, c, d), .15, .68, green)
    p.block(-.33, .33, -.31, .31, top - .005, top + .04, green)                   # rim
    p.frustum((-.345, .345, -.325, .325), (-.28, .27, -.25, .25), top + .04, top + .125, green)   # lid
    p.block(.33, .375, -.12, .12, top + .02, top + .055, green)                   # lid lip
    p.block(-.385, -.355, -.27, .27, top + .1, top + .135, green)                 # handle
    for u in (-.27, .27):
        p.block(-.385, -.33, u - .022, u + .022, top - .04, top + .135, green)    # hinge arms
    p.block(-.295, -.27, -.27, .27, .1, .125, rubber)                             # axle

    def wheel(side):
        for u0, u1, radius, mat in ((.27, .325, .115, rubber), (.325, .335, .06, hub)):
            ua, ub = (u0, u1) if side > 0 else (-u1, -u0)
            ring = [(radius * math.cos(math.radians(a)), radius * math.sin(math.radians(a))) for a in range(0, 360, 20)]
            n = len(ring)
            pts = [p.at(-.28 + c, ua, .115 + d) for c, d in ring] + [p.at(-.28 + c, ub, .115 + d) for c, d in ring]
            k.add(pts, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], mat)
    wheel(1)
    wheel(-1)


def replace_station_dumpster():
    """The gas station's dumpster takes the two-lid design at the old size. The old plank corral goes too, leaving a steel pad."""
    ob = bpy.data.objects["Dumpster_Corral"]
    ob.modifiers.clear()
    bx, by = 13, 18.6
    k = Kit()
    k.box((bx - .1, by - .1, 0), (bx + 2.5, by + 1.7, .03), "GS_steel")
    dumpster(k, bx + 1.2, by + .8, .03, (0, -1), (2.35, 2.2, 1.65))
    pour(ob, k)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def cigarette_picture():
    """Cuts the stocked front out of the design sheet for CigaretteWall."""
    path = os.path.join(ROOT, "original Design", "ChatGPT Image Nov 4, 2026, 06_19_21 AM.png")
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(im)
    sx, sy = w / 1774, h / 887
    crop = a[int(78 * sy):int(400 * sy), int(38 * sx):int(472 * sx)]
    crop = np.repeat(np.repeat(crop, 2, axis=0), 2, axis=1)
    folder = os.path.join(UNITY, "Resources", "Interior")
    os.makedirs(folder, exist_ok=True)
    out = bpy.data.images.new("cigarette_wall", crop.shape[1], crop.shape[0], alpha=True)
    out.colorspace_settings.name = "Non-Color"
    out.pixels.foreach_set(crop[::-1].ravel())
    out.filepath_raw = os.path.join(folder, "cigarette_wall.png")
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)


def cigarette_case():
    """The Nov 4 sheet's weathered black case, in place of the old ticket pegboard. CigaretteWall fills it with stocked rows.
    It reuses the pegboard's object so Unity's existing scene setup for it carries over."""
    x0, x1, y0, y1, z0, z1 = -9.7, -9.46, 1.975, 3.525, 1.2, 2.43
    black = "GS_dark"
    k = Kit()
    k.box((x0, y0, z0), (x0 + .03, y1, z1), black)
    k.box((x0, y0, z0), (x1, y1, z0 + .035), black)
    k.box((x0, y0, z1 - .035), (x1, y1, z1), black)
    k.box((x0, y0, z0), (x1, y0 + .05, z1), black)
    k.box((x0, y1 - .05, z0), (x1, y1, z1), black)
    k.box((x1 - .1, y0 + .1, z1 - .08), (x1 - .07, y1 - .1, z1 - .05), "GS_light_panel")
    for edge in (.185, .345, .5, .66, .82):
        z = 2.28 + (1.24 - 2.28) * edge
        k.box((-9.53, y0 + .05, z - .012), (x1 - .012, y1 - .05, z + .004), "GS_steel")
    ob = bpy.data.objects["Ticket_Pegboard"]
    ob.modifiers.clear()
    pour(ob, k)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    props = bpy.data.objects["Props_Interior"]
    bm = bmesh.new()
    bm.from_mesh(props.data)
    old = []
    for f in bm.faces:
        c = props.matrix_world @ f.calc_center_median()
        if c.x < -9.5 and 2.3 < c.y < 3.7 and 1.3 < c.z < 2.5:      # the pegboard's printed cards
            old.append(f)
    bmesh.ops.delete(bm, geom=old, context="FACES")
    bm.to_mesh(props.data)
    bm.free()
    print("AREA1 cigarette wall built; old pegboard cards removed:", len(old))


def export_item_meshes(ns, protos, used, material, folder):
    ex = load_exporter()
    temp = []
    for name in used:
        m = ns["Merge"](name, bpy.context.scene.collection)
        m.add(protos[name], (0, 0, 0), 0)
        temp.append(m.done(material))
    bpy.context.view_layer.update()
    ex.export_selected(temp, os.path.join(folder, "StockItems.fbx"))
    for ob in temp:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)


def clear_box_shelf():
    """Empties the stockroom shelving's middle level, where Unity puts the labeled product boxes."""
    ob = bpy.data.objects["Stockroom_Shelving"]
    me = ob.data
    cardboard = me.materials.find("GS_cardboard")
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, kill, removed = set(), [], 0
    for f in bm.faces:
        if f.index in seen or f.material_index != cardboard:
            continue
        stack, faces, verts = [f], [], set()
        seen.add(f.index)
        while stack:
            q = stack.pop()
            faces.append(q)
            for v in q.verts:
                verts.add(v)
                for h in v.link_faces:
                    if h.index not in seen and h.material_index == cardboard:
                        seen.add(h.index)
                        stack.append(h)
        z = sum((ob.matrix_world @ v.co).z for v in verts) / len(verts)
        if 1.05 < z < 1.75:
            kill += faces
            removed += 1
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()
    print("AREA1 box shelf cleared:", removed, "old cartons removed")


def stockroom_door():
    """Gives the stockroom door a steel frame over the rough opening, and proper door furniture."""
    x0, x1, y0, y1, top = 5.73, 6.67, 10.77, 10.98, 2.3
    frame = Kit()
    for a, b in ((x0 - .22, x0 + .01), (x1 - .01, x1 + .22)):
        frame.box((a, y0 - .02, .16), (b, y1 + .02, top + .12), "GS_dark")
    frame.box((x0 - .22, y0 - .02, top), (x1 + .22, y1 + .02, top + .12), "GS_dark")
    # This object has no collider and is already drawn with the interior, so the frame doesn't narrow the doorway for the player.
    pour(bpy.data.objects["Mats_Interior"], frame, keep=True)
    door = Kit()
    # The door keeps its own object, so these all slide with it.
    ya, yb = 10.84, 10.91
    for y0_, y1_ in ((ya - .004, ya), (yb, yb + .004)):
        door.box((x0 + .12, y0_, .2), (x1 - .12, y1_, .42), "GS_steel")        # kick plate
        door.box((x0 + .3, y0_, 1.46), (x1 - .3, y1_, 1.92), "GS_dark")        # window
    for ya_, yb_ in ((ya - .07, ya), (yb, yb + .07)):
        door.box((x1 - .14, ya_, .94), (x1 - .1, yb_, 1.2), "GS_steel")        # pull handle
    # Each face names the room you're walking into.
    text_mesh(door, "STOCKROOM", .07, Vector(((x0 + x1) / 2, ya - .006, 1.3)), Vector((1, 0, 0)), "GS_safety_yellow")
    text_mesh(door, "STORE", .07, Vector(((x0 + x1) / 2, yb + .006, 1.3)), Vector((-1, 0, 0)), "GS_safety_yellow")
    pour(bpy.data.objects["Door_Stockroom"], door, keep=True)


def restock_shelves():
    """Re-faces every shelf and cooler from build_products.py's plan, without rebuilding the store around them."""
    ns = {"bpy": bpy, "bmesh": bmesh, "math": math, "random": random, "np": np, "os": os}
    for name in ("gs_helpers", "gs_materials", "build_structure", "build_interior", "build_products"):
        with open(os.path.join(ROOT, "blender", "scripts", name + ".py"), encoding="utf-8") as f:
            exec(f.read(), ns)
    random.seed(9)
    protos = {n: ns["make_proto"](n) for n in ns["SHAPE"]}
    material = bpy.data.materials["GS_products"]
    skus, plan = ns["CATEGORY_SKUS"], ns["PLAN"]
    merges = {}

    def merge(name):
        if name not in merges:
            merges[name] = ns["Merge"]("restock_" + name, bpy.context.scene.collection)
        return merges[name]

    # Shelf items are drawn live by Unity from this plan, so the job can really fill them.
    sections = []

    def plan_shelf(fixture, side, level, z, face_x, start, length, depth, hmax):
        fit = [n for n in skus[plan[(fixture, side)][level]] if protos[n].h <= hmax]
        block = length / len(fit)
        yaw = 0 if side > 0 else 180
        for b, name in enumerate(fit):
            P = protos[name]
            facings = max(1, int(block / (P.w + .004)))
            pitch = block / facings
            small = P.w < .09
            stacks = 2 if small and P.h * 2 <= hmax else 1
            # Three rows spread across the shelf read as full to the back, at a fraction of the items a truly packed shelf would draw.
            rows = max(1, min(3, int(depth / P.d)))
            step = (depth - P.d) / (rows - 1) if rows > 1 else 0
            front = face_x - side * .03
            slots = []
            for level_up in range(stacks):
                for f in range(facings):
                    y = start + b * block + (f + .5) * pitch
                    slots += [round(front - side * (P.d / 2 + .004), 4), round(z + level_up * P.h, 4), round(y, 4), yaw]
            sections.append(dict(id=f"{fixture}/{side}/{level}/{name}", sku=name, level=level, pointX=round(face_x + side * .65, 3), pointZ=round(start + (b + .5) * block, 3),
                                 surfaceX=round(face_x, 3), normalX=side, centerZ=round(start + (b + .5) * block, 3), halfWidth=round(block / 2, 3), shelfY=round(z, 3), slots=slots, rows=rows, rowStep=round(step, 4)))

    for fixture, cx in (("Shelf_Gondola_1", -3.4), ("Shelf_Gondola_2", .6), ("Shelf_Gondola_3", 4.6)):
        for side in (-1, 1):
            for level, z in enumerate((.325, .705, 1.085)):
                plan_shelf(fixture, side, level, z, cx + side * .45, 3.24, 4.52, .38, .335)
    for level, z in enumerate((.325, .775, 1.225, 1.675)):
        plan_shelf("Wall_Back_Shelf", 1, level, z, -9.3, 6.36, 2.98, .31, .34)
    stock_dir = os.path.join(UNITY, "Resources", "Stock")
    os.makedirs(stock_dir, exist_ok=True)
    used = sorted({s["sku"] for s in sections})
    cells = ns["CELL"]
    with open(os.path.join(stock_dir, "planogram.json"), "w") as f:
        json.dump(dict(sections=sections, labels=[dict(sku=n, cellX=cells[n][0], cellY=cells[n][1]) for n in used], atlasCells=ns["ATLAS_N"]), f)
    # One mesh per product for Unity to draw at each spot
    export_item_meshes(ns, protos, used, material, stock_dir)
    # The shelf objects stay in the scene, emptied, because Unity's scene still refers to them. A mesh with no faces wouldn't export.
    for name in ("Products_Gondola_1", "Products_Gondola_2", "Products_Gondola_3", "Products_Wall_Back_Shelf"):
        ob = bpy.data.objects[name]
        ob.data.clear_geometry()
        ob.data.from_pydata([(0, 0, -5), (.001, 0, -5), (0, .001, -5)], [], [(0, 1, 2)])
        ob.data.update()
    for door in range(8):
        a, e = 1.34 + door * 1.14, 1.34 + (door + 1) * 1.14
        for level, z in enumerate((.398, .838, 1.278, 1.718)):
            cats = skus[ns["COOLER_PLAN"][door][level]]
            for rx in (8.8,):
                ns["fill"](merge("Products_Coolers"), protos, ((rx, e - .06), (0, -1), (-1, 0), e - a - .12, .17, .3, z), cats, rows_max=1)
    for z in (.31, .61, .91, 1.19):
        ns["fill"](merge("Products_Snack_Rack"), protos, ((-8.24, 1.58), (1, 0), (0, -1), 1.28, .5, .21, z), skus["nuts"], rows_max=1)
    total = 0
    for name, m in merges.items():
        temp = m.done(material)
        ob = bpy.data.objects[name]
        old = ob.data
        ob.matrix_world = temp.matrix_world
        ob.data = temp.data
        bpy.data.objects.remove(temp)
        bpy.data.meshes.remove(old)
        total += len(ob.data.polygons)
    print("AREA1 static stock:", {n: len(bpy.data.objects[n].data.polygons) for n in merges}, "planogram sections", len(sections), "items", sum(len(s["slots"]) // 4 for s in sections), "products", len(used))


def replace_bins(g, houses):
    """Swaps the old box bins for the rolling carts, in the same driveway spots and facing the street."""
    cart_material()
    ob = bpy.data.objects["Yard_Details"]
    me = ob.data
    doors = {i for i, m in enumerate(me.materials) if m and m.name.startswith("GS_door_")}
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, kill, spots = set(), [], []
    for f in bm.faces:
        if f.index in seen or f.material_index not in doors:
            continue
        stack, verts = [f], set()
        seen.add(f.index)
        while stack:
            q = stack.pop()
            kill.append(q)
            for v in q.verts:
                verts.add(v)
                for h in v.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        spots.append(sum((ob.matrix_world @ v.co for v in verts), Vector()) / len(verts))
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()
    k = Kit()
    for c in spots:
        hx, hy = min((((x0 + x1) / 2, (y0 + y1) / 2) for x0, x1, y0, y1 in houses), key=lambda h: (h[0] - c.x) ** 2 + (h[1] - c.y) ** 2)
        dx, dy = c.x - hx, c.y - hy
        fwd = (math.copysign(1, dx), 0) if abs(dx) > abs(dy) else (0, math.copysign(1, dy))
        wheelie_bin(k, c.x, c.y, g.z(c.x, c.y), fwd)
    pour(ob, k, keep=True)
    print("AREA1 bins", len(spots))


def xz_prism(k, pts, y0, y1, mat):
    """Extrudes an (x, z) outline along the counter."""
    n = len(pts)
    ring = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    k.add(ring, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], mat)


def ticket_display():
    """The Nov 4 sheet: acrylic stepped case with twelve pockets, black back and arched header. TicketDisplayCards adds the live card faces."""
    x_back, x_front, yc, z0 = -7.75, -7.33, 3.3, 1.06
    bottom, top = (x_front, z0 + .05), (x_back + .08, z0 + .6)     # the glass slope; must match TicketDisplayCards
    black, clear, paper = "GS_dark", "GS_glass", "GS_white"
    k = Kit()
    k.box((x_back - .02, yc - .35, z0), (x_front + .03, yc + .35, z0 + .03), black)
    k.box((x_back, yc - .31, z0 + .03), (x_back + .03, yc + .31, z0 + .66), black)
    arch = [(-.29, .66), (.29, .66), (.29, .72), (.27, .75), (.22, .765), (-.22, .765), (-.27, .75), (-.29, .72)]
    outline = [(yc + y, z0 + z) for y, z in arch]
    n = len(outline)
    k.add([(x_back, y, z) for y, z in outline] + [(x_back + .03, y, z) for y, z in outline],
          [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], black)
    length = math.hypot(top[0] - bottom[0], top[1] - bottom[1])
    ax, az = (top[0] - bottom[0]) / length, (top[1] - bottom[1]) / length
    nx, nz = az, -ax
    xz_prism(k, [bottom, top, (top[0] - nx * .006, top[1] - nz * .006), (bottom[0] - nx * .006, bottom[1] - nz * .006)], yc - .3, yc + .3, clear)
    side = [(x_back + .03, z0 + .03), (x_front, z0 + .03), bottom, top, (x_back + .03, top[1])]
    for y in (yc - .3, yc + .296):
        xz_prism(k, side, y, y + .004, clear)
    k.box((x_front - .006, yc - .3, z0 + .03), (x_front, yc + .3, z0 + .05), clear)
    for row in range(5):
        t = row / 4
        sx, sz = bottom[0] + (top[0] - bottom[0]) * t, bottom[1] + (top[1] - bottom[1]) * t
        if row < 4:       # a pale stack of spare tickets behind each row
            k.box((x_back + .035, yc - .27, sz + .002), (sx - .07, yc + .27, sz + .032), paper)
        k.box((x_back + .03, yc - .296, sz - .002), (sx, yc + .296, sz + .002), clear)
        if row < 4:       # glass dividers between the three columns
            for y in (-.095, .095):
                xz_prism(k, [(sx, sz), (sx - .03, sz), (sx - .03, sz + .13), (sx + ax * .13, sz + az * .13)], yc + y - .002, yc + y + .002, clear)
    for row in range(4):      # dispenser slots on the staff side
        for col in (-1, 0, 1):
            y, z = yc + col * .19, z0 + .11 + row * .135
            k.box((x_back - .006, y - .07, z), (x_back, y + .07, z + .09), black)
            k.box((x_back - .009, y - .055, z + .01), (x_back - .006, y + .055, z + .05), paper)
    ob = bpy.data.objects["Ticket_Display"]
    pour(ob, k)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    words = Kit()
    face_x = x_back + .032
    text_mesh(words, "SCRATCH TICKETS", .062, Vector((face_x, yc, z0 + .712)), Vector((0, 1, 0)), "GS_white", IMPACT)
    for y in (-.265, .21):
        pts = [(face_x, yc + y, z0 + .708), (face_x, yc + y + .055, z0 + .708), (face_x, yc + y + .055, z0 + .716), (face_x, yc + y, z0 + .716)]
        words.add(pts, [(0, 1, 2, 3)], "GS_safety_yellow")
    pour(ob, words, keep=True)
    # The old wedge's printed cards sat in the shared interior mesh
    props = bpy.data.objects["Props_Interior"]
    bm = bmesh.new()
    bm.from_mesh(props.data)
    old = []
    for f in bm.faces:
        c = props.matrix_world @ f.calc_center_median()
        if -7.85 < c.x < -7.1 and 2.75 < c.y < 3.85 and 1.05 < c.z < 1.55:
            old.append(f)
    bmesh.ops.delete(bm, geom=old, context="FACES")
    bm.to_mesh(props.data)
    bm.free()
    print("AREA1 ticket display rebuilt; old card faces removed:", len(old))


CEDAR, BLACK, FLAG = "GS_cardboard", "GS_dark", "GS_red"


def mailbox(k, x, y, z, fwd):
    """The Nov 4 sheet: black dome box and red flag on a cedar post, with an angled arm. Faces the street along fwd."""
    fwd = Vector((fwd[0], fwd[1], 0))
    right = Vector((fwd.y, -fwd.x, 0))
    up = Vector((0, 0, 1))
    base = Vector((x, y, z))
    at = lambda s, u, v: base + fwd * s + right * u + up * v

    def prism(section, s0, s1, mat):
        n = len(section)
        pts = [at(s0, u, v) for u, v in section] + [at(s1, u, v) for u, v in section]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        k.add(pts, fs + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], mat)

    prism([(-.045, -.3), (.045, -.3), (.045, 1.32), (-.045, 1.32)], -.045, .045, CEDAR)
    half, floor, wall = .095, .98, .105
    dome = [(half * math.cos(math.radians(a)), floor + wall + half * math.sin(math.radians(a))) for a in range(0, 181, 20)]
    prism([(-half, floor), (half, floor)] + dome, .045, .53, BLACK)
    door = [(-half - .006, floor - .006), (half + .006, floor - .006)] + [(u * 1.07, v + .004) for u, v in dome]
    prism(door, .53, .542, BLACK)
    prism([(-.035, floor + .1), (.035, floor + .1), (.035, floor + .125), (-.035, floor + .125)], .542, .562, BLACK)
    prism([(-.04, floor), (.04, floor), (.04, floor - .022), (-.04, floor - .022)], .045, .36, CEDAR)
    arm = [(s, v) for s, v in ((.045, floor - .022), (.36, floor - .022), (.26, floor - .1), (.045, floor - .1))]
    pts = [at(s, -.04, v) for s, v in arm] + [at(s, .04, v) for s, v in arm]
    k.add(pts, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], CEDAR)
    for s in (.12, .2, .28, .36, .44):      # rivets along the bottom edge
        for side in (-1, 1):
            k.box(at(s - .0035, side * (half + .002) - .0035, floor + .012), at(s + .0035, side * (half + .002) + .0035, floor + .019), "GS_steel")
    fu = half + .006
    prism([(fu, floor + .045), (fu + .008, floor + .045), (fu + .008, floor + .075), (fu, floor + .075)], .2, .42, FLAG)
    prism([(fu, floor + .03), (fu + .008, floor + .03), (fu + .008, floor + .09), (fu, floor + .09)], .14, .2, FLAG)
    prism([(fu, floor + .04), (fu + .008, floor + .04), (fu + .008, floor + .08), (fu, floor + .08)], .42, .46, FLAG)


def replace_mailboxes(g, houses):
    """Swaps every old mailbox head for the new design, at the same spot and facing away from its house."""
    ob = bpy.data.objects["Yard_Details"]
    me = ob.data
    dark = me.materials.find("GS_dark")
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, kill, spots = set(), [], []
    for f in bm.faces:
        if f.index in seen or f.material_index != dark:
            continue
        stack, verts = [f], set()
        seen.add(f.index)
        while stack:
            q = stack.pop()
            kill.append(q)
            for v in q.verts:
                verts.add(v)
                for h in v.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        c = sum((ob.matrix_world @ v.co for v in verts), Vector()) / len(verts)
        spots.append(c)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()
    k = Kit()
    for c in spots:
        hx, hy = min((((x0 + x1) / 2, (y0 + y1) / 2) for x0, x1, y0, y1 in houses), key=lambda h: (h[0] - c.x) ** 2 + (h[1] - c.y) ** 2)
        dx, dy = c.x - hx, c.y - hy
        fwd = (math.copysign(1, dx), 0) if abs(dx) > abs(dy) else (0, math.copysign(1, dy))
        mailbox(k, c.x, c.y, g.z(c.x, c.y), fwd)
    pour(ob, k, keep=True)
    print("AREA1 mailboxes", len(spots), "first at", round(spots[0].x, 1), round(spots[0].y, 1))


def load_fries():
    spec = importlib.util.spec_from_file_location("build_fries_in_bag", os.path.join(ROOT, "blender", "scripts", "build_fries_in_bag.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def clear_paved_plants():
    """Strips plants from paving in the placement files Unity already has, and stops the source scatter making more."""
    ex = load_exporter()
    paved = ex.off_pavement_filter()
    x0, x1, y0, y1 = load_fries().SITE
    keep = lambda r: paved(r) and not (x0 - .5 < r[0] < x1 + .5 and y0 - .5 < r[2] < y1 + .5)
    folder = os.path.join(UNITY, "Data")
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".bytes") or f.startswith("GameTree"):
            continue
        path = os.path.join(folder, f)
        with open(path, "rb") as h:
            raw = h.read()
        rows = [struct.unpack_from("<5f", raw, i) for i in range(0, len(raw), 20)]
        kept = [r for r in rows if keep(r)]
        with open(path, "wb") as h:
            for r in kept:
                h.write(struct.pack("<5f", *r))
        print(f"AREA1 {f}: {len(rows)} plants, {len(kept)} kept")
    emitter = bpy.data.objects["Pavement_Weed_Emitter"]
    emitter.hide_viewport = emitter.hide_render = True


TREE_SPACING = 4.0       # between trunks
TREE_MIN_SCALE = .5
TREE_ROOM = .4           # gap kept between a canopy and a building


def box_gap(x, y, box):
    """Metres from a point to a footprint box; zero when inside it."""
    x0, x1, y0, y1 = box
    return math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))


def move_trees_off_buildings(g, house_boxes):
    """Finds each overlapping tree the nearest open ground, and shrinks it to fit when the gap is narrower than its canopy.
    Also rewrites the placement files Unity draws trees from. Keeps the file order, which FoliageInstancer's trunks rely on."""
    boxes = list(house_boxes)
    for name in ("Store_Walls", "Canopy", "Dumpster_Corral", "Price_Sign"):
        ob = bpy.data.objects.get(name)
        if ob:
            bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            boxes.append((min(p.x for p in bb), max(p.x for p in bb), min(p.y for p in bb), max(p.y for p in bb)))
    site = load_fries().SITE
    boxes.append(site)
    paved = load_exporter().off_pavement_filter()
    keep = lambda r: paved(r) and not (site[0] - .5 < r[0] < site[1] + .5 and site[2] - .5 < r[2] < site[3] + .5)
    trees = sorted((o for o in bpy.data.collections["GS_Context"].objects if o.name.startswith("Tree_")), key=lambda o: o.name)
    canopy = {}
    for t in trees:
        if t.data.name not in canopy:
            canopy[t.data.name] = max(max(abs(v.co.x), abs(v.co.y)) for v in t.data.vertices)
    clearance = lambda x, y: min(box_gap(x, y, b) for b in boxes)
    x0, x1, y0, y1 = BORDER["x0"], BORDER["x1"], BORDER["y0"], BORDER["y1"]

    def ground_ok(x, y, tree):
        if not keep((x, 0, y)):
            return False
        if -29 < y < 45.5 and abs(x - ditch_center(y)) < 2.5:
            return False
        if abs(x - min(WEST_FENCE_MAX_X, ditch_center(y) - DITCH_CLEARANCE)) < .8 and WEST_FENCE_Y[0] - 1 < y < WEST_FENCE_Y[1] + 1:
            return False
        if abs(abs(x + 89.5) - 2.75) < .8:      # alley fences
            return False
        if (y0 - 1 < y < y1 + 1 and (abs(x - x0) < 1 or abs(x - x1) < 1)) or (x0 - 1 < x < x1 + 1 and (abs(y - y0) < 1 or abs(y - y1) < 1)):
            return False
        return all(o is tree or math.hypot(o.location.x - x, o.location.y - y) >= TREE_SPACING for o in trees)

    moved = shrunk = 0
    for tree in trees:
        reach = canopy[tree.data.name]
        ox, oy, scale = tree.location.x, tree.location.y, tree.scale.x
        if clearance(ox, oy) >= reach * scale + TREE_ROOM and keep((ox, 0, oy)):
            continue
        best, best_score = None, -1e9
        for dx in range(-22, 23):
            for dy in range(-22, 23):
                x, y = ox + dx, oy + dy
                room = clearance(x, y)
                if room < TREE_MIN_SCALE * reach + TREE_ROOM:
                    continue
                score = min(room, reach * scale + TREE_ROOM) * 3 - math.hypot(dx, dy) * .25
                if score > best_score and ground_ok(x, y, tree):
                    best, best_score = (x, y), score
        if best is None:
            print("AREA1 no room for", tree.name, "- removed")
            tree.scale = (0, 0, 0)
            continue
        fit = min(scale, (clearance(*best) - TREE_ROOM) / reach)
        tree.location = (best[0], best[1], g.z(*best) - .05)
        tree.scale = (fit, fit, fit)
        moved += 1
        shrunk += fit < scale - .001
    left = 0
    for tree in trees:
        if tree.scale.x > 0 and clearance(tree.location.x, tree.location.y) < canopy[tree.data.name] * tree.scale.x:
            left += 1
    names = ("GameTree_A", "GameTree_B", "GameTree_C")
    rows = {n: [] for n in names}
    for i, t in enumerate(trees):
        rows[names[i % 3]].append((t.location.x, t.location.z, t.location.y, math.degrees(t.rotation_euler.z), t.scale.x))
    for name, data in rows.items():
        with open(os.path.join(UNITY, "Data", name + ".bytes"), "wb") as f:
            for r in data:
                f.write(struct.pack("<5f", *r))
    print(f"AREA1 trees moved {moved}, shrunk to fit {shrunk}, canopies still over a building {left}")


def build():
    rnd = random.Random(9)
    g = Ground()
    boxes = []
    for o in bpy.data.objects:
        if o.name.startswith("House_") and o.type == "MESH":
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            boxes.append((min(p.x for p in bb), max(p.x for p in bb), min(p.y for p in bb), max(p.y for p in bb)))
    lines = take_out_old_fence(bpy.data.objects["Yard_Details"]) + take_out_old_fence(bpy.data.objects["Alley_Fences_Poles"])
    k = Kit()
    moved = dropped = 0
    for line in lines:
        (ax, ay), (bx, by) = line
        if WEST_FENCE_MAX_X - 3.5 < ax < WEST_FENCE_MAX_X + 3.5 and abs(ax - bx) < 1:
            dropped += 1      # already covered by the long west fence
            continue
        fixed = clear_of_houses(line, boxes)
        moved += fixed != line
        pickets(k, *fixed, g, rnd)
    pour(bpy.data.objects["Alley_Fences_Poles"], k, keep=True)
    west = Kit()
    line = west_fence_line()
    for a, b in zip(line, line[1:]):
        pickets(west, a, b, g, rnd)
    print("AREA1 west fence lowest ground", round(min(g.z(x, y) for x, y in line), 2), "(water is at -0.8)")
    pour(bpy.data.objects["Fence_West"], west)
    replace_mailboxes(g, boxes)     # first: it finds old mailboxes by their dark material, which the new bins also use
    replace_bins(g, boxes)
    yard = bpy.data.objects["Yard_Details"].data
    bm = bmesh.new()
    bm.from_mesh(yard)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(yard)
    bm.free()
    ticket_display()
    restock_shelves()
    clear_box_shelf()
    stockroom_door()
    load_fries().build(load_exporter())
    replace_station_dumpster()
    cigarette_case()
    cigarette_picture()
    panels, faces = border(g)
    move_trees_off_buildings(g, boxes)
    print(f"AREA1 old lines {len(lines)}, moved clear {moved}, merged into west fence {dropped}, border panels {panels}, border faces {faces}")
    clear_paved_plants()
    print("AREA1 exported world objects", export_world())


build()
