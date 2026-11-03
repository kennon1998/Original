"""Free scripted damage: geometry that is actually broken rather than painted on.
Sidewalk slabs heave and chip, curbs crack into offset pieces, bollards lean, canopy panels warp, fence boards go missing."""


def slab(P, x0, y0, x1, y1, rnd, m="concrete", heave=.012):
    """One concrete slab whose corners sit at slightly different heights, sometimes with a broken corner."""
    z = [rnd.gauss(0, heave) for _ in range(4)]
    if rnd.random() < .09:                # a slab lifted by roots
        z[rnd.randrange(4)] += rnd.uniform(.025, .06)
    z = [min(q, .07) for q in z]
    P.hexa([(x0, y0, -.3), (x1, y0, -.3), (x1, y1, -.3), (x0, y1, -.3),
            (x0, y0, z[0]), (x1, y0, z[1]), (x1, y1, z[2]), (x0, y1, z[3])], m)
    if rnd.random() < .1:                 # corner snapped off and sunk
        cx, cy = (x0, y0) if rnd.random() < .5 else (x1, y1)
        dx, dy = rnd.uniform(.14, .34), rnd.uniform(.14, .34)
        sx, sy = (1 if cx == x0 else -1), (1 if cy == y0 else -1)
        P.quad([(cx, cy, z[0] + .004), (cx + sx * dx, cy, z[0] + .004), (cx, cy + sy * dy, z[0] + .004)][::(1 if sx * sy > 0 else -1)], "dirt")


def slabs_in(P, rect, rnd, seg=1.5):
    x0, y0, x1, y1 = rect
    P.box(x0, y0, -.3, x1, y1, -.05, "dark")     # continuous sub-base, so slab seams never show through to nothing
    if x1 - x0 >= y1 - y0:
        x = x0
        while x < x1 - .01:
            b = min(x + seg, x1)
            slab(P, x + .006, y0, b - .006, y1, rnd)
            x = b
    else:
        y = y0
        while y < y1 - .01:
            b = min(y + seg, y1)
            slab(P, x0, y + .006, x1, b - .006, rnd)
            y = b


def rebuild_sidewalks():
    rnd = random.Random(31)
    c = coll("GS_Site")
    old = bpy.data.objects.get("Sidewalks")
    if old:
        d = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d)
    x0, y0, x1, y1 = EXT
    s = Part("Sidewalks", c)
    # Main St frontage, cut for Elm and the two station driveways
    for a, b in ((x0, ASH[0]), (ASH[1], ALLEY[0]), (ALLEY[1], ELM[0]), (ELM[1], -17), (-9, 8), (16, PINE0)):
        slabs_in(s, (a, SW_S0, b, LOT_S), rnd)
    # Pine St frontage, cut for the rear lane and both side streets
    for a, b in ((LOT_S, LOT_N), (LOT_N + 9, OAK[0]), (OAK[1], BIRCH[0]), (BIRCH[1], y1)):
        slabs_in(s, (PINE0 - 2, a, PINE0, b), rnd)
    for rect in SIDEWALK_RECTS:
        slabs_in(s, rect, rnd)
    for a, b in ((-17, -9), (8, 16)):
        s.hexa([(a, SW_S0, -.3), (b, SW_S0, -.3), (b, LOT_S, -.3), (a, LOT_S, -.3),
                (a, SW_S0, -.15), (b, SW_S0, -.15), (b, LOT_S, 0), (a, LOT_S, 0)], "concrete")
    return s.done()


