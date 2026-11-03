"""Suburban streets and solid homes (no interiors) west and north of the gas station. All geometry is original."""

ELM = (-56.0, -48.0)      # N-S street west of the station
OAK = (48.0, 56.0)        # E-W street north of the station
BIRCH = (106.0, 114.0)     # next E-W street north
SW = 2.0                  # sidewalk width
ALLEY = (-92.0, -87.0)    # service alley behind the Elm homes
ASH = (-121.0, -113.0)    # new street west of the second row
NBR_RECTS = []            # paved areas, read by the terrain builder
LOT_RECTS = []            # mowed lawns, read by the terrain builder
HOUSE_RECTS = []          # ground is levelled, never cut, around homes
SIDEWALK_RECTS = []       # replaced with individual broken slabs by the damage pass

SIDINGS = ["#d8d2c0", "#b7c0b2", "#a9b5bd", "#c9b48f", "#9c8f7c", "#e0dccf"]
ROOFS = ["#4a4743", "#5a5048", "#3d4044"]
DOORS = ["#6d2b22", "#29465e", "#2e4a36", "#d8d4c6", "#3a2c22"]


def neighborhood_materials(brick_id):
    for i, hx in enumerate(SIDINGS):
        g = G(f"siding_{i}")
        m = maps("brown_planks_05")
        su = g.math("ADD", g.x, g.y)
        a = g.vec(su, g.z)
        d, r, h = tex(g, m["diff"], a), tex(g, m["rough"], a), tex(g, m["disp"], a)
        grain = g.rng(gray(g, d), .02, .3, .68, 1.1)
        paint = srgb_paint(hx)
        mul = g.t.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1
        ins = [s for s in mul.inputs if s.type == "RGBA"]
        ins[0].default_value = paint
        g.l(g.vec(grain, grain, grain), ins[1])
        base = next(s for s in mul.outputs if s.type == "RGBA")
        dirt = g.rng(g.noise(g.vec(g.math("MULTIPLY", su, 3), g.math("MULTIPLY", g.z, .4)), 1, 7, .6), .5, .74, 0, .5)
        g.set(g.mix(dirt, base, (.1, .09, .07, 1)), gray(g, r), 0)
        g.bump(gray(g, h), .8, .012)
        g.m.diffuse_color = paint
    g = G("house_brick")
    m = maps(brick_id)
    su = g.math("ADD", g.x, g.y)
    d, r, h = tiled(g, m, su, g.z, BRICK_SIZE)
    br = g.t.nodes.new("ShaderNodeMix")
    br.data_type = "RGBA"
    br.blend_type = "MULTIPLY"
    br.inputs[0].default_value = 1
    ins = [s for s in br.inputs if s.type == "RGBA"]
    g.l(d, ins[0])
    ins[1].default_value = (.72, .46, .38, 1)
    g.set(next(s for s in br.outputs if s.type == "RGBA"), gray(g, r), 0)
    g.bump(gray(g, h), .9, .015)
    g.m.diffuse_color = (.35, .14, .09, 1)
    for i, hx in enumerate(ROOFS):
        g = G(f"shingle_{i}")
        m = maps("asphalt_07")
        c = srgb_paint(hx)
        uv = g.vec(g.math("ADD", g.x, g.y), g.math("MULTIPLY", g.z, 1.6))
        bc, bf = g.brick(uv, .34, .14, .006, c, shade(c, .8), shade(c, .35), smooth=.05)
        gr = tex(g, m["diff"], g.vec(g.math("DIVIDE", g.math("ADD", g.x, g.y), 1.2), g.math("DIVIDE", g.z, .8)))
        moss = g.rng(g.noise(g.pos, .6, 6, .62), .56, .72, 0, .6)
        col = g.mix(.3, bc, gr)
        g.set(g.mix(moss, col, (.09, .13, .04, 1)), .92, 0)
        g.bump(g.math("ADD", g.math("SUBTRACT", 1, bf), g.math("MULTIPLY", gray(g, gr), .35)), .8, .012)
        g.m.diffuse_color = c
    g = G("house_glass")
    n = g.noise(g.pos, .7, 3)
    g.set(g.mix(g.rng(n, .4, .6), (.015, .02, .025, 1), (.04, .05, .055, 1)), .06, 0)
    g.m.diffuse_color = (.03, .04, .05, 1)
    g = G("curtain")
    g.set((.62, .58, .48, 1), .9, 0)
    g.m.diffuse_color = (.62, .58, .48, 1)
    for i, hx in enumerate(DOORS):
        worn_paint(f"door_{i}", srgb_paint(hx), wear=.76)
        bpy.data.materials[f"GS_door_{i}"].diffuse_color = srgb_paint(hx)
    worn_paint("trim", srgb_paint("#dcd8cc"), under=(.3, .27, .22, 1), wear=.7, rough=.6)
    bpy.data.materials["GS_trim"].diffuse_color = srgb_paint("#dcd8cc")
    g = G("hedge")
    n = g.noise(g.pos, 2.2, 5)
    g.set(g.mix(g.rng(n, .35, .65), (.05, .12, .02, 1), (.16, .24, .05, 1)), .85, 0)
    g.bump(g.noise(g.pos, 12, 4), 1, .05)
    g.m.diffuse_color = (.1, .18, .04, 1)


