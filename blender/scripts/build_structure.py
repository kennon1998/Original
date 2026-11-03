"""Rebuilds the store, canopy, pumps and paved site. Run after gs_helpers.py and gs_materials.py.
Metres. +X east, +Y north. Store front wall sits on y=0, entrance facing Main St to the south.
Change W, D and the heights to resize the store: doors, shelves and pumps stay real-world size."""
import math, random
from mathutils import Vector

W, D = 20.0, 14.0        # store exterior footprint
F = .15                  # floor level
CEIL = 3.65              # ceiling height
TOP = 5.0                # parapet top
STOCK = 2.9              # stockroom depth
GLASS_INSET = 1.4        # solid pier at each end of the storefront
HW, T = W / 2, .3
FLOOR_Z = F + .01

CAN_X, CAN_Y0, CAN_Y1, CAN_Z = 12.0, -15.0, -4.0, 5.0     # canopy half-width, south and north edges, soffit height
ISLAND_X = 6.5
LOT_E, LOT_S, LOT_N, LOT_W = 29.0, -29.0, 18.0, -20.0
SW_S0, ROAD_S0, ROAD_S1 = -31.5, -43.0, -31.5             # sidewalk edge and Main St
PINE0, PINE1 = 35.0, 46.0
EXT = (-150.0, -80.0, 75.0, 150.0)                          # site extents

ITEMS = [(.55, .07, .03), (.75, .42, .03), (.04, .15, .42), (.06, .32, .1), (.7, .68, .6),
         (.5, .3, .05), (.32, .05, .3), (.03, .28, .36), (.75, .6, .05), (.12, .12, .12)]
IT = [f"item_{i}" for i in range(len(ITEMS))]


def bev(o, w=.006, seg=2):
    b = o.modifiers.new("GS_Bevel", "BEVEL")
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(40)
    b.width, b.segments = w, seg
    return o


def tube(P, pts, r, m, n=10):
    pts = [Vector(p) for p in pts]
    prev, a = None, None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if a is None:
            a = t.cross(Vector((1, 0, 0)))
            if a.length < .01:
                a = t.cross(Vector((0, 1, 0)))
        a = (a - t * a.dot(t)).normalized()
        b = t.cross(a).normalized()
        st = len(P.v)
        for k in range(n):
            q = 2 * math.pi * k / n
            P.v.append(tuple(p + a * math.cos(q) * r + b * math.sin(q) * r))
        if prev is not None:
            for k in range(n):
                P.f.append((prev + k, prev + (k + 1) % n, st + (k + 1) % n, st + k))
                P.m.append(m)
        prev = st


def guard(x, yy, top=1.0, w=.5, rad=.1, seg=6):
    pts = [(x - w, yy, .15), (x - w, yy, top - rad)]
    pts += [(x - w + rad - rad * math.cos(k / seg * math.pi / 2), yy, top - rad + rad * math.sin(k / seg * math.pi / 2)) for k in range(1, seg + 1)]
    pts += [(x + w - rad + rad * math.sin(k / seg * math.pi / 2), yy, top - rad + rad * math.cos(k / seg * math.pi / 2)) for k in range(seg)]
    return pts + [(x + w, yy, top - rad), (x + w, yy, .15)]


def text(name, s, loc, size, m, c, rot=(math.pi / 2, 0, 0), extrude=.004):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x = s, size, extrude, "CENTER"
    o = bpy.data.objects.new(name, cu)
    c.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    w = o.matrix_world.copy()
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    me.materials.append(mat(m))
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = w
    c.objects.link(ob)
    return ob


