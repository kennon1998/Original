"""Gas pump, trash can, checkout counter and marketing signs from the design sheets in original Design/refernce images.
Faces use one atlas cropped from those sheets. Run after build_products.py (needs Proto, Merge, add_face, _resize)."""
import numpy as np

SHEETS = {
    "pump": "ChatGPT Image Nov 2, 2026, 06_19_07 AM.png",
    "trash": "ChatGPT Image Nov 2, 2026, 06_23_00 AM.png",
    "counter": "counter reference",
    "brand": "gasstastion branding",
    "sign": "marketing gas price sign",
    "tk_oops": r"..\\scratch tickets\\exec-46744cf1-7c16-455c-ab1c-d028ea44f4b5.png",
    "tk_teeth": r"..\\scratch tickets\\exec-3e018bd1-0b91-43e9-8a11-61eab84c72a7.png",
    "tk_maybe": r"..\\scratch tickets\\exec-a6b943ef-a757-4a6f-9966-03c1a31b88c4.png",
    "tk_luck": r"..\\scratch tickets\\exec-aacf17d5-619b-42c6-bcba-8ba1324f072a.png",
}
# name: sheet, x0, y0, x1, y1 (top-left pixels), atlas width, atlas height
CROPS = {
    "sign_fuel": ("brand", 66, 21, 755, 143, 1024, 186), "sign_coffee": ("brand", 818, 21, 1506, 143, 1024, 186),
    "sign_drinks": ("brand", 66, 164, 755, 288, 1024, 186), "sign_snacks": ("brand", 818, 164, 1506, 288, 1024, 186),
    "sign_food": ("brand", 66, 308, 755, 431, 1024, 186), "sign_ice": ("brand", 818, 308, 1506, 431, 1024, 186),
    "sign_grocery": ("brand", 66, 452, 755, 575, 1024, 186), "sign_go": ("brand", 818, 452, 1506, 575, 1024, 186),
    "price": ("sign", 265, 114, 1040, 921, 1024, 1066),
    "pump_control": ("pump", 893, 556, 1238, 1002, 720, 930),
    "pump_lower": ("pump", 89, 335, 234, 461, 500, 434),
    "pump_door": ("pump", 1304, 195, 1441, 455, 500, 950),
    "pump_head": ("pump", 57, 83, 267, 122, 800, 150),
    "pump_side": ("pump", 742, 130, 788, 462, 170, 900),
    "trash_body": ("trash", 682, 158, 856, 440, 620, 1000),
    "trash_lid": ("trash", 1276, 554, 1490, 746, 500, 450),
    "trash_rim": ("trash", 672, 104, 864, 146, 620, 130),
    "card_oops": ("tk_oops", 0, 0, 1024, 1536, 320, 480),
    "card_teeth": ("tk_teeth", 0, 0, 1024, 1536, 320, 480),
    "card_maybe": ("tk_maybe", 0, 0, 1024, 1536, 320, 480),
    "card_luck": ("tk_luck", 0, 0, 1024, 1536, 320, 480),
}
PROP = {}
ATLAS_S = 4096


def compose_prop_atlas(project_root, path):
    loaded = {}
    folder = os.path.join(project_root, "original Design", "refernce images")
    for key, fn in SHEETS.items():
        im = bpy.data.images.load(os.path.join(folder, fn), check_existing=False)
        w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        loaded[key] = px.reshape(h, w, 4)[::-1][..., :3].copy()   # row 0 is the top of the picture
        bpy.data.images.remove(im)
    atlas = np.full((ATLAS_S, ATLAS_S, 4), .5, dtype=np.float32)
    atlas[..., 3] = 1
    pad = 8
    x, y, row = pad, pad, 0
    PROP.clear()
    for name, (sheet, x0, y0, x1, y1, tw, th) in sorted(CROPS.items(), key=lambda kv: -kv[1][6]):
        if x + tw + pad > ATLAS_S:
            x, y, row = pad, y + row + pad, 0
        res = _resize(loaded[sheet][y0:y1, x0:x1][::-1], th, tw)    # flipped: row 0 is the crop's bottom, matching UVs
        atlas[y:y + th, x:x + tw, :3] = res
        # Repeat the edge into the padding so mipmaps never pick up a neighbour
        atlas[y - 4:y, x:x + tw, :3] = res[:1]
        atlas[y + th:y + th + 4, x:x + tw, :3] = res[-1:]
        atlas[y:y + th, x - 4:x, :3] = res[:, :1]
        atlas[y:y + th, x + tw:x + tw + 4, :3] = res[:, -1:]
        PROP[name] = (x / ATLAS_S, y / ATLAS_S, (x + tw) / ATLAS_S, (y + th) / ATLAS_S)
        x += tw + pad
        row = max(row, th)
    out = bpy.data.images.get("GS_PropAtlas") or bpy.data.images.new("GS_PropAtlas", ATLAS_S, ATLAS_S, alpha=False)
    out.pixels.foreach_set(atlas.ravel())
    out.filepath_raw = path
    out.file_format = "PNG"
    out.save()
    return out