class H:
    """Local house frame: origin at the centre, front faces -Y, z=0 at grade. Finished in world space by yaw and offset."""

    def __init__(self, name, c, x, y, yaw):
        self.P = Part(name, c)
        self.x, self.y, self.yaw = x, y, yaw

    def done(self):
        c_, s_ = math.cos(self.yaw), math.sin(self.yaw)
        self.P.v = [(self.x + c_ * a - s_ * b, self.y + s_ * a + c_ * b, z) for a, b, z in self.P.v]
        return self.P.done()


def window(P, x, y, z, w, h, front, rnd, shutter=None):
    """front: +1 on a +Y wall, -1 on a -Y wall (wall plane at y)."""
    s = front
    P.box(x - w / 2 - .09, y, z - .09, x + w / 2 + .09, y + s * .045, z + h + .09, "trim")
    P.box(x - w / 2 - .13, y, z - .14, x + w / 2 + .13, y + s * .09, z - .08, "trim")
    P.box(x - w / 2, y + s * .045, z, x + w / 2, y + s * .05, z + h, "house_glass")
    P.box(x - .022, y + s * .045, z, x + .022, y + s * .062, z + h, "trim")
    P.box(x - w / 2, y + s * .045, z + h * .48, x + w / 2, y + s * .062, z + h * .53, "trim")
    drop = rnd.uniform(.12, .55) * h
    if rnd.random() < .75:
        P.box(x - w / 2 + .02, y + s * .05, z + h - drop, x + w / 2 - .02, y + s * .053, z + h - .02, "curtain")
    if shutter:
        for q in (-1, 1):
            P.box(x + q * (w / 2 + .1), y, z - .05, x + q * (w / 2 + .42), y + s * .04, z + h + .05, shutter)


def side_window(P, x, y, z, w, h, front, rnd):
    """Same as window but for a wall on the X axis; the width runs along Y."""
    s = front
    P.box(x, y - w / 2 - .09, z - .09, x + s * .045, y + w / 2 + .09, z + h + .09, "trim")
    P.box(x, y - w / 2 - .13, z - .14, x + s * .09, y + w / 2 + .13, z - .08, "trim")
    P.box(x + s * .045, y - w / 2, z, x + s * .05, y + w / 2, z + h, "house_glass")
    P.box(x + s * .045, y - .022, z, x + s * .062, y + .022, z + h, "trim")
    if rnd.random() < .75:
        P.box(x + s * .05, y - w / 2 + .02, z + h * .55, x + s * .053, y + w / 2 - .02, z + h - .02, "curtain")


