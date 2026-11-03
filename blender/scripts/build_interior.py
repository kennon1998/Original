"""Rebuilds the store interior for the current footprint. Run after build_structure.py. Fixtures stay real-world size."""
import random


SLOTS, RACK_SLOTS, TICKET_QUADS = [], [], []


def stock_row(P, x0, x1, y0, y1, z, hmax, bottles=False):
    """Records a shelf to fill; build_products.py places the real products."""
    SLOTS.append((P.name, x0, x1, y0, y1, z, hmax, bottles))


def gondola(c, name, cx, ya, yb):
    g = Part(name, c)
    g.box(cx - .46, ya, FLOOR_Z, cx + .46, yb, .3, "steel")
    g.box(cx - .025, ya, .3, cx + .025, yb, 1.42, "shelf_paint")
    u = ya
    while u <= yb + .001:
        g.box(cx - .03, u - .02, .3, cx + .03, u + .02, 1.45, "steel")
        u += 1
    for z in (.3, .68, 1.06):
        for s in (-1, 1):
            g.box(cx + s * .03, ya + .02, z, cx + s * .45, yb - .02, z + .025, "shelf_paint")
            g.box(cx + s * .44, ya + .02, z - .035, cx + s * .452, yb - .02, z + .025, "steel")
            t_y = ya + .22
            while t_y < yb - .1:
                g.box(cx + s * .452, t_y, z - .03, cx + s * .455, t_y + .07, z + .015, "safety_yellow")
                t_y += .44
            stock_row(g, cx + s * .08, cx + s * .42, ya + .04, yb - .04, z + .025, .335)
    for yy, sg in ((ya - .01, -1), (yb + .01, 1)):
        g.box(cx - .46, yy - .015, FLOOR_Z, cx + .46, yy + .015, 1.42, "shelf_paint")
    bev(g.done(), .003, 1)


