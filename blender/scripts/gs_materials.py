"""Procedural, real-world-scale PBR materials driven by world position. Bake these to textures for game export."""
import bpy


class G:
    def __init__(self, key):
        self.m = bpy.data.materials.get("GS_" + key) or bpy.data.materials.new("GS_" + key)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")
        self.p = self.t.nodes.new("ShaderNodeBsdfPrincipled")
        self.l(self.p.outputs[0], self.out.inputs[0])
        g = self.t.nodes.new("ShaderNodeNewGeometry")
        self.pos = g.outputs["Position"]
        s = self.t.nodes.new("ShaderNodeSeparateXYZ")
        self.l(self.pos, s.inputs[0])
        self.x, self.y, self.z = s.outputs[0], s.outputs[1], s.outputs[2]

    def l(self, a, b):
        self.t.links.new(a, b)

    def _in(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.l(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None):
        n = self.t.nodes.new("ShaderNodeMath")
        n.operation = op
        self._in(n.inputs[0], a)
        if b is not None:
            self._in(n.inputs[1], b)
        return n.outputs[0]

    def vec(self, x, y, z=0.0):
        n = self.t.nodes.new("ShaderNodeCombineXYZ")
        self._in(n.inputs[0], x)
        self._in(n.inputs[1], y)
        self._in(n.inputs[2], z)
        return n.outputs[0]

    def wall_uv(self):
        return self.vec(self.math("ADD", self.x, self.y), self.z)

    def noise(self, vec, scale, detail=6.0, rough=.55):
        n = self.t.nodes.new("ShaderNodeTexNoise")
        self.l(vec, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        return n.outputs[0]

    def rng(self, v, a, b, c=0.0, d=1.0):
        n = self.t.nodes.new("ShaderNodeMapRange")
        self._in(n.inputs["Value"], v)
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = c
        n.inputs["To Max"].default_value = d
        return n.outputs[0]

    def mix(self, f, a, b):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        self._in(n.inputs[0], f)
        ins = [s for s in n.inputs if s.type == "RGBA"]
        self._in(ins[0], a)
        self._in(ins[1], b)
        return next(s for s in n.outputs if s.type == "RGBA")

    def brick(self, vec, w, h, mortar, c1, c2, mc, offset=.5, smooth=.1):
        n = self.t.nodes.new("ShaderNodeTexBrick")
        n.offset = offset
        self.l(vec, n.inputs["Vector"])
        n.inputs["Color1"].default_value = c1
        n.inputs["Color2"].default_value = c2
        n.inputs["Mortar"].default_value = mc
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Mortar Size"].default_value = mortar
        n.inputs["Mortar Smooth"].default_value = smooth
        n.inputs["Brick Width"].default_value = w
        n.inputs["Row Height"].default_value = h
        return n.outputs["Color"], n.outputs["Fac"]

    def bump(self, h, strength=.5, dist=.02):
        n = self.t.nodes.new("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = dist
        self._in(n.inputs["Height"], h)
        self.l(n.outputs[0], self.p.inputs["Normal"])

    def set(self, color=None, rough=None, metal=None):
        if color is not None:
            self._in(self.p.inputs["Base Color"], color)
        if rough is not None:
            self._in(self.p.inputs["Roughness"], rough)
        if metal is not None:
            self._in(self.p.inputs["Metallic"], metal)


def shade(c, f):
    return (c[0] * f, c[1] * f, c[2] * f, 1)


def painted_block(key, col):
    """Painted 400 x 200 mm concrete masonry units in running bond, with grime rising from the ground and rain streaks."""
    g = G(key)
    uv = g.wall_uv()
    bc, bf = g.brick(uv, .4, .2, .006, col, shade(col, .9), shade(col, .62))
    st = g.noise(g.vec(g.math("MULTIPLY", g.math("ADD", g.x, g.y), 4), g.math("MULTIPLY", g.z, .35)), 1.0, 8, .6)
    streak = g.rng(st, .5, .72, 0, .55)
    ground = g.rng(g.z, .15, 1.1, .55, 0)
    patch = g.rng(g.noise(uv, 1.4, 6, .6), .48, .72, 0, .4)
    dirt = g.math("MINIMUM", g.math("ADD", g.math("ADD", streak, ground), patch), .85)
    g.set(g.mix(dirt, bc, shade(col, .28)), g.rng(g.noise(uv, 9), .3, .7, .62, .9), 0)
    pits = g.noise(uv, 95, 3)
    g.bump(g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", 1, bf), .6), g.math("MULTIPLY", pits, .25)), .6, .012)


def worn_paint(key, col, under=(.2, .2, .2, 1), wear=.68, rough=.42):
    """Painted metal with chips exposing bare steel, plus soft dirt."""
    g = G(key)
    uv = g.pos
    chips = g.rng(g.noise(uv, 14, 8, .68), wear, wear + .03)
    dirt = g.rng(g.noise(uv, 2.2, 6, .6), .46, .72, 0, .5)
    painted = g.mix(dirt, col, shade(col, .38))
    g.set(g.mix(chips, painted, under), g.rng(chips, 0, 1, rough, .62), chips)
    g.bump(g.math("SUBTRACT", 1, chips), .25, .002)


def steel(key="steel"):
    g = G(key)
    sc = g.noise(g.vec(g.math("MULTIPLY", g.math("ADD", g.x, g.y), 45), g.math("MULTIPLY", g.z, 2)), 1, 5)
    dirt = g.rng(g.noise(g.pos, 3, 6), .45, .72, 0, .55)
    g.set(g.mix(dirt, (.56, .57, .58, 1), (.16, .15, .13, 1)), g.rng(sc, .3, .7, .28, .6), g.rng(dirt, 0, .55, 1, .45))
    g.bump(sc, .06, .002)


def asphalt(key, base, crack_amount=.5):
    g = G(key)
    fine = g.noise(g.pos, 170, 3, .7)
    patch = g.noise(g.pos, .18, 6, .6)
    col = g.mix(g.rng(fine, .35, .68), shade(base, .55), shade(base, 1.65))
    col = g.mix(g.rng(patch, .38, .65, 0, .55), col, shade(base, .62))
    warp = g.t.nodes.new("ShaderNodeTexNoise")
    g.l(g.pos, warp.inputs["Vector"])
    warp.inputs["Scale"].default_value = .55
    warp.inputs["Detail"].default_value = 6
    add = g.t.nodes.new("ShaderNodeVectorMath")
    add.operation = "SCALE"
    g.l(warp.outputs[1], add.inputs[0])
    add.inputs["Scale"].default_value = 1.6
    v = g.t.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = .32
    g.l(add.outputs[0], v.inputs["Vector"])
    edge = g.rng(v.outputs["Distance"], .004, .014, 1, 0)
    mask = g.rng(g.noise(g.pos, .12, 4), .5 - crack_amount * .12, .56, 0, 1)
    crack = g.math("MULTIPLY", edge, mask)
    g.set(g.mix(crack, col, (.008, .008, .008, 1)), g.rng(fine, .3, .7, .78, .95), 0)
    g.bump(g.math("SUBTRACT", g.math("MULTIPLY", fine, .4), g.math("MULTIPLY", crack, 1.2)), .75, .02)


def concrete(key="concrete", base=(.46, .44, .4, 1)):
    g = G(key)
    jc, jf = g.brick(g.pos, 2.4, 2.4, .012, (1, 1, 1, 1), (1, 1, 1, 1), (0, 0, 0, 1), offset=0, smooth=.1)
    st = g.rng(g.noise(g.pos, .9, 7, .62), .42, .7, 0, .7)
    fine = g.noise(g.pos, 110, 3)
    col = g.mix(st, base, shade(base, .42))
    col = g.mix(g.rng(fine, .35, .7, 0, .3), col, shade(base, 1.25))
    g.set(g.mix(jf, col, (.03, .03, .03, 1)), .88, 0)
    g.bump(g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", 1, jf), .9), g.math("MULTIPLY", fine, .12)), .55, .012)


def floor_tile(key="tile"):
    g = G(key)
    b = (.6, .55, .43, 1)
    bc, bf = g.brick(g.vec(g.x, g.y), .3, .3, .0035, b, shade(b, .86), (.1, .09, .07, 1), offset=0, smooth=.02)
    scuff = g.rng(g.noise(g.pos, 1.6, 7, .65), .44, .68, 0, .62)
    g.set(g.mix(scuff, bc, (.13, .11, .08, 1)), g.rng(scuff, 0, .62, .24, .62), 0)
    g.bump(g.math("SUBTRACT", 1, bf), .5, .004)


def grass(key="grass"):
    g = G(key)
    fine = g.noise(g.pos, 55, 6, .72)
    big = g.noise(g.pos, .35, 5)
    col = g.mix(g.rng(fine, .35, .68), (.035, .075, .012, 1), (.13, .2, .035, 1))
    col = g.mix(g.rng(big, .47, .68, 0, .8), col, (.17, .13, .05, 1))
    g.set(col, .95, 0)
    g.bump(fine, 1.0, .08)


def gravel(key="gravel"):
    g = G(key)
    v = g.t.nodes.new("ShaderNodeTexVoronoi")
    g.l(g.pos, v.inputs["Vector"])
    v.inputs["Scale"].default_value = 26
    rock = g.rng(v.outputs["Distance"], 0, .55, 1, 0)
    c = g.mix(g.noise(g.pos, 80, 2), (.12, .105, .085, 1), (.36, .33, .28, 1))
    g.set(g.mix(g.rng(g.noise(g.pos, .5, 5), .45, .68, 0, .75), c, (.07, .055, .035, 1)), .95, 0)
    g.bump(rock, .9, .04)


def wood(key="wood", base=(.17, .11, .07, 1)):
    g = G(key)
    gr = g.noise(g.vec(g.math("MULTIPLY", g.math("ADD", g.x, g.y), 30), g.math("MULTIPLY", g.z, 1.2)), 1, 8, .62)
    pl = g.noise(g.vec(g.math("MULTIPLY", g.math("ADD", g.x, g.y), 7), 0.0), 1, 1)
    c = g.mix(g.rng(gr, .3, .7), shade(base, .55), shade(base, 1.5))
    g.set(g.mix(g.rng(pl, .42, .6, 0, .55), c, (.06, .055, .05, 1)), .9, 0)
    g.bump(gr, .6, .01)


def road_paint(key, col):
    g = G(key)
    n = g.noise(g.pos, 9, 8, .68)
    g.set(g.mix(g.rng(n, .46, .62), col, (.05, .05, .05, 1)), .72, 0)


def glass():
    g = G("glass")
    d = g.rng(g.noise(g.pos, 2.5, 6), .45, .72, .03, .13)
    g.set((.55, .66, .68, 1), .06, 0)
    g.l(d, g.p.inputs["Alpha"])
    try:
        g.m.surface_render_method = "BLENDED"
        g.m.use_transparency_overlap = False
    except Exception:
        pass


def build_all():
    for key, col in (("block", (.63, .57, .44, 1)), ("red_block", (.36, .03, .03, 1)), ("teal_block", (.04, .24, .24, 1))):
        painted_block(key, col)
    worn_paint("red", (.36, .025, .025, 1))
    worn_paint("teal", (.03, .22, .22, 1))
    worn_paint("door", (.2, .21, .22, 1), wear=.72)
    worn_paint("dark", (.035, .035, .04, 1), wear=.74)
    worn_paint("white", (.72, .72, .68, 1), wear=.72)
    worn_paint("safety_yellow", (.8, .5, .02, 1), wear=.62)
    worn_paint("soffit", (.56, .55, .5, 1), wear=.8, rough=.7)
    steel()
    asphalt("asphalt", (.075, .075, .08, 1), .6)
    asphalt("road", (.058, .058, .062, 1), .75)
    concrete()
    floor_tile()
    grass()
    gravel()
    wood()
    wood("pole", (.1, .07, .045, 1))
    road_paint("paint_white", (.72, .72, .68, 1))
    road_paint("paint_yellow", (.75, .48, .03, 1))
    road_paint("paint_blue", (.04, .17, .5, 1))
    glass()