def isa_symbol(P, xf):
    """The International Symbol of Access in white. xf maps its own (u right, v up) space to the world."""
    m = "paint_white"
    def bar(a, b, th):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * th / 2, dx / ln * th / 2
        P.quad([xf(a[0] - nx, a[1] - ny), xf(b[0] - nx, b[1] - ny), xf(b[0] + nx, b[1] + ny), xf(a[0] + nx, a[1] + ny)], m)
    P.quad([xf(-.08 + .09 * math.cos(2 * math.pi * k / 20), .9 + .09 * math.sin(2 * math.pi * k / 20)) for k in range(20)], m)   # head
    bar((-.08, .76), (-.05, .36), .1)        # torso
    bar((-.07, .6), (.2, .6), .075)          # arm
    bar((-.08, .34), (.3, .34), .09)         # seat
    bar((.28, .34), (.44, .03), .09)         # shin
    bar((.42, .05), (.6, .1), .08)           # foot
    cx, cy, ro, ri = -.03, .2, .37, .29      # wheel, open toward the seat and shin
    a0, a1, n = math.radians(95), math.radians(345), 28
    for k in range(n):
        s, e = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        P.quad([xf(cx + ri * math.cos(s), cy + ri * math.sin(s)), xf(cx + ro * math.cos(s), cy + ro * math.sin(s)),
                xf(cx + ro * math.cos(e), cy + ro * math.sin(e)), xf(cx + ri * math.cos(e), cy + ri * math.sin(e))], m)