def props_materials(atlas_img):
    g = G("props")
    t = g.t.nodes.new("ShaderNodeTexImage")
    t.image = atlas_img
    g.l(t.outputs[0], g.p.inputs["Base Color"])
    g.set(None, .55, 0)
    for key, hx, r_ in (("counter_red", "#6f1e1c", .45), ("counter_top", "#d6c8ac", .3), ("slate", "#3f4a55", .55), ("pump_steel", "#6d6a64", .5)):
        g = G(key)
        c_ = srgb_paint(hx)
        n = g.noise(g.pos, 6, 6, .6)
        g.set(g.mix(g.rng(n, .35, .7, 0, .35), c_, shade(c_, .62)), r_, 0)
        g.m.diffuse_color = c_


def rm(*names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            d = o.data
            bpy.data.objects.remove(o)
            if d is not None and d.users == 0:
                bpy.data.meshes.remove(d)


def face(M, pts, name, us=(0, 1), vs=(0, 1)):
    """pts run bottom-left, bottom-right, top-right, top-left as seen from outside."""
    u0, v0, u1, v1 = PROP[name]
    a, b = u0 + (u1 - u0) * us[0], u0 + (u1 - u0) * us[1]
    c_, e = v0 + (v1 - v0) * vs[0], v0 + (v1 - v0) * vs[1]
    Q = Proto()
    add_face(Q, list(pts), [(a, c_), (b, c_), (b, e), (a, e)])
    M.add(Q, (0, 0, 0), 0)


def catmull(pts, per=5):
    out = []
    P_ = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = (Vector(q) for q in P_[i - 1:i + 3])
        for k in range(per):
            t = k / per
            out.append(tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    out.append(pts[-1])
    return out


def gas_pump(name, c, M, x, y, yaw, z0=.15):
    h = H(name, c, x, y, yaw)
    P = h.P
    ca, sa = math.cos(yaw), math.sin(yaw)
    xf = lambda a, b, z: (x + ca * a - sa * b, y + sa * a + ca * b, z + z0)
    # Base plate with corner bolts, frame uprights, closed core, red head
    P.box(-.6, -.34, 0, .6, .34, .11, "pump_steel")
    for bx, by in ((-.52, -.27), (.52, -.27), (-.52, .27), (.52, .27), (0, -.27), (0, .27)):
        P.cyl(bx, by, .11, .135, .022, "steel", n=8)
    for s in (-1, 1):
        a, b = sorted((s * .37, s * .46))
        P.box(a, -.2, .11, b, .2, 1.97, "pump_steel")
    P.box(-.37, -.18, .11, .37, .18, 1.66, "dark")
    P.box(-.54, -.285, 1.95, .54, .285, 1.98, "pump_steel")
    P.box(-.52, -.27, 1.98, .52, .27, 2.23, "red")
    P.box(-.53, -.28, 2.22, .53, .28, 2.245, "pump_steel")
    # Hoses loop out from under the head and back up to the nozzle in its holster
    for s in (-1, 1):
        tube(P, [(s * .46, 0, 1.92), (s * .55, 0, 1.92)], .026, "steel", n=8)
        pts = [(s * .54, 0, 1.91), (s * .62, -.01, 1.72), (s * .72, -.03, 1.2), (s * .78, -.05, .72), (s * .76, -.06, .4), (s * .64, -.05, .3), (s * .53, -.03, .46), (s * .51, 0, .84)]
        tube(P, catmull(pts), .017, "rubber", n=8)
        a, b = sorted((s * .46, s * .55))
        P.box(a, -.075, .94, b, .075, 1.42, "dark")
        a, b = sorted((s * .5, s * .585))
        P.box(a, -.036, .82, b, .036, 1.2, "red")
        P.box(a, -.042, 1.2, b + (.018 if s > 0 else -.018), .042, 1.36, "red")
        tube(P, [(s * .52, 0, 1.36), (s * .5, 0, 1.42)], .012, "steel", n=6)
        tube(P, [(s * .51, 0, .84), (s * .51, 0, .78)], .022, "steel", n=8)
    P.v = [(a, b, z + z0) for a, b, z in P.v]
    o = h.done()
    bev(o, .004, 1)
    # Printed faces from the sheet
    yf, yr = -.186, .186
    face(M, [xf(-.37, yf, .13), xf(.37, yf, .13), xf(.37, yf, .83), xf(-.37, yf, .83)], "pump_lower")
    face(M, [xf(-.37, yf, .84), xf(.37, yf, .84), xf(.37, yf, 1.66), xf(-.37, yf, 1.66)], "pump_control")
    face(M, [xf(.37, yr, .13), xf(-.37, yr, .13), xf(-.37, yr, 1.56), xf(.37, yr, 1.56)], "pump_door")
    for yq, sgn in ((-.271, -1), (.271, 1)):
        ax, bx = (-.52, .52) if sgn < 0 else (.52, -.52)
        face(M, [xf(ax, yq, 1.985), xf(bx, yq, 1.985), xf(bx, yq, 2.225), xf(ax, yq, 2.225)], "pump_head")
    for sgn in (-1, 1):
        q = sgn * .461
        ya_, yb_ = (-.2, .2) if sgn > 0 else (.2, -.2)
        face(M, [xf(q, ya_, .12), xf(q, yb_, .12), xf(q, yb_, 1.96), xf(q, ya_, 1.96)], "pump_side")


def trash_can(name, c, M, x, y, yaw, z0):
    """Steel cylinder with a framed opening on its local -Y side and a heavy dark lid: 0.98 m tall, as on the sheet."""
    R, ZB, ZL, ZT, RL = .265, .8, .78, .98, .295
    ha, zo0, zo1 = math.radians(41), .53, .745
    ca, sa = math.cos(yaw), math.sin(yaw)
    xf = lambda a, b, z: (x + ca * a - sa * b, y + sa * a + ca * b, z + z0)
    h = H(name, c, x, y, yaw)
    P = h.P
    P.cyl(0, 0, .01, ZB - .01, R - .012, "dark", n=24)      # the dark liner seen through the opening
    P.cyl(0, 0, 0, .012, R + .004, "pump_steel", n=32)
    # Rolled steel frame around the opening
    n_, loop = 8, []
    ctr = -math.pi / 2
    corners = []
    for k in range(n_ + 1):
        corners.append((ctr - ha + 2 * ha * k / n_, zo0))
    for k in range(1, 5):
        corners.append((ctr + ha, zo0 + (zo1 - zo0) * k / 4))
    for k in range(1, n_ + 1):
        corners.append((ctr + ha - 2 * ha * k / n_, zo1))
    for k in range(1, 5):
        corners.append((ctr - ha, zo1 - (zo1 - zo0) * k / 4))
    tube(P, [((R + .004) * math.cos(a), (R + .004) * math.sin(a), z) for a, z in corners], .007, "steel", n=6)
    P.v = [(a, b, z + z0) for a, b, z in P.v]
    o = h.done()
    # Body wall in strips, leaving the real opening
    N, rows = 40, 20
    u0, v0, u1, v1 = PROP["trash_body"]
    def pt(k, j):
        a = 2 * math.pi * k / N
        return R * math.cos(a), R * math.sin(a), ZB * j / rows
    def uv(k, j):
        t = abs(((k / N) * 2) % 2 - 1)   # mirrors around the can so the crop joins itself
        return u0 + (u1 - u0) * t, v0 + (v1 - v0) * j / rows
    Q = Proto()
    for k in range(N):
        am = 2 * math.pi * (k + .5) / N
        da = (am - ctr + math.pi) % (2 * math.pi) - math.pi
        for j in range(rows):
            zm = ZB * (j + .5) / rows
            if abs(da) < ha and zo0 < zm < zo1:
                continue
            quad = [(k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)]
            add_face(Q, [xf(*pt(*q)) for q in quad], [uv(*q) for q in quad], True)
    # Lid: printed top, cast rim
    lu0, lv0, lu1, lv1 = PROP["trash_lid"]
    ring = [(RL * math.cos(2 * math.pi * k / 36), RL * math.sin(2 * math.pi * k / 36)) for k in range(36)]
    add_face(Q, [xf(a, b, ZT) for a, b in ring], [(lu0 + (lu1 - lu0) * (.5 + a / (2.1 * RL)), lv0 + (lv1 - lv0) * (.5 + b / (2.1 * RL))) for a, b in ring], True)
    add_face(Q, [xf(a, b, ZL) for a, b in reversed(ring)], [(lu0 + (lu1 - lu0) * .5, lv0 + (lv1 - lv0) * .5)] * 36, True)
    ru0, rv0, ru1, rv1 = PROP["trash_rim"]
    for k in range(36):
        a, b = ring[k], ring[(k + 1) % 36]
        ta, tb = abs((k / 36 * 2) % 2 - 1), abs(((k + 1) / 36 * 2) % 2 - 1)
        add_face(Q, [xf(a[0], a[1], ZL), xf(b[0], b[1], ZL), xf(b[0], b[1], ZT), xf(a[0], a[1], ZT)],
                 [(ru0 + (ru1 - ru0) * ta, rv0), (ru0 + (ru1 - ru0) * tb, rv0), (ru0 + (ru1 - ru0) * tb, rv1), (ru0 + (ru1 - ru0) * ta, rv1)], True)
    M.add(Q, (0, 0, 0), 0)
    return o


def checkout_counter(c, M):
    cx0, cx1, cy0, cy1 = -8.3, -6.9, 2.5, 6.5
    rm("Checkout_Counter", "Ticket_Display")
    p = Part("Checkout_Counter", c)
    z0, ztop = FLOOR_Z, 1.0
    p.box(cx0, cy0, z0, cx1, cy1, z0 + .13, "pump_steel")              # plinth
    door = 1.25
    b0 = z0 + .13
    # Two solid end sections with doors to the staff side; open shelving between them
    p.box(cx0 + .03, cy0 + .03, b0, cx1 - .03, cy0 + door, ztop - .03, "counter_red")
    p.box(cx0 + .03, cy1 - door, b0, cx1 - .03, cy1 - .03, ztop - .03, "counter_red")
    p.box(cx1 - .08, cy0 + door, b0, cx1 - .03, cy1 - door, ztop - .03, "counter_red")
    p.box(cx1 - .1, cy0 + door, b0, cx1 - .08, cy1 - door, ztop - .03, "slate")
    p.box(cx0 + .03, cy0 + door, b0, cx1 - .1, cy1 - door, b0 + .03, "slate")
    p.box(cx0 + .03, cy0 + door, .6, cx1 - .1, cy1 - door, .63, "slate")
    p.box(cx0 + .03, cy0 + door, ztop - .06, cx1 - .1, cy1 - door, ztop - .03, "slate")
    # Steel frame on the customer face and corners
    for y in (cy0, cy0 + (cy1 - cy0) * 2 / 5, cy0 + (cy1 - cy0) * 3 / 5, cy1):
        p.box(cx1 - .03, y - .03, b0, cx1 + .004, y + .03, ztop, "pump_steel")
    for y in (cy0, cy1):
        p.box(cx0 - .004, y - .03, b0, cx0 + .03, y + .03, ztop, "pump_steel")
    p.box(cx1 - .03, cy0, b0, cx1 + .004, cy1, b0 + .04, "pump_steel")
    p.box(cx0 - .09, cy0 - .09, ztop - .02, cx1 + .09, cy1 + .09, ztop + .01, "pump_steel")
    p.box(cx0 - .08, cy0 - .08, ztop + .01, cx1 + .08, cy1 + .08, ztop + .06, "counter_top")
    for ya_, yb_ in ((cy0 + .3, cy0 + .9), (cy1 - .9, cy1 - .3)):
        p.box(cx0 - .025, (ya_ + yb_) / 2 - .012, .55, cx0, (ya_ + yb_) / 2 + .012, .9, "steel")
    p.box(cx0 - .003, cy0 + .05, b0 + .04, cx0 + .03, cy0 + door - .05, ztop - .05, "counter_red")
    bev(p.done(), .005, 1)

    # Steel wedge holding four card styles, with clear trays, facing the customer
    dx, dy = cx0 + .5, cy0 + .3
    td = Part("Ticket_Display", c)
    ztop2 = ztop + .06
    td.box(dx, dy, ztop2, dx + .66, dy + 1.0, ztop2 + .035, "pump_steel")
    td.hexa([(dx + .1, dy + .03, ztop2 + .035), (dx + .6, dy + .03, ztop2 + .035), (dx + .6, dy + .97, ztop2 + .035), (dx + .1, dy + .97, ztop2 + .035),
             (dx + .1, dy + .03, ztop2 + .46), (dx + .24, dy + .03, ztop2 + .46), (dx + .24, dy + .97, ztop2 + .46), (dx + .1, dy + .97, ztop2 + .46)], "pump_steel")
    sx = lambda z: dx + .6 - .36 * (z - ztop2 - .035) / .425
    for i, card in enumerate(("card_oops", "card_teeth", "card_maybe", "card_luck")):
        y = dy + .05 + i * .228
        za, zb = ztop2 + .06, ztop2 + .4
        face(M, [(sx(za) + .006, y, za), (sx(za) + .006, y + .208, za), (sx(zb) + .006, y + .208, zb), (sx(zb) + .006, y, zb)], card)
        # Clear front pocket
        px0 = sx(za) + .012
        td.box(px0, y - .004, ztop2 + .04, px0 + .05, y + .212, ztop2 + .16, "glass")
    bev(td.done(), .003, 1)
    # Wall pegboard behind the counter, four columns of the same tickets
    xq = -HW + T + .05
    for r in range(3):
        for i, card in enumerate(("card_oops", "card_teeth", "card_maybe", "card_luck")):
            a, zb = 2.47 + i * .27, 1.36 + r * .37
            face(M, [(xq, a, zb), (xq, a + .21, zb), (xq, a + .21, zb + .315), (xq, a, zb + .315)], card)


def price_sign(c, M):
    for n in ["Price_Sign", "Props_Price_Sign"] + [o.name for o in c.objects if o.name.startswith("Sign_Text_") and o.name not in ("Sign_Text_Stop", "Sign_Text_Main")]:
        rm(n)
    sx_, sy_ = -18.5, LOT_S + 4.5
    p = Part("Price_Sign", c)
    for q in (-1.0, 1.0):
        p.box(sx_ + q - .14, sy_ - .1, -.2, sx_ + q + .14, sy_ + .1, 2.46, "dark")
    p.box(sx_ - 1.35, sy_ - .3, -.3, sx_ + 1.35, sy_ + .3, .32, "concrete")
    p.box(sx_ - 1.6, sy_ - .11, 2.45, sx_ + 1.6, sy_ + .11, 5.77, "steel")
    bev(p.done(), .01, 1)
    a, b, z0, z1 = sx_ - 1.6, sx_ + 1.6, 2.45, 5.77
    y = sy_ - .113
    face(M, [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], "price")
    y = sy_ + .113
    face(M, [(b, y, z0), (a, y, z0), (a, y, z1), (b, y, z1)], "price")


def canopy_signs(M):
    """Eight printed panels across the street face as in the concept, and three on each side."""
    X, Y0, Y1, Z = CAN_X, CAN_Y0, CAN_Y1, CAN_Z
    za, zb = Z + .27, Z + .875
    names = ["sign_fuel", "sign_coffee", "sign_drinks", "sign_snacks", "sign_food", "sign_ice", "sign_grocery", "sign_go"]
    y = Y0 - .03
    for i, n in enumerate(names):
        a, b = -X + i * 3 + .012, -X + (i + 1) * 3 - .012
        face(M, [(a, y, za), (b, y, za), (b, y, zb), (a, y, zb)], n)
    mid = (Y0 + Y1) / 2
    for sgn, picks in ((1, ("sign_fuel", "sign_drinks", "sign_snacks")), (-1, ("sign_fuel", "sign_coffee", "sign_food"))):
        x = sgn * (X + .03)
        for i, n in enumerate(picks):
            a = mid - 4.5 + i * 3 + .012
            b = a + 3 - .024
            pa, pb = (a, b) if sgn > 0 else (b, a)
            face(M, [(x, pa, za), (x, pb, za), (x, pb, zb), (x, pa, zb)], n)


def build_props(project_root):
    atlas = compose_prop_atlas(project_root, os.path.join(project_root, "blender", "textures", "prop_atlas.png"))
    props_materials(atlas)
    mat_ = bpy.data.materials["GS_props"]
    can = coll("GS_Canopy_Pumps")
    site = coll("GS_Site")
    shell = coll("GS_Store_Shell")
    inner = coll("GS_Interior")
    for o in [o for o in bpy.data.objects if o.name.startswith(("Gas_Pump_", "Props_"))]:
        rm(o.name)
    rm("Trash_Cans_Store", "Trash_Can_Interior")
    M1 = Merge("Props_Pumps_Signs", can)
    cy = (CAN_Y0 + CAN_Y1) / 2
    # Faces point away from the middle of the forecourt, toward the cars pulling in on the outer lanes
    for side, x_, yaw in (("W", -ISLAND_X, -math.pi / 2), ("E", ISLAND_X, math.pi / 2)):
        for k, y0_ in enumerate((cy - 2.4, cy + 2.4)):
            gas_pump(f"Gas_Pump_{side}{k + 1}", can, M1, x_, y0_, yaw)
    canopy_signs(M1)
    M1.done(mat_)
    M2 = Merge("Props_Price_Sign", site)
    price_sign(site, M2)
    M2.done(mat_)
    M3 = Merge("Props_Trash_Store", shell)
    for i, x_ in enumerate((-2.2, 2.2)):
        trash_can(f"Trash_Can_Store_{i + 1}", shell, M3, x_, -.5, 0, F)
    M3.done(mat_)
    M4 = Merge("Props_Interior", inner)
    trash_can("Trash_Can_Interior", inner, M4, -6.4, 1.9, -math.pi / 2, FLOOR_Z)
    checkout_counter(inner, M4)
    M4.done(mat_)


def audit_houses():
    """Finds faces a game engine would cull away. Rays come at each home from outside; the first thing hit must face the ray."""
    from mathutils.bvhtree import BVHTree
    results = {}
    dirs = []
    for az in range(0, 360, 30):
        for el in (-60, -30, 0, 25, 60, 90):
            a, e_ = math.radians(az), math.radians(el)
            dirs.append(Vector((math.cos(a) * math.cos(e_), math.sin(a) * math.cos(e_), -math.sin(e_))))
    for o in bpy.data.collections["GS_Neighborhood"].objects:
        if "house_type" not in o:
            continue
        me, m = o.data, o.matrix_world
        vs = [m @ v.co for v in me.vertices]
        polys = [list(p.vertices) for p in me.polygons]
        tree = BVHTree.FromPolygons(vs, polys, all_triangles=False)
        key = {}
        for i, p in enumerate(polys):
            key.setdefault(tuple(sorted((round(vs[q].x, 4), round(vs[q].y, 4), round(vs[q].z, 4)) for q in p)), []).append(i)
        two_sided = {i for g in key.values() if len(g) > 1 for i in g}
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), .05))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c_ = (lo + hi) / 2
        rad = (hi - lo).length
        rnd = random.Random(2)
        back, total = 0, 0
        samples = []
        for d in dirs:
            for _ in range(70):
                tgt = Vector((rnd.uniform(lo.x, hi.x), rnd.uniform(lo.y, hi.y), rnd.uniform(lo.z, hi.z)))
                org = tgt - d * rad * 1.5
                loc, nor, idx, dist = tree.ray_cast(org, d, rad * 4)
                if loc is None:
                    continue
                total += 1
                if idx in two_sided:
                    continue
                pg = polys[idx]
                n_ = (vs[pg[1]] - vs[pg[0]]).cross(vs[pg[-1]] - vs[pg[0]])
                if n_.length > 1e-9 and n_.dot(d) > 0:
                    back += 1
                    if len(samples) < 3:
                        samples.append((me.materials[me.polygons[idx].material_index].name[3:], tuple(round(q, 1) for q in loc)))
        results[o.name] = (o["house_type"], total, back, samples)
    return results
