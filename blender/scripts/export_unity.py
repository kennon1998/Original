"""Exports the scene for Unity without changing the Blender scene: world-scale UVs, painted bands as material slots,
lighter game trees from the Sapling add-on, and grass/tree placements as data for GPU instancing.
Unity coordinates: x = Blender x, z = Blender y, y = Blender z (the imported model is rotated 180 degrees to match)."""
import ast, importlib, os, struct
import bmesh, random, math, shutil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COLS = ["GS_Site", "GS_Store_Shell", "GS_Canopy_Pumps", "GS_Interior", "GS_Neighborhood", "GS_Terrain"]
SKIP = {"Terrain_Weeds", "Terrain_Lawn", "Pavement_Weed_Emitter"}
PH_SETS = ("road_damaged_2", "asphalt_02", "concrete_floor_worn_02", "interior_tiles", "concrete_wall_007", "grey_plaster_03",
           "forrest_ground_01", "brick_wall_09", "brown_planks_05", "leafy_grass")
FBX_ARGS = dict(use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                mesh_smooth_type="FACE", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, path_mode="STRIP", object_types={"MESH"})
FILL_COLOURS = {"terracotta": (.42, .19, .1), "gold_trim": (.55, .4, .12), "wall_lamp": (.9, .65, .3), "shelf_paint": (.6, .52, .36),
                "dumpster": (.04, .16, .08), "red": (.34, .05, .03), "safety_yellow": (.8, .5, .02), "steel": (.4, .41, .42), "white": (.75, .75, .72),
                "dark": (.04, .04, .045), "door": (.2, .21, .22), "soffit": (.55, .54, .5), "teal": (.03, .22, .22), "rubber": (.015, .015, .015),
                "lcd": (.25, .9, .5), "wood": (.2, .14, .09), "pole": (.14, .1, .06), "gravel": (.25, .23, .2), "cardboard": (.45, .3, .16)}


def planar_uvs(me, top_down=False):
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = 2 if top_down else max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            l[uv].uv = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
    bm.to_mesh(me)
    bm.free()


def world_copy(o, dg):
    gn = [m for m in o.modifiers if m.type == "NODES"]
    for m in gn:
        m.show_viewport = False
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    for m in gn:
        m.show_viewport = True
    return me


def trim_terrain(me):
    """Drops ground hidden under pavement, then lightly reduces the rest."""
    bm = bmesh.new()
    bm.from_mesh(me)
    hidden = [f for f in bm.faces if all(abs(v.co.z + .22) < 1e-4 or abs(v.co.z + .65) < 1e-4 for v in f.verts)]
    bmesh.ops.delete(bm, geom=hidden, context="FACES")
    bm.to_mesh(me)
    bm.free()
    tmp = bpy.data.objects.new("_trim", me)
    bpy.context.scene.collection.objects.link(tmp)
    mod = tmp.modifiers.new("d", "DECIMATE")
    mod.ratio = .45
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    return out


def band_slots(me, inner):
    red, teal = ((2.95, 3.45), (2.75, 2.87)) if inner else ((4.05, 4.8), (3.85, 3.98))
    for n in ("GS_band_red", "GS_band_teal"):
        me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    base = len(me.materials) - 2
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        z = f.calc_center_median().z
        if red[0] < z < red[1]:
            f.material_index = base
        elif teal[0] < z < teal[1]:
            f.material_index = base + 1
    bm.to_mesh(me)
    bm.free()


def islands(bm):
    seen, out = set(), []
    for v0 in bm.verts:
        if v0 in seen:
            continue
        stack, group = [v0], []
        seen.add(v0)
        while stack:
            q = stack.pop()
            group.append(q)
            for e in q.link_edges:
                o = e.other_vert(q)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        out.append(group)
    return out


def flat_blocks(src_me, name):
    """Distant version of a block wall: each block's 20-face relief becomes one flat quad in the same place."""
    bm = bmesh.new()
    bm.from_mesh(src_me)
    verts, faces, mats = [], [], []
    for group in islands(bm):
        fs = list({f for v in group for f in v.link_faces})
        if not fs:
            continue
        n = sum((f.normal * f.calc_area() for f in fs), fs[0].normal * 0)
        ax = 0 if abs(n.x) > abs(n.y) else 1
        along = [v.co[1 - ax] for v in group]
        zs = [v.co.z for v in group]
        depth = sum(v.co[ax] for v in group) / len(group)
        a0, a1, z0, z1 = min(along), max(along), min(zs), max(zs)
        def P(a, z):
            c = [0.0, 0.0, z]
            c[ax], c[1 - ax] = depth, a
            return tuple(c)
        quad = [P(a0, z0), P(a1, z0), P(a1, z1), P(a0, z1)]
        # Winding comes from which way the block faces
        e1 = (a1 - a0)
        facing = (n[ax] > 0) if ax == 0 else (n[ax] < 0)
        if not facing:
            quad.reverse()
        i = len(verts)
        verts += quad
        faces.append((i, i + 1, i + 2, i + 3))
        mats.append(fs[0].material_index)
    bm.free()
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in src_me.materials:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    me.update()
    return me


