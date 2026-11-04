"""Printed faces for the four new scratch tickets. The foil, symbols and prizes are drawn over these by TicketArt.
Field rectangles here must match TicketArt.Fields. Run: blender -b --python blender/scripts/build_beta_tickets.py"""
import math, os, random
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "BigCity", "Assets", "GasStation", "Resources", "Tickets")
W, H = 1024, 1536
IMPACT, BOLD = r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf"
INK = "#120A06"


def rgb(hex_colour):
    return tuple(int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))


class Sheet:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.render.engine = "BLENDER_EEVEE"
        self.scene.render.resolution_x, self.scene.render.resolution_y = W, H
        self.scene.render.image_settings.file_format = "PNG"
        self.scene.render.image_settings.color_mode = "RGB"
        self.scene.view_settings.view_transform = "Standard"
        self.scene.world = bpy.data.worlds.new("w")
        self.depth = 0.0
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = H / 100
        cam.location = (W / 200, -H / 200, 90)
        cam.data.clip_end = 200
        self.scene.collection.objects.link(cam)
        self.scene.camera = cam
        self.fonts = {p: bpy.data.fonts.load(p) for p in (IMPACT, BOLD)}
        self.materials = {}

    def material(self, colour):
        if colour not in self.materials:
            m = bpy.data.materials.new(colour)
            m.use_nodes = True
            nodes = m.node_tree.nodes
            nodes.clear()
            out = nodes.new("ShaderNodeOutputMaterial")
            em = nodes.new("ShaderNodeEmission")
            em.inputs[0].default_value = (*[c ** 2.2 for c in rgb(colour)], 1)
            m.node_tree.links.new(em.outputs[0], out.inputs[0])
            self.materials[colour] = m
        return self.materials[colour]

    def next_z(self):
        self.depth += .005
        return self.depth

    def poly(self, pts, colour):
        z = self.next_z()
        me = bpy.data.meshes.new("p")
        me.from_pydata([(x / 100, -y / 100, z) for x, y in pts], [], [list(range(len(pts)))])
        me.materials.append(self.material(colour))
        self.scene.collection.objects.link(bpy.data.objects.new("p", me))

    def rect(self, x, y, w, h, colour):
        self.poly([(x, y + h), (x + w, y + h), (x + w, y), (x, y)], colour)

    def disc(self, cx, cy, r, colour, n=48):
        self.poly([(cx + r * math.cos(2 * math.pi * i / n), cy - r * math.sin(2 * math.pi * i / n)) for i in range(n)], colour)

    def wedge(self, cx, cy, r0, r1, a0, a1, colour):
        pts = [(cx + r1 * math.cos(a), cy - r1 * math.sin(a)) for a in (a0, a1)] + [(cx + r0 * math.cos(a), cy - r0 * math.sin(a)) for a in (a1, a0)]
        self.poly(pts, colour)

    def star(self, cx, cy, r, colour):
        self.poly([(cx + (r if i % 2 == 0 else r * .42) * math.cos(math.pi / 2 + i * math.pi / 5),
                    cy - (r if i % 2 == 0 else r * .42) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)], colour)

    def text(self, body, x, y, size, colour, font=IMPACT, align="CENTER"):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body = body
        cu.font = self.fonts[font]
        cu.size = size / 100
        cu.align_x = align
        cu.align_y = "CENTER"
        ob = bpy.data.objects.new("t", cu)
        ob.location = (x / 100, -y / 100, self.next_z())
        cu.materials.append(self.material(colour))
        self.scene.collection.objects.link(ob)

    def title(self, body, x, y, size, fill, edge=INK):
        """Heavy outline and drop, so a title reads like print on a real ticket."""
        t = max(4, size * .045)
        for dx, dy in ((t * 1.3, t * 1.5),) + tuple((t * math.cos(a * math.pi / 4), t * math.sin(a * math.pi / 4)) for a in range(8)):
            self.text(body, x + dx, y + dy, size, edge)
        self.text(body, x, y, size, fill)

    def burst(self, base, ray, cx=W / 2, cy=240):
        self.rect(0, 0, W, H, base)
        for i in range(0, 32, 2):
            a0, a1 = i * math.pi / 16, (i + 1) * math.pi / 16
            self.poly([(cx, cy), (cx + 1900 * math.cos(a0), cy + 1900 * math.sin(a0)), (cx + 1900 * math.cos(a1), cy + 1900 * math.sin(a1))], ray)

    def edge(self, accent):
        for i in range(0, W, 48):
            self.poly([(i, 0), (i + 24, 26), (i + 48, 0)], accent)
            self.poly([(i, H), (i + 48, H), (i + 24, H - 26)], accent)
        for i in range(0, H, 48):
            self.poly([(0, i + 48), (26, i + 24), (0, i)], accent)
            self.poly([(W, i), (W - 26, i + 24), (W, i + 48)], accent)

    def scatter(self, colour, count, seed, y0=40, y1=H - 40, avoid=None):
        rnd = random.Random(seed)
        for _ in range(count):
            x, y = rnd.uniform(36, W - 36), rnd.uniform(y0, y1)
            if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]:
                continue
            self.star(x, y, rnd.uniform(7, 18), colour)

    def panel(self, x, y, w, h, colour, border):
        self.rect(x - 8, y - 8, w + 16, h + 16, border)
        self.rect(x, y, w, h, colour)

    def save(self, name):
        self.scene.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("TICKET", name)