def gable_box(P, x0, x1, y0, y1, z0, z1, ridge_x, pitch, wall, roof, over=.42):
    """Walls with a roof. ridge_x=True: ridge runs along X, gables on the X ends."""
    P.box(x0, y0, z0, x1, y1, z1, wall)
    span = (y1 - y0) if ridge_x else (x1 - x0)
    rise = span / 2 * pitch
    th = .11
    if ridge_x:
        ym = (y0 + y1) / 2
        for gx, s in ((x0, -1), (x1, 1)):
            pts = [(gx, y0, z1), (gx, y1, z1), (gx, ym, z1 + rise)]
            P.quad(pts if s > 0 else pts[::-1], wall)
        ax, bx = x0 - over, x1 + over
        ey0, ey1 = y0 - over, y1 + over
        ez = z1 - over * pitch
        P.hexa([(ax, ey0, ez - th), (bx, ey0, ez - th), (bx, ym, z1 + rise - th), (ax, ym, z1 + rise - th),
                (ax, ey0, ez), (bx, ey0, ez), (bx, ym, z1 + rise), (ax, ym, z1 + rise)], roof)
        P.hexa([(ax, ym, z1 + rise - th), (bx, ym, z1 + rise - th), (bx, ey1, ez - th), (ax, ey1, ez - th),
                (ax, ym, z1 + rise), (bx, ym, z1 + rise), (bx, ey1, ez), (ax, ey1, ez)], roof)
        P.box(ax, ym - .09, z1 + rise - .02, bx, ym + .09, z1 + rise + .035, roof)
        for ey, q in ((ey0, -1), (ey1, 1)):       # fascia and gutter
            P.box(ax, ey + q * .0, ez - th - .13, bx, ey + q * .03, ez - .01, "trim")
            P.box(ax, ey + q * .03, ez - th - .13, bx, ey + q * .13, ez - th - .04, "steel")
    else:
        xm = (x0 + x1) / 2
        for gy, s in ((y0, -1), (y1, 1)):
            pts = [(x0, gy, z1), (x1, gy, z1), (xm, gy, z1 + rise)]
            P.quad(pts if s < 0 else pts[::-1], wall)
        ay, by = y0 - over, y1 + over
        ex0, ex1 = x0 - over, x1 + over
        ez = z1 - over * pitch
        P.hexa([(ex0, ay, ez - th), (xm, ay, z1 + rise - th), (xm, by, z1 + rise - th), (ex0, by, ez - th),
                (ex0, ay, ez), (xm, ay, z1 + rise), (xm, by, z1 + rise), (ex0, by, ez)], roof)
        P.hexa([(xm, ay, z1 + rise - th), (ex1, ay, ez - th), (ex1, by, ez - th), (xm, by, z1 + rise - th),
                (xm, ay, z1 + rise), (ex1, ay, ez), (ex1, by, ez), (xm, by, z1 + rise)], roof)
        P.box(xm - .09, ay, z1 + rise - .02, xm + .09, by, z1 + rise + .035, roof)
        for ex, q in ((ex0, -1), (ex1, 1)):
            P.box(ex + q * .0, ay, ez - th - .13, ex + q * .03, by, ez - .01, "trim")
            P.box(ex + q * .03, ay, ez - th - .13, ex + q * .13, by, ez - th - .04, "steel")
    return rise