def light_foliage(src, name, keep=.4, ratio=.5):
    """Lighter plant for distance: fewer blades, each with fewer segments."""
    me = src.copy()
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    rnd = random.Random(7)
    gone = [v for g in islands(bm) if rnd.random() > keep for v in g]
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    tmp = bpy.data.objects.new("_lod", me)
    bpy.context.scene.collection.objects.link(tmp)
    mod = tmp.modifiers.new("d", "DECIMATE")
    mod.ratio = ratio
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    out.name = name
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(me)
    return out


def export_selected(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for c in objs:
        c.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, **FBX_ARGS)


def game_tree(name, seed, scale):
    mod = importlib.import_module("bl_ext.user_default.sapling_tree_gen")
    pfile = os.path.join(os.path.dirname(mod.__file__), "presets", "small_maple.py")
    t = open(pfile).read()
    p = ast.literal_eval(t[t.index("{"):])
    p.update(seed=seed, scale=scale, makeMesh=False, useArm=False, showLeaves=True, bevel=True, bevelRes=0, resU=1, levels=3,
             branches=(0, 34, 7, 0), leaves=26, leafScale=.46, leafScaleX=.9, leafShape="rect", curveRes=(4, 3, 2, 1))
    valid = {x.identifier for x in bpy.ops.curve.tree_add.get_rna_type().properties}
    before = set(bpy.data.objects)
    bpy.ops.curve.tree_add(do_update=True, **{k: v for k, v in p.items() if k in valid})
    new = list(set(bpy.data.objects) - before)
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in new:
        if o.type in ("CURVE", "MESH"):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            for pg in me.polygons:
                pg.material_index = 1 if o.type == "MESH" else 0
            me.transform(o.matrix_world)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    out.materials.append(bpy.data.materials["GS_bark"])
    out.materials.append(bpy.data.materials["GS_leaf"])
    for o in new:
        d = o.data
        bpy.data.objects.remove(o)
        if isinstance(d, bpy.types.Curve):
            bpy.data.curves.remove(d)
        elif isinstance(d, bpy.types.Mesh):
            bpy.data.meshes.remove(d)
    return out


PAVED = ("Lot_Asphalt", "Lot_Curbs", "Asphalt_Patches", "Rear_Gravel", "Roads", "Sidewalks", "Streets_", "Driveways_", "Store_Pad", "Pump_Island", "Walkway_Curb", "Tactile")
PLANT_SPREAD = .35       # a plant this close to paving would hang over it


def off_pavement_filter():
    """Returns a test for placement rows (x, height, y, yaw, scale): True when the plant and its spread stay off all paving."""
    dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(PAVED):
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            if me.polygons:
                trees.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
            ev.to_mesh_clear()
    down = Vector((0, 0, -1))
    def keep(row):
        for dx, dy in ((0, 0), (PLANT_SPREAD, 0), (-PLANT_SPREAD, 0), (0, PLANT_SPREAD), (0, -PLANT_SPREAD)):
            start = Vector((row[0] + dx, row[2] + dy, 60))
            if any(t.ray_cast(start, down)[0] is not None for t in trees):
                return False
        return True
    return keep


