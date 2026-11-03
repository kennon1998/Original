"""The three home types from the design sheets: brick ranch, two-story colonial, seventies split-level.
Solid shells with no interiors, modelled at real size. Local frame: front faces -Y, z=0 at grade.
Run after build_neighborhood.py; this build_house replaces the generic one there."""

COLONIAL_SIDING = ["#7f97ae", "#8f9a94", "#c8c0ad", "#a7b0a0", "#d9d6cb", "#9b8f83"]
SPLIT_SIDING = ["#c9ad78", "#a8a488", "#b9b1a0", "#c4a98c"]
RANCH_DOORS = ["door_green", "door_navy", "door_red"]
COLONIAL_DOORS = ["door_red", "door_navy", "door_green"]


def house_type_materials():
    for key, hx in (("door_green", "#5d6b4f"), ("door_red", "#8e2a24"), ("door_mustard", "#c4a03f"), ("door_navy", "#25364d"),
                    ("shutter_navy", "#212b3b"), ("shutter_brown", "#4d463b")):
        worn_paint(key, srgb_paint(hx), wear=.8, rough=.45)
        bpy.data.materials["GS_" + key].diffuse_color = srgb_paint(hx)
    for name, pal in (("col", COLONIAL_SIDING), ("spl", SPLIT_SIDING)):
        for i, hx in enumerate(pal):
            siding_material(f"{name}_siding_{i}", hx)
    g = G("deck_wood")
    m = maps("brown_planks_05")
    a = g.vec(g.math("ADD", g.x, g.y), g.z)
    d = tex(g, m["diff"], a)
    g.set(g.mix(.25, d, (.32, .2, .1, 1)), .75, 0)
    g.m.diffuse_color = (.3, .19, .1, 1)
    g = G("mulch")
    n = g.noise(g.pos, 30, 5)
    g.set(g.mix(g.rng(n, .35, .68), (.03, .018, .012, 1), (.09, .055, .035, 1)), .95, 0)
    g.bump(n, 1.0, .03)
    g.m.diffuse_color = (.06, .035, .022, 1)
    g = G("wall_lamp")
    g.set((.04, .04, .03, 1), .4, 0)
    g.p.inputs["Emission Color"].default_value = (1, .75, .4, 1)
    g.p.inputs["Emission Strength"].default_value = 3
    g = G("flower_pink")
    g.set((.65, .32, .42, 1), .6, 0)
    g.m.diffuse_color = (.65, .32, .42, 1)


def siding_material(key, hx):
    g = G(key)
    m = maps("brown_planks_05")
    su = g.math("ADD", g.x, g.y)
    a = g.vec(su, g.z)
    d, r, h = tex(g, m["diff"], a), tex(g, m["rough"], a), tex(g, m["disp"], a)
    grain = g.rng(gray(g, d), .02, .3, .7, 1.1)
    paint = srgb_paint(hx)
    mul = g.t.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1
    ins = [s for s in mul.inputs if s.type == "RGBA"]
    ins[0].default_value = paint
    g.l(g.vec(grain, grain, grain), ins[1])
    base = next(s for s in mul.outputs if s.type == "RGBA")
    dirt = g.rng(g.noise(g.vec(g.math("MULTIPLY", su, 3), g.math("MULTIPLY", g.z, .4)), 1, 7, .6), .52, .76, 0, .35)
    g.set(g.mix(dirt, base, (.12, .11, .09, 1)), gray(g, r), 0)
    g.bump(gray(g, h), .85, .012)
    g.m.diffuse_color = paint


