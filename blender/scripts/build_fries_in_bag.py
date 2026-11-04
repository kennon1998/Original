"""Fries in Bag: the fast food restaurant from original Design/Potential Building Designs, one self-contained area module.
Builds the 40 x 32 m restaurant and its lot across Main St, south-west of the gas station, outside Area 1's border. You can walk inside:
dining room, order counter, restrooms, the full kitchen (cook line, prep, burger build, fry bagging, dish pit, drive-through station)
and the inventory room with its loading dock.
Exports to Resources/Areas/FriesInBag; FriesInBagArea.cs loads it. Local axes: +x east, +y north (the front), +z up, ground at 0.
Drive-through runs north up the east side, with the building on the driver's left: menu, speaker, then pickup window."""
import json, math, os, random
import bmesh, bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "BigCity", "Assets", "GasStation", "Resources", "Areas", "FriesInBag")
ORIGIN = (-37.0, -62.0)
# World box of the whole site, used to level the ground and keep trees and weeds off it: x0, x1, y0, y1
SITE = (-65.5, -5.5, -109.5, -43.0)
WORLD_SOUTH = -80.0       # where the town's terrain stops; this module brings its own ground past it
WORLD_EDGE_SOUTH = -150.0
ROUND_FONT = r"C:\Windows\Fonts\ARLRDBD.TTF"
BOLD_FONT = r"C:\Windows\Fonts\arialbd.ttf"
SCRIPT_FONT = r"C:\Windows\Fonts\segoesc.ttf"

PALETTE = {       # sRGB colour, smoothness, emission strength, opacity
    "cream": ("#E9D8B4", .15, 0, 1), "teal": ("#2C8279", .3, 0, 1), "orange": ("#EE8B2B", .4, 0, 1), "plum": ("#55203C", .35, 0, 1),
    "cheese": ("#F6B42C", .5, 0, 1), "fry": ("#F2C230", .35, 0, 1), "bun": ("#D2872F", .45, 0, 1), "bun_low": ("#C97C2C", .35, 0, 1),
    "sesame": ("#F6E9C4", .3, 0, 1), "patty": ("#46281A", .25, 0, 1), "lettuce": ("#6CA52F", .3, 0, 1), "tomato": ("#C42F1D", .5, 0, 1),
    "pickle": ("#7B9E2B", .5, 0, 1), "pickle_face": ("#C6D267", .5, 0, 1), "pickle_seed": ("#EAE9A8", .4, 0, 1), "onion": ("#E6DDF0", .4, 0, 1),
    "potato": ("#C89B58", .2, 0, 1), "shoe": ("#6A2A1C", .4, 0, 1), "white": ("#F3F0E6", .3, 0, 1), "black": ("#141414", .5, 0, 1),
    "red": ("#D02A22", .5, 0, 1), "steel": ("#9EA2A4", .6, 0, 1), "inox": ("#C4C8CA", .5, 0, 1), "inox_dark": ("#74787B", .4, 0, 1), "dark": ("#26282B", .35, 0, 1),
    "roof": ("#8E8D88", .1, 0, 1), "asphalt": ("#3A3B3D", .08, 0, 1), "concrete": ("#A9A49A", .08, 0, 1), "paint": ("#E9E7DF", .1, 0, 1), "blue": ("#2A54A8", .1, 0, 1),
    "yellow": ("#E4B41E", .1, 0, 1), "mulch": ("#4A3324", .03, 0, 1), "shrub": ("#3E7A2C", .1, 0, 1), "shrub_light": ("#5C9A36", .1, 0, 1), "grass": ("#5A5230", .03, 0, 1),
    "bark": ("#4E3B2A", .05, 0, 1), "tile_a": ("#E6D3AE", .5, 0, 1), "tile_b": ("#D98F4C", .5, 0, 1), "quarry_a": ("#8A4A32", .35, 0, 1), "quarry_b": ("#7A3F2A", .35, 0, 1),
    "wtile": ("#3C9A90", .6, 0, 1), "seat": ("#23786F", .45, 0, 1), "wood": ("#9A6B3F", .3, 0, 1), "card": ("#B98F5E", .1, 0, 1), "card_dark": ("#9B7446", .1, 0, 1), "pallet": ("#B59A6E", .1, 0, 1),
    "sack": ("#A88E62", .05, 0, 1), "rubber": ("#1B1C1D", .1, 0, 1), "oil": ("#E0A92C", .85, 0, 1), "ember": ("#FF5A1E", .4, 1.6, 1), "heat": ("#FF7A3A", .3, 1.8, 1),
    "bulb_a": ("#FFE6A0", .3, 3, 1), "bulb_b": ("#FFE6A0", .3, 3, 1), "lamp": ("#FFF1CC", .3, 1.6, 1), "screen": ("#FFF6DC", .3, .9, 1), "kds": ("#2FD07A", .4, 1.2, 1),
    "ceiling": ("#F4EFE3", .05, .35, 1), "glass": ("#CFE3E8", .95, 0, .13), "porthole": ("#3C5E6A", .9, 0, 1), "bin": ("#2F5A34", .3, 0, 1), "mirror": ("#BFD0D6", .97, 0, 1),
    "neon_pink": ("#FF2E88", .6, 1.8, 1), "neon_cyan": ("#20E6FF", .6, 1.8, 1), "neon_amber": ("#FFB020", .6, 1.8, 1), "neon_red": ("#FF2A1E", .6, 1.8, 1), "neon_green": ("#7CFF3A", .6, 1.8, 1),
    "neon_open": ("#FF2A1E", .6, 1.8, 1), "chase_a": ("#FFB020", .6, 1.8, 1), "chase_b": ("#FFB020", .6, 1.8, 1), "chase_c": ("#FFB020", .6, 1.8, 1),
}


