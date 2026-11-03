"""Rough terrain from the A.N.T. Landscape add-on, plus Geometry Nodes grass and weeds using original blade meshes."""
import numpy as np
from mathutils import noise as mnoise


def paved_rects():
    return [
        (EXT[0], ROAD_S0, EXT[2], ROAD_S1), (PINE0, EXT[1], PINE1, EXT[3]),
        (EXT[0], SW_S0, PINE0, LOT_S), (-17.15, LOT_S, LOT_E + .15, -12), (LOT_W - .15, -12, LOT_E + .15, LOT_N),
        (LOT_W - .15, LOT_N, PINE0, LOT_N + 9), (PINE0 - 2, LOT_S, PINE0, EXT[3]),
        (-HW - .3, 0, HW + .3, D + .3),
    ] + list(NBR_RECTS)


def rect_dist(x, y, rects):
    d = np.full(x.shape, 1e9)
    for a, b, c_, e in rects:
        dx = np.maximum(np.maximum(a - x, x - c_), 0)
        dy = np.maximum(np.maximum(b - y, y - e), 0)
        d = np.minimum(d, np.hypot(dx, dy))
    return d


def ditch_center(y):
    return -24.5 + 1.3 * np.sin(y / 13.0) + .5 * np.sin(y / 4.7 + 1.0)


def terrain_materials():
    g = G("terrain")
    fine = g.noise(g.pos, 34, 6, .7)
    big = g.noise(g.pos, .22, 5)
    c = g.mix(g.rng(fine, .36, .66), (.022, .04, .01, 1), (.06, .085, .022, 1))
    c = g.mix(g.rng(big, .44, .64, 0, .85), c, (.09, .065, .035, 1))
    g.set(c, .96, 0)
    g.bump(fine, 1.0, .09)
    g = G("water")
    n = g.noise(g.pos, 6, 4)
    g.set(g.mix(g.rng(n, .4, .65, 0, .4), (.012, .018, .014, 1), (.05, .055, .03, 1)), .08, 0)
    g.bump(g.noise(g.pos, 14, 3), .08, .01)
    g = G("blade")
    n = g.noise(g.pos, .55, 5)
    fine = g.noise(g.pos, 9, 3)
    c = g.mix(g.rng(n, .4, .62), (.045, .13, .018, 1), (.27, .28, .07, 1))
    c = g.mix(g.rng(fine, .5, .7, 0, .35), c, (.09, .2, .03, 1))
    g.set(g.mix(g.rng(g.z, .0, .45, .55, 0), c, (.012, .03, .008, 1)), .55, 0)
    g.m.use_backface_culling = False
    g = G("straw")
    n = g.noise(g.pos, 3, 4)
    g.set(g.mix(g.rng(n, .35, .65), (.34, .27, .12, 1), (.55, .46, .24, 1)), .7, 0)
    g.m.use_backface_culling = False
    g = G("weed_leaf")
    n = g.noise(g.pos, 2, 4)
    g.set(g.mix(g.rng(n, .35, .65), (.025, .09, .018, 1), (.08, .17, .035, 1)), .45, 0)
    g.m.use_backface_culling = False
    for k, col in (("flower_y", (.85, .55, .02, 1)), ("flower_w", (.75, .73, .62, 1))):
        g = G(k)
        g.set(col, .6, 0)


def blade(P, x, y, h, lean, ang, w, m, segs=4):
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = -sa * w / 2, ca * w / 2
    st = len(P.v)
    for i in range(segs + 1):
        u = i / segs
        off = lean * u * u
        z = h * u * (1 - .18 * u)
        wid = 1 - u ** 2.2
        P.v.append((x + ca * off - px * wid, y + sa * off - py * wid, z))
        P.v.append((x + ca * off + px * wid, y + sa * off + py * wid, z))
    for i in range(segs):
        a = st + i * 2
        P.f.append((a, a + 1, a + 3, a + 2))
        P.m.append(m)