def hip_roof(P, x0, x1, y0, y1, z, pitch, roof, over=.45, trim="trim"):
    """Hipped roof over a rectangle, with soffit, fascia and white gutters."""
    ax, bx, ay, by = x0 - over, x1 + over, y0 - over, y1 + over
    w, d = bx - ax, by - ay
    rise = min(w, d) / 2 * pitch
    zt = z + rise
    if w >= d:
        i = d / 2
        r0, r1 = (ax + i, (ay + by) / 2), (bx - i, (ay + by) / 2)
    else:
        i = w / 2
        r0, r1 = ((ax + bx) / 2, ay + i), ((ax + bx) / 2, by - i)
    A, B, C, E = (ax, ay, z), (bx, ay, z), (bx, by, z), (ax, by, z)
    R0, R1 = (r0[0], r0[1], zt), (r1[0], r1[1], zt)
    if w >= d:
        P.quad([A, B, R1, R0], roof)
        P.quad([C, E, R0, R1], roof)
        P.quad([E, A, R0], roof)
        P.quad([B, C, R1], roof)
    else:
        P.quad([B, C, R1, R0], roof)
        P.quad([E, A, R0, R1], roof)
        P.quad([A, B, R0], roof)
        P.quad([C, E, R1], roof)
    # Ridge and hip caps stand slightly proud
    P.box(min(r0[0], r1[0]) - .07, min(r0[1], r1[1]) - .07, zt - .01, max(r0[0], r1[0]) + .07, max(r0[1], r1[1]) + .07, zt + .035, roof)
    P.box(ax, ay, z - .09, bx, by, z, trim)     # soffit slab, seen from below as a light underside
    for q in ((ax - .1, ay - .1, bx + .1, ay), (ax - .1, by, bx + .1, by + .1), (ax - .1, ay, ax, by), (bx, ay, bx + .1, by)):
        P.box(q[0], q[1], z - .13, q[2], q[3], z - .02, "white")
    return zt


def downspout(P, x, y, ztop, sx=0, sy=-1):
    P.box(x - .045, y - .045, .05, x + .045, y + .045, ztop, "white")
    P.box(x - .05 + sx * .22, y - .05 + sy * .22, .02, x + .05, y + .05, .09, "white")


def garage_door(P, x0, x1, y, z0=.04, h=2.2, windows=False):
    P.box(x0 - .1, y - .05, z0, x1 + .1, y, z0 + h + .1, "trim")
    P.box(x0, y - .075, z0, x1, y - .03, z0 + h, "white")
    n = 4
    ph = h / n
    for r in range(n):
        z = z0 + r * ph
        P.box(x0, y - .085, z, x1, y - .075, z + .022, "steel")
        cols = max(2, int((x1 - x0) / .75))
        for c_ in range(cols):
            a = x0 + .07 + c_ * ((x1 - x0 - .14) / cols)
            b = a + (x1 - x0 - .14) / cols - .07
            if windows and r == n - 1:
                P.box(a, y - .09, z + .08, b, y - .08, z + ph - .08, "house_glass")
            else:
                P.box(a, y - .09, z + .08, b, y - .08, z + ph - .08, "white")


def entry_door(P, x, y, z, door, w=.95, h=2.05, sidelight=False):
    P.box(x - w / 2 - .12, y - .05, z, x + w / 2 + .12, y, z + h + .12, "trim")
    P.box(x - w / 2, y - .08, z, x + w / 2, y - .03, z + h, door)
    for yy, hh in ((z + .22, .62), (z + 1.0, .28)):
        for q in (-1, 1):
            P.box(x + q * .25 - .16, y - .088, yy, x + q * .25 + .16, y - .08, yy + hh, door)
    for q in range(3):
        cx = x - .28 + q * .28
        P.box(cx - .1, y - .088, z + h - .42, cx + .1, y - .082, z + h - .18, "house_glass")
    P.cyl(x + w / 2 - .09, y - .1, z + .98, z + 1.04, .028, "gold_trim", n=8)
    if sidelight:
        P.box(x + w / 2 + .14, y - .03, z + .1, x + w / 2 + .42, y - .01, z + h, "house_glass")
        P.box(x + w / 2 + .12, y - .05, z, x + w / 2 + .46, y, z + .1, "trim")
        P.box(x + w / 2 + .42, y - .05, z, x + w / 2 + .46, y, z + h + .12, "trim")


def wall_lamp(P, x, y, z):
    P.box(x - .07, y - .13, z, x + .07, y - .03, z + .22, "wall_lamp")
    P.box(x - .09, y - .15, z + .22, x + .09, y - .01, z + .26, "dark")
    P.box(x - .025, y - .03, z + .08, x + .025, y, z + .16, "dark")