def rebuild_curbs():
    rnd = random.Random(52)
    c = coll("GS_Site")
    old = bpy.data.objects.get("Lot_Curbs")
    if old:
        d = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d)
    p = Part("Lot_Curbs", c)
    runs = [(LOT_E, LOT_S, LOT_E + .15, LOT_N), (LOT_W - .15, -12, LOT_W, LOT_N), (-17.15, LOT_S, -17, -12), (LOT_W - .15, -12.15, -17, -12)]
    for x0, y0, x1, y1 in runs:
        along_y = y1 - y0 > x1 - x0
        u = y0 if along_y else x0
        end = y1 if along_y else x1
        while u < end - .01:
            ln = rnd.uniform(.5, 1.6)
            b = min(u + ln, end)
            if rnd.random() > .05:           # the occasional piece is simply gone
                top = .14 + rnd.gauss(0, .012)
                sh = rnd.uniform(-.012, .012)
                ch = rnd.random() < .22      # one end broken down
                z0, z1 = top * (rnd.uniform(.45, .75) if ch else 1), top
                if rnd.random() < .5:
                    z0, z1 = z1, z0
                if along_y:
                    p.hexa([(x0 + sh, u, -.3), (x1 + sh, u, -.3), (x1 + sh, b - .01, -.3), (x0 + sh, b - .01, -.3),
                            (x0 + sh, u, z0), (x1 + sh, u, z0), (x1 + sh, b - .01, z1), (x0 + sh, b - .01, z1)], "concrete")
                else:
                    p.hexa([(u, y0 + sh, -.3), (b - .01, y0 + sh, -.3), (b - .01, y1 + sh, -.3), (u, y1 + sh, -.3),
                            (u, y0 + sh, z0), (b - .01, y0 + sh, z1), (b - .01, y1 + sh, z1), (u, y1 + sh, z0)], "concrete")
            u = b
    bev(p.done(), .012, 1)


def rebuild_bollards():
    rnd = random.Random(9)
    c = coll("GS_Store_Shell")
    old = bpy.data.objects.get("Bollards")
    if old:
        d = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d)
    p = Part("Bollards", c)
    for x, y, z0 in ((-HW - .5, -2, F), (HW + .5, -2, F), (-3.5, -2.2, F), (3.5, -2.2, F), (-HW - .55, D + .6, 0), (HW + .55, D + .6, 0), (HW + .55, 7, 0), (-HW - .55, 7, 0)):
        lean = rnd.uniform(.0, .05)
        if rnd.random() < .3:
            lean = rnd.uniform(.08, .2)      # clipped by a car at some point
        a = rnd.uniform(0, 6.28)
        pts = [(x + math.cos(a) * lean * t, y + math.sin(a) * lean * t, z0 + (1.08 - z0) * t) for t in (0, .35, .7, 1)]
        tube(p, pts, .085, "safety_yellow", n=14)
        tp = pts[-1]
        p.cyl(tp[0], tp[1], tp[2], tp[2] + .03, .068, "safety_yellow", n=14)
    p.done()


def rebuild_fence():
    rnd = random.Random(14)
    c = coll("GS_Site")
    old = bpy.data.objects.get("Fence_West")
    if old:
        d = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d)
    f = Part("Fence_West", c)
    wf = -28.0
    y0, y1 = LOT_S, LOT_N + 15
    y = y0
    while y <= y1:
        f.box(wf - .05, y - .05, -.5, wf + .05, y + .05, 1.85 + rnd.uniform(-.06, .04), "pole")
        y += 2.4
    f.box(wf + .05, y0, .5, wf + .09, y1, .58, "pole")
    f.box(wf + .05, y0, 1.45, wf + .09, y1, 1.53, "pole")
    y = y0
    while y < y1:
        w = rnd.uniform(.11, .15)
        roll = rnd.random()
        if roll > .035:                      # some boards are missing altogether
            h = 1.8 + rnd.uniform(-.05, .03)
            lean = rnd.gauss(0, .012)
            if roll > .96:
                lean += rnd.uniform(.06, .22)   # a loose board hanging out of line
            f.hexa([(wf + .09, y, -.2), (wf + .11, y, -.2), (wf + .11, y + w, -.2), (wf + .09, y + w, -.2),
                    (wf + .09 + lean, y + lean * .3, h), (wf + .11 + lean, y + lean * .3, h), (wf + .11 + lean, y + w + lean * .3, h), (wf + .09 + lean, y + w + lean * .3, h)], "wood")
        y += w + rnd.uniform(.002, .012)
    f.done()