def prototypes():
    src = coll("GS_Foliage_Src")
    clear_collection("GS_Foliage_Src")
    random.seed(21)
    def tuft(name, n, h0, h1, spread, wid, m):
        p = Part(name, src)
        for _ in range(n):
            blade(p, random.uniform(-spread, spread), random.uniform(-spread, spread), random.uniform(h0, h1),
                  random.uniform(.05, .3) * (h0 + h1), random.uniform(0, 6.28), wid, m if random.random() > .14 else "straw")
        o = p.done()
        for pg in o.data.polygons:
            pg.use_smooth = True
        o.location = (0, 0, 0)
        return o
    tuft("Grass_Low", 22, .14, .32, .09, .012, "blade")
    tuft("Grass_Mid", 30, .28, .55, .12, .013, "blade")
    tuft("Grass_Tall", 34, .55, .95, .14, .014, "blade")
    tuft("Grass_Low_B", 26, .12, .28, .11, .012, "blade")
    tuft("Grass_Low_C", 18, .1, .24, .08, .013, "blade")
    tuft("Grass_Mid_B", 34, .25, .5, .14, .013, "blade")
    tuft("Grass_Mid_C", 28, .3, .6, .1, .012, "blade")
    tuft("Grass_Mid_D", 36, .22, .46, .16, .013, "blade")
    tuft("Grass_Tall_B", 30, .5, .85, .12, .014, "blade")
    # Dry seed-head grass
    p = Part("Grass_Seedhead", src)
    for _ in range(14):
        x, y = random.uniform(-.1, .1), random.uniform(-.1, .1)
        h, a = random.uniform(.75, 1.2), random.uniform(0, 6.28)
        lean = random.uniform(.05, .22)
        blade(p, x, y, h, lean, a, .006, "straw", 5)
        tx, ty = x + math.cos(a) * lean, y + math.sin(a) * lean
        p.cyl(tx, ty, h * .82 - .07, h * .82 + .02, .0045, "straw", n=5)
    for _ in range(12):
        blade(p, random.uniform(-.12, .12), random.uniform(-.12, .12), random.uniform(.3, .6), .14, random.uniform(0, 6.28), .012, "blade")
    p.done().location = (0, 0, 0)
    # Broad-leaf weed rosette with a flower
    for name, fm in (("Weed_Yellow", "flower_y"), ("Weed_White", "flower_w")):
        p = Part(name, src)
        for i in range(9):
            blade(p, 0, 0, random.uniform(.08, .2), random.uniform(.1, .24), i * 2.4, .055, "weed_leaf", 4)
        for _ in range(3):
            a = random.uniform(0, 6.28)
            r = random.uniform(.01, .08)
            h = random.uniform(.25, .5)
            x, y = math.cos(a) * r, math.sin(a) * r
            p.cyl(x, y, 0, h, .0035, "weed_leaf", n=5)
            p.cyl(x, y, h, h + .012, .022, fm, n=8)
        p.done().location = (0, 0, 0)
    vl = bpy.context.view_layer.layer_collection.children[ROOT].children
    vl[src.name].exclude = True
    return src


def scatter_group(name, src, density_attr, density, smin, smax, seed, keep_surface=False):
    ng = bpy.data.node_groups.get(name)
    if ng:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes
    l = ng.links.new
    i, o = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    dist = n.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "RANDOM"
    dist.inputs["Seed"].default_value = seed
    l(i.outputs[0], dist.inputs["Mesh"])
    if density_attr:
        attr = n.new("GeometryNodeInputNamedAttribute")
        attr.data_type = "FLOAT"
        attr.inputs["Name"].default_value = density_attr
        m = n.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        m.inputs[1].default_value = density
        val = next(s for s in attr.outputs if s.type == "VALUE" and s.enabled)
        l(val, m.inputs[0])
        l(m.outputs[0], dist.inputs["Density"])
    else:
        dist.inputs["Density"].default_value = density
    info = n.new("GeometryNodeCollectionInfo")
    info.inputs["Collection"].default_value = src
    info.inputs["Separate Children"].default_value = True
    info.inputs["Reset Children"].default_value = True
    inst = n.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True
    l(dist.outputs["Points"], inst.inputs["Points"])
    l(info.outputs[0], inst.inputs["Instance"])
    pick = n.new("FunctionNodeRandomValue")
    pick.data_type = "INT"
    ints = [s for s in pick.inputs if s.type == "INT" and s.enabled]
    ints[0].default_value, ints[1].default_value = 0, 40
    next(s for s in pick.inputs if s.name == "Seed").default_value = seed + 1
    l(next(s for s in pick.outputs if s.type == "INT" and s.enabled), inst.inputs["Instance Index"])
    rot = n.new("FunctionNodeRandomValue")
    rot.data_type = "FLOAT_VECTOR"
    vs = [s for s in rot.inputs if s.type == "VECTOR" and s.enabled]
    vs[0].default_value, vs[1].default_value = (-.2, -.2, 0), (.2, .2, 6.28)
    next(s for s in rot.inputs if s.name == "Seed").default_value = seed + 2
    l(next(s for s in rot.outputs if s.type == "VECTOR" and s.enabled), inst.inputs["Rotation"])
    sc = n.new("FunctionNodeRandomValue")
    sc.data_type = "FLOAT"
    fs = [s for s in sc.inputs if s.type == "VALUE" and s.enabled and s.name in ("Min", "Max")]
    fs[0].default_value, fs[1].default_value = smin, smax
    next(s for s in sc.inputs if s.name == "Seed").default_value = seed + 3
    l(next(s for s in sc.outputs if s.type == "VALUE" and s.enabled), inst.inputs["Scale"])
    if keep_surface:
        join = n.new("GeometryNodeJoinGeometry")
        l(inst.outputs[0], join.inputs[0])
        l(i.outputs[0], join.inputs[0])
        l(join.outputs[0], o.inputs[0])
    else:
        l(inst.outputs[0], o.inputs[0])
    return ng