def spin_the_block():
    s = Sheet()
    gold, paper, red, green = "#F4C430", "#FBF1D3", "#C4161C", "#0B5D3B"
    s.burst(green, "#0E6E46", cy=510)
    s.scatter(gold, 26, 4, avoid=(60, 690, 960, 1190))
    s.title("SPIN THE BLOCK", W / 2, 130, 128, gold)
    s.text("HIT THE WHEEL. CASH EVERY BET THAT FITS.", W / 2, 232, 36, paper, BOLD)
    cx, cy = 512, 510
    s.disc(cx, cy, 208, INK)
    s.disc(cx, cy, 198, gold)
    for i in range(24):
        a0, a1 = i * 2 * math.pi / 24, (i + 1) * 2 * math.pi / 24
        s.wedge(cx, cy, 150, 190, a0, a1, "#0B0B0B" if i % 2 else red)
    s.disc(cx, cy, 150, gold)
    s.text("BETS: RED, BLACK, ODD, EVEN, LOW, HIGH OR A NUMBER", W / 2, 732, 30, paper, BOLD)
    s.rect(52, 752, 920, 394, INK)
    for y in (760, 960):
        for x in (72, 372, 672):
            s.rect(x, y, 280, 170, paper)
    s.rect(70, 1176, 884, 300, paper)
    s.text("LOW = 1-18     HIGH = 19-36", W / 2, 1222, 40, green, BOLD)
    s.text("EVERY MATCHING BET PAYS", W / 2, 1290, 54, red)
    s.title("TOP PRIZE $500", W / 2, 1400, 110, gold)
    s.edge(gold)
    s.save("spin_the_block")


def stash_house():
    s = Sheet()
    pink, gold, paper, purple = "#FF3D8B", "#FFD23F", "#FFF6DC", "#2B0B4E"
    s.burst("#4B1283", "#5D1BA0", cy=170)
    s.scatter(gold, 24, 9, avoid=(50, 300, 980, 1190))
    s.title("STASH HOUSE", W / 2, 130, 150, gold)
    s.text("CHECK THE STASH. $25 IN ANY BOX WINS IT.", W / 2, 248, 36, paper, BOLD)
    for x in (130, 392, 654):
        s.panel(x, 330, 240, 150, paper, pink)
        s.rect(x + 104, 304, 32, 22, gold)
    s.text("WINNING NUMBERS", W / 2, 522, 36, gold)
    s.rect(60, 550, 904, 116, INK)
    for i in range(5):
        s.rect(72 + i * 179, 560, 165, 96, paper)
    s.text("YOUR NUMBERS", W / 2, 690, 34, pink)
    s.rect(62, 712, 900, 450, INK)
    for r in range(3):
        for c in range(4):
            s.rect(72 + c * 224, 720 + r * 150, 208, 134, paper)
    s.rect(70, 1186, 884, 150, paper)
    s.text("KEY WINS THE PRIZE SHOWN", W / 2, 1228, 44, purple)
    s.text("ALL WINS EVERY PRIZE ON THE TICKET", W / 2, 1292, 44, pink)
    s.title("TOP PRIZE $2,500", W / 2, 1418, 104, gold)
    s.edge(pink)
    s.save("stash_house")


def cross_town():
    s = Sheet()
    blue, gold, paper = "#0D4FA8", "#FFD23F", "#F7F3E3"
    s.burst(blue, "#1561C4", cy=120)
    s.scatter(paper, 18, 3, y0=40, y1=380)
    s.title("CROSS TOWN", W / 2, 130, 156, gold)
    s.text("YOUR LETTERS FILL THE GRID. FINISH WORDS, WIN CASH.", W / 2, 248, 32, paper, BOLD)
    for x, words, prize in ((142, "2 WORDS", "$3"), (327, "3 WORDS", "$5"), (512, "4 WORDS", "$15"), (697, "5 WORDS", "$100"), (882, "ALL 6", "$1,000")):
        s.text(words, x, 298, 26, paper, BOLD)
        s.text(prize, x, 348, 50, gold)
    s.panel(92, 400, 840, 576, "#071C3D", gold)
    s.text("YOUR LETTERS", W / 2, 1010, 40, gold)
    s.rect(38, 1034, 948, 262, INK)
    for r in range(2):
        for c in range(8):
            s.rect(48 + c * 116, 1040 + r * 130, 108, 120, paper)
    s.title("16 LETTERS. 6 WORDS.", W / 2, 1400, 88, gold)
    s.edge(gold)
    s.save("cross_town")


def redline_sevens():
    s = Sheet()
    red, gold, paper = "#E0241B", "#FFC400", "#FFF4D6"
    s.burst("#1A1A1F", "#2B2B33", cy=210)
    cx, cy = 512, 300
    for i in range(30):
        a0, a1 = math.pi - i * math.pi / 30, math.pi - (i + .8) * math.pi / 30
        s.wedge(cx, cy, 250, 290, a0, a1, red if i > 21 else gold if i > 14 else "#D8D8D8")
    s.title("REDLINE 7s", W / 2, 170, 130, paper, "#7A0A06")
    s.text("3 ALIKE WINS THE PRIZE. THREE 7s PAY DOUBLE.", W / 2, 345, 34, paper, BOLD)
    s.rect(60, 388, 904, 648, INK)
    for row in range(5):
        y = 400 + row * 128
        s.text(str(row + 1), 90, y + 56, 60, gold)
        for r in range(3):
            s.rect(120 + r * 160, y, 148, 112, paper)
        s.rect(630, y, 300, 112, paper)
    s.text("NITRO", 170, 1170, 64, red)
    s.text("3 BOLTS:", 860, 1140, 34, paper, BOLD)
    s.text("ALL WINS X2", 860, 1192, 34, gold)
    for x in (375, 545, 715):
        s.disc(x, 1170, 83, red)
    s.title("TOP PRIZE $4,000", W / 2, 1400, 104, gold, "#7A0A06")
    s.edge(red)
    s.save("redline_sevens")


spin_the_block()
stash_house()
cross_town()
redline_sevens()