def build_interior():
    random.seed(11)
    SLOTS.clear()
    TICKET_QUADS.clear()
    RACK_SLOTS.clear()
    c = coll("GS_Interior")
    clear_collection("GS_Interior")
    xw, xe, ys, yp = -HW + T, HW - T, T, D - T - STOCK
    yn = D - T
    Part("Floor_Tile", c).box(xw, ys, F - .01, xe, yn, FLOOR_Z, "tile").done()
    Part("Ceiling", c).box(xw, ys, CEIL, xe, yn, CEIL + .05, "ceiling_tile").done()
    lp = Part("Ceiling_Lights", c)
    for x in (-7.2, -3.6, 0, 3.6, 7.2):
        for y in (2.2, 5.4, 8.6):
            lp.box(x - .6, y - .3, CEIL - .03, x + .6, y + .3, CEIL, "light_panel")
    for x in (-6, 0, 6):
        lp.box(x - .6, yp + 1.15, CEIL - .03, x + .6, yp + 1.75, CEIL, "light_panel")
    lp.done()

    # Checkout on the west side, with room to stand and work behind it
    cx0, cx1, cy0, cy1 = -8.3, -6.9, 2.5, 6.5
    ck = Part("Checkout_Counter", c)
    ck.box(cx0, cy0, FLOOR_Z, cx1, cy1, .26, "steel")
    ck.box(cx0 + .02, cy0 + .02, .26, cx1 - .02, cy1 - .02, 1.0, "red")
    ck.box(cx0 - .08, cy0 - .08, 1.0, cx1 + .08, cy1 + .08, 1.06, "tile")
    ck.box(cx1 + .07, cy0 - .07, .98, cx1 + .09, cy1 + .07, 1.06, "steel")
    y = cy0 + 1
    while y < cy1:
        ck.box(cx1 - .015, y - .012, .26, cx1 + .005, y + .012, 1.0, "steel")
        y += 1
    bev(ck.done(), .005)
    tx, ty = cx0 + .75, cy0 + 2
    t = Part("Till", c)
    t.box(tx - .27, ty - .25, 1.06, tx + .27, ty + .25, 1.16, "dark")
    t.box(tx - .19, ty - .15, 1.16, tx + .19, ty + .15, 1.26, "door")
    t.box(tx - .08, ty - .1, 1.26, tx, ty + .1, 1.46, "door")
    t.box(tx - .12, ty - .17, 1.44, tx + .08, ty + .17, 1.68, "dark")
    t.box(tx + .08, ty - .14, 1.46, tx + .085, ty + .14, 1.66, "lcd")
    bev(t.done(), .003)
    dx, dy = cx0 + .55, cy0 + .25
    td = Part("Ticket_Display", c)
    td.box(dx, dy, 1.06, dx + .63, dy + 1, 1.12, "steel")
    td.hexa([(dx + .1, dy + .05, 1.12), (dx + .6, dy + .05, 1.12), (dx + .6, dy + .95, 1.12), (dx + .1, dy + .95, 1.12),
             (dx + .1, dy + .05, 1.58), (dx + .26, dy + .05, 1.58), (dx + .26, dy + .95, 1.58), (dx + .1, dy + .95, 1.58)], "steel")
    bev(td.done(), .002, 1)
    sk = Part("Snack_Rack", c)
    sa, sb = cy0 - .95, cy0 - .36
    sk.box(cx0, sb - .04, FLOOR_Z, cx1, sb, 1.34, "steel")
    sk.box(cx0, sa, FLOOR_Z, cx0 + .04, sb, 1.34, "steel")
    sk.box(cx1 - .04, sa, FLOOR_Z, cx1, sb, 1.34, "steel")
    for z in (.26, .56, .86, 1.14):
        sk.hexa([(cx0 + .04, sa, z), (cx1 - .04, sa, z), (cx1 - .04, sb - .04, z + .06), (cx0 + .04, sb - .04, z + .06),
                 (cx0 + .04, sa, z + .018), (cx1 - .04, sa, z + .018), (cx1 - .04, sb - .04, z + .078), (cx0 + .04, sb - .04, z + .078)], "white")
        RACK_SLOTS.append((cx0 + .06, cx1 - .06, sa + .03, sb - .06, z + .05))
    bev(sk.done(), .002, 1)

    wg = Part("Wall_Back_Shelf", c)
    wa, wb = 6.3, 9.4
    wg.box(xw, wa, FLOOR_Z, xw + .04, wb, 2.1, "steel")
    wg.box(xw, wa, FLOOR_Z, xw + .4, wa + .03, 2.1, "steel")
    wg.box(xw, wb - .03, FLOOR_Z, xw + .4, wb, 2.1, "steel")
    for z in (.3, .75, 1.2, 1.65):
        wg.box(xw + .04, wa + .03, z, xw + .4, wb - .03, z + .025, "white")
        stock_row(wg, xw + .08, xw + .36, wa + .06, wb - .06, z + .025, .34)
    bev(wg.done(), .003, 1)
    Part("Ticket_Pegboard", c).box(xw, 2.4, 1.3, xw + .04, 3.6, 2.5, "white").done()
    Part("Job_Board", c).box(xw, 3.8, 1.35, xw + .04, 5.1, 2.3, "cork").done()
    TICKET_QUADS.append(((xw + .05, 4.05, 1.45), (xw + .05, 4.75, 1.45), (xw + .05, 4.75, 2.2), (xw + .05, 4.05, 2.2), "flyer"))
    cl = Part("Wall_Clock", c)
    cl.box(xw, 5.4, 2.26, xw + .04, 5.68, 2.54, "dark")
    cl.box(xw + .04, 5.42, 2.28, xw + .045, 5.66, 2.52, "white")
    cl.box(xw + .046, 5.535, 2.4, xw + .05, 5.545, 2.5, "dark")
    cl.box(xw + .046, 5.54, 2.395, xw + .05, 5.63, 2.405, "dark")
    cl.done()
    cm = Part("Mats_Interior", c)
    cm.box(-1.3, .45, FLOOR_Z, 1.3, 1.9, FLOOR_Z + .015, "mat")
    cm.box(cx1 + .25, cy0 + .6, FLOOR_Z, cx1 + 1.5, cy1 - .6, FLOOR_Z + .015, "mat")
    cm.done()
    tc = Part("Trash_Can_Interior", c)
    tc.cyl(cx1 + .5, cy0 - .6, FLOOR_Z, 1, .24, "steel", n=20)
    tc.cyl(cx1 + .5, cy0 - .6, 1, 1.08, .26, "dark", n=20)
    bev(tc.done(), .004)

    for i, gx in enumerate((-3.4, .6, 4.6)):
        gondola(c, f"Shelf_Gondola_{i + 1}", gx, 3.2, 7.8)

    # Lit coolers with real cavities along the east wall
    co, g2 = Part("Coolers", c), Part("Cooler_Glass", c)
    x0, x1, y0, y1 = xe - 1.05, xe, 1.3, yp - .3
    n = int((y1 - y0) / 1.1)
    dw = (y1 - y0 - .08) / n
    co.box(x1 - .25, y0, FLOOR_Z, x1, y1, 2.6, "steel")
    co.box(x0, y0, 2.3, x1, y1, 2.6, "steel")
    co.box(x0, y0, FLOOR_Z, x1, y1, .34, "dark")
    co.box(x0, y0, .34, x1 - .25, y0 + .04, 2.3, "steel")
    co.box(x0, y1 - .04, .34, x1 - .25, y1, 2.3, "steel")
    for i in range(n):
        a = y0 + .04 + i * dw
        e = a + dw
        co.box(x0 - .05, a - .012, .34, x0 + .01, a + .012, 2.3, "dark")
        co.box(x0 - .05, e - .012, .34, x0 + .01, e + .012, 2.3, "dark")
        co.box(x0 - .05, a, .34, x0 + .01, e, .4, "dark")
        co.box(x0 - .05, a, 2.24, x0 + .01, e, 2.3, "dark")
        g2.box(x0 - .03, a + .012, .4, x0 - .015, e - .012, 2.24, "glass")
        co.box(x0 - .08, e - .09, .95, x0 - .05, e - .06, 1.75, "steel")
        co.box(x0 + .05, a + .02, 2.26, x1 - .26, e - .02, 2.29, "light_panel")
        co.box(x1 - .27, a + .02, .34, x1 - .25, e - .02, 2.29, "cooler_glow")
        for z in (.38, .82, 1.26, 1.7):
            co.box(x0 + .07, a + .04, z, x1 - .28, e - .04, z + .018, "steel")
            for rx in (x0 + .15, x0 + .33, x0 + .51):
                stock_row(co, rx, rx + .1, a + .06, e - .06, z + .018, .3, bottles=True)
    co.done()
    g2.done()

    # Coffee station against the stockroom wall
    cf = Part("Coffee_Station", c)
    fa, fb = -2.6, 1.6
    cf.box(fa, yp - .65, FLOOR_Z, fb, yp, .9, "wood")
    cf.box(fa - .03, yp - .68, .9, fb + .03, yp, .95, "tile")
    for x in (fa + .3, fa + 1.1):
        cf.box(x, yp - .5, .95, x + .55, yp - .08, 1.55, "steel")
        cf.box(x + .05, yp - .52, 1.2, x + .5, yp - .5, 1.48, "dark")
        cf.cyl(x + .27, yp - .36, .95, 1.12, .07, "dark", n=14)
    cf.box(fa + 2, yp - .55, .95, fb - .3, yp - .1, 1.55, "white")
    bev(cf.done(), .004)

    Part("Door_Stockroom", c).box(HW - 4.27, yp + .05, FLOOR_Z, HW - 3.33, yp + .1, 2.3, "door").done()

    # Stockroom along the north wall
    sr = Part("Stockroom_Shelving", c)
    xs = xw + .2
    while xs < 4:
        a, z_ = xs, xs + 2.6
        sr.box(a, yn - .55, FLOOR_Z, a + .05, yn, 2.4, "steel")
        sr.box(z_ - .05, yn - .55, FLOOR_Z, z_, yn, 2.4, "steel")
        for z in (.3, 1.05, 1.8):
            sr.box(a, yn - .55, z, z_, yn, z + .04, "steel")
            sr.box(a + .15, yn - .45, z + .04, a + .9, yn - .05, z + .48, "cardboard")
            sr.box(a + 1.1, yn - .45, z + .04, z_ - .2, yn - .05, z + .38, "cardboard")
        xs += 2.8
    bev(sr.done(), .004, 1)
    Part("Utility_Sink", c).box(5, yn - .5, FLOOR_Z, 5.8, yn, .95, "steel").box(5.35, yn - .1, .95, 5.45, yn - .02, 1.2, "steel").done()
    Part("Electrical_Panel", c).box(xe - .08, yp + .7, 1.2, xe, yp + 1.4, 2.1, "steel").done()
    hb = Part("Stock_Boxes", c)
    for a, y, w_, h in ((7.4, yp + .4, .8, .6), (8.4, yp + .5, .7, .55), (7.6, yp + 1.3, .55, 1.05)):
        hb.box(a, y, FLOOR_Z, a + w_, y + .65, FLOOR_Z + h, "cardboard")
    bev(hb.done(), .006, 1)

    # PROPOSED, from the design docs rather than the concept sheets
    Part("PROPOSED_Clerk_Placeholder", c).box(cx0 - .75, cy0 + 3.0, FLOOR_Z, cx0 - .3, cy0 + 3.4, FLOOR_Z + 1.72, "placeholder").done()
    pt = Part("PROPOSED_Ticket_Table", c)
    pt.box(-6.9, 8.4, .85, -6, 9.2, .9, "placeholder")
    pt.box(-6.5, 8.75, FLOOR_Z, -6.4, 8.85, .85, "placeholder")
    pt.done()

    # Preview lights only
    li = coll("GS_Lighting")
    for o in list(li.objects):
        if o.type == "LIGHT" and o.name.startswith("Preview_Interior"):
            d = o.data
            bpy.data.objects.remove(o)
            bpy.data.lights.remove(d)
    k = 0
    for lx in (-6.5, 0, 6.5):
        for ly in (3.2, 7.6):
            d = bpy.data.lights.new(f"Preview_Interior_{k}", "POINT")
            d.energy, d.color = 75, (1, .9, .72)
            o = bpy.data.objects.new(d.name, d)
            o.location = (lx, ly, CEIL - .35)
            li.objects.link(o)
            k += 1
    for lx in (-5, 5):
        d = bpy.data.lights.new(f"Preview_Interior_{k}", "POINT")
        d.energy, d.color = 30, (1, .9, .72)
        o = bpy.data.objects.new(d.name, d)
        o.location = (lx, yp + 1.4, CEIL - .35)
        li.objects.link(o)
        k += 1