def build_paving():
    c = coll("GS_Site")
    clear_collection("GS_Site")
    x0, y0, x1, y1 = EXT
    r = Part("Roads", c)
    r.box(x0, ROAD_S0, -.5, x1, ROAD_S1, -.15, "road")
    r.box(PINE0, y0, -.5, PINE1, ROAD_S0, -.15, "road")
    r.box(PINE0, ROAD_S1, -.5, PINE1, y1, -.15, "road")
    r.done()
    p = Part("Road_Paint", c)
    mid = (ROAD_S0 + ROAD_S1) / 2
    for a, b in ((x0, PINE0), (PINE1, x1)):
        p.box(a, mid - .17, -.15, b, mid - .07, -.14, "paint_yellow")
        p.box(a, mid + .07, -.15, b, mid + .17, -.14, "paint_yellow")
    cx = (PINE0 + PINE1) / 2
    for a, b in ((y0, ROAD_S0), (ROAD_S1, y1)):
        p.box(cx - .17, a, -.15, cx - .07, b, -.14, "paint_yellow")
        p.box(cx + .07, a, -.15, cx + .17, b, -.14, "paint_yellow")
    p.box(PINE0 - 2.4, ROAD_S0, -.15, PINE0 - 2.1, ROAD_S1, -.14, "paint_white")
    p.box(PINE0 - .3, ROAD_S0, -.15, PINE0, ROAD_S1, -.14, "paint_white")
    p.box(PINE0, ROAD_S1 + .3, -.15, PINE1, ROAD_S1 + .6, -.14, "paint_white")
    p.box(PINE0, ROAD_S1 + 2.4, -.15, PINE1, ROAD_S1 + 2.7, -.14, "paint_white")
    p.box(cx + .2, ROAD_S1 + 3.2, -.15, PINE1, ROAD_S1 + 3.6, -.14, "paint_white")
    p.done()

    l = Part("Lot_Asphalt", c)
    l.box(-17, LOT_S, -.3, LOT_E, -12, 0, "asphalt")
    l.box(LOT_W, -12, -.3, LOT_E, LOT_N, 0, "asphalt")
    l.done()
    cb = Part("Lot_Curbs", c)
    for a in ((LOT_E, LOT_S, LOT_E + .15, LOT_N), (LOT_W - .15, -12, LOT_W, LOT_N), (-17.15, LOT_S, -17, -12), (LOT_W - .15, -12.15, -17, -12)):
        cb.box(a[0], a[1], -.3, a[2], a[3], .14, "concrete")
    bev(cb.done(), .015)
    g = Part("Rear_Gravel", c)
    g.box(LOT_W - .15, LOT_N, -.3, PINE0 - 2, LOT_N + 9, 0, "gravel")
    g.hexa([(PINE0 - 2, LOT_N, -.3), (PINE0, LOT_N, -.3), (PINE0, LOT_N + 9, -.3), (PINE0 - 2, LOT_N + 9, -.3),
            (PINE0 - 2, LOT_N, 0), (PINE0, LOT_N, -.15), (PINE0, LOT_N + 9, -.15), (PINE0 - 2, LOT_N + 9, 0)], "gravel")
    g.done()
    s = Part("Sidewalks", c)
    for a, b in ((x0, -17), (-9, 8), (16, PINE0)):
        s.box(a, SW_S0, -.3, b, LOT_S, 0, "concrete")
    s.box(PINE0 - 2, LOT_S, -.3, PINE0, LOT_N, 0, "concrete")
    s.box(PINE0 - 2, LOT_N + 9, -.3, PINE0, y1, 0, "concrete")
    for a, b in ((-17, -9), (8, 16)):
        s.hexa([(a, SW_S0, -.3), (b, SW_S0, -.3), (b, LOT_S, -.3), (a, LOT_S, -.3),
                (a, SW_S0, -.15), (b, SW_S0, -.15), (b, LOT_S, 0), (a, LOT_S, 0)], "concrete")
    s.done()
    t = Part("Tactile_Paving", c)
    t.box(PINE0 - 1.9, SW_S0 + .05, 0, PINE0 - .1, SW_S0 + 1.2, .012, "paint_yellow")
    t.box(16.2, SW_S0 + .05, 0, 17.2, SW_S0 + 1.2, .012, "paint_yellow")
    t.box(6.8, SW_S0 + .05, 0, 7.9, SW_S0 + 1.2, .012, "paint_yellow")
    t.done()

    st = Part("Parking_Paint", c)
    ys = [-16, -12.6, -10.8, -8.1, -5.4, -2.7, 0, 2.7, 5.4, 8.1, 10.8]
    for y in ys:
        st.box(22.5, y - .05, 0, 28, y + .05, .015, "paint_white")
    for y in (-12.2, -11.7, -11.2):
        st.box(22.5, y - .05, 0, 28, y + .05, .01, "paint_white")
    st.box(23.7, -15.3, 0, 26.0, -13.3, .014, "paint_blue")
    isa_symbol(st, lambda u, v: (24.85 + (v - .5) * 1.55, -14.3 - (u - .08) * 1.55, .02))
    st.done()
    sn = Part("Accessible_Sign", c)
    sx_, sy_ = 28.5, -14.3
    sn.cyl(sx_, sy_, -.05, 2.1, .03, "steel", n=10)
    sn.box(sx_ - .035, sy_ - .16, 1.62, sx_ - .025, sy_ + .16, 2.1, "paint_blue")
    isa_symbol(sn, lambda u, v: (sx_ - .037, sy_ + (u - .08) * .36, 1.68 + v * .36))
    sn.done()
    ws = Part("Wheel_Stops", c)
    for a, b in zip(ys, ys[1:]):
        if abs(b - a - 1.8) > .01:
            m = (a + b) / 2
            ws.box(27.5, m - .9, 0, 27.7, m + .9, .12, "safety_yellow")
    bev(ws.done(), .012)

    wf = -28.0
    f = Part("Fence_West", c)
    f.box(wf - .03, LOT_S, -.5, wf + .03, LOT_N + 15, 1.8, "wood")
    y = LOT_S
    while y <= LOT_N + 15:
        f.box(wf - .08, y - .05, -.5, wf + .08, y + .05, 1.9, "pole")
        y += 2.4
    f.done()

    s = Part("Price_Sign", c)
    sx, sy = -18.5, LOT_S + 4.5
    s.box(sx - 1.5, sy - .15, .05, sx - 1.2, sy + .15, 8.6, "dark")
    s.box(sx + 1.2, sy - .15, .05, sx + 1.5, sy + .15, 8.6, "dark")
    s.box(sx - 1.8, sy - .17, 6.9, sx + 1.8, sy + .17, 8.8, "red")
    s.box(sx - 1.8, sy - .17, 4.5, sx + 1.8, sy + .17, 6.9, "white")
    s.box(sx - 1.82, sy - .19, 6.85, sx + 1.82, sy + .19, 6.92, "teal")
    for z in (4.6, 5.35, 6.1):
        s.box(sx - 1.68, sy - .18, z, sx + 1.68, sy - .17, z + .68, "dark")
    s.box(sx - 1.65, sy - .3, -.2, sx + 1.65, sy + .3, .5, "concrete")
    bev(s.done(), .012)
    for i, (lab, pr) in enumerate((("PREM", "4.09"), ("MID", "3.79"), ("REG", "3.49"))):
        text(f"Sign_Text_{lab}", lab, (sx - .85, sy - .185, 4.78 + i * .75), .32, "white", c)
        text(f"Sign_Text_{lab}_P", pr, (sx + .7, sy - .185, 4.72 + i * .75), .52, "safety_yellow", c)

    up = Part("Utility_Poles", c)
    east = [(31, -19), (31, 4), (31, 30)]
    rear = [(-18, 28.5), (6, 28.5), (31, 30)]
    for x, y in set(east + rear):
        up.cyl(x, y, -.5, 10.5, .15, "pole", n=14)
        up.box(x - 1.2, y - .07, 9.4, x + 1.2, y + .07, 9.56, "pole")
        for a in (-1.05, 0, 1.05):
            up.cyl(x + a, y, 9.56, 9.74, .035, "steel", n=8)
    up.box(31.18, 3.78, 6.9, 31.56, 4.22, 7.9, "steel")
    for chain in (east, rear):
        for (ax, ay), (bx, by) in zip(chain, chain[1:]):
            for a in (-1.05, 0, 1.05):
                tube(up, [(ax + a + (bx - ax) * t / 14, ay + (by - ay) * t / 14, 9.72 - 1.1 * (1 - (2 * t / 14 - 1) ** 2)) for t in range(15)], .011, "rubber", n=5)
    up.done()

    sg = Part("Street_Signs", c)
    px, py = PINE0 - 1.2, LOT_S + .6
    sg.cyl(px, py, -.05, 3.5, .03, "steel", n=10)
    sg.quad([(px + .38 * math.cos(math.pi / 8 + k * math.pi / 4), py - .05, 2.5 + .38 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)][::-1], "stock_c")
    sg.box(px - .75, py - .02, 3.28, px + .75, py + .02, 3.48, "stock_d")
    sg.cyl(px + .6, py - .3, 0, 1, .28, "dark", n=20)
    bev(sg.done(), .003)
    text("Sign_Text_Stop", "STOP", (px, py - .055, 2.42), .2, "white", c)
    text("Sign_Text_Main", "MAIN ST", (px, py - .025, 3.33), .13, "white", c)

    dc = Part("Dumpster_Corral", c)
    bx, by = 13, LOT_N + .6
    dc.box(bx, by, 0, bx + 2.4, by + 1.6, .15, "steel")
    dc.hexa([(bx + .05, by + .05, .15), (bx + 2.35, by + .05, .15), (bx + 2.35, by + 1.55, .15), (bx + .05, by + 1.55, .15),
             (bx - .05, by - .05, 1.35), (bx + 2.45, by - .05, 1.35), (bx + 2.45, by + 1.65, 1.35), (bx - .05, by + 1.65, 1.35)], "dumpster")
    dc.box(bx - .08, by - .08, 1.35, bx + 1.2, by + 1.68, 1.42, "dark")
    dc.box(bx + 1.22, by - .08, 1.35, bx + 2.48, by + 1.68, 1.42, "dark")
    dc.box(bx - .4, by + 2, 0, bx + 2.8, by + 2.06, 1.9, "wood")
    dc.box(bx - .4, by - .4, 0, bx - .34, by + 2.06, 1.9, "wood")
    dc.box(bx + 2.74, by - .4, 0, bx + 2.8, by + 2.06, 1.9, "wood")
    bev(dc.done(), .012)