def build_house(name, c, x, y, yaw, seed):
    rnd = random.Random(seed)
    H_ = H(name, c, x, y, yaw)
    P = H_.P
    W = rnd.uniform(9, 11.5)
    D_ = rnd.uniform(8, 10)
    two = rnd.random() < .38
    brick = rnd.random() < .28
    wall = "house_brick" if brick else f"siding_{rnd.randrange(len(SIDINGS))}"
    roof = f"shingle_{rnd.randrange(len(ROOFS))}"
    door = f"door_{rnd.randrange(len(DOORS))}"
    shutter = f"door_{rnd.randrange(len(DOORS))}" if rnd.random() < .5 and not brick else None
    pitch = rnd.uniform(.42, .68)
    base = .38
    sh = 2.75
    top = base + sh * (2 if two else 1)
    garage_side = rnd.choice((-1, 1))
    has_garage = rnd.random() < .72
    x0, x1 = -W / 2, W / 2
    y0, y1 = -D_ / 2, D_ / 2
    P.box(x0 - .03, y0 - .03, -.1, x1 + .03, y1 + .03, base, "concrete")
    ridge_x = rnd.random() < .7
    gable_box(P, x0, x1, y0, y1, base, top, ridge_x, pitch, wall, roof)
    # Front entry, kept off-centre from the garage
    dx = -garage_side * rnd.uniform(.2, W * .18)
    P.box(dx - .62, y0 - .06, base, dx + .62, y0, base + 2.2, "trim")
    P.box(dx - .47, y0 - .09, base + .02, dx + .47, y0 - .05, base + 2.08, door)
    P.box(dx - .24, y0 - .095, base + 1.42, dx + .24, y0 - .085, base + 1.92, "house_glass")
    P.cyl(dx + .38, y0 - .115, base + .95, base + 1.0, .03, "steel", n=8)
    P.box(dx - .95, y0 - 1.5, -.1, dx + .95, y0, base, "concrete")
    P.box(dx - .95, y0 - 1.8, -.1, dx + .95, y0 - 1.5, base * .5, "concrete")
    if rnd.random() < .55:   # small porch roof on posts
        for q in (-1, 1):
            P.box(dx + q * .85, y0 - 1.42, base, dx + q * .95, y0 - 1.32, base + 2.45, "trim")
        P.hexa([(dx - 1.3, y0 - 1.75, base + 2.45), (dx + 1.3, y0 - 1.75, base + 2.45), (dx + 1.3, y0, base + 2.75), (dx - 1.3, y0, base + 2.75),
                (dx - 1.3, y0 - 1.75, base + 2.55), (dx + 1.3, y0 - 1.75, base + 2.55), (dx + 1.3, y0, base + 2.85), (dx - 1.3, y0, base + 2.85)], roof)
    # Windows on every wall
    wz = base + .95
    for sgn_y, wy in ((-1, y0), (1, y1)):
        for f in range(2 if two else 1):
            z = wz + f * sh
            xs = [x0 + W * q for q in (.17, .5, .83)]
            for wx in xs:
                if sgn_y < 0 and f == 0 and abs(wx - dx) < 1.35:
                    continue
                if rnd.random() < .9:
                    window(P, wx, wy, z, rnd.choice((1.0, 1.25, 1.5)), 1.35, sgn_y, rnd, shutter if sgn_y < 0 else None)
    for sgn_x, wx in ((-1, x0), (1, x1)):
        for f in range(2 if two else 1):
            for wy in (y0 + D_ * .3, y0 + D_ * .72):
                if rnd.random() < .7:
                    side_window(P, wx, wy, wz + f * sh, 1.0, 1.25, sgn_x, rnd)
    # Chimney and downspouts
    if rnd.random() < .65:
        cx = x0 + W * rnd.choice((.2, .8))
        cy = (y0 + y1) / 2 + rnd.uniform(-1, 1)
        rise = (D_ if ridge_x else W) / 2 * pitch
        P.box(cx - .38, cy - .32, top, cx + .38, cy + .32, top + rise + .75, "house_brick")
        P.box(cx - .44, cy - .38, top + rise + .75, cx + .44, cy + .38, top + rise + .85, "concrete")
    for dxs in (x0 + .05, x1 - .05):
        P.box(dxs - .04, y0 - .08, 0, dxs + .04, y0, top - .1, "steel")
    # Attached garage with a panelled door
    if has_garage:
        gw, gd, gh = 5.8, 6.8, 2.7
        gx0 = x1 if garage_side > 0 else x0 - gw
        gx1 = gx0 + gw
        gy0 = y0 - rnd.uniform(.0, .8)
        P.box(gx0, gy0, -.1, gx1, gy0 + gd, .05, "concrete")
        gable_box(P, gx0, gx1, gy0, gy0 + gd, .05, gh, False, .4, wall, roof, over=.3)
        ga, gb = gx0 + .55, gx1 - .55
        P.box(ga - .1, gy0 - .04, .05, gb + .1, gy0, 2.42, "trim")
        P.box(ga, gy0 - .07, .06, gb, gy0 - .03, 2.32, "trim")
        z = .1
        while z < 2.25:
            P.box(ga + .04, gy0 - .085, z + .04, gb - .04, gy0 - .07, z + .5, "white")
            P.box(ga + .04, gy0 - .09, z, gb - .04, gy0 - .07, z + .025, "steel")
            z += .56
        for q in range(4):
            xq = ga + .15 + q * (gb - ga - .3) / 4
            P.box(xq, gy0 - .09, 1.74, xq + (gb - ga - .3) / 4 - .05, gy0 - .085, 2.1, "house_glass")
        P.cyl((ga + gb) / 2, gy0 - .1, 2.5, 2.7, .08, "dark", n=10) if False else None
        drive = (gx0 + .3, gx1 - .3)
    else:
        drive = (x1 + .6, x1 + 4) if garage_side > 0 else (x0 - 4, x0 - .6)
        gy0 = y0
    # Foundation shrubs
    for q in (-1, 1):
        bx = dx + q * rnd.uniform(1.9, 3.2)
        if x0 + .5 < bx < x1 - .5 and rnd.random() < .8:
            P.ico(bx, y0 - .45, .38, rnd.uniform(.42, .68), "hedge", sz=.85)
    o = H_.done()
    for pg in o.data.polygons:
        pg.use_smooth = False
    wobble_mesh(o, .012, .7)
    return o, drive, gy0, dx, y0 - 1.8, W, D_, has_garage