def build_terrain():
    terrain_materials()
    t = coll("GS_Terrain")
    clear_collection("GS_Terrain")
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[ROOT].children["GS_Terrain"]
    x0, y0, x1, y1 = EXT
    sx, sy = x1 - x0, y1 - y0
    bpy.context.scene.cursor.location = ((x0 + x1) / 2, (y0 + y1) / 2, 0)
    before = set(bpy.data.objects)
    bpy.ops.mesh.landscape_add(ant_terrain_name="Terrain_Rough", at_cursor=True, smooth_mesh=True,
                               subdivision_x=int(sx / .45), subdivision_y=int(sy / .45), mesh_size_x=sx, mesh_size_y=sy,
                               noise_type="hetero_terrain", basis_type="BLENDER", random_seed=7, noise_size=.09, noise_depth=4,
                               height=1.0, maximum=4, minimum=-4, refresh=True)
    bpy.context.scene.cursor.location = (0, 0, 0)
    new = list(set(bpy.data.objects) - before)
    ob = next(o for o in new if o.type == "MESH")
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    ob.name = "Terrain_Rough"
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    wm = np.array(ob.matrix_world)
    x = co[:, 0] * wm[0, 0] + wm[0, 3]
    y = co[:, 1] * wm[1, 1] + wm[1, 3]
    ant = co[:, 2]
    ant = np.clip((ant - np.percentile(ant, 50)) / max(np.percentile(ant, 98) - np.percentile(ant, 2), 1e-4), -.6, .6)
    print("ANT raw z range", float(co[:, 2].min()), float(co[:, 2].max()))

    rects = paved_rects()
    d = rect_dist(x, y, rects)
    inset = [(a + .45, b + .45, c_ - .45, e - .45) for a, b, c_, e in rects]
    deep = rect_dist(x, y, inset) == 0
    micro = np.array([mnoise.noise((a * 1.3, b * 1.3, 2.0)) + .5 * mnoise.noise((a * 3.7, b * 3.7, 5.0)) for a, b in zip(x, y)])
    patch = np.array([mnoise.noise((a * .11, b * .11, 9.0)) + .5 * mnoise.noise((a * .37, b * .37, 3.0)) for a, b in zip(x, y)])
    hd = rect_dist(x, y, HOUSE_RECTS)
    in_lot = rect_dist(x, y, LOT_RECTS) == 0
    amp = np.clip(d / 5, 0, 1) * np.where(in_lot, .3, 1.0)
    z = -.045 + amp * (ant * .55) + np.clip(d / 1.2, 0, 1) * micro * .05
    near_home = np.clip(1 - hd / 2.5, 0, 1)
    z = z * (1 - near_home) + .012 * near_home
    # Meandering drainage ditch on the west side, north of the sidewalk
    dx = np.abs(x - ditch_center(y))
    cut = np.clip(1 - dx / 3.0, 0, 1) ** 1.4
    cut *= (y > LOT_S) * (y < 45.5) * (x < -21.0) * (x > -29.0)
    z = z * (1 - cut * .85) - cut * 1.0
    z = np.where(d == 0, -.22, z)
    z = np.where(deep, -.65, z)
    co[:, 0], co[:, 1] = x, y
    co[:, 2] = z
    ob.matrix_world.identity()
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    for pg in me.polygons:
        pg.use_smooth = True
    me.materials.clear()
    me.materials.append(bpy.data.materials["GS_terrain"])

    # Density: patchy, thins with distance so close views stay rich, none on pavement or in the water
    near = np.clip(1.15 - np.hypot(x - 4, y + 8) / 60, .14, 1)
    open_ = np.clip((d - .03) / .35, 0, 1) * (1 - np.clip((cut - .72) / .15, 0, 1))
    base = np.clip(.72 + patch * .9, .12, 1)
    bare = np.clip((np.abs(patch - .25) - .02) / .12, .25, 1)
    dens = open_ * near * base * bare
    lawn = (rect_dist(x, y, LOT_RECTS) == 0).astype(np.float32) * open_
    dens = dens * (1 - lawn * .995)
    a3 = me.attributes.get("lawn") or me.attributes.new("lawn", "FLOAT", "POINT")
    a3.data.foreach_set("value", lawn)
    a = me.attributes.get("grass_density") or me.attributes.new("grass_density", "FLOAT", "POINT")
    a.data.foreach_set("value", dens.astype(np.float32))
    weed = open_ * near * np.clip(.5 - patch, .05, 1) * (1 - lawn * .96)
    a2 = me.attributes.get("weed_density") or me.attributes.new("weed_density", "FLOAT", "POINT")
    a2.data.foreach_set("value", weed.astype(np.float32))
    me.update()

    src = prototypes()
    grass_only = bpy.data.collections.get("GS_Src_Grass") or bpy.data.collections.new("GS_Src_Grass")
    weeds_only = bpy.data.collections.get("GS_Src_Weeds") or bpy.data.collections.new("GS_Src_Weeds")
    for o in list(grass_only.objects):
        grass_only.objects.unlink(o)
    for o in list(weeds_only.objects):
        weeds_only.objects.unlink(o)
    for o in src.objects:
        (grass_only if o.name.startswith("Grass") else weeds_only).objects.link(o)
    m = ob.modifiers.new("GS_Grass", "NODES")
    m.node_group = scatter_group("GS_Scatter_Grass", grass_only, "grass_density", 19.0, .8, 1.35, 3, keep_surface=True)

    # Separate object so grass and weeds can be tuned or turned off independently
    w = bpy.data.objects.new("Terrain_Weeds", me)
    t.objects.link(w)
    m2 = w.modifiers.new("GS_Weeds", "NODES")
    m2.node_group = scatter_group("GS_Scatter_Weeds", weeds_only, "weed_density", 1.3, .8, 1.5, 11)

    lc_ = bpy.data.collections.get("GS_Src_Lawn") or bpy.data.collections.new("GS_Src_Lawn")
    for o_ in list(lc_.objects):
        lc_.objects.unlink(o_)
    for nm in ("Grass_Low", "Grass_Low_B", "Grass_Low_C"):
        lc_.objects.link(bpy.data.objects[nm])
    ol = bpy.data.objects.new("Terrain_Lawn", me)
    t.objects.link(ol)
    ml = ol.modifiers.new("GS_Lawn", "NODES")
    ml.node_group = scatter_group("GS_Scatter_Lawn", lc_, "lawn", 16.0, .55, .85, 29)

    # Water in the ditch
    wp = Part("Ditch_Water", t)
    wp.box(-29, LOT_S + .1, -.86, -20.5, 45.2, -.8, "water")
    wp.done()

    # Weeds breaking through the pavement: along curbs, walls, islands, joints and cracks
    random.seed(5)
    e = Part("Pavement_Weed_Emitter", t)
    def strip(ax, ay, bx, by, wid, z, cover):
        L = math.hypot(bx - ax, by - ay)
        u = 0
        while u < L:
            s = random.uniform(.4, 3.5)
            if random.random() < cover:
                tx, ty = (bx - ax) / L, (by - ay) / L
                nx, ny = -ty, tx
                a0, a1 = u, min(u + s, L)
                pts = [(ax + tx * a0 - nx * wid, ay + ty * a0 - ny * wid), (ax + tx * a1 - nx * wid, ay + ty * a1 - ny * wid),
                       (ax + tx * a1 + nx * wid, ay + ty * a1 + ny * wid), (ax + tx * a0 + nx * wid, ay + ty * a0 + ny * wid)]
                e.quad([(p[0], p[1], z) for p in pts], "blade")
            u += s + random.uniform(.2, 2.5)
    strip(LOT_W + .15, -12, LOT_W + .15, LOT_N, .14, .001, .75)
    strip(LOT_E - .15, LOT_S, LOT_E - .15, LOT_N, .14, .001, .8)
    strip(-16.85, LOT_S, -16.85, -12, .12, .001, .7)
    strip(-17, LOT_S + .12, -9, LOT_S + .12, .1, .001, .4)
    strip(16, LOT_S + .12, LOT_E, LOT_S + .12, .12, .001, .7)
    strip(-HW - .45, 0, -HW - .45, D, .12, .001, .8)
    strip(HW + .45, 0, HW + .45, D, .12, .001, .8)
    strip(-HW - .3, D + .45, HW + .3, D + .45, .15, .001, .9)
    strip(-HW - 1, -2.65, HW + 1, -2.65, .08, .001, .35)
    strip(EXT[0], LOT_S - 1.25, -17, LOT_S - 1.25, .03, .002, .4)
    strip(16, LOT_S - 1.25, PINE0 - 2, LOT_S - 1.25, .03, .002, .5)
    for sx_ in (-ISLAND_X, ISLAND_X):
        cy = (CAN_Y0 + CAN_Y1) / 2
        strip(sx_ - .95, cy - 4.4, sx_ - .95, cy + 4.4, .08, .001, .3)
        strip(sx_ + .95, cy - 4.4, sx_ + .95, cy + 4.4, .08, .001, .3)
    for _ in range(46):   # meandering crack lines across the lot
        ax, ay = random.uniform(-16, 28), random.uniform(LOT_S + 1, 17)
        if -HW - 1 < ax < HW + 1 and -3 < ay < D + .5:
            continue
        an = random.uniform(0, 6.28)
        for s in range(random.randint(2, 6)):
            bx, by = ax + math.cos(an) * random.uniform(.8, 2.2), ay + math.sin(an) * random.uniform(.8, 2.2)
            strip(ax, ay, bx, by, .03, .001, .6)
            ax, ay = bx, by
            an += random.uniform(-.6, .6)
    eo = e.done()
    pw = bpy.data.collections.get("GS_Src_Pavement") or bpy.data.collections.new("GS_Src_Pavement")
    for o in list(pw.objects):
        pw.objects.unlink(o)
    for nm in ("Grass_Low", "Grass_Mid", "Weed_Yellow"):
        pw.objects.link(bpy.data.objects[nm])
    m3 = eo.modifiers.new("GS_PavementWeeds", "NODES")
    m3.node_group = scatter_group("GS_Scatter_Pavement", pw, None, 42.0, .55, 1.15, 17)

    # Dark asphalt repair patches and oil staining
    for old in [o for o in bpy.data.objects if o.name.startswith("Asphalt_Patches")]:
        od = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(od)
    rp = Part("Asphalt_Patches", coll("GS_Site"))
    for a, b, c_, f in ((-14, -25, -9.5, -22.2), (17, -10, 20, -5.5), (-3, -27.5, 2.5, -25.4), (15, 4, 19, 8), (-18, 2, -14.5, 9)):
        rp.box(a, b, -.05, c_, f, .012, "patch_asphalt")
    rp.done()
    return ob