def bed(P, x0, x1, y0, y1, rnd, shrubs=4, flowers=True, s=(.42, .75)):
    """Mulched planting bed with rounded shrubs and a few flowers, as on the sheets."""
    P.box(x0, y0, -.15, x1, y1, .035, "mulch")
    for k in range(shrubs):
        px = x0 + (x1 - x0) * (k + rnd.uniform(.25, .75)) / shrubs
        py = rnd.uniform(y0, y1)
        r = rnd.uniform(*s)
        for _c in range(3):   # a shrub is several overlapping lumpy masses
            ox, oy = rnd.uniform(-.3, .3) * r, rnd.uniform(-.25, .25) * r
            rr = r * rnd.uniform(.62, .85)
            P.ico(px + ox, py + oy, rr * .78 + rnd.uniform(0, .12) * r, rr, "hedge", sz=.9, subdiv=2, rough=.42)
        if flowers and rnd.random() < .5:
            fm = rnd.choice(("flower_w", "flower_pink", "flower_y"))
            for _ in range(5):
                a, b = rnd.uniform(-.28, .28), rnd.uniform(-.28, .28)
                P.ico(px + r * .85 + a, py + b * .4, .22, .045, fm, sz=.8)


def ac_unit(P, x, y):
    P.box(x - .4, y - .4, 0, x + .4, y + .4, .06, "concrete")
    P.box(x - .36, y - .36, .06, x + .36, y + .36, .72, "steel")
    P.box(x - .38, y - .38, .72, x + .38, y + .38, .77, "dark")
    P.cyl(x, y, .77, .8, .24, "dark", n=14)


def roof_vent(P, x, y, z):
    P.cyl(x, y, z - .02, z + .22, .07, "steel", n=8)
    P.cyl(x, y, z + .22, z + .27, .11, "dark", n=8)


def chimney(P, x0, x1, y0, y1, z_top, base=0.0):
    P.box(x0, y0, base, x1, y1, z_top, "house_brick")
    P.box(x0 - .06, y0 - .06, z_top, x1 + .06, y1 + .06, z_top + .1, "concrete")
    P.box((x0 + x1) / 2 - .13, (y0 + y1) / 2 - .13, z_top + .1, (x0 + x1) / 2 + .13, (y0 + y1) / 2 + .13, z_top + .32, "terracotta")


def deck(P, x0, x1, y0, y1, z, stair_x, rnd):
    """Timber deck behind the house: boards, posts, railings and stairs toward the yard (+Y)."""
    n = int((x1 - x0) / .16)
    for i in range(n):
        a = x0 + i * (x1 - x0) / n
        P.box(a, y0, z - .04, a + (x1 - x0) / n - .012, y1, z, "deck_wood")
    for bx in (x0 + .1, x1 - .1, (x0 + x1) / 2):
        P.box(bx - .07, y1 - .17, 0, bx + .07, y1 - .03, z, "deck_wood")
    P.box(x0, y0, z - .22, x1, y0 + .04, z - .04, "deck_wood")
    P.box(x0, y1 - .04, z - .22, x1, y1, z - .04, "deck_wood")
    top = z + .95
    rails = [((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y1), (stair_x - .55, y1)), ((stair_x + .55, y1), (x1, y1))]
    for (a, b), (c_, e) in rails:
        ln = math.hypot(c_ - a, e - b)
        if ln < .2:
            continue
        P.box(min(a, c_) - .05, min(b, e) - .05, top - .05, max(a, c_) + .05, max(b, e) + .05, top, "deck_wood")
        k = 0
        while k <= ln:
            px, py = a + (c_ - a) * k / ln, b + (e - b) * k / ln
            P.box(px - .02, py - .02, z, px + .02, py + .02, top - .05, "deck_wood")
            k += .3
    steps = max(2, int(z / .18))
    for s in range(steps):
        zz = z - (s + 1) * z / steps
        yy = y1 + s * .27
        P.box(stair_x - .55, yy, zz - .04, stair_x + .55, yy + .27, zz, "deck_wood")
    for q in (-1, 1):
        P.hexa([(stair_x + q * .55 - .03, y1, z - .25), (stair_x + q * .55 + .03, y1, z - .25), (stair_x + q * .55 + .03, y1 + steps * .27, -.05), (stair_x + q * .55 - .03, y1 + steps * .27, -.05),
                (stair_x + q * .55 - .03, y1, z), (stair_x + q * .55 + .03, y1, z), (stair_x + q * .55 + .03, y1 + steps * .27, .25), (stair_x + q * .55 - .03, y1 + steps * .27, .25)], "deck_wood")