def canopy_panels():
    """Fascia made of separate sheet panels, each a little out of true, with one sprung loose."""
    rnd = random.Random(22)
    c = coll("GS_Canopy_Pumps")
    old = bpy.data.objects.get("Canopy_Fascia_Panels")
    if old:
        d = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d)
    p = Part("Canopy_Fascia_Panels", c)
    X, Y0, Y1, Z = CAN_X, CAN_Y0, CAN_Y1, CAN_Z
    z0, z1 = Z + .26, Z + .88

    def panel(a, b, fixed, along_x, side, loose=False):
        o = [rnd.uniform(.006, .022) for _ in range(4)]
        dz = [rnd.gauss(0, .004) for _ in range(4)]
        if loose:
            o[1], o[3] = .09, .13
            dz[1], dz[3] = -.05, -.07
        q = fixed + side * .004
        if along_x:
            pts = [(a, q + side * o[0], z0 + dz[0]), (b, q + side * o[1], z0 + dz[1]), (b, q + side * o[3], z1 + dz[3]), (a, q + side * o[2], z1 + dz[2])]
            p.quad(pts if side < 0 else pts[::-1], "red")
        else:
            pts = [(q + side * o[0], a, z0 + dz[0]), (q + side * o[1], b, z0 + dz[1]), (q + side * o[3], b, z1 + dz[3]), (q + side * o[2], a, z1 + dz[2])]
            p.quad(pts if side > 0 else pts[::-1], "red")

    x = -X
    i = 0
    while x < X - .01:
        panel(x + .012, x + 1.988, Y0, True, -1)
        panel(x + .012, x + 1.988, Y1, True, 1, loose=(i == 8))
        x += 2
        i += 1
    y = Y0
    while y < Y1 - .01:
        b = min(y + 2, Y1)
        panel(y + .012, b - .012, -X, False, -1)
        panel(y + .012, b - .012, X, False, 1)
        y = b
    p.done()


def lot_dirt():
    """Patches where the asphalt has worn away and dirt shows through, with irregular outlines."""
    from mathutils import noise as nz
    rnd = random.Random(77)
    c = coll("GS_Site")
    old = bpy.data.objects.get("Lot_Dirt_Patches")
    if old:
        d = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d)
    p = Part("Lot_Dirt_Patches", c)
    centres = [(-14, -26, 3.4), (-11, -16, 2.2), (13, -24, 4.6), (22, -26, 3.0), (26, -17, 3.2), (-3, -22, 2.6), (6, -27, 2.8),
               (17, -7, 2.4), (20, 10, 2.8), (-16, 3, 3.0), (-17, 13, 2.2), (12, 14, 2.6), (-10, 16, 2.4), (24, 5, 1.8), (-7, -27, 1.8), (17, -16, 1.6)]
    for cx, cy, r in centres:
        # Blobs of blobs, so no patch reads as a neat circle
        for _ in range(rnd.randint(2, 4)):
            ox, oy = cx + rnd.uniform(-r, r) * .6, cy + rnd.uniform(-r, r) * .45
            rr = r * rnd.uniform(.45, .85)
            n = 22
            ring = []
            for k in range(n):
                a = 2 * math.pi * k / n
                w = 1 + nz.noise((math.cos(a) * 1.6 + ox, math.sin(a) * 1.6 + oy, 3.3)) * .85 + nz.noise((math.cos(a) * 5 + ox, math.sin(a) * 5 + oy, 7.1)) * .28
                ring.append((ox + math.cos(a) * rr * max(w, .25), oy + math.sin(a) * rr * .72 * max(w, .25), .004 + rnd.uniform(0, .002)))
            hub = len(p.v)
            p.v.append((ox, oy, .007))
            p.v += ring
            for k in range(n):
                p.f.append((hub, hub + 1 + k, hub + 1 + (k + 1) % n))
                p.m.append("lot_dirt")
    return p.done()


def apply_palette():
    """Warmer cream and faded red, taken from the ChatGPT colour references."""
    worn_paint("red", srgb_paint("#9c3a2b"), under=(.2, .19, .18, 1))
    bpy.data.materials["GS_red"].diffuse_color = srgb_paint("#9c3a2b")