def wobble_mesh(o, amp, freq):
    from mathutils import noise as nz
    mw = o.matrix_world
    for vt in o.data.vertices:
        w = mw @ vt.co
        vt.co.x += nz.noise((w.x * freq, w.y * freq, w.z * freq + 11)) * amp
        vt.co.y += nz.noise((w.x * freq, w.y * freq, w.z * freq + 37)) * amp
        vt.co.z += nz.noise((w.x * freq, w.y * freq, w.z * freq + 71)) * amp
    o.data.update()


def lot_rect(x, y, yaw, a0, b0, a1, b1):
    """A rectangle given in a house's local frame, returned as an axis-aligned world rectangle."""
    c_, s_ = round(math.cos(yaw)), round(math.sin(yaw))
    pts = [(x + c_ * p - s_ * q, y + s_ * p + c_ * q) for p, q in ((a0, b0), (a1, b1))]
    return (min(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), max(pts[0][0], pts[1][0]), max(pts[0][1], pts[1][1]))


def build_neighborhood():
    NBR_RECTS.clear()
    LOT_RECTS.clear()
    HOUSE_RECTS.clear()
    SIDEWALK_RECTS.clear()
    c = coll("GS_Neighborhood")
    clear_collection("GS_Neighborhood")
    x0, y0, x1, y1 = EXT
    r = Part("Streets_Residential", c)
    r.box(ELM[0], ROAD_S1, -.5, ELM[1], y1, -.15, "road")
    r.box(ELM[1], OAK[0], -.5, PINE0, OAK[1], -.15, "road")
    r.box(ELM[1], BIRCH[0], -.5, PINE0, BIRCH[1], -.15, "road")
    r.done()
    r2 = Part("Streets_Ash_Alley", c)
    r2.box(ASH[0], ROAD_S1, -.5, ASH[1], y1, -.15, "road")
    r2.box(ALLEY[0], LOT_S, -.3, ALLEY[1], y1, -.01, "asphalt")
    r2.hexa([(ALLEY[0], SW_S0, -.3), (ALLEY[1], SW_S0, -.3), (ALLEY[1], LOT_S, -.3), (ALLEY[0], LOT_S, -.3),
             (ALLEY[0], SW_S0, -.15), (ALLEY[1], SW_S0, -.15), (ALLEY[1], LOT_S, -.01), (ALLEY[0], LOT_S, -.01)], "concrete")
    r2.done()
    NBR_RECTS.extend([(ELM[0], ROAD_S1, ELM[1], y1), (ELM[1], OAK[0], PINE0, OAK[1]), (ELM[1], BIRCH[0], PINE0, BIRCH[1]),
                      (ASH[0], ROAD_S1, ASH[1], y1), (ALLEY[0], SW_S0, ALLEY[1], y1)])
    # Back fences and service poles along the alley
    af = Part("Alley_Fences_Poles", c)
    arnd = random.Random(61)
    for fx in (ALLEY[0] - .25, ALLEY[1] + .25):
        yy = LOT_S + 1
        while yy < y1 - 2:
            ln = arnd.uniform(14, 26)
            if arnd.random() < .78:
                af.box(fx - .03, yy, -.2, fx + .03, min(yy + ln, y1), 1.75, "wood")
                pz = yy
                while pz < min(yy + ln, y1):
                    af.box(fx - .05, pz - .05, -.3, fx + .05, pz + .05, 1.85, "pole")
                    pz += 2.4
            yy += ln + arnd.uniform(1, 4)
    alley_poles = [(ALLEY[0] - .7, q) for q in range(-18, int(y1), 30)]
    for px, py in alley_poles:
        af.cyl(px, py, -.3, 10.5, .15, "pole", n=14)
        af.box(px - 1.2, py - .07, 9.4, px + 1.2, py + .07, 9.56, "pole")
    for (ax, ay), (bx, by) in zip(alley_poles, alley_poles[1:]):
        for o_ in (-1.05, 0, 1.05):
            tube(af, [(ax + o_, ay + (by - ay) * t / 14, 9.6 - 1.0 * (1 - (2 * t / 14 - 1) ** 2)) for t in range(15)], .011, "rubber", n=5)
    af.done()
    walks = [(ELM[0] - SW, LOT_S, ELM[0], y1),
             (ELM[1], LOT_S, ELM[1] + SW, OAK[0]), (ELM[1], OAK[1], ELM[1] + SW, BIRCH[0]), (ELM[1], BIRCH[1], ELM[1] + SW, y1)]
    for a, b in ((OAK[0] - SW, OAK[0]), (OAK[1], OAK[1] + SW), (BIRCH[0] - SW, BIRCH[0]), (BIRCH[1], BIRCH[1] + SW)):
        walks.append((ELM[1] + SW, a, PINE0 - SW, b))
    walks += [(ASH[0] - SW, LOT_S, ASH[0], y1), (ASH[1], LOT_S, ASH[1] + SW, y1)]
    SIDEWALK_RECTS.extend(walks)
    NBR_RECTS.extend(walks)

    # Homes face their street. (x, y, yaw) with yaw 0 facing south, pi north, +pi/2 east, -pi/2 west
    sites = []
    # Each site: x, y, yaw, then the distance from the house centre to the sidewalk it fronts
    sites.append((ELM[0] - SW - 13.5, LOT_S + 11, 0, 11))          # corner lot facing Main St
    for yy in (6, 30, 54, 78, 102, 126):                           # west side of Elm, facing east
        sites.append((ELM[0] - SW - 13, yy, math.pi / 2, 13))
    for yy in (-17, 8, 32):                                        # east side of Elm, facing west
        sites.append((ELM[1] + SW + 8, yy, -math.pi / 2, 8))
    for xx in (-8, 16):                                            # south side of Oak, facing north
        sites.append((xx, OAK[0] - SW - 9, math.pi, 9))
    for xx in (-33, -9, 15):                                       # north side of Oak, facing south
        sites.append((xx, OAK[1] + SW + 11, 0, 11))
    for xx in (-33, -9, 15):                                       # south side of Birch, facing north
        sites.append((xx, BIRCH[0] - SW - 9.5, math.pi, 9.5))
    for xx in (-33, -9, 15):                                       # north side of Birch, facing south
        sites.append((xx, BIRCH[1] + SW + 11, 0, 11))
    # Second row west of the alley, fronting Ash St
    sites.append((ASH[1] + SW + 9.2, LOT_S + 11, 0, 11))          # corner lot facing Main St
    for yy in (6, 30, 54, 78, 102, 126):
        sites.append((ASH[1] + SW + 7.2, yy, -math.pi / 2, 7.2))

    dw = Part("Driveways_Walks", c)
    yard = Part("Yard_Details", c)
    rnd = random.Random(1234)
    made = 0
    for i, (hx, hy, yaw, edge) in enumerate(sites):
        o, drive, gy, dx, stoop, W, D_, garage = build_house(f"House_{i:02d}", c, hx, hy, yaw, 500 + i * 13)
        made += 1
        ly = -edge
        LOT_RECTS.append(lot_rect(hx, hy, yaw, -11.8, ly, 11.8, D_ / 2 + 8.5))
        for rect_local, top in (((drive[0], ly - SW, drive[1], gy), 0.0), ((dx - .6, ly, dx + .6, stoop), .0)):
            wr = lot_rect(hx, hy, yaw, *rect_local)
            dw.box(wr[0], wr[1], -.25, wr[2], wr[3], top + .002, "concrete")
            NBR_RECTS.append(wr)
        HOUSE_RECTS.append(lot_rect(hx, hy, yaw, -W / 2 - 1.8, -D_ / 2 - 2.6, W / 2 + 1.8, D_ / 2 + 4.2))
        # Mailbox by the sidewalk
        mb = lot_rect(hx, hy, yaw, drive[1] + .5, ly + .25, drive[1] + .5, ly + .25)
        yard.cyl(mb[0], mb[1], -.1, 1.05, .035, "pole", n=8)
        yard.box(mb[0] - .13, mb[1] - .13, 1.05, mb[0] + .13, mb[1] + .13, 1.27, "dark")
        # Some back fences, for a lived-in edge
        if rnd.random() < .5:
            ba = lot_rect(hx, hy, yaw, -8.5, D_ / 2 + 5.2, 8.5, D_ / 2 + 5.25)
            yard.box(ba[0], ba[1], -.5, ba[2], ba[3], 1.7, "wood")
        # Trash bin at some driveways
        if rnd.random() < .4:
            tb = lot_rect(hx, hy, yaw, drive[0] - .55, ly + .6, drive[0] - .55, ly + .6)
            yard.box(tb[0] - .3, tb[1] - .3, 0, tb[0] + .3, tb[1] + .3, 1.05, f"door_{rnd.randrange(len(DOORS))}")
    dw.done()
    yard.done()
    return made