def build_shell():
    c = coll("GS_Store_Shell")
    clear_collection("GS_Store_Shell")
    pad = Part("Store_Pad_Walkway", c)
    pad.box(-HW - .3, 0, -.3, HW + .3, D + .3, F, "concrete")
    pad.box(-HW - 1, -2.5, -.3, HW + 1, 0, F, "concrete")
    pad.done()
    cu = Part("Walkway_Curb_Paint", c)
    cu.box(-HW - 1.03, -2.53, 0, HW + 1.03, -2.5, F + .002, "safety_yellow")
    cu.done()

    gx = HW - GLASS_INSET
    DH, HEAD, SILL = 2.3, 3.3, .6
    w = Part("Store_Walls", c)
    w.box(-HW, 0, F, -gx, T, TOP, "block")
    w.box(gx, 0, F, HW, T, TOP, "block")
    w.box(-gx, 0, F, -1.1, T, SILL, "block")
    w.box(1.1, 0, F, gx, T, SILL, "block")
    w.box(-gx, 0, HEAD, gx, T, TOP, "block")
    rd = HW - 2.5
    w.box(-HW, D - T, F, rd, D, TOP, "block")
    w.box(rd + 1, D - T, F, HW, D, TOP, "block")
    w.box(rd, D - T, DH, rd + 1, D, TOP, "block")
    w.box(HW - T, T, F, HW, D - T, TOP, "block")
    w.box(-HW, T, F, -HW + T, D - T, TOP, "block")
    py = D - T - STOCK
    pd = HW - 4.3
    w.box(-HW + T, py, F, pd, py + .15, CEIL, "block")
    w.box(pd + 1, py, F, HW - T, py + .15, CEIL, "block")
    w.box(pd, py, DH, pd + 1, py + .15, CEIL, "block")
    w.done()

    b = Part("Store_Fascia_Bands", c)
    e = .04
    b.box(-HW - .05, -.05, TOP, HW + .05, D + .05, TOP + .06, "steel")
    b.done()

    g = Part("Storefront_Glass", c)
    g.box(-gx, .13, SILL, -1.1, .17, HEAD, "glass")
    g.box(1.1, .13, SILL, gx, .17, HEAD, "glass")
    g.box(-1.1, .13, 2.95, 1.1, .17, HEAD, "glass")
    g.done()
    mu = Part("Storefront_Mullions", c)
    n = max(3, int((gx - 1.1) / 1.25))
    for side in (-1, 1):
        for k in range(n + 1):
            x = side * (1.1 + (gx - 1.1) * k / n)
            mu.box(x - .04, .1, SILL, x + .04, .2, HEAD, "steel")
        a, z = sorted((side * 1.1, side * gx))
        mu.box(a, .1, SILL, z, .2, SILL + .08, "steel")
        mu.box(a, .1, HEAD - .08, z, .2, HEAD, "steel")
    mu.box(-1.1, .08, F, -1.04, .22, HEAD, "steel")
    mu.box(1.04, .08, F, 1.1, .22, HEAD, "steel")
    mu.box(-1.1, .08, 2.88, 1.1, .22, 2.95, "steel")
    mu.box(-1.1, .1, HEAD - .08, 1.1, .2, HEAD, "steel")
    mu.done()
    for nm, a, z in (("Door_Front_L", -1.04, 0), ("Door_Front_R", 0, 1.04)):
        d = Part(nm, c)
        d.box(a, .13, F, z, .17, 2.88, "glass")
        d.box(a, .12, F, a + .06, .18, 2.88, "steel")
        d.box(z - .06, .12, F, z, .18, 2.88, "steel")
        d.box(a, .12, F, z, .18, .3, "steel")
        d.box(a, .12, 2.78, z, .18, 2.88, "steel")
        h = a + .1 if a < 0 else z - .1
        h2 = z - .08 if a < 0 else a + .08
        d.box(min(h, h2), .09, 1.05, max(h, h2), .12, 1.09, "steel")
        d.done()
    Part("Door_Rear", c).box(rd + .02, D - T + .12, F, rd + .98, D - T + .18, DH, "door").done()

    r = Part("Store_Roof", c)
    r.box(-HW + T, T, TOP - .5, HW - T, D - T, TOP - .3, "dark")
    r.box(-1.2, D * .38, TOP - .3, 1.8, D * .38 + 2.2, TOP + .75, "steel")
    r.box(HW - 6, 2, TOP - .3, HW - 4, 3.6, TOP + .45, "steel")
    r.box(-HW + 3, D - 4, TOP - .3, -HW + 3.5, D - 3.5, TOP + .1, "steel")
    bev(r.done(), .01)

    e_ = Part("Store_Exterior_Details", c)
    e_.box(HW, D * .45, 3.3, HW + .06, D * .45 + .9, 3.75, "steel")
    for x in (-HW + 1.5, -HW + 1.95):
        e_.box(x, D + .06, F, x + .05, D + .12, TOP + .5, "steel")
    z = .5
    while z < TOP + .4:
        e_.box(-HW + 1.5, D + .07, z, -HW + 2, D + .11, z + .04, "steel")
        z += .3
    for x, y0_, y1_, h in ((3, D, D + .18, .8), (4, D, D + .15, .6)):
        e_.box(x, D, 1.1, x + .6, D + .18, 1.1 + h, "steel")
        e_.box(x + .26, D + .02, 1.1 + h, x + .34, D + .1, 3.8, "steel")
    e_.box(rd - .1, D, DH + .2, rd + 1.1, D + .2, DH + .32, "steel")
    for x, y in ((-HW - .06, .4), (HW + .06, .4), (-HW - .06, D - .4), (HW + .06, D - .4)):
        e_.box(x - .05, y - .05, F, x + .05, y + .05, TOP, "steel")
    for x in (-HW + .7, HW - .7):
        e_.box(x - .11, -.14, 3.35, x + .11, 0, 3.65, "steel")
        e_.box(x - .08, -.145, 3.38, x + .08, -.14, 3.62, "light_panel")
    bev(e_.done(), .005)

    t = Part("Trash_Cans_Store", c)
    for x in (-2.2, 2.2):
        t.cyl(x, -.5, F, 1.02, .28, "steel", n=24)
        t.cyl(x, -.5, 1.02, 1.16, .31, "dark", n=24)
        t.box(x - .17, -.79, .72, x + .17, -.78, .98, "dark")
    bev(t.done(), .005)
    bo = Part("Bollards", c)
    for x, y, z0 in ((-HW - .5, -2, F), (HW + .5, -2, F), (-3.5, -2.2, F), (3.5, -2.2, F), (-HW - .55, D + .6, 0), (HW + .55, D + .6, 0), (HW + .55, 7, 0), (-HW - .55, 7, 0)):
        bo.cyl(x, y, z0, 1.05, .085, "safety_yellow", n=16)
        bo.cyl(x, y, 1.05, 1.09, .07, "safety_yellow", n=16)
    bev(bo.done(), .006)
    Part("Mat_Outside", c).box(-1.2, -1.45, F, 1.2, -.2, F + .015, "mat").done()


