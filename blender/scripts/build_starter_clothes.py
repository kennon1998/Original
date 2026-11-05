"""Starter outfit from the Nov 4 character sheet: torn zip hoodie over the old tee, patched cargos.
The hoodie joins the existing Shirt mesh and its texture, so Unity's material and rig setup carry over unchanged."""
import importlib.util, math, os, random, shutil
import bmesh, bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX = os.path.join(ROOT, "blender", "textures", "char")
UNITY = os.path.join(ROOT, "BigCity", "Assets", "GasStation")
_s = importlib.util.spec_from_file_location("add_wear", os.path.join(ROOT, "blender", "scripts", "add_wear.py"))
paint = importlib.util.module_from_spec(_s)
_s.loader.exec_module(paint)

STYLE = {
    "Male": dict(tag="m", cloth=(.42, .225, .235), patch=(.33, .35, .22), pants_patch=(.33, .36, .22), seed=11),
    "Female": dict(tag="f", cloth=(.36, .385, .25), patch=(.44, .28, .17), pants_patch=(.44, .28, .17), seed=23),
}
TORSO, SLEEVE_L, SLEEVE_R, HOOD = (.60, .995, .50, 1.), (.60, .795, .25, .49), (.805, .995, .25, .49), (.60, .995, .01, .24)   # stop short of u = 1, which wraps round to the tee
# x as a share of half-width, height as a share of hem-to-shoulder, y side, radius in metres
TORSO_HOLES = [(-.42, .13, -1, .036), (.48, .22, -1, .026), (.30, .08, -1, .022), (-.62, .42, -1, .022), (.62, .50, -1, .018),
               (-.32, .22, 1, .034), (.40, .14, 1, .024), (.52, .46, 1, .022), (-.55, .55, 1, .018)]
# distance along the arm as a share, angle around it in degrees (0 = behind), radius
SLEEVE_HOLES = [(.70, 200, .02), (.30, 150, .017), (.86, 60, .014)]


def to_region(r, u, v):
    return r[0] + (r[1] - r[0]) * min(max(u, 0), 1), r[2] + (r[3] - r[2]) * min(max(v, 0), 1)


def uv_all(bm, fn):
    """fn gives (region, u, v). Faces crossing the wrap seam collapse to the region edge instead of smearing the whole texture."""
    layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        vals = [fn(l.vert.co) for l in f.loops]
        us = [q[1] for q in vals]
        wrap = max(us) - min(us) > .5
        for l, (r, u, v) in zip(f.loops, vals):
            l[layer].uv = to_region(r, 1. if wrap and u < .5 else u, v)


def slice_plane(bm, co, no):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)


def spawn_copy(src, name, mat):
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = name
    ob.modifiers.clear()
    src.users_collection[0].objects.link(ob)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.material_index = 0
    return ob