def run(unity_root, project_root, lawn_keep=.35):
    for sub in ("Models", "Textures", "Materials", "Scenes", "Editor", "Scripts", "Data"):
        os.makedirs(os.path.join(unity_root, sub), exist_ok=True)
    report = {}
    tmp = bpy.data.collections.new("GS_ExportTmp")
    bpy.context.scene.collection.children.link(tmp)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["GS_ExportTmp"]
    dg = bpy.context.evaluated_depsgraph_get()
    copies, faces, interior = [], 0, []
    for cn in COLS:
        for o in bpy.data.collections[cn].objects:
            if o.type != "MESH" or o.name in SKIP:
                continue
            me = world_copy(o, dg)
            if not me.polygons:
                bpy.data.meshes.remove(me)
                continue
            me.transform(o.matrix_world)
            if o.name == "Terrain_Rough":
                old = me
                me = trim_terrain(old)
                bpy.data.meshes.remove(old)
            if not o.name.startswith(("Products_", "Props_")):
                planar_uvs(me, top_down=o.name == "Terrain_Rough")
            if o.name.startswith("Block_Walls"):
                far = flat_blocks(me, o.name + "_Far")
                planar_uvs(far)
                band_slots(far, o.name.endswith("Interior"))
                cf = bpy.data.objects.new(o.name + "_Far_X", far)
                tmp.objects.link(cf)
                copies.append(cf)
                faces += len(far.polygons)
                band_slots(me, o.name.endswith("Interior"))
            if cn == "GS_Interior":
                interior.append(o.name + "_X")
            c = bpy.data.objects.new(o.name + "_X", me)
            tmp.objects.link(c)
            copies.append(c)
            faces += len(me.polygons)
    report["world_faces"] = faces
    with open(os.path.join(unity_root, "Editor", "gs_interior.txt"), "w") as f:
        f.write("\n".join(interior))
    bpy.context.view_layer.update()
    export_selected(copies, os.path.join(unity_root, "Models", "GasStation.fbx"))
    used = {m.name for c in copies for m in c.data.materials if m}
    for c in copies:
        me = c.data
        bpy.data.objects.remove(c)
        bpy.data.meshes.remove(me)

    # Foliage prototypes and lighter trees
    protos = []
    src = bpy.data.collections["GS_Foliage_Src"]
    for o in src.objects:
        me = o.data.copy()
        me.name = o.name
        c = bpy.data.objects.new(o.name, me)
        tmp.objects.link(c)
        protos.append(c)
        lod = light_foliage(o.data, o.name + "_L1")
        report.setdefault("grass_faces", {})[o.name] = (len(o.data.polygons), len(lod.polygons))
        cl = bpy.data.objects.new(o.name + "_L1", lod)
        tmp.objects.link(cl)
        protos.append(cl)
    trees = []
    bpy.context.scene.cursor.location = (0, 0, 0)
    for nm, seed, sc in (("GameTree_A", 1, 10), ("GameTree_B", 7, 12), ("GameTree_C", 12, 9)):
        me = game_tree(nm, seed, sc)
        c = bpy.data.objects.new(nm, me)
        tmp.objects.link(c)
        trees.append(c)
        report[nm] = len(me.polygons)
    export_selected(protos + trees, os.path.join(unity_root, "Models", "Foliage.fbx"))
    used |= {m.name for c in protos + trees for m in c.data.materials if m}
    for c in protos + trees:
        me = c.data
        bpy.data.objects.remove(c)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)

    # Instance placement: x, y, z, yaw degrees, scale, little-endian floats
    rnd = random.Random(3)
    buckets = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for inst in dg.object_instances:
        if not inst.is_instance or inst.parent is None:
            continue
        pn = inst.parent.name
        if not (pn.startswith("Terrain_") or pn.startswith("Pavement_")):
            continue
        if pn in ("Terrain_Lawn", "Terrain_Rough"):   # the ground texture stands in for these blades
            continue
        if pn == "Terrain_Weeds" and rnd.random() > .22:   # a few scattered weeds read better than a field of them
            continue
        name = inst.object.name
        mw = inst.matrix_world
        loc, rot, sc = mw.decompose()
        buckets.setdefault(name, []).append((loc.x, loc.z, loc.y, math.degrees(rot.to_euler().z), sc.x))
    keep = off_pavement_filter()
    buckets = {name: [r for r in rows if keep(r)] for name, rows in buckets.items()}
    meshes_ = ("GameTree_A", "GameTree_B", "GameTree_C")
    tree_list = sorted((o for o in bpy.data.collections["GS_Context"].objects if o.name.startswith("Tree_")), key=lambda q: q.name)
    for i, o in enumerate(tree_list):
        buckets.setdefault(meshes_[i % 3], []).append((o.location.x, o.location.z, o.location.y, math.degrees(o.rotation_euler.z), o.scale.x))
    data_dir = os.path.join(unity_root, "Data")
    for f in os.listdir(data_dir):
        os.remove(os.path.join(data_dir, f))
    for name, rows in buckets.items():
        with open(os.path.join(unity_root, "Data", name + ".bytes"), "wb") as f:
            for r in rows:
                f.write(struct.pack("<5f", *r))
    report["instances"] = {k: len(v) for k, v in buckets.items()}

    # Textures, as the original files embedded in the .blend
    for ph in PH_SETS:
        for suf in ("Diffuse", "nor_gl"):
            im = bpy.data.images.get(f"{ph}_{suf}")
            if im and im.packed_file:
                open(os.path.join(unity_root, "Textures", f"{ph}_{suf}.jpg"), "wb").write(im.packed_file.data)
    hd = bpy.data.images.get("autumn_road_2k")
    if hd and hd.packed_file:
        open(os.path.join(unity_root, "Textures", "autumn_road_2k.hdr"), "wb").write(hd.packed_file.data)
    for tn in ("product_labels.png", "prop_atlas.png"):
        shutil.copy(os.path.join(project_root, "blender", "textures", tn), os.path.join(unity_root, "Textures", tn))

    used |= {m.name for m in bpy.data.materials if m.name.startswith("GS_char_") and m.users}
    lines = []
    for n in sorted(used):
        m = bpy.data.materials.get(n)
        if not m:
            continue
        c = FILL_COLOURS.get(n[3:], m.diffuse_color[:3])
        lines.append(f"{n} {c[0]:.3f} {c[1]:.3f} {c[2]:.3f}")
    open(os.path.join(unity_root, "Editor", "gs_material_colors.txt"), "w").write("\n".join(lines))
    report["materials"] = len(lines)
    return report