def pump(P, x, y0):
    P.box(x - .33, y0 - .64, .15, x + .33, y0 + .64, .3, "steel")
    P.box(x - .27, y0 - .58, .3, x + .27, y0 + .58, 1.25, "white")
    P.box(x - .3, y0 - .61, 1.25, x + .3, y0 + .61, 1.98, "white")
    P.box(x - .33, y0 - .65, 1.98, x + .33, y0 + .65, 2.3, "red")
    P.box(x - .335, y0 - .655, 1.94, x + .335, y0 + .655, 1.98, "teal")
    for s in (-1, 1):
        fx, ld = x + s * .3, x + s * .27
        P.box(fx, y0 - .46, 1.42, fx + s * .012, y0 + .46, 1.88, "dark")
        P.box(fx + s * .012, y0 - .4, 1.68, fx + s * .016, y0 + .08, 1.84, "lcd")
        P.box(fx + s * .012, y0 - .4, 1.56, fx + s * .016, y0 + .08, 1.65, "lcd")
        P.box(fx + s * .012, y0 + .14, 1.5, fx + s * .018, y0 + .42, 1.84, "steel")
        for r in range(4):
            for q in range(3):
                P.box(fx + s * .018, y0 + .17 + q * .08, 1.52 + r * .045, fx + s * .022, y0 + .23 + q * .08, 1.555 + r * .045, "dark")
        for q, cc in enumerate(("stock_d", "safety_yellow", "stock_c")):
            P.box(fx, y0 - .45 + q * .22, 1.28, fx + s * .012, y0 - .27 + q * .22, 1.4, cc)
        P.box(ld, y0 - .52, .38, ld + s * .006, y0 + .52, 1.16, "steel")
        P.box(ld + s * .006, y0 - .49, .41, ld + s * .009, y0 + .49, 1.13, "white")
        P.box(ld + s * .009, y0 + .3, .72, ld + s * .014, y0 + .38, .78, "dark")
        for e in (-1, 1):
            hy = y0 + e * .52
            P.box(fx, hy - .05, 1.02, fx + s * .1, hy + .05, 1.2, "dark")
            pts = []
            for t in range(19):
                u = t / 18
                pts.append((fx + s * (.02 + .2 * math.sin(u * math.pi)), hy + e * (.1 + .12 * math.sin(u * math.pi)),
                            max(2.05 * (1 - u) + 1.12 * u - 1.25 * math.sin(u * math.pi) ** 1.4, .32)))
            tube(P, pts, .014, "rubber", n=7)
            P.box(fx + s * .07, hy - .022, 1.08, fx + s * .11, hy + .022, 1.26, "dark")
            tube(P, [(fx + s * .09, hy, 1.24), (fx + s * .09, hy, 1.34), (fx + s * .16, hy, 1.3)], .012, "steel", n=7)