def place_context():
    x = coll("GS_Context")
    for nm in [o.name for o in x.objects if not o.name.startswith("Tree_")]:
        o = bpy.data.objects[nm]
        d = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(d)
    h = Part("Context_Buildings", x)
    for r in ((-57, -20, -41, -6), (-57, 2, -41, 18), (-57, 30, -40, 46), (-18, 36, 2, 50), (10, 36, 28, 52),
              (50, -20, 70, -2), (50, 8, 70, 26), (-45, -66, -22, -46), (-8, -66, 18, -46), (52, -65, 72, -46)):
        h.box(r[0], r[1], -.8, r[2], r[3], 4.2, "context")
    h.done()
    te = bpy.data.objects["Terrain_Rough"].data
    n = len(te.vertices)
    co = np.empty(n * 3)
    te.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    spots = [(-31, -12), (-33, 8), (-20, 31), (9, 32), (28, 32.5), (-34, 25), (48, -12), (48, 14),
             (-36, -41), (0, -41), (30, -41), (-34.5, -3), (-31, 16)]
    for i, (px, py) in enumerate(spots):
        o = bpy.data.objects.get(f"Tree_{i:02d}")
        if o:
            k = np.argmin((co[:, 0] - px) ** 2 + (co[:, 1] - py) ** 2)
            o.location = (px, py, float(co[k, 2]) - .05)