def place_yard_trees():
    """Reuses the three Sapling trees as linked copies, so memory stays low."""
    c = coll("GS_Context")
    meshes = [bpy.data.meshes[n] for n in ("Tree_Maple_A", "Tree_Maple_B", "Tree_Maple_C")]
    for o in [o for o in c.objects if o.name.startswith("Tree_")]:
        bpy.data.objects.remove(o)
    te = bpy.data.objects["Terrain_Rough"].data
    co = np.empty(len(te.vertices) * 3)
    te.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    rnd = random.Random(8)
    spots = [(-33, -24), (-38, 42), (-31, 20), (-34, -4),
             (-83, -6), (-84, 16), (-84, 40), (-85, 66), (-84, 90), (-84, 114), (-85, 136),
             (-96, -2), (-96, 18), (-97, 42), (-96, 66), (-96, 90), (-97, 114), (-96, 138),
             (-126, -22), (-132, 8), (-128, 34), (-135, 58), (-127, 84), (-133, 110), (-128, 136), (-142, -12), (-145, 44), (-143, 96),
             (-40, 88), (-22, 90), (-3, 88), (16, 84), (33, 90), (-41, 132), (-22, 133), (-3, 138), (16, 136), (34, 131),
             (-1, 34), (15, 34), (33, 41), (-23, 70), (-3, 71), (16, 67), (34, 72),
             (40, -8), (42, 18), (58, 42), (64, -12), (0, -54), (-35, -56), (30, -56), (66, -53), (-80, -55), (-120, -56), (52, 70), (68, 96)]
    for i, (px, py) in enumerate(spots):
        k = int(np.argmin((co[:, 0] - px) ** 2 + (co[:, 1] - py) ** 2))
        o = bpy.data.objects.new(f"Tree_{i:02d}", meshes[i % 3])
        o.location = (px, py, float(co[k, 2]) - .05)
        o.rotation_euler[2] = rnd.uniform(0, 6.28)
        s = rnd.uniform(.85, 1.2)
        o.scale = (s, s, s)
        c.objects.link(o)
    return len(spots)
