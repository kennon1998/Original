"""Poly Haven PBR materials (CC0), real irregular block geometry on the walls, natural plant colour and slight wobble.
Run after build_structure.py and build_interior.py. Textures come from the imported Poly Haven materials."""
from mathutils import noise as mnoise, Vector as V_


def maps(src):
    """Diffuse, roughness and height images from an imported Poly Haven material (or its saved images)."""
    out = {}
    for suffix, key in (("Diffuse", "diff"), ("Rough", "rough"), ("Displacement", "disp")):
        out[key] = bpy.data.images.get(f"{src}_{suffix}")
        if out[key] is None:
            raise KeyError(f"{src}_{suffix}")
    return out


def tex(g, img, vec):
    n = g.t.nodes.new("ShaderNodeTexImage")
    n.image = img
    n.extension = "REPEAT"
    g.l(vec, n.inputs["Vector"])
    return n.outputs[0]


def tiled(g, m, u, v, size, angle_break=True):
    """Samples a texture at true size; a second, offset sample blended by noise hides repeats."""
    a = g.vec(g.math("DIVIDE", u, size), g.math("DIVIDE", v, size))
    b = g.vec(g.math("ADD", g.math("DIVIDE", v, size * 1.37), .37), g.math("ADD", g.math("DIVIDE", u, size * 1.37), .61))
    mask = g.rng(g.noise(g.vec(u, v), .35, 3, .5), .44, .56)
    d = g.mix(mask, tex(g, m["diff"], a), tex(g, m["diff"], b))
    r = g.mix(mask, tex(g, m["rough"], a), tex(g, m["rough"], b))
    h = g.mix(mask, tex(g, m["disp"], a), tex(g, m["disp"], b))
    return d, r, h


def gray(g, col):
    n = g.t.nodes.new("ShaderNodeRGBToBW")
    g.l(col, n.inputs[0])
    return n.outputs[0]


def road_material(key, primary, secondary, s1, s2, tint):
    g = G(key)
    a = maps(primary)
    b = maps(secondary)
    d1, r1, h1 = tiled(g, a, g.x, g.y, s1)
    d2, r2, h2 = tiled(g, b, g.x, g.y, s2)
    mask = g.rng(g.noise(g.pos, .09, 5, .55), .42, .58)
    col = g.mix(mask, d1, d2)
    # Neutralise the warm scan colour slightly and vary it across the lot
    col = g.mix(.5, col, g.mix(.0, gray(g, col), gray(g, col)))
    stain = g.rng(g.noise(g.pos, .35, 6, .6), .42, .7, 0, .55)
    mul = g.t.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1
    ins = [s for s in mul.inputs if s.type == "RGBA"]
    g.l(col, ins[0])
    ins[1].default_value = tint
    out = next(s for s in mul.outputs if s.type == "RGBA")
    g.set(g.mix(stain, out, (.012, .011, .01, 1)), g.mix(mask, r1, r2), 0)
    g.bump(g.mix(mask, h1, h2), .9, .03)
    g.p.inputs["Specular IOR Level"].default_value = .32


def concrete_material(key="concrete"):
    g = G(key)
    m = maps("concrete_floor_worn_02")
    d, r, h = tiled(g, m, g.x, g.y, 2.0)
    jc, jf = g.brick(g.pos, 2.4, 2.4, .012, (1, 1, 1, 1), (1, 1, 1, 1), (0, 0, 0, 1), offset=0, smooth=.1)
    st = g.rng(g.noise(g.pos, .7, 6, .6), .44, .7, 0, .55)
    col = g.mix(st, d, (.1, .09, .075, 1))
    g.set(g.mix(jf, col, (.025, .025, .025, 1)), r, 0)
    g.bump(g.math("ADD", gray(g, h), g.math("MULTIPLY", g.math("SUBTRACT", 1, jf), 1.0)), .75, .018)