def build_outfit(name, style):
    rig = bpy.data.objects[f"Player_{name}_Rig"]
    shirt = bpy.data.objects[f"Player_{name}_Shirt"]
    body = bpy.data.objects[f"Player_{name}_Body"]
    bone = lambda n: rig.data.bones["mixamorig:" + n].head_local
    mat = shirt.data.materials[0]
    rnd = random.Random(style["seed"])
    zs = [v.co.z for v in shirt.data.vertices]
    tee_lo, tee_hi = min(zs), max(zs)
    arm_x, hand_x = bone("LeftArm").x, bone("LeftHand").x
    half_w = arm_x + .02
    arm_y, arm_z = bone("LeftArm").y, bone("LeftArm").z
    neck = bone("Neck")
    chest_z = bone("Spine2").z + .14

    torso_uv = lambda c: (TORSO, .5 + math.atan2(c.x, -c.y) / (2 * math.pi), (c.z - tee_lo) / (tee_hi - tee_lo))
    def sleeve_uv(c):
        r = SLEEVE_L if c.x > 0 else SLEEVE_R
        return r, .5 + math.atan2(c.z - arm_z, c.y - arm_y) / (2 * math.pi), (abs(c.x) - arm_x) / (hand_x - arm_x)

    # Torso shell from the tee, cut open at the zip, at the hem, and at each hole
    t = spawn_copy(shirt, "hoodie_torso", mat)
    bm = bmesh.new()
    bm.from_mesh(t.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.003)   # split UV seams would open up when offset
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * (.017 + .002 * rnd.random())
    hem_z = tee_lo + .034
    edge_x = arm_x + .09
    for side in (1, -1):
        slice_plane(bm, Vector((side * .012, 0, chest_z)), Vector((side, 0, -.52)))
        slice_plane(bm, Vector((side * edge_x, 0, 0)), Vector((1, 0, 0)))
    slice_plane(bm, Vector((0, 0, hem_z)), Vector((0, 0, 1)))
    gone = []
    for f in bm.faces:
        c = f.calc_center_median()
        if (c.y < 0 and c.z > chest_z and abs(c.x) < .012 + (c.z - chest_z) * .52) or abs(c.x) > edge_x or c.z < hem_z:
            gone.append(f)
    torso_paint = []
    for hx, hf, side, r in TORSO_HOLES:
        tx, tz = hx * half_w, hem_z + hf * (arm_z - hem_z)
        near = min((v for v in bm.verts if (v.co.y > 0) == (side > 0)), key=lambda v: (v.co.x - tx) ** 2 + (v.co.z - tz) ** 2)
        torso_paint.append((torso_uv(near.co), r))
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    uv_all(bm, torso_uv)
    bm.to_mesh(t.data)
    bm.free()

    # The tee's own short sleeves would poke through the hoodie's
    bm = bmesh.new()
    bm.from_mesh(shirt.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > arm_x + .03], context="FACES")
    bm.to_mesh(shirt.data)
    bm.free()

    # Sleeves from the arm skin, so they bend exactly with the arm
    a = spawn_copy(body, "hoodie_sleeves", mat)
    bm = bmesh.new()
    bm.from_mesh(a.data)
    bm.normal_update()
    deform = bm.verts.layers.deform.verify()
    gi = {g.name: g.index for g in body.vertex_groups}
    cut = hand_x - .012
    keep = set()
    for v in bm.verts:
        w = v[deform]
        s = "Left" if v.co.x > 0 else "Right"
        hw = w.get(gi["mixamorig:" + s + "Hand"], 0)
        aw = w.get(gi["mixamorig:" + s + "Arm"], 0) + w.get(gi["mixamorig:" + s + "ForeArm"], 0)
        if arm_x - .05 < abs(v.co.x) < cut and aw > .35 and hw < .3:
            keep.add(v)
    length = cut - arm_x
    sleeve_paint = []
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * (.021 + .007 * min((abs(v.co.x) - arm_x) / length, 1) * (1 - min((abs(v.co.x) - arm_x) / length, 1)) * 4)
    # Skin was removed under the old tee, so run each sleeve on inward until it is well inside the torso shell
    for side in (1, -1):
        rim = [e for e in bm.edges if e.is_boundary and all(v.co.x * side > 0 for v in e.verts) and abs(e.verts[0].co.x) < arm_x + .5 * length]
        made = bmesh.ops.extrude_edge_only(bm, edges=rim)["geom"]
        for v in made:
            if isinstance(v, bmesh.types.BMVert):
                v.co.x = side * (arm_x + .02)
    uv_all(bm, sleeve_uv)
    bm.to_mesh(a.data)
    bm.free()
    for frac, deg, r in SLEEVE_HOLES:
        for side in (1, -1):
            ang = math.radians(deg)
            sleeve_paint.append((sleeve_uv(Vector((side * (arm_x + frac * length), arm_y + math.cos(ang) * .05, arm_z + math.sin(ang) * .05))), r))

    # Hood lying back on the shoulders, both faces present so its inside reads from the front
    n_u, n_v = 22, 12
    cy, cz = neck.y + .045, neck.z - .05
    rx, ry, rz = half_w * .54, half_w * .56, half_w * .42
    pts, faces, uvs = [], [], []
    for j in range(n_v + 1):
        lat = math.radians(-58 + 118 * j / n_v)
        for i in range(n_u + 1):
            lon = math.radians(-118 + 236 * i / n_u)
            sag = 1 - .24 * max(0, -math.sin(lat))
            pts.append((rx * math.cos(lat) * math.sin(lon) * sag, cy + ry * math.cos(lat) * math.cos(lon) * sag, cz + rz * math.sin(lat)))
    for j in range(n_v):
        for i in range(n_u):
            q = (j * (n_u + 1) + i, j * (n_u + 1) + i + 1, (j + 1) * (n_u + 1) + i + 1, (j + 1) * (n_u + 1) + i)
            faces.append(q)
            uvs.append(q)
    # Inner lining: its own vertices, because a mesh cannot hold two faces on the same four points
    lining = len(pts)
    pts = pts + [(p[0] * .97, cy + (p[1] - cy) * .97, cz + (p[2] - cz) * .97) for p in pts]
    for q in list(faces):
        faces.append(tuple(i + lining for i in q[::-1]))
        uvs.append(q[::-1])
    me = bpy.data.meshes.new("hoodie_hood")
    me.from_pydata(pts, [], faces)
    me.materials.append(mat)
    h = bpy.data.objects.new("hoodie_hood", me)
    shirt.users_collection[0].objects.link(h)
    uv = me.uv_layers.new(name=shirt.data.uv_layers[0].name)
    for p, q in zip(me.polygons, uvs):
        for li, vi in zip(p.loop_indices, q):
            uv.data[li].uv = to_region(HOOD, (vi % (n_u + 1)) / n_u, (vi // (n_u + 1)) / n_v)
    for bn, wgt in (("mixamorig:Neck", .35), ("mixamorig:Spine2", .65)):
        h.vertex_groups.new(name=bn).add(range(len(pts)), wgt, "REPLACE")

    with bpy.context.temp_override(active_object=shirt, object=shirt, selected_objects=[shirt, t, a, h], selected_editable_objects=[shirt, t, a, h]):
        bpy.ops.object.join()
    shirt.data.update()
    return torso_paint, sleeve_paint


def stamp_rect(img, u0, u1, v0, v1, colour, rng, stitch):
    H, W = img.shape[:2]
    x0, x1, y0, y1 = int(u0 * W), int(u1 * W), int((1 - v1) * H), int((1 - v0) * H)
    n = .78 + .3 * rng.random((y1 - y0, x1 - x0, 1), dtype=np.float32)
    img[y0:y1, x0:x1, :3] = np.array(colour, dtype=np.float32) * n
    img[y0:y0 + 3, x0:x1, :3] *= .55
    img[y1 - 3:y1, x0:x1, :3] *= .55
    img[y0:y1, x0:x0 + 3, :3] *= .55
    img[y0:y1, x1 - 3:x1, :3] *= .55
    gap = max(8, (x1 - x0) // 12)
    for x in range(x0, x1, gap):
        for yy in (y0, y1 - 9):
            img[yy:yy + 9, x:x + 3, :3] = stitch
    for y in range(y0, y1, gap):
        for xx in (x0, x1 - 9):
            img[y:y + 3, xx:xx + 9, :3] = stitch


def paint_shirt(style, torso_paint, sleeve_paint):
    tag = style["tag"]
    rng = np.random.default_rng(style["seed"])
    tee = paint.load(os.path.join(paint.CLEAN, f"{tag}_shirt.png"))
    S = 2048
    f = S // tee.shape[0]
    a = np.repeat(np.repeat(tee, f, 0), f, 1)
    a[..., :3] *= .88 + .1 * paint.smooth_noise(rng, S, S, 40)[..., None]     # a grubby undershirt
    cloth = np.array(style["cloth"], dtype=np.float32)
    x0 = int(.59 * S)
    region = a[:, x0:]
    h, w = region.shape[:2]
    fleece = .74 + .34 * paint.smooth_noise(rng, h, w, 7)[..., None] + .14 * paint.smooth_noise(rng, h, w, 140)[..., None] + .06 * rng.random((h, w, 1), dtype=np.float32)
    region[..., :3] = cloth * fleece
    region[..., 3] = 1
    px = lambda u, v: (int(u * S), int((1 - v) * S))

    def box(u0, u1, v0, v1, mul):
        xa, ya, xb, yb = int(u0 * S), int((1 - v1) * S), int(u1 * S), int((1 - v0) * S)
        a[ya:yb, xa:xb, :3] *= mul

    def in_region(r, u, v):
        return to_region(r, u, v)

    # Ribbed hem and cuffs, darker and worn pale at the very edge
    u0, v0 = in_region(TORSO, 0, .03)
    u1, v1 = in_region(TORSO, 1, .15)
    box(u0, u1, v0, v1, .68)
    for r in (SLEEVE_L, SLEEVE_R):
        u0, v0 = in_region(r, 0, .90)
        u1, v1 = in_region(r, 1, 1)
        box(u0, u1, v0, v1, .68)
    for x in range(int(TORSO[0] * S), S, 7):
        ya, yb = int((1 - in_region(TORSO, 0, .15)[1]) * S), int((1 - in_region(TORSO, 0, .03)[1]) * S)
        a[ya:yb, x:x + 2, :3] *= .75
    # Zip line and kangaroo pocket on the front (u = .5 is dead centre)
    cu = in_region(TORSO, .5, 0)[0]
    zw = 4
    xa = int(cu * S) - zw
    ya, yb = int((1 - in_region(TORSO, 0, .62)[1]) * S), int((1 - in_region(TORSO, 0, .03)[1]) * S)
    a[ya:yb, xa:xa + zw * 2, :3] = (.2, .2, .19)
    a[ya:yb, xa + 3:xa + 5, :3] = (.55, .52, .46)
    a[ya:yb, xa - 3:xa, :3] *= .7
    a[ya:yb, xa + zw * 2:xa + zw * 2 + 3, :3] *= .7
    pv0, pv1 = .17, .40
    for side in (-1, 1):
        for i in range(0, 90):
            t = i / 89
            u = .5 + side * (.012 + .135 * (1 - .55 * t))
            uu, vv = in_region(TORSO, u, pv0 + (pv1 - pv0) * t)
            x, y = px(uu, vv)
            a[y:y + 5, x:x + 5, :3] *= .6
        uu0, v_a = in_region(TORSO, .5 + side * .012, pv1)
        uu1, _ = in_region(TORSO, .5 + side * .077, pv1)
        x_a, x_b = sorted((int(uu0 * S), int(uu1 * S)))
        y = int((1 - v_a) * S)
        a[y:y + 5, x_a:x_b, :3] *= .6
        uu0, v_b = in_region(TORSO, .5 + side * .012, pv0)
        uu1, _ = in_region(TORSO, .5 + side * .147, pv0)
        x_a, x_b = sorted((int(uu0 * S), int(uu1 * S)))
        y = int((1 - v_b) * S)
        a[y:y + 5, x_a:x_b, :3] *= .6
    # Drawstrings
    for side in (() if style.get("real_strings") else (-1, 1)):
        uu, top = in_region(TORSO, .5 + side * .045, .98)
        _, bot = in_region(TORSO, .5, .68)
        x = int(uu * S)
        a[int((1 - top) * S):int((1 - bot) * S), x:x + 5, :3] = (.72, .68, .58)
    # Fade and grime where hands and the ground get at it
    yy = np.linspace(1, 0, S, dtype=np.float32)[:, None, None]
    grime = np.clip(.3 + .9 * paint.smooth_noise(rng, S, S, 12)[..., None], 0, 1)
    mask = np.zeros((S, S, 1), dtype=np.float32)
    mask[:, x0:] = 1
    a[..., :3] = a[..., :3] * (1 - mask * grime * .22) + a[..., :3] * np.array((.74, .66, .54), dtype=np.float32) * mask * grime * .22
    # Elbow patches, stitched, on the outside of each sleeve
    for r in (() if style.get("clean") else (SLEEVE_L, SLEEVE_R)):
        u0, v0 = in_region(r, .36, .42)
        u1, v1 = in_region(r, .64, .62)
        stamp_rect(a, u0, u1, v0, v1, style["patch"], rng, np.array(style.get("stitch", (.82, .77, .62)), dtype=np.float32))
    # Torn holes showing the tee or skin beneath, with a dark inner edge and pale thread around it
    tee_tone = np.array(style.get("hole_tone", (.74, .69, .56)), dtype=np.float32)
    holes = [(q, r, 2048 * .4 / 1.05, 2048 * .5 / .5, tee_tone) for q, r in torso_paint] + [(q, r, 2048 * .195 / .34, 2048 * .24 / .27, np.array((.70, .50, .40), dtype=np.float32)) for q, r in sleeve_paint]
    for (reg, nu, nv), r, su, sv, under in holes:
        u, v = to_region(reg, nu, nv)
        cx, cy = px(u, v)
        rx, ry = int(r * su * 1.7) + 4, int(r * sv * 1.7) + 4
        ya, yb, xa, xb = max(cy - ry, 0), min(cy + ry, S), max(cx - rx, 0), min(cx + rx, S)
        gy, gx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        hh, ww = gy.shape
        ang = np.arctan2((gy - cy) / sv, (gx - cx) / su)
        wob = 1 + .16 * np.sin(ang * 3 + rng.random() * 6) + .1 * np.sin(ang * 7 + rng.random() * 6) + .34 * (paint.smooth_noise(rng, hh, ww, 9) - .5)
        d = np.hypot((gy - cy) / sv, (gx - cx) / su) / (r * wob)
        patch = a[ya:yb, xa:xb, :3]
        shade = np.clip(.72 + .34 * d, .72, 1)[..., None]
        thread = rng.random(d.shape) < .5
        patch[(d >= 1) & (d < 1.2) & thread] = patch[(d >= 1) & (d < 1.2) & thread] * .5 + np.array((.74, .68, .56), dtype=np.float32) * .5
        patch[(d >= 1) & (d < 1.1) & ~thread] *= .5
        patch[d < 1] = (under * shade)[d < 1]
    # Worn, snagged hem and cuffs
    for r, v0, v1 in (() if style.get("clean") else ((TORSO, .03, .08), (SLEEVE_L, .95, 1.), (SLEEVE_R, .95, 1.))):
        ua, va = to_region(r, 0, v0)
        ub, vb = to_region(r, 1, v1)
        xa, xb, ya, yb = int(ua * S), int(ub * S), int((1 - vb) * S), int((1 - va) * S)
        n = rng.random((yb - ya, xb - xa)) < .3
        band = a[ya:yb, xa:xb, :3]
        band[n] = band[n] * .5 + .3
    return a


def nearest_uv(ob, target):
    """UV under the mesh point closest to target, used to find the knee on the pants texture."""
    me = ob.data
    best = min(me.vertices, key=lambda v: (v.co - target).length_squared)
    uv = me.uv_layers.active.data
    for li, l in enumerate(me.loops):
        if l.vertex_index == best.index:
            return uv[li].uv.copy()


def paint_pants(name, style):
    rig = bpy.data.objects[f"Player_{name}_Rig"]
    pants = bpy.data.objects[f"Player_{name}_Pants"]
    a = paint.worn_pants(style["tag"], style["seed"] + 100)
    rng = np.random.default_rng(style["seed"] + 7)
    knee = rig.data.bones["mixamorig:LeftLeg"].head_local
    front = min(v.co.y for v in pants.data.vertices if abs(v.co.z - knee.z) < .04 and v.co.x > 0)
    u, v = nearest_uv(pants, Vector((knee.x, front, knee.z)))
    print(name, "knee uv", round(u, 3), round(v, 3))
    stamp_rect(a, u - .045, u + .045, v - .04, v + .04, style["pants_patch"], rng, np.array((.78, .73, .58), dtype=np.float32))
    return a


def export_player(name):
    rig = bpy.data.objects[f"Player_{name}_Rig"]
    meshes = [o for o in rig.children if o.type == "MESH"]
    root = bpy.context.scene.collection
    for o in meshes + [rig]:      # the character collection is excluded from the view layer
        root.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes + [rig]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=os.path.join(UNITY, "Models", f"Player_{name}.fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, mesh_smooth_type="FACE", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False,
                             path_mode="STRIP", object_types={"MESH", "ARMATURE"}, primary_bone_axis="Y", secondary_bone_axis="X", armature_nodetype="NULL")
    for o in meshes + [rig]:
        root.objects.unlink(o)


if __name__ == "__main__":
    for name, style in STYLE.items():
        torso_paint, sleeve_paint = build_outfit(name, style)
        shirt_img = paint_shirt(style, torso_paint, sleeve_paint)
        pants_img = paint_pants(name, style)
        for key, img in (("shirt", shirt_img), ("pants", pants_img)):
            path = os.path.join(TEX, f"{style['tag']}_{key}.png")
            paint.save(img, path)
            shutil.copy(path, os.path.join(UNITY, "Textures", "Char", f"{style['tag']}_{key}.png"))
        export_player(name)
        print("CLOTHES", name, "shirt faces", len(bpy.data.objects[f"Player_{name}_Shirt"].data.polygons))
    for im in bpy.data.images:
        if im.filepath and im.source == "FILE" and ("_shirt" in im.name or "_pants" in im.name):
            im.reload()