def brick_ranch(P, rnd):
    W, D_ = 15.0, 9.2
    x0, x1, y0, y1 = -W / 2, W / 2, -D_ / 2, D_ / 2
    base, top = .34, 2.95
    roof = "shingle_0"
    door = rnd.choice(RANCH_DOORS)
    P.box(x0 - .02, y0 - .02, -.1, x1 + .02, y1 + .02, base, "concrete")
    P.box(x0, y0, base, x1, y1, top, "house_brick")
    # Forward garage bay under its own lower hip
    gx0, gx1 = 3.2, x1
    gy = y0 - 1.1
    P.box(gx0, gy, -.1, gx1, y0 + .1, .05, "concrete")
    P.box(gx0, gy, .05, gx1, y0 + .1, top - .1, "house_brick")
    garage_door(P, gx0 + .55, gx1 - .55, gy, h=2.2)
    zt = hip_roof(P, x0, x1, y0, y1, top, .46, roof)
    hip_roof(P, gx0, gx1, gy, y0 + 1.6, top - .1, .46, roof, over=.35)
    # Front windows and picture window, with a covered entry
    for wx in (x0 + 1.25, x0 + 3.05):
        window(P, wx, y0, base + .75, 1.15, 1.35, -1, rnd)
    window(P, 1.1, y0, base + .6, 2.8, 1.55, -1, rnd)
    dx = -1.75
    entry_door(P, dx, y0, base, door)
    wall_lamp(P, dx + .85, y0, base + 1.7)
    P.box(dx - 1.15, y0 - 1.35, -.1, dx + 1.15, y0, base, "concrete")
    P.box(dx - 1.15, y0 - 1.65, -.1, dx + 1.15, y0 - 1.35, base * .5, "concrete")
    for q in (-1, 1):
        P.box(dx + q * .95, y0 - 1.25, base, dx + q * 1.05, y0 - 1.15, top - .15, "white")
    P.box(dx - 1.3, y0 - 1.42, top - .17, dx + 1.3, y0, top - .05, "white")
    P.hexa([(dx - 1.42, y0 - 1.55, top - .05), (dx + 1.42, y0 - 1.55, top - .05), (dx + 1.42, y0, top - .05), (dx - 1.42, y0, top - .05),
            (dx - 1.42, y0 - 1.55, top + .04), (dx + 1.42, y0 - 1.55, top + .04), (dx + 1.42, y0, top + .55), (dx - 1.42, y0, top + .55)], roof)
    # Sides, rear, sliding door, patio and service clutter
    for wy in (y0 + 2.5, y0 + 6.6):
        side_window(P, x0, wy, base + .85, 1.25, 1.2, -1, rnd)
        side_window(P, x1, wy, base + .85, 1.25, 1.2, 1, rnd)
    for wx in (x0 + 2.2, 4.8):
        window(P, wx, y1, base + .85, 1.25, 1.2, 1, rnd)
    P.box(-1.6, y1, base - .24, 1.6, y1 + .05, 2.5, "trim")
    P.box(-1.5, y1 + .05, base - .2, 1.5, y1 + .06, 2.42, "house_glass")
    P.box(-.03, y1 + .05, base - .2, .03, y1 + .08, 2.42, "trim")
    P.box(-3, y1, -.1, 3.2, y1 + 3.2, .07, "concrete")
    P.cyl(1.9, y1 + 1.7, .07, .78, .03, "dark", n=6)
    P.cyl(1.9, y1 + 1.7, .78, .81, .46, "dark", n=14)
    for a in (-.65, .65):
        P.box(1.9 + a - .2, y1 + 1.5, .07, 1.9 + a + .2, y1 + 1.9, .46, "dark")
    ac_unit(P, x1 + .75, y1 - 1.5)
    # Foundation vents, chimney, roof vents, downspouts
    for wx in (x0 + 4.5, 0.5, x1 - 3):
        P.box(wx - .22, y1, .12, wx + .22, y1 + .02, .3, "steel")
    for wy in (y0 + 4, y1 - 2):
        P.box(x0 - .02, wy - .22, .12, x0, wy + .22, .3, "steel")
    chimney(P, -.7, .25, .5, 1.4, zt + .7, base=top)
    for vx, vy in ((-3.5, -1.4), (3.2, 1.6), (-1, 2.5)):
        roof_vent(P, vx, vy, top + 1.15)
    for x_, y_ in ((x0 - .03, y0 - .1), (x1 + .05, y1 + .1), (x0 - .03, y1 + .1), (x1 + .05, gy - .1)):
        downspout(P, x_, y_, top - .15)
    # Planting beds wrapping the front and sides
    bed(P, x0 + .1, dx - 1.2, y0 - 1.05, y0 - .03, rnd, shrubs=4)
    bed(P, dx + 1.2, gx0 - .1, y0 - .9, y0 - .03, rnd, shrubs=3)
    bed(P, x0 - .9, x0 - .05, y0 + 1, y1 - 1, rnd, shrubs=3, flowers=False)
    bed(P, x1 + .05, x1 + .85, y0 + 1, y1 - 3, rnd, shrubs=2, flowers=False)
    bed(P, -6.5, -3.2, y1 + .03, y1 + .9, rnd, shrubs=3)
    drive = (gx0 + .3, gx1 - .3)
    return drive, gy, dx, y0 - 1.65, W, D_