def wall_material(key, paint_zones, base, grime=.8):
    """Painted block: Poly Haven concrete grain under the paint, colour by height bands, streaks and peeling."""
    g = G(key)
    m = maps("concrete_wall_007")
    su = g.math("ADD", g.x, g.y)
    d, r, h = tiled(g, m, su, g.z, 2.16)
    grain = g.rng(gray(g, d), .05, .55, .62, 1.12)
    col = base
    for z0, z1, c_ in paint_zones:
        band = g.math("MULTIPLY", g.math("GREATER_THAN", g.z, z0), g.math("LESS_THAN", g.z, z1))
        col = g.mix(band, col, c_)
    mul = g.t.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1
    ins = [s for s in mul.inputs if s.type == "RGBA"]
    g._in(ins[0], col)
    gv = g.vec(grain, grain, grain)
    g.l(gv, ins[1])
    shaded = next(s for s in mul.outputs if s.type == "RGBA")
    st = g.noise(g.vec(g.math("MULTIPLY", su, 4), g.math("MULTIPLY", g.z, .35)), 1.0, 8, .6)
    streak = g.rng(st, .5, .72, 0, .6 * grime)
    ground = g.rng(g.z, .15, 1.2, .6 * grime, 0)
    patch = g.rng(g.noise(g.vec(su, g.z), 1.1, 6, .6), .5, .74, 0, .45 * grime)
    dirt = g.math("MINIMUM", g.math("ADD", g.math("ADD", streak, ground), patch), .85)
    painted = g.mix(dirt, shaded, (.06, .05, .035, 1))
    peel = g.rng(g.noise(g.vec(su, g.z), 3.2, 8, .68), .685, .71)
    final = g.mix(peel, painted, d)
    g.set(final, g.rng(gray(g, r), 0, 1, .6, .95), 0)
    g.bump(g.math("ADD", gray(g, h), g.math("MULTIPLY", peel, -.5)), .55, .01)
    return g.m


def mortar_material(key, col):
    g = G(key)
    n = g.noise(g.pos, 40, 4)
    g.set(g.mix(g.rng(n, .35, .7), shade(col, .5), shade(col, .85)), .95, 0)


def floor_material():
    g = G("tile")
    m = maps("interior_tiles")
    d, r, h = tiled(g, m, g.x, g.y, 1.9)
    # Single tile sample keeps the grout grid continuous, so skip the anti-repeat offset here
    a = g.vec(g.math("DIVIDE", g.x, 1.9), g.math("DIVIDE", g.y, 1.9))
    d0, r0, h0 = tex(g, m["diff"], a), tex(g, m["rough"], a), tex(g, m["disp"], a)
    sc = g.rng(g.noise(g.pos, 1.1, 7, .65), .44, .68, 0, .6)
    traffic = g.rng(g.noise(g.vec(g.x, g.math("MULTIPLY", g.y, .3)), .5, 4), .46, .62, 0, .25)
    col = g.mix(g.math("MINIMUM", g.math("ADD", sc, traffic), .75), d0, (.11, .085, .05, 1))
    g.set(col, g.rng(gray(g, r0), 0, 1, .22, .7), 0)
    g.bump(gray(g, h0), .7, .006)