def build_canopy():
    c = coll("GS_Canopy_Pumps")
    clear_collection("GS_Canopy_Pumps")
    X, Y0, Y1, Z = CAN_X, CAN_Y0, CAN_Y1, CAN_Z
    ca = Part("Canopy", c)
    ca.box(-X, Y0, Z + .25, X, Y1, Z + .9, "red")
    ca.box(-X, Y0, Z + .1, X, Y1, Z + .25, "teal")
    ca.box(-X + .05, Y0 + .05, Z, X - .05, Y1 - .05, Z + .1, "soffit")
    ca.box(-X + .2, Y0 + .2, Z + .9, X - .2, Y1 - .2, Z + .92, "dark")
    ca.done()
    cd = Part("Canopy_Details", c)
    x = -X
    while x <= X + .001:
        cd.box(x - .008, Y0 - .012, Z + .25, x + .008, Y0 + .01, Z + .9, "dark")
        cd.box(x - .008, Y1 - .01, Z + .25, x + .008, Y1 + .012, Z + .9, "dark")
        x += 2
    y = Y0
    while y <= Y1 + .001:
        cd.box(-X - .012, y - .008, Z + .25, -X + .01, y + .008, Z + .9, "dark")
        cd.box(X - .01, y - .008, Z + .25, X + .012, y + .008, Z + .9, "dark")
        y += 2
    cd.box(-X - .03, Y0 - .03, Z + .88, X + .03, Y0 + .01, Z + .94, "steel")
    cd.box(-X - .03, Y1 - .01, Z + .88, X + .03, Y1 + .03, Z + .94, "steel")
    cd.box(-X - .03, Y0, Z + .88, -X + .01, Y1, Z + .94, "steel")
    cd.box(X - .01, Y0, Z + .88, X + .03, Y1, Z + .94, "steel")
    x = -X + .5
    while x < X:
        cd.box(x - .006, Y0 + .1, Z - .012, x + .006, Y1 - .1, Z, "dark")
        x += .5
    ll = Part("Canopy_Lights", c)
    for lx in (-9, -3, 3, 9):
        for ly in (Y0 + 2.8, Y1 - 2.8):
            cd.box(lx - .56, ly - .36, Z - .04, lx + .56, ly + .36, Z - .005, "steel")
            ll.box(lx - .5, ly - .3, Z - .045, lx + .5, ly + .3, Z - .04, "light_panel")
    cd.done()
    ll.done()
    cy = (Y0 + Y1) / 2
    for side, x in (("W", -ISLAND_X), ("E", ISLAND_X)):
        i = Part(f"Pump_Island_{side}", c)
        ya, yb = cy - 4.4, cy + 4.4
        i.box(x - .8, ya, -.1, x + .8, yb, .15, "concrete")
        for q in ((x - .82, ya - .02, x + .82, ya), (x - .82, yb, x + .82, yb + .02), (x - .82, ya - .02, x - .8, yb + .02), (x + .8, ya - .02, x + .82, yb + .02)):
            i.box(q[0], q[1], 0, q[2], q[3], .153, "safety_yellow")
        i.box(x - .36, cy - .36, .15, x + .36, cy + .36, .8, "concrete")
        i.box(x - .22, cy - .22, .8, x + .22, cy + .22, Z, "dark")
        i.box(x - .3, cy - .3, .8, x + .3, cy + .3, .84, "steel")
        i.box(x + .22, cy - .04, .8, x + .255, cy + .04, Z, "steel")
        for yy in (ya + .35, yb - .35, cy - .9, cy + .9):
            tube(i, guard(x, yy), .05, "safety_yellow", n=12)
        i.done()
        for k, y0 in enumerate((cy - 2.4, cy + 2.4)):
            p = Part(f"Gas_Pump_{side}{k + 1}", c)
            pump(p, x, y0)
            bev(p.done(), .005)