def colonial(P, rnd):
    bw, bd, gw = 11.0, 8.2, 6.4
    total = bw + gw
    x0 = -total / 2
    x1 = x0 + bw
    gx1 = x1 + gw
    y0, y1 = -bd / 2, bd / 2
    base, f1, top = .3, 3.0, 5.7
    i = rnd.randrange(len(COLONIAL_SIDING))
    wall = f"col_siding_{i}"
    door = rnd.choice(COLONIAL_DOORS)
    shutter = "shutter_navy" if i in (0, 3, 4) else "shutter_brown"
    roof = "shingle_2"
    P.box(x0 - .03, y0 - .03, -.1, x1 + .03, y1 + .03, base, "house_brick")
    rise = gable_box(P, x0, x1, y0, y1, base, top, True, .78, wall, roof, over=.32)
    # Two rows of windows with shutters; centred door below the middle bay
    cols = [x0 + bw * q for q in (.1, .29, .5, .71, .9)]
    mid = cols[2]
    for k, wx in enumerate(cols):
        window(P, wx, y0, f1 + .55, 1.05, 1.45, -1, rnd, shutter)
        if k != 2:
            window(P, wx, y0, base + .75, 1.05, 1.5, -1, rnd, shutter)
    P.box(x0 - .02, y0 - .04, f1 - .08, x1 + .02, y0, f1 + .05, "trim")
    entry_door(P, mid, y0, base + .3, door, sidelight=False)
    P.box(mid - .85, y0 - .04, base + .3, mid - .6, y0, base + 2.45, "trim")
    P.box(mid + .6, y0 - .04, base + .3, mid + .85, y0, base + 2.45, "trim")
    P.box(mid - .6, y0 - .05, base + 2.28, mid + .6, y0 - .03, base + 2.62, "house_glass")
    # Pedimented portico on round columns, brick steps
    for q in (-1, 1):
        P.cyl(mid + q * 1.0, y0 - 1.1, base + .3, base + 2.55, .12, "trim", n=14)
        P.box(mid + q * 1.0 - .16, y0 - 1.26, base + .3, mid + q * 1.0 + .16, y0 - .94, base + .42, "trim")
        P.box(mid + q * 1.0 - .16, y0 - 1.26, base + 2.5, mid + q * 1.0 + .16, y0 - .94, base + 2.62, "trim")
    pz = base + 2.62
    P.box(mid - 1.28, y0 - 1.38, pz, mid + 1.28, y0, pz + .22, "trim")
    P.hexa([(mid - 1.4, y0 - 1.48, pz + .22), (mid + 1.4, y0 - 1.48, pz + .22), (mid + 1.4, y0 + .02, pz + .22), (mid - 1.4, y0 + .02, pz + .22),
            (mid, y0 - 1.48, pz + .92), (mid, y0 - 1.48, pz + .92), (mid, y0 + .02, pz + .92), (mid, y0 + .02, pz + .92)], "trim")
    P.hexa([(mid - 1.52, y0 - 1.55, pz + .22), (mid, y0 - 1.55, pz + 1.0), (mid, y0 + .02, pz + 1.0), (mid - 1.52, y0 + .02, pz + .22),
            (mid - 1.52, y0 - 1.55, pz + .3), (mid, y0 - 1.55, pz + 1.08), (mid, y0 + .02, pz + 1.08), (mid - 1.52, y0 + .02, pz + .3)], roof)
    P.hexa([(mid, y0 - 1.55, pz + 1.0), (mid + 1.52, y0 - 1.55, pz + .22), (mid + 1.52, y0 + .02, pz + .22), (mid, y0 + .02, pz + 1.0),
            (mid, y0 - 1.55, pz + 1.08), (mid + 1.52, y0 - 1.55, pz + .3), (mid + 1.52, y0 + .02, pz + .3), (mid, y0 + .02, pz + 1.08)], roof)
    for s, (w_, dy) in enumerate(((1.3, 1.5), (1.05, 1.15))):
        P.box(mid - w_ - .25, y0 - dy - (1 - s) * .35, -.05, mid + w_ + .25, y0, base + .3 - (1 - s) * .3, "house_brick")
    for q in (-1, 1):
        wall_lamp(P, mid + q * .75, y0, base + 1.7) if False else None
    # Attached garage with its own gable
    gy0, gy1 = y0 + .3, y1 - .3
    P.box(x1, gy0, -.1, gx1, gy1, .05, "concrete")
    gable_box(P, x1, gx1, gy0, gy1, .05, 2.85, True, .62, wall, roof, over=.28)
    garage_door(P, x1 + .6, gx1 - .6, gy0, h=2.2)
    # Exterior brick chimney up the far gable end
    ridge = top + rise
    chimney(P, x0 - .78, x0, -.65, .65, ridge + .75)
    # Sides and rear
    side_window(P, x0, y0 + 1.5, f1 + .55, 1, 1.35, -1, rnd)
    side_window(P, x0, y1 - 1.5, f1 + .55, 1, 1.35, -1, rnd)
    side_window(P, x1, y1 - 1.5, f1 + .55, 1, 1.35, 1, rnd)
    for wx in (x0 + bw * .12, mid, x0 + bw * .88):
        window(P, wx, y1, f1 + .55, 1.05, 1.4, 1, rnd)
    window(P, x0 + bw * .12, y1, base + .85, 1.05, 1.35, 1, rnd)
    window(P, x0 + bw * .88, y1, base + .85, 1.05, 1.35, 1, rnd)
    P.box(mid - 1.1, y1, base + .3, mid + 1.1, y1 + .05, base + 2.4, "trim")
    P.box(mid - 1, y1 + .05, base + .33, mid + 1, y1 + .06, base + 2.32, "house_glass")
    deck(P, mid - 3.1, mid + 3.1, y1, y1 + 3.1, base + .3, mid, rnd)
    ac_unit(P, x1 + 2.2, gy1 + .75)
    P.box(x1 + .45, gy1 - .02, .05, x1 + 1.35, gy1, 2.1, "door")
    P.box(x0 - .02, y1 - 3.5, 1.1, x0, y1 - 3.05, 1.65, "steel")
    for x_, y_ in ((x0 - .03, y0 - .05), (x1 - .05, y0 - .05), (x0 - .03, y1 + .05), (x1 - .05, y1 + .05), (gx1 + .03, gy0 - .05), (gx1 + .03, gy1 + .05)):
        downspout(P, x_, y_, f1 + 2.5 if x_ < x1 else 2.65)
    bed(P, x0 + .1, mid - 1.9, y0 - 1.0, y0 - .03, rnd, shrubs=5)
    bed(P, mid + 1.9, x1 - .1, y0 - 1.0, y0 - .03, rnd, shrubs=4)
    bed(P, gx1 + .08, gx1 + .95, gy0 + .2, gy1 - .2, rnd, shrubs=2, flowers=False)
    bed(P, x0 - 1.5, x0 - .85, y0 + .3, y1 - .3, rnd, shrubs=2, flowers=False)
    drive = (x1 + .35, gx1 - .35)
    return drive, gy0, mid, y0 - 1.85, total, bd


