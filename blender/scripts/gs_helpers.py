"""Blockout helpers for the gas station. Metres. +X east, +Y north, +Z up.
Store footprint x[-7,7] y[0,10], entrance on the south wall. Main St to the south, Pine St to the east."""
import bpy, bmesh

ROOT = "GasStation_Blockout"

PALETTE = {
    "asphalt": (.07, .07, .075, 1), "road": (.055, .055, .06, 1), "concrete": (.42, .41, .38, 1),
    "gravel": (.27, .25, .22, 1), "grass": (.13, .22, .07, 1), "dirt": (.17, .13, .08, 1),
    "paint_white": (.8, .8, .78, 1), "paint_yellow": (.8, .55, .05, 1), "paint_blue": (.05, .2, .55, 1),
    "block": (.62, .56, .43, 1), "tile": (.62, .57, .45, 1), "red": (.42, .04, .04, 1), "teal": (.05, .3, .3, 1),
    "steel": (.35, .36, .37, 1), "dark": (.05, .05, .055, 1), "door": (.25, .26, .27, 1), "soffit": (.55, .54, .5, 1),
    "safety_yellow": (.85, .6, .03, 1), "white": (.75, .75, .72, 1), "wood": (.2, .14, .09, 1), "pole": (.16, .11, .07, 1),
    "foliage": (.07, .16, .05, 1), "context": (.4, .4, .4, 1), "water": (.07, .1, .1, 1), "cardboard": (.45, .3, .16, 1),
    "mat": (.03, .03, .035, 1), "stock_a": (.6, .35, .05, 1), "stock_b": (.05, .22, .45, 1), "stock_c": (.45, .08, .05, 1),
    "stock_d": (.08, .32, .12, 1), "cork": (.4, .27, .14, 1), "placeholder": (.6, .15, .6, 1),
}
EMISSIVE = {"light_panel": ((1, .97, .88, 1), 6.0), "cooler_glow": ((.8, .9, 1, 1), 1.5)}
GLASS = {"glass": (.45, .6, .62, .28)}


def _set(node, key, value):
    if key in node.inputs:
        node.inputs[key].default_value = value


def mat(key):
    name = "GS_" + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if key in EMISSIVE:
        col, strength = EMISSIVE[key]
        _set(p, "Base Color", col)
        _set(p, "Emission Color", col)
        _set(p, "Emission Strength", strength)
    elif key in GLASS:
        col = GLASS[key]
        _set(p, "Base Color", col)
        _set(p, "Alpha", col[3])
        _set(p, "Roughness", .08)
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    else:
        col = PALETTE[key]
        _set(p, "Base Color", col)
        _set(p, "Roughness", .35 if key in ("steel", "red") else .85)
    m.diffuse_color = PALETTE.get(key, EMISSIVE.get(key, (GLASS.get(key), 0))[0] if key not in GLASS else GLASS[key])
    return m


def root():
    c = bpy.data.collections.get(ROOT)
    if not c:
        c = bpy.data.collections.new(ROOT)
        bpy.context.scene.collection.children.link(c)
    return c


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        root().children.link(c)
    return c


def clear_collection(name):
    """Remove only objects inside one of this blockout's own collections."""
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects):
            data = o.data
            bpy.data.objects.remove(o)
            if data is not None and getattr(data, "users", 1) == 0:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Light):
                    bpy.data.lights.remove(data)


class Part:
    """One logical object made of many primitives, with its origin at the bottom centre."""

    def __init__(self, name, collection):
        self.name, self.collection = name, collection
        self.v, self.f, self.m = [], [], []

    def hexa(self, pts, m):
        i = len(self.v)
        self.v += pts
        for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.f.append(tuple(i + k for k in q))
            self.m.append(m)
        return self

    def box(self, x0, y0, z0, x1, y1, z1, m):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        return self.hexa([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                          (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], m)

    def quad(self, pts, m):
        # Two-sided on purpose: thin sheets such as gables, hips and fascia panels must show from either side
        for ring in (pts, pts[::-1]):
            i = len(self.v)
            self.v += ring
            self.f.append(tuple(i + k for k in range(len(ring))))
            self.m.append(m)
        return self

    def cyl(self, cx, cy, z0, z1, r, m, n=10):
        import math
        i = len(self.v)
        for z in (z0, z1):
            for k in range(n):
                a = 2 * math.pi * k / n
                self.v.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        self.f.append(tuple(i + k for k in range(n - 1, -1, -1)))
        self.m.append(m)
        self.f.append(tuple(i + n + k for k in range(n)))
        self.m.append(m)
        for k in range(n):
            a, b = k, (k + 1) % n
            self.f.append((i + a, i + b, i + n + b, i + n + a))
            self.m.append(m)
        return self

    def ico(self, cx, cy, cz, r, m, sz=1.0, subdiv=1, rough=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
        if rough:
            from mathutils import noise as _n
            for w in bm.verts:
                q = w.co * (3.2 / max(r, .01)) + type(w.co)((cx, cy, cz))
                w.co *= 1 + _n.noise(q) * rough
        bm.verts.index_update()
        i = len(self.v)
        self.v += [(cx + w.co.x, cy + w.co.y, cz + w.co.z * sz) for w in bm.verts]
        for fc in bm.faces:
            self.f.append(tuple(i + w.index for w in fc.verts))
            self.m.append(m)
        bm.free()
        return self

    def done(self):
        xs, ys, zs = zip(*self.v)
        o = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs))
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([(x - o[0], y - o[1], z - o[2]) for x, y, z in self.v], [], self.f)
        keys = list(dict.fromkeys(self.m))
        for k in keys:
            me.materials.append(mat(k))
        idx = {k: i for i, k in enumerate(keys)}
        for poly, k in zip(me.polygons, self.m):
            poly.material_index = idx[k]
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        ob.location = o
        self.collection.objects.link(ob)
        return ob