def ceiling_material():
    g = G("ceiling_tile")
    m = maps("grey_plaster_03")
    b = (.62, .6, .55, 1)
    bc, bf = g.brick(g.vec(g.x, g.y), 1.2, .6, .012, b, shade(b, .95), (.18, .18, .17, 1), offset=0, smooth=0)
    d, r, h = tiled(g, m, g.x, g.y, 1.0)
    sta = g.rng(g.noise(g.pos, 1.0, 6), .5, .74, 0, .55)
    g.set(g.mix(sta, g.mix(.35, bc, d), (.28, .22, .13, 1)), .92, 0)
    g.bump(g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", 1, bf), .8), g.math("MULTIPLY", gray(g, h), .25)), .5, .006)


def plant_materials():
    """Natural mid greens with dry straw, matching the site sheet. Leaves transmit light."""
    def two_sided(g, translucent_col, amount):
        tr = g.t.nodes.new("ShaderNodeBsdfTranslucent")
        g._in(tr.inputs[0], translucent_col)
        mx = g.t.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = amount
        g.l(g.p.outputs[0], mx.inputs[1])
        g.l(tr.outputs[0], mx.inputs[2])
        g.l(mx.outputs[0], g.out.inputs[0])
        g.m.use_backface_culling = False

    g = G("leaf")
    n = g.noise(g.pos, .9, 5)
    fine = g.noise(g.pos, 14, 3)
    c = g.mix(g.rng(n, .36, .66), (.1, .2, .025, 1), (.3, .38, .06, 1))
    c = g.mix(g.rng(fine, .55, .74, 0, .55), c, (.42, .42, .08, 1))
    g.set(c, .5, 0)
    two_sided(g, g.mix(g.rng(n, .36, .66), (.2, .36, .03, 1), (.46, .55, .08, 1)), .32)

    g = G("blade")
    n = g.noise(g.pos, .5, 5)
    fine = g.noise(g.pos, 7, 3)
    c = g.mix(g.rng(n, .4, .6), (.16, .3, .05, 1), (.42, .42, .14, 1))
    c = g.mix(g.rng(fine, .5, .72, 0, .4), c, (.26, .38, .08, 1))
    g.set(g.mix(g.rng(g.z, .0, .3, .5, 0), c, (.05, .09, .02, 1)), .55, 0)
    two_sided(g, c, .25)

    g = G("straw")
    n = g.noise(g.pos, 3, 4)
    c = g.mix(g.rng(n, .35, .65), (.55, .44, .22, 1), (.78, .67, .42, 1))
    g.set(c, .7, 0)
    two_sided(g, c, .2)

    g = G("weed_leaf")
    n = g.noise(g.pos, 2, 4)
    c = g.mix(g.rng(n, .35, .65), (.1, .24, .05, 1), (.26, .4, .09, 1))
    g.set(c, .45, 0)
    two_sided(g, c, .25)

    g = G("terrain")
    m = maps("forrest_ground_01")
    d, r, h = tiled(g, m, g.x, g.y, 2.0)
    big = g.noise(g.pos, .2, 5)
    # Lift the forest soil toward dry grassland so it reads as a roadside verge
    soil = g.t.nodes.new("ShaderNodeMix")
    soil.data_type = "RGBA"
    soil.blend_type = "MULTIPLY"
    soil.inputs[0].default_value = 1
    ins = [s for s in soil.inputs if s.type == "RGBA"]
    g.l(d, ins[0])
    ins[1].default_value = (.42, .42, .36, 1)
    dark = next(s for s in soil.outputs if s.type == "RGBA")
    col = g.mix(g.rng(big, .42, .62, .05, .32), dark, (.045, .075, .02, 1))
    la = g.t.nodes.new("ShaderNodeAttribute")
    la.attribute_name = "lawn"
    lawn_c = g.mix(g.rng(g.noise(g.pos, .5, 6, .62), .34, .68), (.055, .105, .022, 1), (.09, .15, .03, 1))
    lawn_c = g.mix(g.rng(g.noise(g.pos, 22, 3), .42, .62, 0, .35), lawn_c, (.035, .07, .014, 1))
    col = g.mix(la.outputs["Fac"], col, lawn_c)
    g.set(col, r, 0)
    g.bump(h, .9, .05)

    g = G("bark")
    fine = g.noise(g.vec(g.math("MULTIPLY", g.math("ADD", g.x, g.y), 22), g.math("MULTIPLY", g.z, 2.2)), 1, 8, .65)
    g.set(g.mix(g.rng(fine, .32, .68), (.05, .04, .03, 1), (.24, .2, .15, 1)), .92, 0)
    g.bump(fine, 1.0, .03)


def block_surface(name, collection, material, faces, seed, mids=2):
    """Builds every concrete block as real geometry on each wall face: uneven faces, chipped corners, wandering joints.
    faces: list of (origin, along, normal, s0, s1, z0, z1, openings) with openings as (s0, s1, z0, z1)."""
    rnd = random.Random(seed)
    v, f = [], []
    L, H = .4, .2
    for origin, along, normal, s0, s1, z0, z1, ops in faces:
        org, a_, n_ = V_(origin), V_(along), V_(normal)
        row = 0
        z = z0
        while z < z1 - .01:
            top = min(z + H, z1)
            s = s0 - (L / 2 if row % 2 else 0)
            while s < s1 - .01:
                b0, b1 = max(s, s0), min(s + L, s1)
                keep = True
                bz0, bz1 = z, top
                for o0, o1, oz0, oz1 in ops:
                    if b1 > o0 and b0 < o1 and bz1 > oz0 and bz0 < oz1:
                        c = (b0 + b1) / 2
                        cz = (bz0 + bz1) / 2
                        if o0 <= c <= o1 and oz0 <= cz <= oz1:
                            keep = False
                            break
                        if c < o0:
                            b1 = o0
                        elif c > o1:
                            b0 = o1
                        elif cz < oz0:
                            bz1 = oz0
                        else:
                            bz0 = oz1
                if keep and b1 - b0 > .03 and bz1 - bz0 > .03:
                    # A block: rim sits at the mortar plane, the face stands proud and uneven
                    j = rnd.uniform(.004, .011)
                    us = [b0 - .0025, b0 + j + rnd.uniform(0, .004)]
                    us += [b0 + (b1 - b0) * (k + 1) / (mids + 1) for k in range(mids)]
                    us += [b1 - j - rnd.uniform(0, .004), b1 + .0025]
                    j2 = rnd.uniform(.004, .01)
                    zs_ = [bz0 - .0025, bz0 + j2 + rnd.uniform(0, .003)]
                    zs_ += [bz0 + (bz1 - bz0) * .5]
                    zs_ += [bz1 - j2 - rnd.uniform(0, .003), bz1 + .0025]
                    proud = rnd.uniform(.009, .017)
                    tu, tz = rnd.uniform(-.008, .008), rnd.uniform(-.012, .012)
                    chip = [rnd.random() < (.26 if z < .9 else .09) for _ in range(4)]
                    st = len(v)
                    nu, nz = len(us), len(zs_)
                    for iz, zz in enumerate(zs_):
                        for iu, uu in enumerate(us):
                            rim = iu in (0, nu - 1) or iz in (0, nz - 1)
                            if rim:
                                dep = 0.0
                            else:
                                fu = (uu - b0) / (b1 - b0) - .5
                                fz = (zz - bz0) / (bz1 - bz0) - .5
                                n1 = mnoise.noise((uu * 9, zz * 9, seed)) * .007
                                n2 = mnoise.noise((uu * 37, zz * 37, seed + 3)) * .0035
                                dep = proud + tu * fu + tz * fz + n1 + n2
                                corner = (iu <= 1 and iz <= 1, iu >= nu - 2 and iz <= 1, iu <= 1 and iz >= nz - 2, iu >= nu - 2 and iz >= nz - 2)
                                if any(c_ and q for c_, q in zip(chip, corner)):
                                    dep *= rnd.uniform(.05, .4)
                            p = org + a_ * uu + V_((0, 0, zz)) + n_ * (dep + .005)
                            v.append(tuple(p))
                    flip = a_.cross(V_((0, 0, 1))).dot(n_) < 0
                    for iz in range(nz - 1):
                        for iu in range(nu - 1):
                            q = st + iz * nu + iu
                            fc = (q, q + 1, q + nu + 1, q + nu)
                            f.append(fc[::-1] if flip else fc)
                s += L
            z = top
            row += 1
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(material)
    me.update()
    o = bpy.data.objects.new(name, me)
    collection.objects.link(o)
    return o, len(f)


def build_block_walls():
    c = coll("GS_Store_Shell")
    for nm in ("Block_Walls_Exterior", "Block_Walls_Interior"):
        o = bpy.data.objects.get(nm)
        if o:
            d = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(d)
    gx, HEAD, SILL, DH = HW - GLASS_INSET, 3.3, .6, 2.3
    rd = HW - 2.5
    pd = HW - 4.3
    yp = D - T - STOCK
    front = [(-gx, -1.1, SILL, HEAD), (1.1, gx, SILL, HEAD), (-1.1, 1.1, F, HEAD)]
    ext_mat = wall_material("block_ext", [(TOP - .95, TOP - .2, srgb_paint("#8f2a20")), (TOP - 1.15, TOP - 1.02, srgb_paint("#2a6f6b"))], srgb_paint("#d4c4a0"))
    int_mat = wall_material("block_int", [(2.95, 3.45, srgb_paint("#8f2a20")), (2.75, 2.87, srgb_paint("#2a6f6b"))], srgb_paint("#dccdad"), grime=.55)
    ext = [
        ((0, 0, 0), (1, 0, 0), (0, -1, 0), -HW, HW, F, TOP, front),
        ((0, D, 0), (1, 0, 0), (0, 1, 0), -HW, HW, F, TOP, [(rd, rd + 1, F, DH)]),
        ((HW, 0, 0), (0, 1, 0), (1, 0, 0), 0, D, F, TOP, []),
        ((-HW, 0, 0), (0, 1, 0), (-1, 0, 0), 0, D, F, TOP, []),
    ]
    ie = HW - T
    inner = [
        ((0, T, 0), (1, 0, 0), (0, 1, 0), -ie, ie, FLOOR_Z, CEIL, front),
        ((0, yp, 0), (1, 0, 0), (0, -1, 0), -ie, ie, FLOOR_Z, CEIL, [(pd, pd + 1, F, DH)]),
        ((0, yp + .15, 0), (1, 0, 0), (0, 1, 0), -ie, ie, FLOOR_Z, CEIL, [(pd, pd + 1, F, DH)]),
        ((0, D - T, 0), (1, 0, 0), (0, -1, 0), -ie, ie, FLOOR_Z, CEIL, [(rd, rd + 1, F, DH)]),
        ((ie, 0, 0), (0, 1, 0), (-1, 0, 0), T, D - T, FLOOR_Z, CEIL, []),
        ((-ie, 0, 0), (0, 1, 0), (1, 0, 0), T, D - T, FLOOR_Z, CEIL, []),
    ]
    _, a = block_surface("Block_Walls_Exterior", c, ext_mat, ext, 41, mids=2)
    _, b = block_surface("Block_Walls_Interior", c, int_mat, inner, 77, mids=1)
    mortar_material("block", (.55, .47, .32, 1))
    return a, b


def srgb_paint(hexs):
    h = hexs.lstrip("#")
    out = []
    for k in (0, 2, 4):
        q = int(h[k:k + 2], 16) / 255
        out.append(q / 12.92 if q <= .04045 else ((q + .055) / 1.055) ** 2.4)
    return (*out, 1)


def wobble(names, amp=.008, freq=.6):
    """Takes the machine-perfect edge off hard parts: shared positions move together, so nothing tears."""
    for nm in names:
        o = bpy.data.objects.get(nm)
        if not o or o.type != "MESH":
            continue
        mw = o.matrix_world
        for vt in o.data.vertices:
            w = mw @ vt.co
            vt.co.x += mnoise.noise((w.x * freq, w.y * freq, w.z * freq + 11)) * amp
            vt.co.y += mnoise.noise((w.x * freq, w.y * freq, w.z * freq + 37)) * amp
            vt.co.z += mnoise.noise((w.x * freq, w.y * freq, w.z * freq + 71)) * amp
        o.data.update()


def apply_lighting():
    s = bpy.context.scene
    s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = .1
    w = s.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.get("Preview_Sun")
    if sun:
        sun.data.energy = 1.2
        sun.data.angle = math.radians(18)
        sun.data.color = (1, .95, .88)


def apply_materials():
    road_material("asphalt", "road_damaged_2", "asphalt_02", 2.2, 3.0, (.62, .6, .57, 1))
    road_material("road", "asphalt_02", "road_damaged_2", 3.0, 2.2, (.5, .49, .47, 1))
    road_material("patch_asphalt", "asphalt_02", "asphalt_02", 3.0, 3.0, (.28, .27, .26, 1))
    concrete_material()
    floor_material()
    ceiling_material()
    plant_materials()