def split_level(P, rnd):
    uw, ud, lw, ld = 7.6, 8.8, 8.4, 8.0
    total = uw + lw
    x0 = -total / 2
    x1 = x0 + uw
    x2 = x1 + lw
    y0, y1 = -ud / 2, ud / 2
    ly0, ly1 = -ld / 2 + .2, ld / 2 + .2
    i = rnd.randrange(len(SPLIT_SIDING))
    wall = f"spl_siding_{i}"
    roof = "shingle_1"
    door = "door_mustard" if rnd.random() < .7 else rnd.choice(RANCH_DOORS)
    zm, ztop = 2.55, 5.25
    # Two-storey wing: brick below with the garage, siding above, gable to the street
    P.box(x0 - .02, y0 - .02, -.1, x1 + .02, y1 + .02, .06, "concrete")
    P.box(x0, y0, .06, x1, y1, zm, "house_brick")
    rise = gable_box(P, x0 - .08, x1 + .08, y0 - .08, y1 + .08, zm, ztop, False, .5, wall, roof, over=.42)
    P.box(x0 - .1, y0 - .1, zm - .04, x1 + .1, y1 + .1, zm + .03, "trim")
    garage_door(P, x0 + .75, x0 + 3.85, y0, h=2.15)
    for wx in (x0 + 2.2, x0 + 5.3):
        window(P, wx, y0 - .08, zm + .75, 1.1, 1.3, -1, rnd, "shutter_brown")
    # Lower wing on a raised floor, entered up concrete steps with metal rails
    floor = 1.05
    lt = floor + 2.55
    P.box(x1, ly0, -.1, x2, ly1, .06, "concrete")
    P.box(x1, ly0, .06, x2, ly1, lt, "house_brick")
    gable_box(P, x1, x2, ly0, ly1, lt, lt, True, .46, "house_brick", roof, over=.42)
    dx = x1 + 1.35
    entry_door(P, dx, ly0, floor, door, sidelight=True)
    wall_lamp(P, dx + 1.0, ly0, floor + 1.7)
    window(P, x1 + 5.2, ly0, floor + .55, 3.1, 1.55, -1, rnd)
    P.box(dx - .9, ly0 - 1.1, -.1, dx + .9, ly0, floor, "concrete")
    st = int(floor / .19)
    for s in range(st):
        z = floor - (s + 1) * floor / st
        yy = ly0 - 1.1 - (s + 1) * .28
        P.box(dx - .7, yy, -.1, dx + .7, yy + .28, z + .001, "concrete")
    for q in (-1, 1):
        rx = dx + q * .72
        run = ly0 - 1.1 - st * .28
        tube(P, [(rx, run + .1, .9), (rx, ly0 - 1.1, floor + .9), (rx, ly0 - .05, floor + .9)], .018, "dark", n=6)
        for t in (0, .33, .66, 1):
            yy = run + .1 + (ly0 - 1.1 - run - .1) * t
            zb = floor * t
            P.box(rx - .012, yy - .012, zb, rx + .012, yy + .012, zb + .9, "dark")
    # Exterior chimney on the lower wing's end, plus sides and rear
    chimney(P, x2, x2 + .95, -1.2, .1, lt + 2.6)
    side_window(P, x2, ly1 - 1.3, floor + .85, 1.25, 1.1, 1, rnd)
    side_window(P, x0, -1, zm + .85, 1.05, 1.15, -1, rnd)
    side_window(P, x0, 2.2, zm + .85, 1.05, 1.15, -1, rnd)
    side_window(P, x0, 0, .95, 1.1, .85, -1, rnd)
    window(P, x0 + 2.2, y1 + .08, zm + .8, 1.1, 1.3, 1, rnd)
    P.box(x0 + 3.6, y1 + .08, zm + .1, x0 + 5.8, y1 + .13, zm + 2.25, "trim")
    P.box(x0 + 3.7, y1 + .13, zm + .13, x0 + 5.7, y1 + .14, zm + 2.2, "house_glass")
    window(P, x0 + 2, y1, .85, 1.1, .85, 1, rnd)
    P.box(x0 + 3.9, y1, .08, x0 + 5.7, y1 + .05, 2.2, "house_glass")
    window(P, x1 + 2.6, ly1, floor + .85, 1.25, 1.1, 1, rnd)
    window(P, x1 + 6, ly1, floor + .85, 1.25, 1.1, 1, rnd)
    deck(P, x0 + 2.6, x0 + 7.2, y1, y1 + 2.9, zm + .1, x0 + 6.2, rnd)
    P.box(x0 + 2.2, y1, -.1, x0 + 7.6, y1 + 3.3, .07, "concrete")
    ac_unit(P, x1 + 3.6, ly1 + .75)
    ac_unit(P, x1 + 5, ly1 + .75)
    P.box(x2 - .02, ly1 - 3, 1.15, x2, ly1 - 2.55, 1.7, "steel")
    for vx, vy in ((x0 + 2.4, 0), (x0 + 5, -1.4), (x1 + 2.5, -.6), (x1 + 5, .9)):
        roof_vent(P, vx, vy, (ztop + 1.55) if vx < x1 else (lt + .95))
    for x_, y_ in ((x0 - .12, y0 - .12), (x1 + .12, y1 + .12), (x2 + .03, ly0 - .05), (x1 + .1, ly0 - .05)):
        downspout(P, x_, y_, lt - .1 if x_ > x1 - .2 else ztop - .1)
    bed(P, x0 + 3.95, dx - 1.0, y0 - .85, y0 - .03, rnd, shrubs=2)
    bed(P, dx + 1.0, x2 - .1, ly0 - 1, ly0 - .03, rnd, shrubs=5)
    bed(P, x2 + .08, x2 + .9, ly0 + .2, -1.4, rnd, shrubs=2, flowers=False)
    drive = (x0 + .55, x0 + 4.05)
    return drive, y0, dx, ly0 - 1.1 - st * .28, total, ud


def build_house(name, c, x, y, yaw, seed):
    rnd = random.Random(seed)
    H_ = H(name, c, x, y, yaw)
    kind = KIND_ORDER[seed % len(KIND_ORDER)]
    drive, gy, dx, stoop, W, D_ = {"ranch": brick_ranch, "colonial": colonial, "split": split_level}[kind](H_.P, rnd)
    if rnd.random() < .5:      # mirror half of them so the street isn't a row of clones
        H_.P.v = [(-a, b, z) for a, b, z in H_.P.v]
        H_.P.f = [tuple(reversed(q)) for q in H_.P.f]
        drive = (-drive[1], -drive[0])
        dx = -dx
    o = H_.done()
    soft = {i for i, m in enumerate(o.data.materials) if m.name == "GS_hedge"}
    for pg in o.data.polygons:
        pg.use_smooth = pg.material_index in soft
    wobble_mesh(o, .01, .7)
    o["house_type"] = kind
    return o, drive, gy, dx, stoop, W, D_, False


KIND_ORDER = ["ranch", "colonial", "split"]