def linear(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def rgb(hex_colour):
    return [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]


class Model:
    def __init__(self):
        self.v, self.f, self.m, self.s = [], [], [], []
        self.solids, self.lights = [], []
        self.keep = set()      # faces whose winding is already right

    def add(self, pts, faces, mat, smooth=False):
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        for q in faces:
            self.f.append(tuple(n + i for i in q))
            self.m.append(mat)
            self.s.append(smooth)

    def merge(self, other, scale, offset):
        """Adds another model, scaled about its origin and then moved."""
        n = len(self.v)
        self.v += [(p[0] * scale + offset[0], p[1] * scale + offset[1], p[2] * scale + offset[2]) for p in other.v]
        first = len(self.f)
        self.f += [tuple(n + i for i in q) for q in other.f]
        self.keep |= {first + i for i in other.keep}
        self.m += other.m
        self.s += other.s

    def hexa(self, p, mat):
        """Any closed six-sided block: four bottom corners, then the four above them."""
        self.add(p, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    def box(self, x0, y0, z0, x1, y1, z1, mat):
        self.hexa([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], mat)

    def solid(self, x0, y0, z0, x1, y1, z1):
        """A box the player can't walk through."""
        self.solids.append((min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)))

    def sbox(self, x0, y0, z0, x1, y1, z1, mat):
        self.box(x0, y0, z0, x1, y1, z1, mat)
        self.solid(x0, y0, z0, x1, y1, z1)

    def light(self, x, y, z, colour, reach, strength):
        self.lights.append((x, y, z, rgb(colour), reach, strength))

    def ring_mesh(self, rings, mat, smooth=True, close_ends=True):
        n = len(rings[0])
        pts = [p for r in rings for p in r]
        faces = []
        for a in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                faces.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i))
        if close_ends:
            faces.append(tuple(range(n - 1, -1, -1)))
            faces.append(tuple((len(rings) - 1) * n + i for i in range(n)))
        self.add(pts, faces, mat, smooth)

    def cyl(self, cx, cy, z0, z1, r, mat, n=20, r1=None, smooth=True):
        r1 = r if r1 is None else r1
        rings = [[(cx + q * math.cos(2 * math.pi * i / n), cy + q * math.sin(2 * math.pi * i / n), z) for i in range(n)] for z, q in ((z0, r), (z1, r1))]
        self.ring_mesh(rings, mat, smooth)

    def rod(self, a, b, r, mat, n=8, r1=None):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        side = axis.orthogonal().normalized()
        up = axis.cross(side)
        r1 = r if r1 is None else r1
        rings = []
        for c, q in ((a, r), (b, r1)):
            rings.append([tuple(c + (side * math.cos(2 * math.pi * i / n) + up * math.sin(2 * math.pi * i / n)) * q) for i in range(n)])
        self.ring_mesh(rings, mat)

    def tube(self, pts, r, mat, n=6, closed=False):
        """A continuous bent tube through the points, the way neon glass is."""
        pts = [Vector(p) for p in pts]
        if closed:
            pts = pts + [pts[0]]
        side = (pts[1] - pts[0]).orthogonal().normalized()
        rings = []
        for i, p in enumerate(pts):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            t = (b - a).normalized()
            side = (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            rings.append([tuple(p + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * r) for k in range(n)])
        self.ring_mesh(rings, mat)

    def ball(self, c, rx, ry, rz, mat, nu=16, nv=10, bump=None):
        rings = []
        for j in range(1, nv):
            lat = -math.pi / 2 + math.pi * j / nv
            row = []
            for i in range(nu):
                lon = 2 * math.pi * i / nu
                k = bump(lon, lat) if bump else 1
                row.append((c[0] + rx * k * math.cos(lat) * math.cos(lon), c[1] + ry * k * math.cos(lat) * math.sin(lon), c[2] + rz * k * math.sin(lat)))
            rings.append(row)
        n0 = len(self.v)
        self.ring_mesh(rings, mat, close_ends=False)
        bottom, top = len(self.v), len(self.v) + 1
        self.v += [(c[0], c[1], c[2] - rz), (c[0], c[1], c[2] + rz)]
        last = (nv - 2) * nu
        for i in range(nu):
            j = (i + 1) % nu
            self.f.append((bottom, n0 + j, n0 + i))
            self.f.append((top, n0 + last + i, n0 + last + j))
            self.m += [mat, mat]
            self.s += [True, True]

    def lathe(self, cx, cy, profile, mat, n=40, wobble=None):
        rings = []
        for r, z in profile:
            row = []
            for i in range(n):
                a = 2 * math.pi * i / n
                k = wobble(a) if wobble else 1
                row.append((cx + r * k * math.cos(a), cy + r * k * math.sin(a), z))
            rings.append(row)
        self.ring_mesh(rings, mat)

    def disc_y(self, cx, cz, y0, y1, r, mat, n=24):
        rings = [[(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for y in (y0, y1)]
        self.ring_mesh(rings, mat)

    def disc_x(self, cy, cz, x0, x1, r, mat, n=24):
        rings = [[(x, cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for x in (x0, x1)]
        self.ring_mesh(rings, mat)

    def tilted_disc(self, matrix, r, h, mat, n=28):
        rings = [[tuple(matrix @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))) for i in range(n)] for z in (0, h)]
        self.ring_mesh(rings, mat)

    def label(self, body, origin, right, size, mat, depth=.03, font=ROUND_FONT, tube=0):
        """Solid lettering, or with tube set, neon glass bent round each letter's outline. right is the reading direction; the face points along right x up."""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body = body
        cu.size = size
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        if tube:
            cu.fill_mode = "NONE"
            cu.bevel_depth = tube
            cu.bevel_resolution = 0
            cu.resolution_u = 2
        else:
            cu.extrude = depth / 2
            cu.resolution_u = 3
        if os.path.exists(font):
            cu.font = bpy.data.fonts.load(font, check_existing=True)
        ob = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        right, up = Vector(right), Vector((0, 0, 1))
        out = right.cross(up)
        o = Vector(origin)
        first = len(self.f)
        self.add([tuple(o + right * p.co.x + up * p.co.y + out * p.co.z) for p in me.vertices], [tuple(p.vertices) for p in me.polygons], mat)
        self.keep |= set(range(first, len(self.f)))
        ob.to_mesh_clear()
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)


NORTH, SOUTH, EAST, WEST = (-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0)      # reading direction for text facing that way


# ---------- The building shell

W, D = 20.0, 32.0        # half width, depth
CORNER = 1.2
THICK = .3
FLOOR = .18
CEIL = 4.0
ROOF = 5.8
BANDS = [(0, .6, "teal"), (.6, 3.9, "cream"), (3.9, 4.12, "orange"), (4.12, 6.0, "teal"), (6.0, 6.16, "orange")]
DOOR_X = 2.4             # half width of the automatic doors
FRONT_WINDOWS = ((10.8, 17.6), (-17.6, -10.8))
SIDE_WINDOWS = ((-14.6, -10.6), (-9.6, -5.6), (-4.6, -1.8))
PICKUP_Y = (-23.6, -20.8)
DOCK_X = (-17.0, -13.0)
SERVICE_X = (-10.6, -9.4)


def wall_pieces(a, b, openings):
    """Splits a wall's run into solid pieces around its openings, as (start, end, bottom, top)."""
    pieces, at = [], a
    for o0, o1, z0, z1 in sorted(openings):
        if o0 > at:
            pieces.append((at, o0, 0, 9))
        pieces.append((o0, o1, 0, z0))
        pieces.append((o0, o1, z1, 9))
        at = o1
    if at < b:
        pieces.append((at, b, 0, 9))
    return pieces


def shell(m):
    fronts = {
        "front": [(-6.4, 6.4, .08, 3.9)] + [(a, b, .7, 3.4) for a, b in FRONT_WINDOWS],
        "west": [(a, b, .7, 3.4) for a, b in SIDE_WINDOWS],
        "east": [(a, b, .7, 3.4) for a, b in SIDE_WINDOWS] + [(*PICKUP_Y, .95, 2.35)],
        "rear": [(*DOCK_X, 0, 3.5), (*SERVICE_X, 0, 2.4)],
    }
    for name, openings in fronts.items():
        run = (-W + CORNER, W - CORNER) if name in ("front", "rear") else (-D + CORNER, -CORNER)
        for s0, s1, z0, z1 in wall_pieces(run[0], run[1], openings):
            for b0, b1, mat in BANDS:
                lo, hi = max(z0, b0), min(z1, b1)
                if hi <= lo:
                    continue
                if name == "front":
                    m.box(s0, -THICK, lo, s1, 0, hi, mat)
                elif name == "rear":
                    m.box(s0, -D, lo, s1, -D + THICK, hi, mat)
                elif name == "east":
                    m.box(W - THICK, s0, lo, W, s1, hi, mat)
                else:
                    m.box(-W, s0, lo, -W + THICK, s1, hi, mat)
            # A cream lining inside, up to the ceiling
            hi = min(z1, CEIL)
            if hi > z0:
                if name == "front":
                    m.box(s0, -THICK - .02, z0, s1, -THICK, hi, "cream")
                elif name == "rear":
                    m.box(s0, -D + THICK, z0, s1, -D + THICK + .02, hi, "cream")
                elif name == "east":
                    m.box(W - THICK - .02, s0, z0, W - THICK, s1, hi, "cream")
                else:
                    m.box(-W + THICK, s0, z0, -W + THICK + .02, s1, hi, "cream")
    # Walls you can't pass, glass included; the front doors and the dock stay open
    m.solid(-W, -THICK, 0, -DOOR_X, 0, 6)
    m.solid(DOOR_X, -THICK, 0, W, 0, 6)
    m.solid(-W, -D, 0, DOCK_X[0], -D + THICK, 6)
    m.solid(DOCK_X[1], -D, 0, W, -D + THICK, 6)
    m.solid(*DOCK_X[:1], -D, 3.5, DOCK_X[1], -D + THICK, 6)
    m.solid(-W, -D, 0, -W + THICK, 0, 6)
    m.solid(W - THICK, -D, 0, W, 0, 6)
    for cx, cy, sx, sy in ((W - CORNER, -CORNER, 1, 1), (-W + CORNER, -CORNER, -1, 1), (W - CORNER, -D + CORNER, 1, -1), (-W + CORNER, -D + CORNER, -1, -1)):
        for b0, b1, mat in BANDS:
            quarter_round(m, cx, cy, sx, sy, b0, b1, CORNER, mat)
        quarter_round(m, cx, cy, sx, sy, ROOF, ROOF + .08, CORNER, "roof")
        ax, ay = sorted((cx, cx + sx * CORNER)), sorted((cy, cy + sy * CORNER))
        m.box(ax[0], ay[0], FLOOR, ax[1], ay[1], CEIL, "cream")
        m.solid(ax[0], ay[0], 0, ax[1], ay[1], 6)
    # The orange cheese trim that melts down the walls
    for sign in (-1, 1):
        x0, x1 = (W, W + .05) if sign > 0 else (-W - .05, -W)
        wavy_trim_y(m, x0, x1, -D + CORNER, -CORNER, lambda y: 3.92, lambda y: 3.9 - .5 * drip(y * 1.3, sign), "orange", steps=120)
    wavy_trim_x(m, -D - .05, -D, -W + CORNER, W - CORNER, lambda x: 3.92, lambda x: 3.9 - .5 * drip(x * 1.3, .7), "orange", steps=140)
    m.box(-W + .3, -D + .3, CEIL, W - .3, -.3, CEIL + .04, "ceiling")
    m.box(-W + .3, -D + .3, ROOF, W - .3, -.3, ROOF + .08, "roof")
    rooftop(m)


def quarter_round(m, cx, cy, sx, sy, z0, z1, r, mat, n=8):
    """The rounded outside corner of the building, a solid quarter of a circle."""
    arc = [(cx + sx * r * math.cos(math.pi / 2 * i / n), cy + sy * r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    pts = [(cx, cy)] + arc
    k = len(pts)
    faces = [tuple(range(k - 1, -1, -1)), tuple(k + i for i in range(k))]
    faces += [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    m.add([(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts], faces, mat)


def rooftop(m):
    """Air handlers over the dining room, and an exhaust fan for each stretch of the kitchen hood."""
    t = ROOF + .08
    for x, y in ((-13, -20), (9, -24)):
        m.box(x, y, t, x + 4.6, y + 3.2, t + 1.5, "steel")
        m.box(x + .2, y + .2, t + 1.5, x + 4.4, y + 3, t + 1.62, "dark")
        for k in range(5):
            m.box(x + .4 + k * .8, y + 3.2, t + .3, x + .85 + k * .8, y + 3.22, t + 1.2, "dark")
    for x in (-5, 0, 5, 10):
        m.cyl(x, -30.8, t, t + .9, .55, "inox", n=18)
        m.cyl(x, -30.8, t + .9, t + 1.25, .8, "inox_dark", n=18, r1=.35)
    m.box(14, -31, t, 16.6, -29, t + 1.1, "steel")
    for x in (-16.5, -15, -13.5):
        m.cyl(x, -30.5, t, t + .6, .16, "dark", n=10)


def glazing(m):
    """Storefront, side windows and the frames round the automatic doors."""
    for x0, x1 in ((-6.4, -DOOR_X), (DOOR_X, 6.4)):
        m.box(x0, -.2, .08, x1, -.14, 3.9, "glass")
    m.box(-DOOR_X, -.2, 3.1, DOOR_X, -.14, 3.9, "glass")
    for x in (-6.4, -4.4, -DOOR_X, DOOR_X, 4.4, 6.4):
        m.box(x - .07, -.28, .08, x + .07, -.06, 3.9, "dark")
    m.box(-6.4, -.28, 3.02, 6.4, -.06, 3.14, "dark")
    for x0, x1 in ((-6.4, -DOOR_X), (DOOR_X, 6.4)):
        m.box(x0, -.28, .08, x1, -.06, .2, "dark")
    for x0, x1 in FRONT_WINDOWS:
        m.box(x0, -.2, .7, x1, -.14, 3.4, "glass")
        for x in (x0, x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3, x1):
            m.box(x - .06, -.28, .7, x + .06, -.06, 3.4, "dark")
        m.box(x0, -.28, .7, x1, -.06, .8, "dark")
        m.box(x0, -.28, 3.3, x1, -.06, 3.4, "dark")
    for sign in (-1, 1):
        xo = sign * W
        xa, xb = sorted((xo - sign * .26, xo - sign * .06))
        for y0, y1 in SIDE_WINDOWS:
            ga, gb = sorted((xo - sign * .2, xo - sign * .14))
            m.box(ga, y0, .7, gb, y1, 3.4, "glass")
            for y in (y0, (y0 + y1) / 2, y1):
                m.box(xa, y - .06, .7, xb, y + .06, 3.4, "dark")
            m.box(xa, y0, .7, xb, y1, .8, "dark")
            m.box(xa, y0, 3.3, xb, y1, 3.4, "dark")
    # Round porthole windows, a signature of the sheet
    for x in (-9.65, 9.65):
        m.disc_y(x, 2.1, -.05, .02, .62, "porthole")
        ring(m, lambda a, r: (x + r * math.cos(a), .03, 2.1 + r * math.sin(a)), lambda a, r: (x + r * math.cos(a), .16, 2.1 + r * math.sin(a)), .62, .8, "orange")
    for ys, x_out, sign in (((-18, -21.5, -25, -28.5), -W, -1), ((-17.5,), W, 1)):
        for y in ys:
            m.disc_x(y, 2.1, x_out - sign * .05, x_out + sign * .02, .62, "porthole")
            ring(m, lambda a, r: (x_out + sign * .03, y + r * math.cos(a), 2.1 + r * math.sin(a)), lambda a, r: (x_out + sign * .16, y + r * math.cos(a), 2.1 + r * math.sin(a)), .62, .8, "orange")


def door_leaves():
    """The two automatic door leaves, kept as their own objects so they can slide."""
    leaves = {}
    for name, x0, x1 in (("FIB_Door_L", -DOOR_X, 0), ("FIB_Door_R", 0, DOOR_X)):
        d = Model()
        d.box(x0, -.2, .1, x1, -.15, 3.0, "glass")
        for x in (x0 + .05, x1 - .05):
            d.box(x - .05, -.24, .1, x + .05, -.11, 3.0, "dark")
        d.box(x0, -.24, .1, x1, -.11, .24, "dark")
        d.box(x0, -.24, 2.88, x1, -.11, 3.0, "dark")
        hx = x1 - .22 if x0 < 0 else x0 + .22
        for y0, y1 in ((-.11, -.07), (-.28, -.24)):
            d.box(hx - .025, y0, .95, hx + .025, y1, 1.75, "inox")
        leaves[name] = d
    return leaves


def ring(m, at_a, at_b, r0, r1, mat, n=24):
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        m.hexa([at_a(a0, r0), at_a(a1, r0), at_a(a1, r1), at_a(a0, r1), at_b(a0, r0), at_b(a1, r0), at_b(a1, r1), at_b(a0, r1)], mat)


def wavy_trim_x(m, y0, y1, x0, x1, top, bottom, mat, steps=60):
    """A band along x whose top and bottom edges follow functions of x."""
    for i in range(steps):
        a, b = x0 + (x1 - x0) * i / steps, x0 + (x1 - x0) * (i + 1) / steps
        m.hexa([(a, y0, bottom(a)), (b, y0, bottom(b)), (b, y1, bottom(b)), (a, y1, bottom(a)), (a, y0, top(a)), (b, y0, top(b)), (b, y1, top(b)), (a, y1, top(a))], mat)


def wavy_trim_y(m, x0, x1, y0, y1, top, bottom, mat, steps=40):
    for i in range(steps):
        a, b = y0 + (y1 - y0) * i / steps, y0 + (y1 - y0) * (i + 1) / steps
        m.hexa([(x0, a, bottom(a)), (x0, b, bottom(b)), (x1, b, bottom(b)), (x1, a, bottom(a)), (x0, a, top(a)), (x0, b, top(b)), (x1, b, top(b)), (x0, a, top(a))], mat)


def drip(t, seed=0.0):
    """Melted-cheese edge: irregular rounded drips, always downward."""
    return .5 + .34 * math.sin(t * 2.1 + seed) + .16 * math.sin(t * 3.7 + seed * 2)


def fry_column(m, cx):
    steps = 60
    z1 = 3.9
    for i in range(steps):
        a, b = z1 * i / steps, z1 * (i + 1) / steps
        w = lambda z: .6 + .14 * math.cos(z * 5)
        c = lambda z: cx + .2 * math.sin(z * 2.5)
        m.hexa([(c(a) - w(a), .15, a), (c(a) + w(a), .15, a), (c(a) + w(a), 1.5, a), (c(a) - w(a), 1.5, a),
                (c(b) - w(b), .15, b), (c(b) + w(b), .15, b), (c(b) + w(b), 1.5, b), (c(b) - w(b), 1.5, b)], "fry")
    m.solid(cx - .9, .15, 0, cx + .9, 1.5, 3.9)


def front_feature(m):
    """The raised entrance bay, wavy cheese canopy, marquee sign with its neon, and fry columns."""
    m.box(-14, -.6, 4.12, 14, 0, 7.3, "teal")
    m.box(-14.1, -.65, 7.3, 14.1, .05, 7.46, "orange")
    arch = lambda x: max(0, math.cos(x * math.pi / 40))
    # Orange cheese canopy across the whole front, rising to the centre
    m.box(-19.8, 0, 3.9, 19.8, 3, 4.06, "orange")
    lip = lambda x: 4.28 + .7 * arch(x) ** 2
    wavy_trim_x(m, 2.78, 3.08, -20, 20, lip, lambda x: 3.9 - .62 * drip(x * .7), "orange", steps=220)
    wavy_trim_x(m, 3.06, 3.14, -20, 20, lambda x: lip(x) - .24, lambda x: 3.9 - .62 * drip(x * .7) + .08, "cheese", steps=220)
    for sign in (-1, 1):
        wavy_trim_y(m, sign * 20 - .15, sign * 20 + .15, 0, 2.9, lambda y: 4.28, lambda y: 3.9 - .5 * drip(y * 2.2, sign), "orange", steps=24)
    # Chasing marquee bulbs along the canopy lip
    x, k = -19.4, 0
    while x <= 19.41:
        m.ball((x, 3.16, lip(x) - .14), .09, .09, .09, "bulb_a" if k % 2 else "bulb_b", nu=8, nv=5)
        x += .7
        k += 1
    m.box(-6.4, .0, 3.88, 6.4, 2.76, 3.9, "dark")
    for x in (-5, -2.5, 0, 2.5, 5):
        for y in (.9, 2):
            m.cyl(x, y, 3.86, 3.88, .15, "lamp", n=10)
    fry_column(m, 7.6)
    fry_column(m, -7.6)
    # Plum arched sign board with its orange rim and bulbs
    bow = lambda x: math.cos(x * math.pi / 28)
    rim_top = lambda x: 7.6 + 1.5 * bow(x)
    rim_bot = lambda x: 4.9 + .75 * bow(x)
    wavy_trim_x(m, 1.1, 1.34, -12.8, 12.8, rim_top, rim_bot, "orange", steps=80)
    wavy_trim_x(m, 1.32, 1.46, -12.4, 12.4, lambda x: rim_top(x) - .24, lambda x: rim_bot(x) + .2, "plum", steps=80)
    x, k = -12, 0
    while x <= 12.01:
        m.ball((x, 1.46, rim_top(x) - .1), .1, .1, .1, "bulb_a" if k % 2 else "bulb_b", nu=8, nv=5)
        x += .6
        k += 1
    # Cream letters with pink neon traced round them, and a cyan tube following the board's edge
    m.label("Fries in Bag", (0, 1.46, 7.58), NORTH, 1.95, "cream", depth=.14)
    m.label("Fries in Bag", (0, 1.57, 7.58), NORTH, 1.95, "neon_pink", tube=.045)
    steps = 72
    tube_y = 1.5
    m.tube([(-11.9 + 23.8 * i / steps, tube_y, rim_top(-11.9 + 23.8 * i / steps) - .46) for i in range(steps + 1)], .035, "neon_cyan")
    m.tube([(-11.9 + 23.8 * i / steps, tube_y, rim_bot(-11.9 + 23.8 * i / steps) + .42) for i in range(steps + 1)], .035, "neon_cyan")
    m.label("BURGERS  -  FRIES  -  SHAKES", (0, 1.5, rim_bot(0) + .78), NORTH, .36, "neon_amber", tube=.014, font=BOLD_FONT)
    for x in (-7, 7):       # brackets holding the board off the wall
        m.box(x - .2, 0, 5.6, x + .2, 1.2, 5.85, "dark")
    m.light(0, 3.6, 7, "#FF5EA0", 18, 9)


def window_neon(m):
    """Neon hung inside the front windows, facing the parking lot."""
    y = -.42
    m.label("OPEN", (14.2, y, 2.1), NORTH, 1.15, "neon_open", tube=.03, font=BOLD_FONT)
    pts = [(11.7, y, 1.15), (16.7, y, 1.15), (16.7, y, 3.05), (11.7, y, 3.05)]
    m.tube([Vector(pts[i]).lerp(Vector(pts[(i + 1) % 4]), t / 3) for i in range(4) for t in range(3)], .025, "neon_cyan", closed=True)
    for x, z0, z1 in ((11.7, 1.15, 3.05), (16.7, 1.15, 3.05)):
        m.box(x - .01, y + .02, z0, x + .01, y + .06, z1, "dark")
    m.label("Hot Fries", (-14.2, y, 2.55), NORTH, .95, "neon_amber", tube=.026, font=SCRIPT_FONT)
    fry_box_neon(m, -14.2, y, 1.2, .55, NORTH, "neon_red", "neon_amber")
    # Drive thru arrow on the east wall, its three chevrons chasing toward the window
    x = W + .18
    m.label("DRIVE THRU", (x, -27.2, 4.75), EAST, .95, "neon_cyan", tube=.028, font=BOLD_FONT)
    for i, mat in enumerate(("chase_a", "chase_b", "chase_c")):
        y0 = -29.4 + i * 1.5
        m.tube([(x, y0, 5.65), (x, y0 + .7, 5.35), (x, y0, 5.05)], .04, mat)


def fry_box_neon(m, cx, y, z, s, right, box_mat, fry_mat):
    """A carton of fries drawn in neon line, flat on a plane facing y."""
    sign = -right[0]
    px = lambda u: cx + sign * u * s
    m.tube([(px(-.6), y, z + .9 * s), (px(-.42), y, z - .55 * s), (px(.42), y, z - .55 * s), (px(.6), y, z + .9 * s), (px(0), y, z + .45 * s)], .025, box_mat, closed=True)
    for u, h in ((-.42, 1.5), (-.2, 1.85), (.05, 1.6), (.28, 1.9), (.48, 1.45)):
        m.tube([(px(u), y, z + .62 * s), (px(u + .03), y, z + h * s)], .022, fry_mat)


def burger():
    """The giant rooftop burger with its tilted pickle: the landmark you see from across the road. Built at the origin and merged at any size."""
    m = Model()
    m.lathe(0, 0, [(0, 0), (3.0, 0), (3.3, .2), (3.32, .55), (3.1, .78), (0, .82)], "bun_low")
    lettuce = lambda a: 1 + .035 * math.sin(a * 17) + .02 * math.sin(a * 7)
    m.lathe(0, 0, [(0, .8), (3.7, .8), (3.92, .9), (3.76, 1.0), (0, 1.02)], "lettuce", n=96, wobble=lettuce)
    m.lathe(0, 0, [(0, 1), (3.42, 1), (3.48, 1.1), (3.42, 1.2), (0, 1.22)], "tomato")
    rough = lambda a: 1 + .012 * math.sin(a * 23) + .012 * math.sin(a * 11)
    m.lathe(0, 0, [(0, 1.2), (3.45, 1.2), (3.62, 1.42), (3.62, 1.7), (3.42, 1.92), (0, 1.95)], "patty", n=64, wobble=rough)
    four = lambda a: 1 + .13 * math.cos(4 * (a - .3)) + .03 * math.sin(a * 9)
    m.lathe(0, 0, [(0, 1.9), (3.72, 1.9), (3.82, 1.97), (3.72, 2.06), (0, 2.08)], "cheese", n=72, wobble=four)
    for i in range(4):      # the slice's corners melt down the patty in soft points
        a = .3 + i * math.pi / 2
        tx, ty = -math.sin(a), math.cos(a)
        rx, ry = math.cos(a), math.sin(a)
        rings = []
        for half, r, z in ((1.25, 3.9, 2.0), (.95, 3.98, 1.8), (.55, 3.86, 1.52), (.2, 3.74, 1.3), (.04, 3.72, 1.2)):
            px, py = r * rx, r * ry
            rings.append([(px + tx * half, py + ty * half, z), (px - tx * half, py - ty * half, z), (px - tx * half - rx * .1, py - ty * half - ry * .1, z), (px + tx * half - rx * .1, py + ty * half - ry * .1, z)])
        m.ring_mesh(rings, "cheese")
    dome = [(0, 2.06), (3.45, 2.06), (3.72, 2.3), (3.68, 2.8), (3.32, 3.45), (2.62, 4.02), (1.5, 4.42), (.5, 4.56), (0, 4.58)]
    m.lathe(0, 0, dome, "bun", n=56)
    rnd = random.Random(21)
    for _ in range(64):
        t = rnd.uniform(.12, .97)
        a = rnd.uniform(0, 2 * math.pi)
        i = 2 + t * (len(dome) - 3.01)
        k = int(i)
        f = i - k
        r = dome[k][0] + (dome[k + 1][0] - dome[k][0]) * f
        z = dome[k][1] + (dome[k + 1][1] - dome[k][1]) * f
        m.ball((r * math.cos(a), r * math.sin(a), z + .02), .13, .08, .05, "sesame", nu=8, nv=5)
    tilt = Matrix.Translation((-1.3, 1.0, 4.2)) @ Matrix.Rotation(math.radians(-26), 4, "Y") @ Matrix.Rotation(math.radians(-34), 4, "X")
    m.tilted_disc(tilt, 1.45, .2, "pickle", n=32)
    m.tilted_disc(tilt @ Matrix.Translation((0, 0, .2)), 1.2, .02, "pickle_face", n=28)
    for i in range(9):
        a = i * 2 * math.pi / 9
        m.tilted_disc(tilt @ Matrix.Translation((.72 * math.cos(a), .72 * math.sin(a), .22)), .12, .015, "pickle_seed", n=8)
    m.tilted_disc(tilt @ Matrix.Translation((0, 0, .22)), .22, .015, "pickle_seed", n=10)
    return m


def mascot():
    """The waving potato statue on its plinth, holding out a tray of burger and fries."""
    m = Model()
    m.cyl(0, 0, 0, .12, .95, "concrete", n=24)
    base = .12
    for side in (-1, 1):
        m.rod((side * .3, 0, base + .1), (side * .3, 0, base + .7), .1, "potato", n=12)
        m.ball((side * .3, .12, base + .1), .24, .36, .13, "shoe", nu=16, nv=9)
    lumps = lambda lon, lat: 1 + .035 * math.sin(lon * 3 + lat * 2) + .03 * math.sin(lon * 5 - lat * 3)
    body = (0, 0, base + 1.72)
    m.ball(body, .8, .66, 1.15, "potato", nu=32, nv=20, bump=lumps)
    rnd = random.Random(5)
    for _ in range(18):      # potato eyes in the skin
        lon, lat = rnd.uniform(0, 6.28), rnd.uniform(-1.1, 1.1)
        m.ball((.79 * math.cos(lat) * math.cos(lon), .65 * math.cos(lat) * math.sin(lon), body[2] + 1.13 * math.sin(lat)), .035, .035, .025, "shoe", nu=6, nv=4)
    fy = .58
    for side in (-1, 1):
        m.ball((side * .27, fy, base + 2.08), .2, .1, .24, "white", nu=22, nv=14)
        m.ball((side * .27, fy + .08, base + 2.06), .1, .05, .13, "black", nu=18, nv=12)
        m.ball((side * .24, fy + .12, base + 2.11), .03, .015, .04, "white", nu=10, nv=6)
        m.rod((side * .46, fy - .02, base + 2.4), (side * .13, fy + .06, base + 2.5), .035, "shoe")
    # The grin: one smooth curve with a tongue
    m.tube([(.46 * math.cos(a), fy + .05, base + 1.72 + .3 * math.sin(a)) for a in (math.pi * (1.14 + .72 * i / 24) for i in range(25))], .05, "shoe", n=8)
    m.ball((0, fy + .02, base + 1.42), .13, .05, .07, "tomato", nu=10, nv=6)
    # A waving arm, and a tray held out on the other
    m.rod((-.72, .1, base + 1.75), (-1.12, .25, base + 2.45), .08, "potato", n=12)
    m.ball((-1.15, .27, base + 2.52), .15, .15, .15, "white", nu=14, nv=9)
    m.rod((.72, .15, base + 1.7), (1.15, .45, base + 1.95), .08, "potato", n=12)
    m.ball((1.18, .45, base + 1.97), .14, .14, .14, "white", nu=14, nv=9)
    tx, ty, tz = 1.32, .45, base + 2.05
    m.cyl(tx, ty, tz, tz + .03, .4, "orange", n=20)
    m.lathe(tx + .1, ty, [(0, tz + .03), (.16, tz + .03), (.17, tz + .08), (0, tz + .09)], "bun_low", n=14)
    m.lathe(tx + .1, ty, [(0, tz + .09), (.17, tz + .09), (.17, tz + .12), (0, tz + .12)], "patty", n=14)
    m.lathe(tx + .1, ty, [(0, tz + .12), (.17, tz + .12), (.16, tz + .2), (.06, tz + .24), (0, tz + .25)], "bun", n=14)
    m.hexa([(tx - .28, ty - .08, tz + .03), (tx - .1, ty - .08, tz + .03), (tx - .1, ty + .08, tz + .03), (tx - .28, ty + .08, tz + .03),
            (tx - .31, ty - .09, tz + .2), (tx - .07, ty - .09, tz + .2), (tx - .07, ty + .09, tz + .2), (tx - .31, ty + .09, tz + .2)], "red")
    for i in range(7):
        fx = tx - .29 + i * .033
        m.box(fx, ty - .03, tz + .15, fx + .018, ty - .012, tz + .3 + .03 * (i % 3), "fry")
    return m


def milkshake():
    """The order speaker: a huge milkshake cup, its grille facing +x, the lane."""
    m = Model()
    m.cyl(0, 0, 0, .15, .95, "concrete", n=20)
    b = .15
    for i in range(8):
        za, zb = b + 2.0 * i / 8, b + 2.0 * (i + 1) / 8
        m.cyl(0, 0, za, zb, .58 + .22 * i / 8, "cream" if i % 2 == 0 else "teal", n=24, r1=.58 + .22 * (i + 1) / 8)
    m.cyl(0, 0, b + 2.0, b + 2.1, .84, "white", n=24)
    m.ball((0, 0, b + 2.24), .78, .78, .34, "white", nu=20, nv=10)
    m.ball((0, 0, b + 2.55), .54, .54, .28, "white", nu=18, nv=9)
    m.ball((0, 0, b + 2.8), .3, .3, .18, "white", nu=14, nv=7)
    m.ball((.1, 0, b + 3.02), .13, .13, .13, "red", nu=12, nv=7)
    a, c = Vector((.25, -.1, b + 2.1)), Vector((.75, -.35, b + 3.6))
    for i in range(6):
        m.rod(a.lerp(c, i / 6), a.lerp(c, (i + 1) / 6), .065, "red" if i % 2 else "white", n=8)
    m.disc_x(0, b + 1.34, .6, .8, .32, "dark")
    for dy in (-.16, -.08, 0, .08, .16):
        m.box(.8, dy - .012, b + 1.14, .815, dy + .012, b + 1.54, "steel")
    m.disc_x(0, b + .55, .5, .74, .3, "plum")
    m.label("ORDER", (.745, 0, b + .55), EAST, .125, "cream", depth=.01, font=BOLD_FONT)
    return m


def drive_through(m):
    """East side: menu board and milkshake speaker first, then the pickup window under its cheese awning."""
    x = W
    y0, y1 = PICKUP_Y
    # Sliding pickup window
    m.box(x - .2, y0, .95, x - .14, (y0 + y1) / 2 + .1, 2.35, "glass")
    m.box(x - .14, (y0 + y1) / 2 - .1, .95, x - .08, y1, 2.35, "glass")
    for y in (y0, (y0 + y1) / 2, y1):
        m.box(x - .26, y - .05, .95, x - .06, y + .05, 2.35, "dark")
    m.box(x - .26, y0, .95, x - .06, y1, 1.03, "dark")
    m.box(x - .26, y0, 2.27, x - .06, y1, 2.35, "dark")
    m.box(x, y0 - .1, .86, x + .45, y1 + .1, .95, "inox")
    # Awning: a cheese slab dripping off the wall, with the PICKUP sign on top
    a0, a1 = y0 - .9, y1 + .9
    m.box(x, a0, 3.2, x + 2, a1, 3.38, "orange")
    wavy_trim_y(m, x + 1.92, x + 2.1, a0 - .1, a1 + .1, lambda y: 3.5, lambda y: 3.2 - .7 * drip(y * 2, 1.1), "orange", steps=40)
    m.hexa([(x + .02, a0 - .1, 3.36), (x + 2, a0 - .1, 3.36), (x + 2, a1 + .1, 3.36), (x + .02, a1 + .1, 3.36),
            (x + .02, a0 + .3, 4.15), (x + 1.7, a0 + .3, 3.56), (x + 1.7, a1 - .3, 3.56), (x + .02, a1 - .3, 4.15)], "orange")
    ym = (y0 + y1) / 2
    m.box(x + 2, ym - 1.5, 3.44, x + 2.14, ym + 1.5, 4.24, "orange")
    m.box(x + 2.08, ym - 1.4, 3.52, x + 2.2, ym + 1.4, 4.16, "plum")
    m.label("PICKUP", (x + 2.2, ym, 3.84), EAST, .46, "neon_amber", tube=.016, font=BOLD_FONT)
    # Order speaker and menu board, in the order a driver reaches them
    sx, sy = x + 1.7, -28.4
    m.merge(milkshake(), 1.3, (sx, sy, 0))
    m.solid(sx - 1.2, sy - 1.2, 0, sx + 1.2, sy + 1.2, 4)
    mx, my = x + 1.6, -32.8
    for y in (my - 1.6, my + 1.6):
        m.sbox(mx - .1, y - .1, 0, mx + .1, y + .1, 3.3, "dark")
    m.box(mx - .12, my - 1.8, 1, mx + .12, my + 1.8, 3.4, "plum")
    colours = ["orange", "red", "cheese", "teal", "tomato", "fry", "lettuce", "bun"]
    for i, c_ in enumerate(colours):
        y = my - 1.4 + i * .4
        m.box(mx + .12, y - .17, 2.3, mx + .14, y + .17, 3.15, "screen")
        m.box(mx + .14, y - .13, 2.52, mx + .145, y + .13, 3.0, c_)
    for i in range(4):
        y = my - 1.2 + i * .8
        m.box(mx + .12, y - .35, 1.15, mx + .14, y + .35, 2.1, "screen")
        for r in range(5):
            m.box(mx + .14, y - .28, 1.27 + r * .14, mx + .145, y + .28 - r * .03, 1.32 + r * .14, "dark")
    m.box(mx + .12, my - 1.7, 1.04, mx + .15, my + 1.7, 1.12, "orange")
    # Bollards along the lane
    for y in (-30.5, -26.2, -24.8, -19.5, -18):
        m.cyl(x + .9, y, 0, 1.0, .12, "orange", n=12)
        m.cyl(x + .9, y, 1.0, 1.03, .1, "dark", n=12)
        m.solid(x + .78, y - .12, 0, x + 1.02, y + .12, 1)
    # Gooseneck wall lamps
    for y in (-30, -15, -7):
        goose(m, x, y, 1, 0)


def goose(m, x, y, dx, dy):
    m.rod((x, y, 4.4), (x + dx * .7, y + dy * .7, 4.6), .04, "teal", n=6)
    m.cyl(x + dx * .7, y + dy * .7, 4.3, 4.6, .05, "teal", n=8, r1=.3)
    m.cyl(x + dx * .7, y + dy * .7, 4.29, 4.31, .2, "lamp", n=10)


def rear_service(m):
    """South side: the loading dock with a delivery truck backed up to it, service door, utility boxes, grease bin and the bin enclosure."""
    y = -D
    # Dock door, rolled up, with bumpers and a striped apron
    d0, d1 = DOCK_X
    m.box(d0 - .2, y - .1, 0, d0, y + .3, 3.6, "dark")
    m.box(d1, y - .1, 0, d1 + .2, y + .3, 3.6, "dark")
    m.box(d0 - .2, y - .1, 3.5, d1 + .2, y + .3, 3.7, "dark")
    m.box(d0 - .05, y + .05, 3.3, d1 + .05, y + .35, 3.5, "steel")     # rolled door drum
    for x in (d0 - .6, d1 + .6):
        m.cyl(x, y - .4, 0, 1.15, .13, "yellow", n=12)
        m.solid(x - .13, y - .53, 0, x + .13, y - .27, 1.15)
    m.box(d0 - .4, y - 5, .001, d1 + .4, y, .012, "yellow")
    m.box(d0 - .2, y - 4.8, .001, d1 + .2, y - .2, .014, "asphalt")
    m.label("DELIVERIES", ((d0 + d1) / 2, y - .04, 4.5), SOUTH, .5, "cream", depth=.04, font=BOLD_FONT)
    m.cyl((d0 + d1) / 2, y - .25, 3.85, 4.0, .22, "lamp", n=10)
    truck(m, (d0 + d1) / 2, y - 4.6)
    # Service door
    s0, s1 = SERVICE_X
    m.sbox(s0, y, 0, s1, y + .1, 2.4, "plum")
    m.box(s0 - .1, y - .03, 0, s0, y + .05, 2.5, "dark")
    m.box(s1, y - .03, 0, s1 + .1, y + .05, 2.5, "dark")
    m.box(s0 - .1, y - .03, 2.4, s1 + .1, y + .05, 2.5, "dark")
    m.box(s1 - .2, y - .06, 1, s1 - .08, y, 1.12, "inox")
    # Utility boxes, conduit and gas meter
    m.box(-7.4, y - .25, 1, -6, y, 2.5, "steel")
    m.box(-5.7, y - .2, 1.2, -4.8, y, 2.2, "steel")
    m.box(-7.4, y - .27, 1.8, -6, y - .25, 1.88, "dark")
    for x in (-6.7, -5.25):
        m.cyl(x, y - .1, 2.5, 3.9, .05, "dark", n=8)
    for x in (-3.8, -3.2):
        m.cyl(x, y - .1, .2, 6, .06, "steel", n=8)
    m.cyl(-2, y - .35, .5, 1.1, .25, "steel", n=14)
    m.box(-2.3, y - .4, 0, -1.7, y - .1, .5, "dark")
    # Grease bin beside the kitchen wall
    m.sbox(.2, y - 1.5, 0, 2.2, y - .3, 1.2, "inox_dark")
    m.box(.1, y - 1.6, 1.2, 2.3, y - .2, 1.28, "dark")
    m.label("GREASE ONLY", (1.2, y - 1.51, .7), SOUTH, .2, "yellow", depth=.01, font=BOLD_FONT)
    for x in (-1, 2.9):
        m.cyl(x, y - .5, 0, 1.0, .12, "orange", n=12)
    # Slatted teal enclosure with four carts inside
    x0, x1, y0 = 4.5, 13, y - 3.6
    x = x0
    while x < x1:
        m.box(x, y0, 0, x + .34, y0 + .07, 2.3, "teal")
        x += .4
    for y_ in [y0 + i * .4 for i in range(9)]:
        for xw in (x0, x1):
            m.box(xw, y_, 0, xw + .07, y_ + .34, 2.3, "teal")
    m.solid(x0, y0, 0, x1 + .07, y0 + .07, 2.3)
    m.solid(x0, y0, 0, x0 + .07, y, 2.3)
    m.solid(x1, y0, 0, x1 + .07, y, 2.3)
    for cx in (6, 8, 10, 12):
        cy = y - 1.8
        m.hexa([(cx - .4, cy - .45, .12), (cx + .4, cy - .45, .12), (cx + .4, cy + .45, .12), (cx - .4, cy + .45, .12),
                (cx - .52, cy - .58, 1.45), (cx + .52, cy - .58, 1.45), (cx + .52, cy + .58, 1.45), (cx - .52, cy + .58, 1.45)], "bin")
        m.box(cx - .56, cy - .64, 1.45, cx + .56, cy + .64, 1.56, "bin")
        for sx in (-1, 1):
            m.disc_x(cy + .45, .16, cx + sx * .4 - .04, cx + sx * .4 + .04, .15, "dark", n=12)
    for x in (-13, 3.6, 16, -3):
        goose(m, x, y, 0, -1)


def truck(m, cx, y_back):
    """A delivery box truck backed up to the dock."""
    y0, y1 = y_back - 6.2, y_back + .4
    m.sbox(cx - 1.25, y0 + 1.4, .9, cx + 1.25, y1, 3.5, "white")
    for k, mat in ((3.1, "orange"), (2.85, "teal")):
        m.box(cx - 1.26, y0 + 1.4, k - .2, cx + 1.26, y1, k, mat)
    for sign, right in ((-1, WEST), (1, EAST)):
        m.label("Fries in Bag", (cx + sign * 1.27, (y0 + y1) / 2 + .7, 1.9), right, .72, "plum", depth=.02)
    m.sbox(cx - 1.15, y0 - .9, .7, cx + 1.15, y0 + 1.4, 2.55, "red")
    m.box(cx - 1.1, y0 - .92, 1.6, cx + 1.1, y0 - .88, 2.35, "porthole")
    for sign in (-1, 1):
        m.box(cx + sign * 1.16 - .02, y0 - .4, 1.6, cx + sign * 1.16 + .02, y0 + .9, 2.3, "porthole")
    m.box(cx - 1.2, y0 - 1, .55, cx + 1.2, y0 + .2, .8, "dark")
    m.box(cx - 1.2, y0 - .4, .55, cx + 1.2, y1, .85, "dark")
    for wy in (y0 - .05, y_back - .9):
        for sign in (-1, 1):
            m.disc_x(wy, .5, cx + sign * 1.05, cx + sign * 1.3, .5, "rubber", n=18)
            m.disc_x(wy, .5, cx + sign * 1.3 - .01 if sign > 0 else cx - 1.32, cx + sign * 1.32 if sign > 0 else cx - 1.29, .26, "steel", n=12)


# ---------- Inside: front of house

def tiled_floor(m, x0, y0, x1, y1, size, a, b):
    i, x = 0, x0
    while x < x1 - .01:
        j, y = 0, y0
        xe = min(x + size, x1)
        while y < y1 - .01:
            ye = min(y + size, y1)
            m.box(x, y, FLOOR - .02, xe, ye, FLOOR, a if (i + j) % 2 == 0 else b)
            y = ye
            j += 1
        x = xe
        i += 1


def iw(m, x0, y0, x1, y1, z0=0.0, z1=CEIL, mat="cream"):
    """An interior wall section."""
    m.sbox(x0, y0, z0, x1, y1, z1, mat)


def interior_walls(m):
    t = .1
    # The back of the dining room, then behind the counter
    iw(m, -W + .3, -16 - t, -12, -16 + t)              # back of the restrooms
    iw(m, 15.2, -16 - t, W - .3, -16 + t)              # back of the self-serve wall
    iw(m, -8 - t, -16 - t, -8 + t, -26)                # hall / counter and walk-ins
    iw(m, -8 - t, -28, -8 + t, -D + .3)                # inventory / kitchen, with its doorway at y -28..-26
    iw(m, -8, -19.4 - t, 1, -19.4 + t)                 # counter wall behind the soda machine
    iw(m, 1, -19.4 - t, 11, -19.4 + t, 0, 1.25)        # below the pass-through
    iw(m, 1, -19.4 - t, 11, -19.4 + t, 2.25, CEIL)     # above it
    iw(m, 11, -19.4 - t, 13, -19.4 + t)
    # Restrooms off the hall, each with its door
    iw(m, -12 - t, -16, -12 + t, -17.4)
    iw(m, -12 - t, -18.6, -12 + t, -21.4)
    iw(m, -12 - t, -22.6, -12 + t, -24)
    iw(m, -12 - t, -17.4, -12 + t, -18.6, 2.3, CEIL)
    iw(m, -12 - t, -21.4, -12 + t, -22.6, 2.3, CEIL)
    iw(m, -W + .3, -20 - t, -12, -20 + t)
    # Inventory room's front wall, with the door from the hall
    iw(m, -W + .3, -24 - t, -11, -24 + t)
    iw(m, -9, -24 - t, -8, -24 + t)
    iw(m, -11, -24 - t, -9, -24 + t, 2.3, CEIL)
    m.box(-8 - t, -28, 2.3, -8 + t, -26, CEIL, "cream")
    # Door trims
    for x0, y0, x1, y1, z in ((-12 - .14, -18.68, -12 + .14, -18.6, 2.3), (-12 - .14, -17.4, -12 + .14, -17.32, 2.3), (-12 - .14, -22.68, -12 + .14, -22.6, 2.3), (-12 - .14, -21.4, -12 + .14, -21.32, 2.3),
                              (-11.08, -24.14, -11, -23.86, 2.3), (-9, -24.14, -8.92, -23.86, 2.3), (-8.14, -28.08, -7.86, -28, 2.3), (-8.14, -26, -7.86, -25.92, 2.3)):
        m.box(x0, y0, FLOOR, x1, y1, z, "dark")
    for x0, y0, x1, y1 in ((-12.14, -18.68, -11.86, -17.32), (-12.14, -22.68, -11.86, -21.32), (-11.08, -24.14, -8.92, -23.86), (-8.14, -28.08, -7.86, -25.92)):
        m.box(x0, y0, 2.3, x1, y1, 2.38, "dark")
    # Signs
    m.box(-11.9, -16.02, 2.65, -8.1, -15.98, 3.2, "plum")
    m.label("RESTROOMS  -  STAFF", (-10, -15.97, 2.92), NORTH, .26, "cream", depth=.015, font=BOLD_FONT)
    for y, text in ((-18, "MEN"), (-22, "WOMEN")):
        m.label(text, (-11.88, y, 2.5), EAST, .15, "plum", depth=.01, font=BOLD_FONT)
    m.label("INVENTORY", (-10, -23.88, 2.55), NORTH, .18, "plum", depth=.01, font=BOLD_FONT)
    m.label("KITCHEN", (-8.12, -27, 2.55), WEST, .18, "plum", depth=.01, font=BOLD_FONT)
    m.box(13.1, -16.02, 2.55, 15.1, -15.98, 3, "plum")
    m.label("EMPLOYEES ONLY", (14.1, -15.97, 2.77), NORTH, .17, "cream", depth=.01, font=BOLD_FONT)
    for x in (13.3, 14.9):
        m.cyl(x, -16, 3, CEIL, .012, "dark", n=4)


def dining(m):
    """Checker floor, bun-backed booths, round tables, pendant pickle lights, the mural and the self-serve drinks."""
    tiled_floor(m, -W + .3, -16, W - .3, -.3, 1.2, "tile_a", "tile_b")
    # Booths with bun-shaped backs along both side walls
    for sx in (-1, 1):
        for yc in (-12.6, -7.6, -3.1):
            cx = sx * 17.3
            for dy in (-1, 1):
                yb = yc + dy * .95
                m.box(cx - 2, yb - .3, FLOOR, cx + 2, yb + .3, FLOOR + .46, "seat")
                back = yb + dy * .36
                m.box(cx - 2, back - .1, FLOOR, cx + 2, back + .1, FLOOR + .75, "seat")
                m.box(cx - 2, back - .12, FLOOR + .75, cx + 2, back + .12, FLOOR + 1.3, "orange")
                m.disc_y(cx - 1, FLOOR + 1.3, back - .12, back + .12, 1, "orange", n=24)
                m.disc_y(cx + 1, FLOOR + 1.3, back - .12, back + .12, 1, "orange", n=24)
                m.solid(cx - 2, yb - .3, 0, cx + 2, back + .1 if dy > 0 else yb + .3, 1)
                m.solid(cx - 2, back - .1 if dy < 0 else yb - .3, 0, cx + 2, yb + .3, 1)
            m.box(cx - 1.8, yc - .4, FLOOR + .72, cx + 1.8, yc + .4, FLOOR + .77, "wood")
            m.cyl(cx, yc, FLOOR, FLOOR + .72, .09, "steel", n=10)
            m.cyl(cx, yc, FLOOR, FLOOR + .03, .4, "dark", n=14)
            m.solid(cx - 1.8, yc - .4, 0, cx + 1.8, yc + .4, 1)
    # Round tables and chairs in the middle of the room, clear of the path from the doors to the counter
    rnd = random.Random(3)
    spots = ((-11.5, -3.2), (-11.5, -7.8), (-11.5, -12.4), (-6.4, -5.5), (-6.4, -10.2), (6.4, -5.5), (6.4, -10.2), (11.5, -3.2), (11.5, -7.8), (11.5, -12.4))
    for cx, cy in spots:
        m.cyl(cx, cy, FLOOR, FLOOR + .72, .06, "dark", n=8)
        m.cyl(cx, cy, FLOOR, FLOOR + .03, .32, "dark", n=12)
        m.cyl(cx, cy, FLOOR + .72, FLOOR + .77, .68, "wood", n=22)
        m.solid(cx - .55, cy - .55, 0, cx + .55, cy + .55, 1)
        for a in range(4):
            ang = a * math.pi / 2 + rnd.uniform(-.2, .2)
            sx_, sy_ = cx + 1.02 * math.cos(ang), cy + 1.02 * math.sin(ang)
            m.cyl(sx_, sy_, FLOOR, FLOOR + .44, .03, "dark", n=6)
            m.cyl(sx_, sy_, FLOOR + .44, FLOOR + .49, .22, "orange", n=12)
            bx, by = sx_ + .19 * math.cos(ang), sy_ + .19 * math.sin(ang)
            m.rod((bx, by, FLOOR + .49), (bx, by, FLOOR + .95), .1, "orange", n=8)
        pendant(m, cx, cy)
    for cx, cy in ((0, -3.5), (0, -8), (0, -12.4), (-17.3, -12.6), (-17.3, -7.6), (-17.3, -3.1), (17.3, -12.6), (17.3, -7.6), (17.3, -3.1)):
        pendant(m, cx, cy)
    for cx in (-14, -3, 3, 14):
        for cy in (-1.6, -9, -14.8):
            m.box(cx - .7, cy - .35, CEIL - .02, cx + .7, cy + .35, CEIL, "lamp")
    # Potato mural on the wall beside the restrooms
    mx0, mx1, z0, z1 = -19.6, -12.2, .7, 3.7
    y = -15.9
    m.box(mx0, y, z0, mx1, y + .02, z1, "plum")
    c = ((mx0 + mx1) / 2, 1.9)
    for i in range(14):
        a0, a1 = math.pi * (i / 14), math.pi * ((i + .5) / 14)
        r = 3.4
        pts = [(c[0], y + .03, c[1]), (c[0] + r * math.cos(a0), y + .03, min(z1, c[1] + r * math.sin(a0))), (c[0] + r * math.cos(a1), y + .03, min(z1, c[1] + r * math.sin(a1)))]
        m.add([pts[0], pts[1], pts[2]], [(0, 1, 2)], "orange")
    m.ball((c[0], y + .1, c[1]), .85, .08, 1.1, "potato", nu=24, nv=14)
    for s in (-1, 1):
        m.ball((c[0] + s * .3, y + .18, c[1] + .25), .2, .03, .25, "white", nu=14, nv=8)
        m.ball((c[0] + s * .3, y + .21, c[1] + .22), .1, .02, .13, "black", nu=12, nv=7)
    m.tube([(c[0] + .45 * math.cos(a), y + .18, c[1] - .05 + .3 * math.sin(a)) for a in (math.pi * (1.14 + .72 * i / 12) for i in range(13))], .04, "shoe", n=6)
    m.label("Fresh Cut!", (c[0], y + .04, 3.3), NORTH, .55, "neon_pink", tube=.016, font=SCRIPT_FONT)
    # Self-serve drinks and napkins by the back wall
    x0, x1 = 15.4, 19.5
    m.sbox(x0, -15.9, 0, x1, -15.2, .95, "teal")
    m.box(x0 - .03, -15.92, .95, x1 + .03, -15.17, 1.01, "inox")
    m.box(16, -15.85, 1.01, 18.8, -15.3, 1.85, "inox_dark")
    m.box(16.05, -15.31, 1.45, 18.75, -15.29, 1.82, "screen")
    for i in range(6):
        x = 16.3 + i * .44
        m.box(x, -15.31, 1.5, x + .3, -15.27, 1.78, ("red", "orange", "teal", "cheese", "plum", "lettuce")[i])
        m.box(x + .1, -15.28, 1.22, x + .2, -15.23, 1.42, "dark")
    m.box(15.5, -15.8, 1.01, 15.9, -15.4, 1.3, "steel")
    m.box(18.9, -15.8, 1.01, 19.4, -15.4, 1.2, "white")
    m.label("Drinks", (17.6, -15.83, 2.5), NORTH, .75, "neon_cyan", tube=.018, font=SCRIPT_FONT)
    for x in (-16, -8, 0, 8, 16):
        for y in (-4, -12):
            m.light(x, y, 2.7, "#FFE6BF", 11, 3.6)
    for x in (-3, 6):
        m.light(x, -17.7, 2.7, "#FFE6BF", 8, 2.4)


def pendant(m, cx, cy):
    """A hanging light shaped as a slice of pickle."""
    m.cyl(cx, cy, 3.1, CEIL, .014, "dark", n=6)
    m.cyl(cx, cy, 2.9, 3.1, .56, "pickle", n=22, r1=.22)
    m.cyl(cx, cy, 2.88, 2.9, .5, "pickle_face", n=22)
    m.cyl(cx, cy, 2.86, 2.88, .38, "lamp", n=16)


def order_counter(m):
    """The counter with its wavy cheese front, registers, lit menu boards, neon ORDER and PICKUP, and what stands behind it."""
    tiled_floor(m, -7.9, -19.3, 15.2, -16, 1.2, "tile_a", "tile_b")
    x0, x1, y0, y1 = -8, 13, -16.5, -15.5
    m.sbox(x0, y0, 0, x1, y1, 1.08, "wtile")
    m.box(x0 - .05, y0 - .05, 1.08, x1 + .05, y1 + .1, 1.16, "inox")
    wavy_trim_x(m, y1, y1 + .1, x0, x1, lambda x: 1.1, lambda x: 1.1 - .55 * drip(x * 1.1, .4), "orange", steps=80)
    # Registers with their screens to the staff, and the customer's card reader
    for x in (9.5, 6, 2.5):
        m.box(x - .24, -16.2, 1.16, x + .24, -15.75, 1.24, "dark")
        m.box(x - .24, -16.1, 1.24, x + .24, -16.06, 1.62, "dark")
        m.box(x - .2, -16.11, 1.28, x + .2, -16.1, 1.58, "kds")
        m.box(x + .35, -15.72, 1.16, x + .47, -15.62, 1.32, "dark")
    # Tray and bag ready at PICKUP
    for x in (-3.4, -5):
        m.box(x - .45, -16.2, 1.16, x + .45, -15.75, 1.19, "plum")
        paper_bag(m, x - .1, -16, 1.19)
    m.cyl(-1.6, -16, 1.16, 1.6, .16, "steel", n=12)
    # Queue rails
    for x in (2.5, 6, 9.5):
        for y in (-14.9, -11.9):
            m.cyl(x + 1.4, y, FLOOR, 1.1, .03, "inox", n=8)
        m.rod((x + 1.4, -14.9, 1.1), (x + 1.4, -11.9, 1.1), .025, "inox", n=6)
        m.solid(x + 1.37, -14.9, 0, x + 1.43, -11.9, 1.1)
    # Back wall: lit menus, plum fascia with its wave, and neon
    y = -19.3
    m.box(-7.9, y, 2.3, 13, y + .03, 3.95, "plum")
    wavy_trim_x(m, y + .03, y + .07, -7.9, 13, lambda x: 3.05, lambda x: 3.05 - .25 * drip(x * 1.3, 2), "orange", steps=60)
    m.label("ORDER", (6, y + .1, 3.45), NORTH, .68, "neon_amber", tube=.02, font=BOLD_FONT)
    m.label("PICKUP", (-3.3, y + .1, 3.45), NORTH, .68, "neon_cyan", tube=.02, font=BOLD_FONT)
    colours = ["orange", "red", "cheese", "teal", "tomato", "fry", "lettuce"]
    for i, x in enumerate((11.5, 8.2, 4.9, 1.6)):
        m.box(x - 1.5, y + .03, 2.32, x + 1.5, y + .06, 2.82, "screen")
        for k in range(4):
            sx = x - 1.2 + k * .8
            m.box(sx - .3, y + .06, 2.4, sx + .3, y + .07, 2.76, colours[(i + k) % 7])
    # Back counter with soda, shake machine, ice and cups, in front of the walk-ins
    bx0, bx1, by0, by1 = -7.8, .9, -19.3, -18.5
    m.sbox(bx0, by0, 0, bx1, by1, .95, "inox_dark")
    m.box(bx0, by0, .95, bx1, by1 + .04, 1.0, "inox")
    m.box(-7.5, -19.2, 1.0, -5.4, -18.6, 1.95, "inox_dark")
    m.box(-7.45, -18.61, 1.5, -5.45, -18.59, 1.92, "screen")
    for i in range(5):
        x = -7.3 + i * .4
        m.box(x, -18.6, 1.55, x + .28, -18.56, 1.86, ("red", "orange", "teal", "cheese", "plum")[i])
        m.box(x + .09, -18.58, 1.25, x + .19, -18.52, 1.42, "dark")
    m.box(-7.45, -18.58, 1.0, -5.45, -18.5, 1.03, "dark")
    m.box(-5, -19.2, 1.0, -3.8, -18.55, 2.05, "inox")           # shake machine
    for x in (-4.65, -4.15):
        m.cyl(x, -18.75, 1.72, 2.02, .16, "white", n=14)
        m.box(x - .06, -18.56, 1.3, x + .06, -18.5, 1.42, "dark")
    m.box(-3.4, -19.2, 1.0, -2.2, -18.6, 1.3, "inox_dark")      # ice bin
    m.box(-3.32, -19.12, 1.3, -2.28, -18.68, 1.31, "white")
    for i in range(4):                                          # cup towers
        x = -1.7 + i * .6
        for k in range(8):
            m.cyl(x, -18.95, 1.0 + k * .07, 1.1 + k * .07, .07 + .004 * i, "white" if k % 3 else "teal", n=10, r1=.09 + .004 * i, smooth=False)
    # Pass-through to the kitchen, its shelf under heat lamps
    m.box(1, -19.6, 1.25, 11, -18.9, 1.31, "inox")
    m.sbox(1, -19.3, 0, 11, -18.6, 1.0, "inox_dark")
    m.box(.95, -19.35, 1.0, 11.05, -18.55, 1.05, "inox")
    for x in range(2, 11, 2):
        m.rod((x, -19.35, 2.25), (x, -19.35, 1.95), .012, "dark", n=6)
        m.cyl(x, -19.35, 1.78, 1.95, .2, "inox_dark", n=12, r1=.06)
        m.cyl(x, -19.35, 1.77, 1.78, .14, "heat", n=10)
    for x in (2.2, 3.4, 5, 6.2, 8.2, 9.8):
        burger_wrap(m, x, -19.25, 1.31)
    for x in (4.2, 7.2, 9):
        fry_carton(m, x, -19.2, 1.31)
    # Ticket rail with its orders on the kitchen side
    m.box(1, -19.62, 2.1, 11, -19.58, 2.16, "inox")
    rnd = random.Random(8)
    for i in range(12):
        x = rnd.uniform(1.3, 10.6)
        m.box(x, -19.63, 1.88, x + .12, -19.62, 2.12, "white")


def paper_bag(m, x, y, z):
    m.hexa([(x - .14, y - .09, z), (x + .14, y - .09, z), (x + .14, y + .09, z), (x - .14, y + .09, z),
            (x - .12, y - .08, z + .3), (x + .12, y - .08, z + .3), (x + .12, y + .08, z + .3), (x - .12, y + .08, z + .3)], "card")
    m.box(x - .12, y - .08, z + .3, x + .12, y + .08, z + .34, "card_dark")
    m.box(x - .08, y + .09, z + .1, x + .08, y + .095, z + .22, "orange")


def burger_wrap(m, x, y, z):
    m.lathe(x, y, [(0, z), (.1, z), (.12, z + .03), (.11, z + .07), (.05, z + .1), (0, z + .1)], "cheese", n=12)


def fry_carton(m, x, y, z):
    m.hexa([(x - .07, y - .04, z), (x + .07, y - .04, z), (x + .07, y + .04, z), (x - .07, y + .04, z),
            (x - .09, y - .05, z + .13), (x + .09, y - .05, z + .13), (x + .09, y + .05, z + .13), (x - .09, y + .05, z + .13)], "red")
    for i in range(6):
        fx = x - .07 + i * .028
        m.box(fx, y - .03 + (i % 2) * .03, z + .09, fx + .013, y - .017 + (i % 2) * .03, z + .2 + .03 * (i % 3), "fry")


def restrooms(m):
    for y0, y1, tint in ((-20, -16, "teal"), (-24, -20, "plum")):
        tiled_floor(m, -W + .3, y0, -12, y1, .8, "white", "tile_a")
        m.box(-W + .32, y0 + .1, FLOOR, -W + .36, y1 - .1, 1.3, tint)
        ym = (y0 + y1) / 2
        # Stall, toilet, sink and mirror
        m.box(-19.65, y0 + .12, FLOOR + .15, -18, y0 + .15, 2.1, tint)
        m.solid(-19.7, y0 + .12, 0, -18, y0 + .15, 2.1)
        m.cyl(-19, ym + .6, FLOOR, FLOOR + .42, .22, "white", n=16, r1=.27)
        m.ball((-19, ym + .6, FLOOR + .44), .28, .34, .05, "white", nu=16, nv=6)
        m.box(-19.68, ym + .4, FLOOR + .42, -19.42, ym + .8, FLOOR + .95, "white")
        m.solid(-19.7, ym + .3, 0, -18.75, ym + .9, .9)
        m.box(-14.4, y1 - .32, .95, -12.9, y1 - .12, 1.02, "white")
        m.solid(-14.4, y1 - .6, 0, -12.9, y1 - .1, .95)
        m.cyl(-13.65, y1 - .34, .84, .96, .22, "white", n=14, r1=.26)
        m.rod((-13.65, y1 - .14, 1.05), (-13.65, y1 - .3, 1.1), .018, "inox", n=6)
        m.box(-14.5, y1 - .12, 1.25, -12.8, y1 - .1, 2.2, "mirror")
        m.box(-W + 3.6, ym - .5, CEIL - .02, -W + 4.8, ym + .5, CEIL, "lamp")
        m.light(-16, ym, 2.7, "#FFF1DC", 6.5, 2.2)


# ---------- Back of house

def steel_table(m, x0, y0, x1, y1, h=.92):
    """A stainless work table with an undershelf."""
    m.box(x0, y0, h - .05, x1, y1, h, "inox")
    m.box(x0 + .05, y0 + .05, FLOOR + .25, x1 - .05, y1 - .05, FLOOR + .28, "inox_dark")
    for x in (x0 + .05, x1 - .05):
        for y in (y0 + .05, y1 - .05):
            m.cyl(x, y, FLOOR, h - .05, .025, "inox", n=8)
    m.solid(x0, y0, 0, x1, y1, h)


def pan(m, x, y, w, d, z, fill):
    """A hotel pan set in the table: steel rim and whatever it holds."""
    m.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + .03, "inox_dark")
    m.box(x - w / 2 + .015, y - d / 2 + .015, z + .03, x + w / 2 - .015, y + d / 2 - .015, z + .035, fill)


def slices(m, x, y, z, mat, r=.04, count=7, rnd=None):
    """A little pile of sliced stuff sitting proud of its pan."""
    rnd = rnd or random
    for i in range(count):
        m.cyl(x + rnd.uniform(-.09, .09), y + rnd.uniform(-.09, .09), z, z + .012, r, mat, n=8, smooth=False)


def kitchen_shell(m):
    tiled_floor(m, -7.9, -D + .32, W - .32, -19.5, .9, "quarry_a", "quarry_b")
    # Teal tile to shoulder height, and steel wall panels behind the cook line
    y = -D + .32
    m.box(-7.9, y, FLOOR, W - .32, y + .02, 2.0, "wtile")
    m.box(-7.3, y + .02, FLOOR, 12.8, y + .04, 3.3, "inox")
    x = W - .32
    m.box(x - .02, -D + .32, FLOOR, x, PICKUP_Y[0], 2.0, "wtile")
    m.box(x - .02, PICKUP_Y[1], FLOOR, x, -16.1, 2.0, "wtile")
    m.box(-7.9 + 0, -D + .32, FLOOR, -7.88, -28, 2.0, "wtile")
    m.box(-7.9, -26, FLOOR, -7.88, -23.4, 2.0, "wtile")
    # Black anti-fatigue mats along the line and a floor drain up the middle
    m.box(-7, -30.65, FLOOR, 12.5, -29.75, FLOOR + .015, "rubber")
    m.box(-6.5, -28.4, FLOOR, 12, -28.15, FLOOR + .006, "inox_dark")
    for i in range(70):
        m.box(-6.45 + i * .265, -28.38, FLOOR + .006, -6.4 + i * .265, -28.17, FLOOR + .008, "black")
    # Bright panel lights
    for cx in (-3, 3, 9, 15):
        for cy in (-22, -27.5):
            m.box(cx - 1, cy - .32, CEIL - .02, cx + 1, cy + .32, CEIL, "lamp")
    for x in (-4, 3, 10, 16.5):
        for y in (-22.5, -28.5):
            m.light(x, y, 2.7, "#FFF1DC", 10.5, 4)


def hood(m):
    """The big stainless exhaust hood the whole cook line works under, with its filters and lights."""
    x0, x1 = -7.3, 12.8
    y0, y1 = -31.68, -29.7
    m.hexa([(x0, y0, 2.5), (x1, y0, 2.5), (x1, y1, 2.5), (x0, y1, 2.5), (x0, y0, 3.5), (x1, y0, 3.5), (x1, -30.6, 3.5), (x0, -30.6, 3.5)], "inox")
    m.box(x0 + .05, y0 + .05, 2.46, x1 - .05, y1 - .05, 2.5, "dark")
    x = x0 + .25
    while x < x1 - .6:
        m.box(x, -30.9, 2.44, x + .52, -29.85, 2.46, "inox_dark")
        for k in range(6):
            m.box(x + .05 + k * .08, -30.88, 2.43, x + .08 + k * .08, -29.87, 2.44, "steel")
        x += .58
    for lx in (-5, -.5, 4, 8.5, 11.5):
        m.box(lx - .4, -31.3, 2.45, lx + .4, -31.05, 2.46, "lamp")
    for lx in (-5, 0, 5, 10):      # ducts up through the ceiling to the roof fans
        m.cyl(lx, -30.8, 3.5, CEIL, .5, "inox", n=14)


def line_base(m, x0, x1, h=.92, mat="inox"):
    """Body of a cook line unit, with a control strip along its front."""
    y0, y1 = -31.68, -30.72
    m.sbox(x0, y0, 0, x1, y1, h, mat)
    m.box(x0 + .02, y1, .75, x1 - .02, y1 + .012, h - .02, "inox_dark")
    m.box(x0 + .03, y1, .22, x1 - .03, y1 + .008, .68, "inox")
    m.box(x0 + .05, y1 + .008, .62, x1 - .05, y1 + .03, .64, "inox_dark")
    m.box(x0, y0, h, x1, y0 + .12, h + .22, "inox_dark")      # splash
    return y0 + .12, y1


def knobs(m, x0, x1, count, mat="dark"):
    for i in range(count):
        x = x0 + (x1 - x0) * (i + .5) / count
        m.disc_y(x, .84, -30.72, -30.67, .035, mat, n=10)


def range_top(m, x0, x1):
    y0, y1 = line_base(m, x0, x1)
    m.box(x0 + .03, y0, .92, x1 - .03, y1 - .02, .93, "black")
    for i in range(3):
        for j in range(2):
            cx = x0 + (x1 - x0) * (i + .5) / 3
            cy = y0 + (y1 - y0) * (j + .5) / 2
            m.cyl(cx, cy, .93, .95, .15, "dark", n=14)
            m.cyl(cx, cy, .95, .955, .09, "ember", n=12)
            m.box(cx - .19, cy - .012, .95, cx + .19, cy + .012, .97, "dark")
            m.box(cx - .012, cy - .19, .95, cx + .012, cy + .19, .97, "dark")
    knobs(m, x0, x1, 6)
    m.cyl(x0 + .4, -31.28, .97, 1.2, .18, "inox", n=18)              # stock pot
    m.cyl(x0 + .4, -31.28, 1.2, 1.215, .19, "inox_dark", n=18)
    m.cyl(x1 - .4, -30.98, .97, 1.08, .17, "inox_dark", n=18)         # sauce pan
    m.rod((x1 - .4, -30.81, 1.05), (x1 - .4, -30.45, 1.08), .012, "dark", n=6)


def charbroiler(m, x0, x1):
    y0, y1 = line_base(m, x0, x1)
    m.box(x0 + .05, y0, .9, x1 - .05, y1 - .03, .94, "black")
    m.box(x0 + .08, y0 + .03, .94, x1 - .08, y1 - .06, .945, "ember")
    x = x0 + .1
    while x < x1 - .1:
        m.box(x, y0 + .01, .95, x + .022, y1 - .04, .975, "dark")
        x += .06
    knobs(m, x0, x1, 4, "red")
    rnd = random.Random(14)
    for _ in range(8):
        cx, cy = rnd.uniform(x0 + .2, x1 - .2), rnd.uniform(y0 + .15, y1 - .15)
        m.cyl(cx, cy, .975, .998, .075, "patty", n=12)
        for k in (-.03, 0, .03):      # grill marks
            m.box(cx - .05, cy + k - .004, .998, cx + .05, cy + k + .004, .999, "black")


def griddle(m, x0, x1, seed):
    y0, y1 = line_base(m, x0, x1)
    m.box(x0 + .03, y0, .92, x1 - .03, y1 - .03, .95, "inox_dark")
    m.box(x0 + .03, y1 - .05, .95, x1 - .03, y1 - .03, .985, "inox")      # grease lip
    m.box(x0 + .03, y0 + .01, .95, x0 + .05, y1 - .05, .985, "inox")
    m.box(x1 - .05, y0 + .01, .95, x1 - .03, y1 - .05, .985, "inox")
    knobs(m, x0, x1, 4)
    rnd = random.Random(seed)
    # Rows of patties at different stages, some with cheese melted on
    for i in range(int((x1 - x0) / .22)):
        for j in range(3):
            if rnd.random() < .78:
                cx, cy = x0 + .2 + i * .22, y0 + .16 + j * .24
                m.cyl(cx, cy, .95, .972, .085, "patty", n=12)
                if rnd.random() < .4:
                    m.box(cx - .07, cy - .07, .972, cx + .07, cy + .07, .976, "cheese")
    m.box(x0 + .3, y1 - .1, .986, x0 + .42, y1 + .02, .99, "inox")       # scraper
    m.rod((x0 + .36, y1 - .02, .99), (x0 + .36, y1 + .22, 1.03), .012, "dark", n=6)


def fryers(m, x0, count, width):
    """A bank of fryers: oil vats, two baskets each, hanging ready or down in the oil."""
    for i in range(count):
        a, b = x0 + i * width, x0 + (i + 1) * width
        y0, y1 = line_base(m, a, b, h=.95)
        m.box(a + .03, y0, .95, b - .03, y1 - .03, .955, "inox")
        m.box(a + .08, y0 + .05, .955, b - .08, y1 - .1, .96, "oil")
        # Basket hanger bar
        m.box(a + .1, y0 - .06, 1.12, b - .1, y0, 1.15, "inox_dark")
        m.disc_y((a + b) / 2, .84, y1, y1 + .04, .05, "red", n=12)
        m.box(a + .12, y1, .78, a + .32, y1 + .025, .9, "kds")
        for s, lifted in ((a + width * .29, i % 2 == 0), (a + width * .71, i % 3 != 1)):
            basket(m, s, y0 + .34, lifted)
    m.box(x0 - .02, -31.68, 1.15, x0 + count * width + .02, -31.56, 1.4, "inox_dark")


def basket(m, x, y, lifted):
    """A wire fry basket, up on its hanger draining or down in the oil, with its long handle out front."""
    z = 1.0 if lifted else .9
    w, d, h = .15, .2, .16
    for zz in (z, z + h / 2, z + h):
        m.box(x - w, y - d, zz, x + w, y - d + .008, zz + .008, "steel")
        m.box(x - w, y + d - .008, zz, x + w, y + d, zz + .008, "steel")
        m.box(x - w, y - d, zz, x - w + .008, y + d, zz + .008, "steel")
        m.box(x + w - .008, y - d, zz, x + w, y + d, zz + .008, "steel")
    for cx in (x - w, x + w):
        for cy in (y - d, y + d):
            m.box(cx - .005, cy - .005, z, cx + .005, cy + .005, z + h, "steel")
    m.box(x - w, y - d, z, x + w, y + d, z + .01, "steel")
    rnd = random.Random(int(x * 100))
    for _ in range(14):
        fx, fy = x + rnd.uniform(-w + .02, w - .05), y + rnd.uniform(-d + .02, d - .05)
        zf = z + .02 + rnd.uniform(0, .07)
        if rnd.random() < .5:
            m.box(fx, fy, zf, fx + .09, fy + .012, zf + .012, "fry")
        else:
            m.box(fx, fy, zf, fx + .012, fy + .09, zf + .012, "fry")
    m.rod((x, y + d, z + h), (x, y + d + .32, z + h + .12), .012, "inox", n=6)
    m.rod((x, y + d + .32, z + h + .12), (x, y + d + .46, z + h + .15), .018, "black", n=6)


def fry_dump(m, x0, x1):
    """Where baskets are tipped out: a pile of hot fries under a heat lamp, with scoop and cartons ready."""
    y0, y1 = line_base(m, x0, x1)
    m.box(x0 + .04, y0, .92, x1 - .04, y1 - .04, .94, "inox_dark")
    rnd = random.Random(5)
    for _ in range(90):
        cx, cy = rnd.uniform(x0 + .12, x1 - .22), rnd.uniform(y0 + .08, y1 - .15)
        ang = rnd.uniform(0, 3.14)
        ln = rnd.uniform(.04, .07)
        z = .95 + rnd.uniform(0, .05)
        m.rod((cx - ln * math.cos(ang), cy - ln * math.sin(ang), z), (cx + ln * math.cos(ang), cy + ln * math.sin(ang), z + .004), .008, "fry", n=4)
    for lx in (x0 + (x1 - x0) * .3, x0 + (x1 - x0) * .7):
        m.cyl(lx, -31.1, 1.55, 1.74, .19, "inox_dark", n=12, r1=.05)
        m.cyl(lx, -31.1, 1.54, 1.55, .13, "heat", n=10)
        m.cyl(lx, -31.1, 1.74, 2.46, .008, "dark", n=4)
    m.rod((x1 - .2, y1 - .08, .95), (x1 - .35, y1 + .1, 1.1), .012, "inox", n=6)


def cook_line(m):
    """Along the back wall, under the hood: range, charbroiler, two griddles, a landing shelf, the fry dump and the fryers."""
    range_top(m, -7.2, -4.8)
    charbroiler(m, -4.75, -2.6)
    griddle(m, -2.55, .45, 31)
    griddle(m, .5, 3.5, 47)
    line_base(m, 3.55, 4.65)
    m.box(3.57, -31.56, .92, 4.63, -30.74, .95, "inox")
    for x in (3.85, 4.35):
        pan(m, x, -31.12, .4, .5, .95, "bun")
    fry_dump(m, 4.7, 6.2)
    fryers(m, 6.25, 5, 1.1)
    # Oil caddy at the end of the fryers
    m.sbox(11.85, -31.6, 0, 12.55, -30.8, .85, "inox_dark")
    m.cyl(12.2, -31.2, .85, 1.1, .28, "inox", n=16)
    for sx in (11.95, 12.45):
        m.disc_x(-30.85, .1, sx - .03, sx + .03, .1, "rubber", n=10)
    # Utensils hanging on a rail over the back splash
    m.box(-7, -31.62, 1.75, 3.4, -31.6, 1.78, "inox")
    for i, x in enumerate(a * .55 - 6.7 for a in range(18)):
        m.box(x - .006, -31.6, 1.45, x + .006, -31.59, 1.76, "steel")
        if i % 3 == 0:
            m.box(x - .05, -31.6, 1.33, x + .05, -31.59, 1.45, "inox_dark")
        elif i % 3 == 1:
            m.cyl(x, -31.59, 1.38, 1.46, .05, "steel", n=8)
        else:
            m.box(x - .02, -31.6, 1.27, x + .02, -31.59, 1.45, "dark")
    hood(m)


def prep_station(m):
    """The ingredient prep station: tables down the middle of the room, things being washed, cut and portioned into pans."""
    rnd = random.Random(61)
    y0, y1 = -26.7, -25.1
    steel_table(m, -7, y0, -3.1, y1)
    steel_table(m, -3, y0, 1, y1)
    t = .92
    # Boards and knives, with whole produce waiting and cut produce landing
    for x, whole, r, cut in ((-6.2, "tomato", .055, "tomato"), (-4.5, "onion", .05, "onion"), (-2.2, "lettuce", .1, "lettuce"), (-.5, "pickle", .03, "pickle_face")):
        m.box(x - .32, y0 + .5, t, x + .32, y0 + 1.1, t + .025, "white" if whole != "lettuce" else "lettuce")
        m.box(x - .32, y0 + .5, t + .024, x + .32, y0 + 1.1, t + .026, "white")
        m.box(x + .05, y0 + .68, t + .026, x + .25, y0 + .71, t + .032, "inox")
        m.box(x - .08, y0 + .68, t + .026, x + .05, y0 + .71, t + .04, "black")
        for i in range(10):
            bx, by = x + rnd.uniform(-.28, .28), y1 - rnd.uniform(.09, .28)
            m.ball((bx, by, t + r), r, r, r * .9, whole, nu=10, nv=7)
        slices(m, x - .12, y0 + .86, t + .026, cut, r=r * .8, count=8, rnd=rnd)
    # A row of filled pans along the front edge
    fills = ("tomato", "onion", "lettuce", "pickle_face", "cheese", "tomato", "lettuce", "onion", "pickle_face", "cheese")
    for i, fill in enumerate(fills):
        x = -6.7 + i * .79
        pan(m, x, y0 + .22, .34 + .36, .32, t, fill)
        slices(m, x, y0 + .22, t + .035, fill, r=.05, count=9, rnd=rnd)
    # Bulk produce and tubs on the undershelves
    for x in (-6.2, -5, -3.7, -2.3, -1, .3):
        m.box(x - .45, y0 + .3, FLOOR + .28, x + .45, y1 - .3, FLOOR + .6, rnd.choice(("white", "inox_dark", "card")))
    # Overshelf with labels, order rail and the tomato slicer
    for x in (-6.9, -3.05, .9):
        m.cyl(x, y0 + .8, t, 1.72, .016, "inox", n=6)
    m.box(-7, y0 + .55, 1.7, 1, y0 + 1.05, 1.73, "inox")
    for x in (-6.5, -4.8, -3.4, -1.9, -.3):
        m.box(x - .3, y0 + .6, 1.73, x + .3, y0 + 1, 1.9, rnd.choice(("white", "teal")))
    m.box(-3.05 - .2, y1 - .32, t, -3.05 + .2, y1 - .06, t + .06, "inox_dark")      # slicer
    m.rod((-3.05, y1 - .06, t + .06), (-3.05, y1 - .06, t + .32), .015, "inox", n=6)
    m.rod((-3.05, y1 - .06, t + .32), (-3.05, y1 - .32, t + .3), .015, "red", n=6)
    # Hand and veg sink on the wall by the walk-ins
    m.sbox(-.4, -23.3, 0, 1, -22.7, .9, "inox")
    m.box(-.3, -23.2, .86, .9, -22.8, .9, "inox_dark")
    m.rod((.3, -23.28, .9), (.3, -23.28, 1.25), .018, "inox", n=6)
    m.rod((.3, -23.28, 1.25), (.3, -23.02, 1.18), .018, "inox", n=6)
    m.box(-5, y0 + .77, 2.0, -3, y0 + .79, 2.45, "plum")
    m.label("PREP", (-4, y0 + .8, 2.22), NORTH, .3, "cream", depth=.01, font=BOLD_FONT)
    m.label("PREP", (-4, y0 + .76, 2.22), SOUTH, .3, "cream", depth=.01, font=BOLD_FONT)
    for sx in (-4.8, -3.2):
        m.cyl(sx, y0 + .78, 2.45, CEIL, .01, "dark", n=4)


def build_station(m):
    """Burger build: a refrigerated rail of toppings, bun toaster, wrap paper, order screens and heat lamps."""
    rnd = random.Random(77)
    x0, x1, y0, y1 = 3, 11.4, -24.8, -23.2
    m.sbox(x0, y0, 0, x1, y1, .95, "inox")
    m.box(x0, y0, .95, x1, y1 + .05, .97, "inox")
    for i in range(6):                     # fridge drawers
        dx = x0 + .1 + i * 1.38
        m.box(dx, y0 - .01, .25, dx + 1.3, y0, .85, "inox_dark")
        m.box(dx + .3, y0 - .04, .78, dx + 1, y0 - .01, .81, "inox")
    # Cold rail of toppings on the kitchen side
    m.box(x0 + .05, y0 + .05, .97, x1 - .05, y0 + .55, 1.1, "inox_dark")
    fills = ("tomato", "lettuce", "onion", "pickle_face", "cheese", "white", "red", "cheese", "lettuce", "tomato", "onion", "pickle_face")
    for i, f in enumerate(fills):
        x = x0 + .4 + i * .66
        pan(m, x, y0 + .3, .58, .4, 1.08, f)
        slices(m, x, y0 + .3, 1.115, f, r=.05, count=7, rnd=rnd)
    # Build space: wrap paper, buns with their bases dressed, ready to close up
    for i in range(9):
        x = x0 + .5 + i * .9
        m.box(x - .2, y1 - .55, .97, x + .2, y1 - .15, .975, "white")
        m.lathe(x, y1 - .35, [(0, .975), (.095, .975), (.1, .99), (0, 1.0)], "bun_low", n=12)
        if i % 3 != 2:
            m.lathe(x, y1 - .35, [(0, 1.0), (.09, 1.0), (.09, 1.02), (0, 1.02)], "patty", n=12)
        if i % 3 == 0:
            m.lathe(x, y1 - .35, [(0, 1.02), (.1, 1.02), (.1, 1.03), (0, 1.03)], "lettuce", n=12)
    # Conveyor bun toaster at the end
    m.box(10.6, y1 - .6, .97, 11.35, y1 - .05, 1.4, "inox_dark")
    m.box(10.6, y1 - .05, 1.05, 11.35, y1, 1.15, "dark")
    m.box(10.6, y1 - .9, .97, 11.35, y1 - .6, 1.02, "inox")
    for i in range(6):
        m.lathe(10.75 + i * .12, y1 - .75, [(0, 1.02), (.05, 1.02), (.055, 1.04), (0, 1.05)], "bun", n=10)
    # Screens and lamps on a frame over the table
    for x in (x0 + .2, (x0 + x1) / 2, x1 - .2):
        m.cyl(x, (y0 + y1) / 2, .97, 2.35, .022, "inox", n=8)
    m.box(x0 + .1, (y0 + y1) / 2 - .03, 2.3, x1 - .1, (y0 + y1) / 2 + .03, 2.36, "inox")
    for x in (4.5, 7.2, 9.9):
        m.box(x - .4, (y0 + y1) / 2 - .03, 1.82, x + .4, (y0 + y1) / 2 + .03, 2.3, "dark")
        for sy, s in (((y0 + y1) / 2 + .031, 1), ((y0 + y1) / 2 - .032, -1)):
            m.box(x - .37, sy, 1.85, x + .37, sy + .001, 2.27, "kds")
    for x in (3.8, 5.2, 6.6, 8, 9.4):
        m.rod((x, (y0 + y1) / 2, 2.3), (x, y1 - .35, 1.75), .012, "dark", n=4)
        m.cyl(x, y1 - .35, 1.58, 1.75, .17, "inox_dark", n=12, r1=.05)
        m.cyl(x, y1 - .35, 1.57, 1.58, .12, "heat", n=10)
    m.box(6.2, -23.98, 2.5, 8.2, -23.96, 2.95, "plum")
    for y_, r in ((-23.95, NORTH), (-23.99, SOUTH)):
        m.label("BUILD", (7.2, y_, 2.72), r, .3, "cream", depth=.01, font=BOLD_FONT)
    for sx in (6.4, 8):
        m.cyl(sx, -23.97, 2.95, CEIL, .01, "dark", n=4)


def walk_ins(m):
    """Walk-in cooler and freezer, built into the kitchen's corner, with fridge and freezer doors."""
    x0, x1, x2, y0, y1 = -7.9, -4.2, -.5, -23.4, -19.5
    for a, b, title, temp, tint in ((x0, x1, "COOLER", "38 F", "neon_green"), (x1, x2, "FREEZER", "-10 F", "neon_cyan")):
        m.sbox(a, y0, 0, b, y1, 3.3, "inox")
        m.box(a, y0 - .01, 3.0, b, y0, 3.3, "inox_dark")
        m.label(title, ((a + b) / 2, y0 - .012, 3.15), SOUTH, .17, "white", depth=.005, font=BOLD_FONT)
        cx = (a + b) / 2
        m.box(cx - .65, y0 - .08, FLOOR, cx + .65, y0, 2.35, "inox_dark")
        m.box(cx - .6, y0 - .1, FLOOR + .05, cx + .6, y0 - .08, 2.3, "inox")
        m.box(cx + .35, y0 - .17, .95, cx + .42, y0 - .1, 1.6, "dark")
        m.box(cx - .63, y0 - .12, 1.8, cx - .55, y0 - .09, 1.95, "steel")
        m.box(cx - .63, y0 - .12, .6, cx - .55, y0 - .09, .75, "steel")
        m.box(cx + .72, y0 - .03, 1.75, cx + 1.15, y0, 2.0, "dark")
        m.label(temp, (cx + .935, y0 - .035, 1.875), SOUTH, .1, tint, tube=.004, font=BOLD_FONT)


def reach_ins(m):
    """A wall of reach-in fridges in the far corner, and the fry bagging station."""
    for i in range(3):
        a = 13 + i * 1.65
        m.sbox(a, -31.68, 0, a + 1.6, -30.9, 2.1, "inox")
        m.box(a + .03, -30.9, .15, a + 1.57, -30.87, 2.05, "inox_dark")
        m.box(a + .05, -30.87, .2, a + 1.55, -30.85, 2, "inox")
        m.box(a + 1.4, -30.85, 1, a + 1.46, -30.8, 1.5, "dark")
        m.box(a + .2, -30.86, 1.6, a + .6, -30.85, 1.8, "dark")
    rnd = random.Random(90)
    # Fry station: bagging table with cartons and a heated bin of fries
    x0, x1, y0, y1 = 13.6, 17.6, -28.5, -27.1
    steel_table(m, x0, y0, x1, y1)
    t = .92
    m.box(14, y0 + .2, t, 15.3, y1 - .2, t + .12, "inox_dark")
    m.box(14.06, y0 + .26, t + .12, 15.24, y1 - .26, t + .13, "fry")
    for _ in range(50):
        fx, fy = rnd.uniform(14.1, 15.15), rnd.uniform(y0 + .3, y1 - .35)
        m.box(fx, fy, t + .13, fx + .012, fy + .06, t + .16 + rnd.uniform(0, .03), "fry")
    for lx in (14.3, 15):
        m.cyl(lx, (y0 + y1) / 2, 1.6, 1.8, .2, "inox_dark", n=12, r1=.06)
        m.cyl(lx, (y0 + y1) / 2, 1.59, 1.6, .14, "heat", n=10)
        m.cyl(lx, (y0 + y1) / 2, 1.8, 2.5, .012, "dark", n=4)
    m.box(14, (y0 + y1) / 2 - .02, 2.5, 15.3, (y0 + y1) / 2 + .02, 2.54, "inox")
    for sx in (14, 15.3):
        m.cyl(sx, (y0 + y1) / 2, 2.54, CEIL, .012, "inox", n=4)
    for i in range(14):
        fry_carton(m, 15.6 + (i % 7) * .27, y0 + .3 + (i // 7) * .45, t)
    for i in range(5):
        paper_bag(m, 15.8 + i * .34, y1 - .2, t)


def dish_pit(m):
    """Three-compartment sink, dish machine and drying racks down the east wall."""
    x0, x1 = W - 1.15, W - .34
    y0, y1 = -31.6, -26.4
    m.sbox(x0, y0 + .1, 0, x1, y1, .9, "inox")
    for i in range(3):
        a = -31.3 + i * .85
        m.box(x0 + .08, a, .85, x1 - .08, a + .72, .91, "inox_dark")
        m.box(x0 + .09, a + .01, .85, x1 - .09, a + .71, .86, "porthole")
        m.rod((x1 - .05, a + .36, .91), (x1 - .05, a + .36, 1.25), .018, "inox", n=6)
        m.rod((x1 - .05, a + .36, 1.25), (x1 - .3, a + .36, 1.18), .018, "inox", n=6)
    m.box(x0 + .04, y0 + 3.0, .9, x1 - .04, y0 + 4, 1.95, "inox")          # dish machine
    m.box(x0 + .02, y0 + 3.1, 1.1, x0 + .04, y0 + 3.9, 1.8, "inox_dark")
    m.box(x0 - .02, y0 + 3.4, 1.82, x0 + .02, y0 + 3.6, 1.86, "dark")
    for k in range(2):
        m.box(x0 + .05, y0 + 4.05, 1.3 + k * .5, x1 - .05, y1, 1.33 + k * .5, "inox")
    rnd = random.Random(44)
    for i in range(9):
        m.box(x0 + .1, y0 + 4.1 + i * .12, 1.33, x1 - .1, y0 + 4.11 + i * .12, 1.33 + rnd.uniform(.15, .3), "white")
        m.box(x0 + .1, y0 + 4.1 + i * .12, 1.83, x1 - .1, y0 + 4.11 + i * .12, 1.83 + rnd.uniform(.1, .25), rnd.choice(("inox", "inox_dark")))
    m.box(x0 - .02, y0 + .25, 2.15, x1, y1 - .5, 2.19, "inox")
    for i in range(10):
        m.cyl((x0 + x1) / 2, y0 + .5 + i * .42, 2.19, 2.32, .13, rnd.choice(("inox", "inox_dark", "steel")), n=12)


def drive_station(m):
    """The drive-through station: pickup window counter with its till and headset, cup and bag racks, and a shake and soda island."""
    x0, x1 = W - 1.1, W - .32
    y0, y1 = -25.8, -17.6
    m.sbox(x0, y0, 0, x1, y1, .94, "inox_dark")
    m.box(x0 - .03, y0, .94, x1, y1, .99, "inox")
    # Till and order screen at the window, facing the worker
    ym = (PICKUP_Y[0] + PICKUP_Y[1]) / 2
    m.box(x0 + .05, ym - .3, .99, x0 + .55, ym + .3, 1.08, "dark")
    m.hexa([(x0 + .24, ym - .28, 1.08), (x0 + .34, ym - .28, 1.08), (x0 + .34, ym + .28, 1.08), (x0 + .24, ym + .28, 1.08), (x0 + .08, ym - .28, 1.48), (x0 + .18, ym - .28, 1.48), (x0 + .18, ym + .28, 1.48), (x0 + .08, ym + .28, 1.48)], "dark")
    m.hexa([(x0 + .235, ym - .24, 1.11), (x0 + .24, ym - .24, 1.11), (x0 + .24, ym + .24, 1.11), (x0 + .235, ym + .24, 1.11), (x0 + .075, ym - .24, 1.45), (x0 + .08, ym - .24, 1.45), (x0 + .08, ym + .24, 1.45), (x0 + .075, ym + .24, 1.45)], "kds")
    # Headset on its hook, and the bell
    m.rod((x0 + .15, ym + .7, .99), (x0 + .15, ym + .7, 1.3), .012, "dark", n=5)
    m.ball((x0 + .15, ym + .7, 1.34), .08, .08, .08, "black", nu=10, nv=7)
    # Order monitor up on the wall where they can read it through a shift
    m.box(x1 - .06, y0 + 1, 1.9, x1, y0 + 2, 2.5, "dark")
    m.box(x1 - .065, y0 + 1.04, 1.94, x1 - .06, y0 + 1.96, 2.46, "kds")
    for i in range(6):
        paper_bag(m, x0 + .35, -18.2 - i * .36, .99)
    for i in range(4):
        fry_carton(m, x0 + .2, -19.8 + -i * .2, .99)
    # Shelves over the counter holding cups and bags
    m.box(x1 - .3, -19.6, 1.5, x1, -17.8, 1.53, "inox")
    for i in range(5):
        m.box(x1 - .26, -19.5 + i * .35, 1.53, x1 - .04, -19.25 + i * .35, 1.8, "card")
    # The island behind the worker: shake machine, soda tower, ice, lids and straws
    ix0, ix1, iy0, iy1 = 15.8, 17.2, -24.6, -18.2
    m.sbox(ix0, iy0, 0, ix1, iy1, .94, "inox_dark")
    m.box(ix0 - .03, iy0 - .03, .94, ix1 + .03, iy1 + .03, .99, "inox")
    m.box(ix0 + .1, -24.3, .99, ix1 - .1, -23.2, 1.95, "inox")            # shakes
    for y in (-24, -23.5):
        m.cyl(ix1 - .4, y, 1.68, 1.94, .16, "white", n=14)
        m.box(ix1 - .1, y - .06, 1.28, ix1 - .04, y + .06, 1.42, "dark")
    m.box(ix0 + .1, -22.9, .99, ix1 - .1, -20.9, 1.9, "inox_dark")        # soda tower
    m.box(ix1 - .1, -22.86, 1.48, ix1 - .09, -20.94, 1.86, "screen")
    for i in range(5):
        y = -22.72 + i * .38
        m.box(ix1 - .09, y, 1.54, ix1 - .06, y + .28, 1.8, ("red", "orange", "teal", "cheese", "plum")[i])
        m.box(ix1 - .06, y + .09, 1.22, ix1 - .03, y + .19, 1.38, "dark")
    m.box(ix1 - .4, -22.9, .99, ix1, -20.9, 1.02, "dark")
    for i in range(5):                                                     # cup towers
        y = -20.5 + i * .38
        for k in range(7):
            m.cyl(ix0 + .7, y, .99 + k * .08, 1.09 + k * .08, .075, "white" if k % 3 else "orange", n=10, r1=.09, smooth=False)
    m.box(15.3, -16.12, 2.75, 19.2, -16.1, 3.3, "plum")
    m.label("DRIVE THRU", (17.25, -16.13, 3.02), SOUTH, .36, "neon_cyan", tube=.012, font=BOLD_FONT)


def inventory(m):
    """The back inventory room: tall racking full of labelled cases, pallets off the truck, potato sacks and fryer oil, and a hand truck."""
    tiled_floor(m, -W + .3, -D + .32, -8.1, -24.1, 2, "concrete", "concrete")
    rnd = random.Random(101)
    for cx in (-16.5, -12):
        for cy in (-26.5, -30):
            m.box(cx - 1.2, cy - .32, CEIL - .02, cx + 1.2, cy + .32, CEIL, "lamp")
    for x in (-16.5, -11.5):
        m.light(x, -28, 2.7, "#FFF1DC", 9.5, 3.2)

    def rack(x0, y0, x1, y1, labels):
        """Steel pallet racking with cases on each level, and a label on the odd one."""
        long_x = x1 - x0 > y1 - y0
        length = x1 - x0 if long_x else y1 - y0
        bays = max(1, int(length / 2.4))
        for b in range(bays + 1):
            k = b / bays
            for d in (0, 1):
                px = x0 + (x1 - x0) * (k if long_x else d)
                py = y0 + (y1 - y0) * (d if long_x else k)
                m.box(px - .04, py - .04, FLOOR, px + .04, py + .04, 3.6, "blue")
        for z in (.55, 1.4, 2.25, 3.1):
            m.box(x0, y0, z - .04, x1, y1, z, "inox_dark")
            at = 0.05
            while at < length - .5:
                w = rnd.uniform(.45, .85)
                h = rnd.uniform(.3, .68)
                d0, d1 = .05, (y1 - y0 if long_x else x1 - x0) - .05
                if long_x:
                    bx0, by0, bx1, by1 = x0 + at, y0 + d0, x0 + at + w, y0 + d1
                else:
                    bx0, by0, bx1, by1 = x0 + d0, y0 + at, x0 + d1, y0 + at + w
                m.box(bx0, by0, z, bx1, by1, z + h, rnd.choice(("card", "card_dark", "card", "white")))
                at += w + .05
            for _ in range(2):
                title = rnd.choice(labels)
                at = rnd.uniform(.5, max(.6, length - .5))
                if long_x:
                    # facing the room: the rack's open side
                    face = y0 if y0 > -25 else y1
                    m.label(title, (x0 + at, face - .01 if y0 > -25 else face + .01, z + .22), SOUTH if y0 > -25 else NORTH, .1, "plum", depth=.005, font=BOLD_FONT)
                else:
                    face = x1 if x0 < -15 else x0
                    m.label(title, (face + .01 if x0 < -15 else face - .01, y0 + at, z + .22), EAST if x0 < -15 else WEST, .1, "plum", depth=.005, font=BOLD_FONT)
        m.solid(x0, y0, 0, x1, y1, 3.6)

    dry = ("BUNS", "CUPS", "LIDS", "BAGS", "NAPKINS", "SALT", "KETCHUP", "CARTONS")
    rack(-W + .35, -31.6, -18.6, -24.3, dry)
    rack(-18.2, -25.4, -11.3, -24.2, dry)
    rack(-9.6, -31.65, -8.3, -28.2, ("OIL", "FLOUR", "SAUCE", "PICKLES", "ONIONS"))
    # Pallets as they came off the truck
    def pallet(cx, cy):
        for dy in (-.5, 0, .5):
            m.box(cx - .6, cy + dy - .08, FLOOR, cx + .6, cy + dy + .08, FLOOR + .09, "pallet")
        for i in range(7):
            x = cx - .6 + i * .2
            m.box(x, cy - .6, FLOOR + .09, x + .16, cy + .6, FLOOR + .13, "pallet")
        return FLOOR + .13
    # Stacked frozen fry cases
    z = pallet(-16, -27.6)
    for lvl in range(4):
        for i in range(2):
            for j in range(2):
                m.box(-16.58 + i * .6, -28.18 + j * .6, z + lvl * .42, -16.02 + i * .6, -27.62 + j * .6, z + .4 + lvl * .42, "white")
    for x, y_, r in ((-16, -27, NORTH), (-16, -28.2, SOUTH)):
        m.label("FROZEN FRIES", (x, y_ + (.005 if r == NORTH else -.005), z + 1.3), r, .13, "blue", depth=.005, font=BOLD_FONT)
    m.solid(-16.7, -28.3, 0, -15.3, -26.9, z + 1.7)
    # Potato sacks: the whole business starts here
    z = pallet(-12.6, -27.6)
    for lvl in range(4):
        for i in range(2):
            ofs = .2 * (lvl % 2)
            m.ball((-12.95 + i * .68, -27.85 + ofs, z + .15 + lvl * .24), .34, .24, .15, "sack", nu=12, nv=7)
            m.ball((-12.95 + i * .68, -27.35 - ofs, z + .15 + lvl * .24), .34, .24, .15, "sack", nu=12, nv=7)
    m.solid(-13.3, -28.2, 0, -11.9, -26.95, z + 1.1)
    m.box(-13.1, -26.92, z + .02, -12.1, -26.9, z + .3, "white")
    m.label("POTATOES", (-12.6, -26.89, z + .16), NORTH, .13, "shoe", depth=.005, font=BOLD_FONT)
    # Drums of fryer oil, and a jug rack
    for x, y_ in ((-12.8, -31.2), (-12.8, -30.45)):
        m.cyl(x, y_, FLOOR, 1.05, .3, "teal", n=18)
        m.cyl(x, y_, 1.05, 1.08, .28, "steel", n=18)
    m.solid(-13.1, -31.5, 0, -12.5, -30.15, 1.1)
    # Hand truck with a load
    for x in (-11.2, -10.75):
        m.rod((x, -29.6, FLOOR + .1), (x, -29.85, 1.4), .018, "red", n=6)
    m.rod((-11.2, -29.85, 1.4), (-10.75, -29.85, 1.4), .018, "red", n=6)
    m.box(-11.3, -29.55, FLOOR + .03, -10.65, -29.25, FLOOR + .06, "red")
    for s in (-11.32, -10.63):
        m.disc_x(-29.62, FLOOR + .1, s - .03, s + .03, .1, "rubber", n=10)
    m.box(-11.2, -29.55, FLOOR + .06, -10.75, -29.2, FLOOR + .5, "card")
    m.box(-11.18, -29.6, FLOOR + .5, -10.77, -29.25, FLOOR + .86, "card_dark")
    m.solid(-11.35, -29.9, 0, -10.6, -29.2, 1.4)
    # Yellow safety lines by the dock, inside the room
    m.box(DOCK_X[0] - .15, -31.45, FLOOR, DOCK_X[1] + .15, -31.35, FLOOR + .004, "yellow")
    for x in (DOCK_X[0], DOCK_X[1]):
        m.box(x - .03, -31.68, FLOOR, x + .03, -31.45, FLOOR + .004, "yellow")


# ---------- Outside

def pylon(m, x, y):
    """The tall neon road sign, so you can see it across the street from the gas station. Both faces read."""
    m.box(x - 1.6, y - 1.6, 0, x + 1.6, y + 1.6, .18, "concrete")
    m.box(x - 1.5, y - 1.5, .18, x + 1.5, y + 1.5, .2, "mulch")
    for i in range(10):
        a = i * 2 * math.pi / 10
        s = .3 + .1 * (i % 3)
        m.ball((x + 1.15 * math.cos(a), y + 1.15 * math.sin(a), .2 + s * .6), s, s, s * .85, "shrub" if i % 2 else "shrub_light", nu=10, nv=7)
    for dx in (-.9, .9):
        m.cyl(x + dx, y, .18, 10, .22, "teal", n=14)
    m.solid(x - 1.2, y - .3, 0, x + 1.2, y + .3, 10)
    # Main cabinet
    m.box(x - 5, y - .5, 10, x + 5, y + .5, 14, "plum")
    m.box(x - 5.2, y - .55, 9.85, x + 5.2, y + .55, 10.05, "orange")
    m.box(x - 5.2, y - .55, 13.95, x + 5.2, y + .55, 14.15, "orange")
    for s, right in ((1, NORTH), (-1, SOUTH)):
        yf = y + s * .52
        m.label("Fries in Bag", (x, yf, 12.45), right, 1.65, "neon_pink", tube=.055)
        m.label("BURGERS  FRIES  SHAKES", (x, yf, 10.85), right, .52, "neon_amber", tube=.016, font=BOLD_FONT)
        pts = [(x - 4.8, yf, 10.2), (x + 4.8, yf, 10.2), (x + 4.8, yf, 13.8), (x - 4.8, yf, 13.8)]
        m.tube([Vector(pts[i]).lerp(Vector(pts[(i + 1) % 4]), t / 5) for i in range(4) for t in range(5)], .035, "neon_cyan", closed=True)
    # A chasing arrow under the cabinet, pointing into the lot, with an OPEN box beneath it
    m.box(x - 3.1, y - .3, 8.1, x + 3.1, y + .3, 9.6, "dark")
    for s in (1, -1):
        yf = y + s * .32
        for i, mat in enumerate(("chase_a", "chase_b", "chase_c", "chase_a", "chase_b")):
            # Each chevron points toward the entrance on the west of this sign
            cx = x + 2.3 - i * 1.15
            m.tube([(cx + .4, yf, 9.3), (cx - .3, yf, 8.85), (cx + .4, yf, 8.4)], .05, mat)
    m.box(x - 2.4, y - .28, 6.4, x + 2.4, y + .28, 7.9, "plum")
    for s, right in ((1, NORTH), (-1, SOUTH)):
        m.label("OPEN 24 HRS", (x, y + s * .3, 7.15), right, .78, "neon_open", tube=.022, font=BOLD_FONT)
    # A small burger crowning it
    m.merge(burger(), .62, (x, y, 14.15))
    m.light(x, y + 2.2, 11, "#FF5EA0", 13, 6)


def site(m):
    """Lot, walkway, parking, the drive-through loop and landscaping. The lot runs to the road through two curb cuts."""
    # Ground past the edge of the town's terrain, level with it, so the site doesn't float at the world's end
    gx0, gx1 = -150 - ORIGIN[0], 75 - ORIGIN[0]
    gy0, gy1 = WORLD_EDGE_SOUTH - ORIGIN[1], WORLD_SOUTH - ORIGIN[1]
    m.sbox(gx0, gy0, -2, gx1, gy1, -.1, "grass")
    x0, x1, y0, y1 = -28, 31, -47, 18
    m.sbox(x0, y0, -.3, x1, y1, 0, "asphalt")
    for a, b in ((-26, -18), (20, 28)):
        m.sbox(a, y1, -.3, b, 19.2, -.02, "asphalt")
    wall = .16
    # The building sits on a raised pad, with a deep walkway across the front
    m.sbox(-W - .5, -D - .5, 0, W + .5, 0, FLOOR - .006, "concrete")
    m.sbox(-W - .5, 0, 0, W + .5, 5.4, wall, "concrete")
    m.box(-W - .6, 5.32, 0, W + .6, 5.46, wall + .01, "yellow")
    # Ramps up from the lot at either end of the walkway
    for x in (-W - .5, W + .5):
        s = 1 if x > 0 else -1
        m.hexa([(x, 0, 0), (x + s * 1.6, 0, 0), (x + s * 1.6, 5.4, 0), (x, 5.4, 0), (x, 0, wall), (x + s * 1.6, 0, 0.002), (x + s * 1.6, 5.4, .002), (x, 5.4, wall)], "concrete")
    # Planters each side of the door, and shrubs along the front
    rnd = random.Random(17)
    for a, b in ((-18.4, -11), (11, 18.4)):
        m.sbox(a, 3.4, wall, b, 5, wall + .4, "concrete")
        m.box(a + .1, 3.5, wall + .4, b - .1, 4.9, wall + .41, "mulch")
        for i in range(int((b - a) / .62)):
            s = rnd.uniform(.3, .48)
            m.ball((a + .32 + i * .62, 4.2, wall + .5 + s * .6), s, s * .9, s * .85, "shrub" if i % 2 else "shrub_light", nu=10, nv=7)
    # Mascot in the middle of the walkway's west side, big enough to hold the eye
    m.merge(mascot(), 1.35, (-9.6, 4.25, wall))
    m.solid(-10.7, 3.2, 0, -8.5, 5.3, 4)
    # Parking facing the door, with wheel stops
    paint = .006
    for i in range(14):
        x = -19 + i * 3
        m.box(x - .07, 5.5, 0, x + .07, 11, paint, "paint")
    for i in range(13):
        x = -19 + i * 3 + 1.5
        if abs(x) > 2.5:
            m.box(x - .95, 5.7, 0, x + .95, 5.92, .12, "concrete")
    # The accessible bays and their symbols
    m.box(-18.93, 5.5, 0, -13.07, 11, .004, "blue")
    m.box(-16.05, 5.5, 0, -15.95, 11, .005, "paint")
    for ax in (-17.5, -14.5):
        m.ball((ax, 8.3, .007), .78, .78, .002, "paint", nu=16, nv=4)
        m.ball((ax, 8.3, .008), .6, .6, .002, "blue", nu=16, nv=4)
    # Lane arrows, showing the one-way loop down the west side, across the back and up to the window
    arrows = ((-24, 8, (0, -1)), (-24, -10, (0, -1)), (-24, -28, (0, -1)), (-8, -43.5, (1, 0)), (12, -43.5, (1, 0)), (24, -38, (0, 1)), (24, -14, (0, 1)), (24, 6, (0, 1)), (-8, 14.5, (-1, 0)), (10, 14.5, (-1, 0)))
    for ax, ay, (dx, dy) in arrows:
        nx, ny = -dy, dx
        at = lambda s, u: (ax + dx * s + nx * u, ay + dy * s + ny * u, .006)
        m.add([at(-1.6, -.18), at(.5, -.18), at(.5, -.65), at(1.6, 0), at(.5, .65), at(.5, .18), at(-1.6, .18)], [(0, 1, 5, 6), (2, 3, 4)], "paint")
    # The drive-through lane's curb
    m.sbox(26.4, -38, 0, 26.7, -8, .14, "concrete")
    # Curbs around the lot edge
    for a, b, c, d in ((x0 - .2, y0 - .2, x0, y1 + .2), (x1, y0 - .2, x1 + .2, y1 + .2), (x0 - .2, y0 - .2, x1 + .2, y0), (x0, y1, -26, y1 + .2), (-18, y1, 20, y1 + .2), (28, y1, x1, y1 + .2)):
        m.sbox(a, b, -.3, c, d, .14, "concrete")
    # Landscaped beds
    for (a, b, c, d) in ((-27.5, -46.5, -21, -40), (27, -46.5, 30.6, -9), (26.9, -7, 30.6, 11), (-27.6, 11, -27, 11.5)):
        m.sbox(a, b, 0, c, d, .16, "concrete")
        m.box(a + .1, b + .1, .16, c - .1, d - .1, .18, "mulch")
        for _ in range(int((c - a) * (d - b) / 1.6)):
            s = rnd.uniform(.26, .55)
            m.ball((rnd.uniform(a + .4, c - .4), rnd.uniform(b + .4, d - .4), .2 + s * .6), s, s, s * .85, "shrub" if rnd.random() < .6 else "shrub_light", nu=10, nv=7)
    # Lot lights
    for px, py in ((-27.2, 16.8), (0, 16.8), (30.2, -8), (-27.2, -20), (-22, -46), (6, -46), (30.2, -46)):
        m.cyl(px, py, 0, .6, .26, "concrete", n=12)
        m.cyl(px, py, .6, 8, .09, "dark", n=10, r1=.06)
        m.box(px - .7, py - .12, 8, px + .7, py + .12, 8.15, "dark")
        m.box(px - .6, py - .1, 7.98, px + .6, py + .1, 8, "lamp")
        m.solid(px - .26, py - .26, 0, px + .26, py + .26, 8)
    pylon(m, 29, 13.8)
    # A belt of trees closing off the land behind the lot
    for _ in range(46):
        tx, ty = rnd.uniform(-70, 74), rnd.uniform(-62, -49)
        s = rnd.uniform(.85, 1.35)
        h = 4.2 * s
        m.cyl(tx, ty, -.1, h, .24 * s, "bark", n=8, r1=.12 * s)
        for k, (ox, oy, oz, r) in enumerate(((0, 0, h + 1.1, 2.4), (1.1, .4, h + .1, 1.7), (-1, -.5, h + .3, 1.8))):
            m.ball((tx + ox * s, ty + oy * s, oz * 1), r * s, r * s, r * s * .85, "shrub" if k else "shrub_light", nu=10, nv=7)


# ---------- Assembly and export

def build_model():
    m = Model()
    site(m)
    shell(m)
    glazing(m)
    front_feature(m)
    window_neon(m)
    # The burger sits on a plinth behind the sign, big as a bus from the road
    m.cyl(0, -6.5, ROOF, 8.9, 3.9, "dark", n=28)
    m.merge(burger(), 1.72, (0, -6.5, 8.7))
    drive_through(m)
    rear_service(m)
    interior_walls(m)
    dining(m)
    order_counter(m)
    restrooms(m)
    kitchen_shell(m)
    cook_line(m)
    prep_station(m)
    build_station(m)
    walk_ins(m)
    reach_ins(m)
    dish_pit(m)
    drive_station(m)
    inventory(m)
    return m


def to_blender(m, name, ground, materials_cache):
    names = sorted(set(m.m))
    me = bpy.data.meshes.new(name)
    ox, oy = ORIGIN
    me.from_pydata([(p[0] + ox, p[1] + oy, p[2] + ground) for p in m.v], [], m.f)
    slots = {}
    for key in names:
        full = "fib_" + key
        mat = materials_cache.get(key)
        if mat is None:
            mat = bpy.data.materials.get(full) or bpy.data.materials.new(full)
            mat.use_nodes = True
            colour, smooth, emit, alpha = PALETTE[key]
            lin = [linear(c) for c in rgb(colour)]
            bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Base Color"].default_value = (*lin, 1)
            bsdf.inputs["Roughness"].default_value = 1 - smooth
            bsdf.inputs["Alpha"].default_value = alpha
            if emit:
                bsdf.inputs["Emission Color"].default_value = (*lin, 1)
                bsdf.inputs["Emission Strength"].default_value = emit
            mat.diffuse_color = (*lin, alpha)
            if alpha < 1:
                mat.surface_render_method = "BLENDED"
            materials_cache[key] = mat
        slots[key] = len(me.materials)
        me.materials.append(mat)
    me.polygons.foreach_set("material_index", [slots[n] for n in m.m])
    me.polygons.foreach_set("use_smooth", m.s)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=[face for i, face in enumerate(bm.faces) if i not in m.keep])
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob = bpy.data.objects.new(name, me)
    col = bpy.data.collections.get("Area_FriesInBag") or bpy.data.collections.new("Area_FriesInBag")
    if col.name not in [c.name for c in bpy.context.scene.collection.children]:
        bpy.context.scene.collection.children.link(col)
    col.objects.link(ob)
    return ob


def level_ground():
    """Flattens the terrain under the lot and returns its height. The rest of the ground is untouched."""
    x0, x1, y0, y1 = SITE
    ter = bpy.data.objects["Terrain_Rough"]
    mw = ter.matrix_world
    inside = [v for v in ter.data.vertices if x0 - 1 < (mw @ v.co).x < x1 + 1 and y0 - 1 < (mw @ v.co).y < y1 + 1]
    heights = sorted((mw @ v.co).z for v in inside)
    level = heights[len(heights) // 2] if heights else 0
    inv = mw.inverted()
    for v in inside:
        w = mw @ v.co
        buried = x0 + 1.5 < w.x < x1 - 1.5 and y0 + 1.5 < w.y < y1 - 2.5
        v.co = inv @ Vector((w.x, w.y, level - (1.5 if buried else .06)))
    ter.data.update()
    return level


def export(objs, model, level, exporter):
    os.makedirs(OUT, exist_ok=True)
    bpy.context.view_layer.update()
    exporter.export_selected(objs, os.path.join(OUT, "FriesInBag.fbx"))
    palette = [dict(name="fib_" + n, r=rgb(c)[0], g=rgb(c)[1], b=rgb(c)[2], smoothness=s, emission=e, alpha=a) for n, (c, s, e, a) in PALETTE.items()]
    with open(os.path.join(OUT, "palette.json"), "w") as f:
        json.dump(dict(colours=palette), f)
    # What the game needs beyond the mesh, already in world space: Unity x = Blender x, Unity y = up, Unity z = Blender y
    ox, oy = ORIGIN
    boxes = [dict(x=(a + d) / 2 + ox, y=(c + g) / 2 + level, z=(b + e) / 2 + oy, sx=d - a, sy=g - c, sz=e - b) for a, b, c, d, e, g in model.solids]
    lights = [dict(x=x + ox, y=z + level, z=y + oy, r=c[0], g=c[1], b=c[2], reach=reach, strength=s) for x, y, z, c, reach, s in model.lights]
    with open(os.path.join(OUT, "layout.json"), "w") as f:
        json.dump(dict(boxes=boxes, lights=lights, doorX=ox, doorY=level, doorZ=oy, slide=DOOR_X - .1, south=WORLD_EDGE_SOUTH), f)


def build(exporter):
    level = level_ground()
    model = build_model()
    cache = {}
    objs = [to_blender(model, "FriesInBag", level, cache)]
    for name, leaf in door_leaves().items():
        objs.append(to_blender(leaf, name, level, cache))
    export(objs, model, level, exporter)
    print("FRIES built:", len(objs[0].data.polygons), "faces,", len(model.solids), "colliders, ground level", round(level, 3))
    return objs[0]
