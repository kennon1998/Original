"""Default players from MPFB with CC0 MakeHuman assets, recoloured to the character sheets.
Each character is a Mixamo-named rig with separate skinned meshes for body, clothes, hair, eyes, brows and lashes.
Pelvis weights are rewritten so the cheeks and groin move as one surface when the thighs swing."""
import importlib, math, os, random, re, shutil
import bmesh, bpy
import numpy as np
from mathutils import Vector

ROOT = "bl_ext.user_default.mpfb"
SPECS = {
    "Player_Male": dict(
        gender=1.0, height=1.78, muscle=.72, weight=.46, proportions=.8, race={"asian": .2, "caucasian": .55, "african": .25},
        skin="skins/young_caucasian_male/young_caucasian_male.mhmat", skin_tint=(.44, .24, .135),
        hair="hair/short01/short01.mhclo", hair_tint=(.03, .02, .015),
        shirt="clothes/elvs_crude_t-shirt_male/elvs_crude_t-shirt_male.mhclo", shirt_tint=(.6, .55, .44),
        pants="clothes/cortu_cargo_pants/cortu_cargo_pants.mhclo", pants_tint=(.062, .08, .125),
        shoes="clothes/shoes02/shoes02.mhclo", shoe_tint=(.085, .058, .04),
        brows="eyebrows/eyebrow002/eyebrow002.mhclo", lashes="eyelashes/eyelashes01/eyelashes01.mhclo", eyes="eyes/high-poly/high-poly.mhclo", eye_mat="eyes/materials/brown.mhmat"),
    "Player_Female": dict(
        gender=.0, height=1.67, muscle=.42, weight=.45, proportions=.72, race={"asian": .2, "caucasian": .6, "african": .2},
        skin="skins/young_caucasian_female/young_caucasian_female.mhmat", skin_tint=(.47, .27, .165),
        hair="hair/ponytail01/ponytail01.mhclo", hair_tint=(.038, .024, .017),
        shirt="clothes/joepal_crude_t-shirt_female/joepal_crude_t-shirt_female.mhclo", shirt_tint=(.6, .55, .44),
        pants="clothes/cortu_cargo_pants/cortu_cargo_pants.mhclo", pants_tint=(.062, .08, .125),
        shoes="clothes/shoes02/shoes02.mhclo", shoe_tint=(.085, .058, .04),
        brows="eyebrows/eyebrow001/eyebrow001.mhclo", lashes="eyelashes/eyelashes02/eyelashes02.mhclo", eyes="eyes/high-poly/high-poly.mhclo", eye_mat="eyes/materials/brown.mhmat"),
}


def mhmat_diffuse(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.lower().startswith("diffusetexture"):
                return os.path.join(os.path.dirname(path), os.path.basename(line.split(None, 1)[1].strip()))
    return None


def mhclo_material(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("material "):
                return os.path.join(os.path.dirname(path), line.split(None, 1)[1].strip())
    return None


def load_rgba(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def save_rgba(a, path):
    h, w = a.shape[:2]
    im = bpy.data.images.new("gs_tmp", w, h, alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def tinted(src, dst, tint, mode="luma", contrast=1.0, max_ratio=2.6, min_ratio=0.0):
    """Recolours a CC0 texture while keeping all its surface detail. luma: tint times detail, ratio: tint times the source colour."""
    a = load_rgba(src)
    rgb = a[..., :3]
    t = np.array(tint, dtype=np.float32)
    lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    mask = a[..., 3] > .5
    if mode == "luma":
        lum = lin.mean(axis=2, keepdims=True)
        ref = np.median(lum[mask]) if mask.any() else .5
        out = t * np.clip((lum / max(ref, 1e-3)) ** contrast, min_ratio, max_ratio)
    else:
        ref = np.median(lin[mask], axis=0) if mask.any() else np.array((.5, .5, .5))
        out = lin / np.maximum(ref, 1e-3) * t
    out = np.clip(out, 1e-6, 1)
    a[..., :3] = np.where(out <= .0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - .055)
    save_rgba(a, dst)


def char_material(key, tex_path, alpha=False, rough=.7):
    name = "GS_char_" + key
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, p, t = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled"), nt.nodes.new("ShaderNodeTexImage")
    im = bpy.data.images.load(tex_path, check_existing=True)
    im.reload()
    t.image = im
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    nt.links.new(p.outputs[0], o.inputs[0])
    p.inputs["Roughness"].default_value = rough
    if alpha:
        nt.links.new(t.outputs[1], p.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
        m.use_backface_culling = False
    px = np.empty(4 * im.size[0] * im.size[1], dtype=np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    keep = px[px[:, 3] > .5, :3]
    c_ = keep.mean(axis=0) if len(keep) else px[:, :3].mean(axis=0)
    m.diffuse_color = (*c_, 1)
    return m


def fix_pelvis_weights(ob, crotch_z):
    """The rig's cheek bones are children of the thighs, which drags each cheek off with its leg. This removes them
    and replaces the thigh/hip split with one smooth, height-based blend across the pelvis, shared by body and clothes."""
    groups = {g.name: g.index for g in ob.vertex_groups}
    nm = lambda s: groups.get("mixamorig:" + s)
    H_, L, R, BL, BR = nm("Hips"), nm("LeftUpLeg"), nm("RightUpLeg"), nm("LeftButtock"), nm("RightButtock")
    if L is None and R is None and H_ is None:
        return 0
    for g_name, idx in (("mixamorig:Hips", H_), ("mixamorig:LeftUpLeg", L), ("mixamorig:RightUpLeg", R)):
        if idx is None:
            groups[g_name] = ob.vertex_groups.new(name=g_name).index
    H_, L, R = nm("Hips"), nm("LeftUpLeg"), nm("RightUpLeg")
    hi, lo = crotch_z + .085, crotch_z - .13

    def sstep(a, b, v):
        t = min(max((v - a) / (b - a), 0.0), 1.0)
        return t * t * (3 - 2 * t)

    m = ob.matrix_world
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    dl = bm.verts.layers.deform.verify()
    changed = 0
    pel = {H_, L, R} | ({BL} if BL is not None else set()) | ({BR} if BR is not None else set())
    for v in bm.verts:
        d = v[dl]
        total = sum(w for g, w in d.items() if g in pel)
        if total <= 1e-4:
            continue
        w = m @ v.co
        if w.z > hi + .12:
            continue
        for g in (BL, BR):
            if g is not None and g in d:
                del d[g]
        if w.z < lo:      # below the blend: pure thigh, chosen by side
            side, other = (L, R) if w.x > 0 else (R, L)
            for g in (H_, other):
                if g in d:
                    del d[g]
            d[side] = total
            changed += 1
            continue
        t = sstep(hi, lo, w.z)                # 0 at the waist, 1 down the thigh
        s = sstep(-.05, .05, w.x)
        d[H_] = total * (1 - t)
        d[L] = total * t * s
        d[R] = total * t * (1 - s)
        changed += 1
    bm.to_mesh(ob.data)
    bm.free()
    return changed


def bake_shapes(ob):
    if ob.data.shape_keys:
        ob.shape_key_clear() if False else None
        bpy.context.view_layer.objects.active = ob
        ob.active_shape_key_index = 0
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True)


def strip_body(base):
    """Keeps only skin the clothes don't hide, so the body can never poke through them while moving."""
    groups = {g.name: g.index for g in base.vertex_groups}
    body = groups["body"]
    masks = [m for m in base.modifiers if m.type == "MASK"]
    hide = set()
    for md in masks:
        idx = groups.get(md.vertex_group)
        if idx is not None:
            hide.add(idx if md.invert_vertex_group else -1 - idx)
    bm = bmesh.new()
    bm.from_mesh(base.data)
    dl = bm.verts.layers.deform.verify()
    kill = []
    for v in bm.verts:
        d = v[dl]
        if body not in d:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(base.data)
    bm.free()
    for md in masks:
        idx = groups.get(md.vertex_group)
        print("mask", md.name, md.vertex_group, md.invert_vertex_group)
    return masks


def build_character(name, assets):
    spec = SPECS[name]
    Hs = importlib.import_module(ROOT + ".services.humanservice").HumanService
    T = importlib.import_module(ROOT + ".services.targetservice").TargetService
    c = bpy.data.collections.get("GS_Characters")
    prefix = name + "_"
    for o in [o for o in c.objects if o.name.startswith(prefix)]:
        bpy.data.objects.remove(o)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["GS_Characters"]
    macro = T.get_default_macro_info_dict()
    macro.update(gender=spec["gender"], age=.42, muscle=spec["muscle"], weight=spec["weight"], height=.5, proportions=spec["proportions"])
    macro["race"] = spec["race"]
    probe = Hs.create_human(mask_helpers=True, detailed_helpers=False, extra_vertex_groups=True, feet_on_ground=False, scale=.1, macro_detail_dict=macro)
    bpy.context.view_layer.update()
    gi = probe.vertex_groups["body"].index
    dg = bpy.context.evaluated_depsgraph_get()
    ev = probe.evaluated_get(dg).to_mesh()
    zs = [v.co.z for v in ev.vertices if any(g.group == gi for g in probe.data.vertices[v.index].groups)] if len(ev.vertices) == len(probe.data.vertices) else [v.co.z for v in ev.vertices]
    raw = max(zs) - min(zs)
    probe.evaluated_get(dg).to_mesh_clear()
    d0 = probe.data
    bpy.data.objects.remove(probe)
    bpy.data.meshes.remove(d0)
    base = Hs.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=False, scale=.1 * spec["height"] / raw, macro_detail_dict=macro)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = base
    T.bake_targets(base)                 # the skeleton must fit this body's proportions, so bake them first
    rig = Hs.add_builtin_rig(base, "mixamo_unity", import_weights=True)
    pieces = {}
    for key, rel, atype in (("eyes", spec["eyes"], "Eyes"), ("brows", spec["brows"], "Eyebrows"), ("lashes", spec["lashes"], "Eyelashes"), ("hair", spec["hair"], "Hair"),
                            ("pants", spec["pants"], "Clothes"), ("shirt", spec["shirt"], "Clothes"), ("shoes", spec["shoes"], "Clothes")):
        before = set(bpy.data.objects)
        Hs.add_mhclo_asset(os.path.join(assets, rel.replace("/", os.sep)), base, asset_type=atype, subdiv_levels=0, material_type="MAKESKIN", set_up_rigging=True, interpolate_weights=True, import_subrig=False, import_weights=True)
        new = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
        pieces[key] = new[0]
    return base, rig, pieces


TEX_DIR_NAME = os.path.join("blender", "textures", "char")
# Head-detail panels on the character sheets: image file, then eye-line and mouth positions in pixels
FACE_REF = {
    "Player_Male": ("ChatGPT Image Nov 2, 2026, 06_02_50 AM.png", 1039.5, 1103.0, 641.0, 706.0),
    "Player_Female": ("ChatGPT Image Nov 2, 2026, 06_09_00 AM.png", 882.5, 943.75, 652.5, 716.0),
}


def box_blur(a, r):
    out = a
    for axis in (0, 1):
        c = np.cumsum(np.concatenate([np.take(out, [0] * (r + 1), axis=axis), out, np.take(out, [-1] * r, axis=axis)], axis=axis), axis=axis)
        n = out.shape[axis]
        hi = np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), axis=axis)
        lo = np.take(c, np.arange(0, n), axis=axis)
        out = (hi - lo) / (2 * r + 1)
    return out


def project_face(name, base, eyes_ob, skin_path, project):
    """Paints the sheet's face onto the head by front projection, lined up on the eyes and mouth. Fine skin grain from the
    CC0 texture is kept on top, the eye openings are left alone, and the edges feather into the skin."""
    fn, ex0, ex1, ey, my = FACE_REF[name]
    ref = load_rgba(os.path.join(project, "original Design", "character model", fn))[::-1][..., :3]     # row 0 = top of the picture
    ref = np.where(ref <= .04045, ref / 12.92, ((ref + .055) / 1.055) ** 2.4)
    tex = load_rgba(skin_path)
    S = tex.shape[0]
    rgb = np.where(tex[..., :3] <= .04045, tex[..., :3] / 12.92, ((tex[..., :3] + .055) / 1.055) ** 2.4)
    me = base.data
    gi = {g.name: g.index for g in base.vertex_groups}
    ev = np.array([v.co for v in eyes_ob.data.vertices])
    eye_x = float(np.abs(ev[:, 0]).mean())
    eye_z = float(ev[:, 2].mean())
    eye_y = float(ev[:, 1].mean())
    lips = gi["lips"]
    lv = [v.co for v in me.vertices if any(g.group == lips and g.weight > .5 for g in v.groups)]
    mouth_z = sum(p.z for p in lv) / len(lv)
    sx = (ex1 - ex0) / (2 * eye_x)
    sz = (my - ey) / (eye_z - mouth_z)
    xc = (ex0 + ex1) / 2
    cx_ = 0.0
    head_groups = {gi[n] for n in ("mixamorig:Head", "mixamorig:Jaw") if n in gi}
    wt = np.zeros((S, S), dtype=np.float32)
    col = np.zeros((S, S, 3), dtype=np.float32)
    uv = me.uv_layers.active.data

    def sstep(a, b, v):
        t = np.clip((v - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    for pg in me.polygons:
        vs = [me.vertices[i] for i in pg.vertices]
        if -pg.normal.y < .12 or not any(g.group in head_groups and g.weight > .4 for v in vs for g in v.groups):
            continue
        ls = list(pg.loop_indices)
        for k in range(1, len(ls) - 1):
            tri = (ls[0], ls[k], ls[k + 1])
            pts = np.array([me.vertices[me.loops[l].vertex_index].co for l in tri])
            nrm = np.array([me.vertices[me.loops[l].vertex_index].normal for l in tri])
            uvs = np.array([uv[l].uv for l in tri]) * S
            x0, y0 = np.floor(uvs.min(0)).astype(int)
            x1, y1 = np.ceil(uvs.max(0)).astype(int) + 1
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, S), min(y1, S)
            if x1 <= x0 or y1 <= y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            (ax, ay), (bx, by), (cx, cy) = uvs
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-6:
                continue
            l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
            l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
            l3 = 1 - l1 - l2
            ins = (l1 > -.02) & (l2 > -.02) & (l3 > -.02)
            if not ins.any():
                continue
            X = l1 * pts[0, 0] + l2 * pts[1, 0] + l3 * pts[2, 0]
            Z = l1 * pts[0, 2] + l2 * pts[1, 2] + l3 * pts[2, 2]
            ny = -(l1 * nrm[0, 1] + l2 * nrm[1, 1] + l3 * nrm[2, 1])
            # The female sheet has loose strands across one temple, so the upper face is sampled from its clean side
            py = ey - (Z - eye_z) * sz

            def read(xv):
                ix, iy = np.clip(xc + xv * sx, 0, ref.shape[1] - 2), np.clip(py, 0, ref.shape[0] - 2)
                i0, j0 = ix.astype(int), iy.astype(int)
                fx, fy = (ix - i0)[..., None], (iy - j0)[..., None]
                return (ref[j0, i0] * (1 - fx) + ref[j0, i0 + 1] * fx) * (1 - fy) + (ref[j0 + 1, i0] * (1 - fx) + ref[j0 + 1, i0 + 1] * fx) * fy

            sample = read(X)
            if name == "Player_Female":      # feathered, so no line shows where the two sides meet
                mix_ = (sstep(eye_z - .035, eye_z + .002, Z) * (X < 0))[..., None]
                sample = sample * (1 - mix_) + read(-X) * mix_
            w = sstep(.34, .72, ny)                                        # only where the head faces the camera
            w = w * sstep(eye_z + .05, eye_z + .03, Z)                     # below the hairline
            w = w * (1 - sstep(eye_z + .012, eye_z + .03, Z) * sstep(eye_x * 1.2, eye_x * 1.5, np.abs(X)))   # no hair from the temples
            w = w * sstep(mouth_z - .058, mouth_z - .03, Z)                # above the chin edge
            w = w * sstep(eye_x * 2.05, eye_x * 1.68, np.abs(X))           # inside the cheeks and temples
            for s in (-1, 1):                                               # leave the eye openings alone
                d = np.sqrt(((X - s * eye_x) / .0165) ** 2 + ((Z - eye_z) / .0095) ** 2)
                w = w * sstep(.82, 1.25, d)
            w = np.where(ins, w, 0)
            better = w > wt[y0:y1, x0:x1]
            wt[y0:y1, x0:x1][better] = w[better]
            col[y0:y1, x0:x1][better] = sample[better]
    # Match the sheet's overall skin level to the body skin so the join is invisible, and keep the texture's grain
    mask = wt > .6
    gain = np.median(rgb[mask], axis=0) / np.maximum(np.median(col[mask], axis=0), 1e-3)
    # Meet in the middle: the whole body warms toward the sheet, and the painted face moves the rest of the way
    col = col * gain ** .3
    rgb = rgb / gain ** .7
    grain = rgb / np.maximum(box_blur(rgb, 6), 1e-3)
    wt = box_blur(wt[..., None], 3)
    merged = rgb * (1 - wt) + col * np.clip(grain, .8, 1.25) * wt
    merged = np.clip(merged, 1e-6, 1)
    tex[..., :3] = np.where(merged <= .0031308, merged * 12.92, 1.055 * merged ** (1 / 2.4) - .055)
    save_rgba(tex, skin_path)
    print(name, "face texels", int((wt > .5).sum()), "gain", np.round(gain, 2))


def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    for pg in ob.data.polygons:
        pg.material_index = 0
        pg.use_smooth = True


def delete_body_hidden(base, pants, shirt):
    """Removes helpers, the regions the garments flag for deletion, and everything under the pants."""
    T = importlib.import_module(ROOT + ".services.targetservice").TargetService
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = base
    if base.data.shape_keys:
        T.bake_targets(base)
    groups = {g.name: g.index for g in base.vertex_groups}
    body = groups["body"]
    dele = {i for n, i in groups.items() if n.startswith("Delete.")}
    legs = {i for n, i in groups.items() if any(k in n for k in ("Hips", "UpLeg", "Leg", "Buttock"))}
    top = max((pants.matrix_world @ v.co).z for v in pants.data.vertices)
    m = base.matrix_world
    bm = bmesh.new()
    bm.from_mesh(base.data)
    dl = bm.verts.layers.deform.verify()
    kill = []
    for v in bm.verts:
        d = v[dl]
        if body not in d or any(g in d and d[g] > 0 for g in dele):
            kill.append(v)
            continue
        wmax = max(((w, g) for g, w in d.items() if base.vertex_groups[g].name.startswith("mixamorig")), default=(0, -1))
        if wmax[1] in legs and (m @ v.co).z < top - .035:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(base.data)
    bm.free()
    for md in [md for md in base.modifiers if md.type == "MASK"]:
        base.modifiers.remove(md)


def subdivide_keep_weights(ob, levels):
    arm = [md for md in ob.modifiers if md.type == "ARMATURE"]
    for md in arm:
        md.show_viewport = False
    sub = ob.modifiers.new("GS_Sub", "SUBSURF")
    sub.levels = levels
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.remove(sub)
    old = ob.data
    ob.data = me
    for md in arm:
        md.show_viewport = True
    if old.users == 0:
        bpy.data.meshes.remove(old)


def height_normal(src, dst, strength, blur):
    """Fine surface relief (pores, leather grain) from a texture's high-frequency detail only, so painted features don't emboss."""
    a = load_rgba(src)
    l = a[..., :3].mean(axis=2, keepdims=True)
    hi = (l - box_blur(l, blur))[..., 0]
    dx = np.roll(hi, -1, 1) - np.roll(hi, 1, 1)
    dy = np.roll(hi, -1, 0) - np.roll(hi, 1, 0)
    n = np.dstack((-dx * strength, -dy * strength, np.ones_like(hi)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    o = np.ones_like(a)
    o[..., :3] = n * .5 + .5
    h, w = o.shape[:2]
    im = bpy.data.images.new("gs_n", w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(o.ravel())
    im.filepath_raw = dst
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def fit_garments(rig, pants, shirt):
    """Straightens the cargo legs and cuffs, and lets the untucked tee hang cleanly outside the waistband."""
    from mathutils.bvhtree import BVHTree
    bones = rig.data.bones
    me = pants.data
    zmin = min(v.co.z for v in me.vertices)
    for v in me.vertices:
        side = "Left" if v.co.x > 0 else "Right"
        knee, ankle = bones[f"mixamorig:{side}Leg"].head_local, bones[f"mixamorig:{side}Foot"].head_local
        if v.co.z < knee.z:
            t = min((knee.z - v.co.z) / max(knee.z - ankle.z, 1e-3), 1.2)
            ax = knee + (ankle - knee) * min(t, 1.0)
            k = 1 - .26 * min(t, 1.0)
            v.co.x = ax.x + (v.co.x - ax.x) * k
            v.co.y = ax.y + (v.co.y - ax.y) * k
        if v.co.z < zmin + .05:     # level the cuff
            v.co.z = zmin + .05 - (zmin + .05 - v.co.z) * .15
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    tree = BVHTree.FromBMesh(bm)
    sm = shirt.data
    top = max(v.co.z for v in me.vertices)
    hem = min(v.co.z for v in sm.vertices)
    for v in sm.vertices:
        if v.co.z > top + .05:
            continue
        loc, nor, idx, dist = tree.find_nearest(v.co)
        if loc is None or dist > .09:
            continue
        s = (v.co - loc).dot(nor)
        if s < .017:
            v.co = loc + nor * .017
    # One gentle smoothing pass over the moved band, then a straight hem
    bms = bmesh.new()
    bms.from_mesh(sm)
    band = [v for v in bms.verts if v.co.z < top + .07]
    bmesh.ops.smooth_vert(bms, verts=band, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    h2 = min(v.co.z for v in bms.verts)
    for v in bms.verts:
        if v.co.z < h2 + .035:
            v.co.z = h2 + .035 - (h2 + .035 - v.co.z) * .12
    # Crew neck: draw the neckline in around the neck and lift its low front, as on the sheets
    loops = []
    bms.edges.ensure_lookup_table()
    edge_verts = {v for e in bms.edges if e.is_boundary for v in e.verts}
    seen = set()
    for v0 in edge_verts:
        if v0 in seen:
            continue
        stack, ring = [v0], []
        seen.add(v0)
        while stack:
            q = stack.pop()
            ring.append(q)
            for e in q.link_edges:
                if e.is_boundary:
                    o_ = e.other_vert(q)
                    if o_ not in seen:
                        seen.add(o_)
                        stack.append(o_)
        loops.append(ring)
    neck = max(loops, key=lambda r: sum(v.co.z for v in r) / len(r))
    head = bones["mixamorig:Neck"].head_local
    ztop = max(v.co.z for v in neck)
    cx, cy = sum(v.co.x for v in neck) / len(neck), sum(v.co.y for v in neck) / len(neck)
    near = {}
    for v in neck:
        near[v] = 1.0
        for e in v.link_edges:
            o_ = e.other_vert(v)
            near.setdefault(o_, .45)
            for e2 in o_.link_edges:
                near.setdefault(e2.other_vert(o_), .15)
    moved = {}
    for v, k in near.items():
        drop = max(ztop - v.co.z, 0)
        moved[v] = (cx + (v.co.x - cx) * (1 - .2 * k), cy + (v.co.y - cy) * (1 - .24 * k), v.co.z + drop * .42 * k)
    for v, p_ in moved.items():
        v.co = p_
    bms.to_mesh(sm)
    bms.free()
    bm.free()


def finish_character(name, base, rig, pieces, project):
    spec = SPECS[name]
    tag = "m" if "Male" in name else "f"
    assets = os.path.join(project, "blender", "assets_mh")
    tex = os.path.join(project, TEX_DIR_NAME)
    os.makedirs(tex, exist_ok=True)
    delete_body_hidden(base, pieces["pants"], pieces["shirt"])
    subdivide_keep_weights(pieces["pants"], 2)
    subdivide_keep_weights(base, 1)
    subdivide_keep_weights(pieces["shirt"], 2)
    # Feet on the ground: the skeleton and every mesh move together, then the offset is applied
    meshes = [base] + list(pieces.values())
    low = min((o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices)
    rig.location.z -= low
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes + [rig]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True, properties=False)
    fit_garments(rig, pieces["pants"], pieces["shirt"])
    fold_garment(pieces["shirt"], .0045, 3.0 if tag == "m" else 8.0)
    fold_garment(pieces["pants"], .0035, 5.0 if tag == "m" else 9.0)
    hide_skin_under(base, pieces["shirt"])
    hem_loops(pieces["shirt"], neck_radius=.0075, edge_radius=.0035)
    hem_loops(pieces["pants"], edge_radius=.0042)
    hip = rig.data.bones["mixamorig:LeftUpLeg"].head_local.z
    crotch = hip - .06
    for o in (base, pieces["pants"], pieces["shirt"]):
        print(o.name, "pelvis verts", fix_pelvis_weights(o, crotch))
    # Materials recoloured to the sheet
    def dst(part):
        return os.path.join(tex, f"{tag}_{part}.png")
    A_ = lambda rel: os.path.join(assets, rel.replace("/", os.sep))
    tinted(mhmat_diffuse(A_(spec["skin"])), dst("skin"), spec["skin_tint"], "ratio")
    project_face(name, base, pieces["eyes"], dst("skin"), project)
    height_normal(dst("skin"), dst("skin_n"), 2.2, 2)
    set_mat(base, char_material(f"{tag}_skin", dst("skin"), rough=.52))
    for key, tint, mode, rough, alpha in (("hair", spec["hair_tint"], "luma", .55, True), ("shirt", spec["shirt_tint"], "luma", .9, False), ("pants", spec["pants_tint"], "luma", .85, False), ("shoes", spec["shoe_tint"], "luma", .75, False)):
        mhclo = A_(spec[key])
        src = mhmat_diffuse(mhclo_material(mhclo))
        tinted(src, dst(key), tint, mode, contrast={"pants": 1.0, "shoes": .55, "shirt": .8, "hair": 1.2}.get(key, 1.0), max_ratio={"shirt": 1.12, "pants": 1.7, "shoes": 1.5, "hair": 1.5}.get(key, 2.6), min_ratio={"shirt": .86}.get(key, 0.0))
        set_mat(pieces[key], char_material(f"{tag}_{key}", dst(key), alpha, rough))
        if key == "hair":
            hp = next(n for n in pieces[key].data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            hp.inputs["Specular IOR Level"].default_value = .18
    for key, rel in (("brows", spec["brows"]), ("lashes", spec["lashes"])):
        src = mhmat_diffuse(mhclo_material(A_(rel)))
        tinted(src, dst(key), spec["hair_tint"], "luma", max_ratio=1.1)
        set_mat(pieces[key], char_material(f"{tag}_{key}", dst(key), True, .7))
    src = mhmat_diffuse(A_(spec["eye_mat"]))
    ea = load_rgba(src)
    sat = np.clip((ea[..., 0] - ea[..., 2] - .12) / .2, 0, 1)[..., None]      # calm the red in the iris, leave the white alone
    ea[..., :3] = ea[..., :3] * (1 - sat) + ea[..., :3] * np.array((.58, .68, .74), dtype=np.float32) * sat
    save_rgba(ea, dst("eyes"))
    nrm = os.path.join(os.path.dirname(A_(spec["pants"])), "cargo_pants_norm.png")
    shutil.copy(nrm, dst("pants_n"))
    set_mat(pieces["eyes"], char_material(f"{tag}_eyes", dst("eyes"), True, .15))
    # Cream rubber sole, as on the sheet: everything at the very bottom of the shoe
    sole = np.ones((8, 8, 4), dtype=np.float32)
    sole[..., :3] = (.72, .66, .54)
    save_rgba(sole, dst("sole"))
    shoe = pieces["shoes"]
    shoe.data.materials.append(char_material(f"{tag}_sole", dst("sole"), False, .8))
    for pg in shoe.data.polygons:
        if max(shoe.data.vertices[i].co.z for i in pg.vertices) < .028:
            pg.material_index = 1
    for key in ("brows",) + (("lashes",) if tag == "m" else ()):
        ob = pieces.pop(key)
        bpy.data.objects.remove(ob)
    height_normal(dst("shoes"), dst("shoes_n"), 3.5, 4)
    tpose_and_apply(rig, [base] + list(pieces.values()))
    base.name, rig.name = name + "_Body", name + "_Rig"
    for k, o in pieces.items():
        o.name = f"{name}_{k.capitalize()}"
    rig.data.name = name + "_Armature"
    return base, rig, pieces


def pose_stride(rig, amount):
    """Tests the same swing the game's walk uses, without touching the rest pose."""
    bpy.context.view_layer.objects.active = rig
    for n, deg in (("LeftUpLeg", amount), ("RightUpLeg", -amount)):
        pb = rig.pose.bones["mixamorig:" + n]
        pb.rotation_mode = "XYZ"
        # Swing around the world's left-right axis, expressed in the bone's own space
        wa = (rig.matrix_world.to_3x3() @ pb.bone.matrix_local.to_3x3()).inverted() @ Vector((1, 0, 0))
        pb.rotation_mode = "QUATERNION"
        from mathutils import Quaternion
        pb.rotation_quaternion = Quaternion(wa.normalized(), math.radians(deg))
    bpy.context.view_layer.update()


def clear_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()


def export_player(name, unity_root, project):
    rig = bpy.data.objects[name + "_Rig"]
    meshes = [o for o in rig.children if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes + [rig]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=os.path.join(unity_root, "Models", name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, mesh_smooth_type="FACE", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False,
                             path_mode="STRIP", object_types={"MESH", "ARMATURE"}, primary_bone_axis="Y", secondary_bone_axis="X", armature_nodetype="NULL")
    dst = os.path.join(unity_root, "Textures", "Char")
    os.makedirs(dst, exist_ok=True)
    tag = "m" if "Male" in name else "f"
    src = os.path.join(project, TEX_DIR_NAME)
    for f in os.listdir(src):
        if f.startswith(tag + "_"):
            shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    return sum(len(o.data.polygons) for o in meshes)


def hide_skin_under(base, garment):
    """Deletes skin the garment covers, keeping one row of overlap at its open edges so no gap shows at the hems or collar."""
    from mathutils.bvhtree import BVHTree
    gb = bmesh.new()
    gb.from_mesh(garment.data)
    gb.faces.ensure_lookup_table()
    edge = {v for e in gb.edges if e.is_boundary for v in e.verts}
    near_edge = set(edge)
    for _ in range(2):
        near_edge |= {e.other_vert(v) for v in list(near_edge) for e in v.link_edges}
    tree = BVHTree.FromBMesh(gb)
    bm = bmesh.new()
    bm.from_mesh(base.data)
    bm.normal_update()
    neck_z = max(q.co.z for q in gb.verts) - .006
    kill = []
    for v in bm.verts:
        loc, nor, idx, dist = tree.find_nearest(v.co)
        if loc is None or dist > .06:
            continue
        if not any(q in near_edge for q in gb.faces[idx].verts):
            kill.append(v)
        else:
            # Skin kept under the cloth's edge sinks below it, so it can't poke through the neckline or sleeves
            off = v.co - loc
            outward = v.normal
            if off.length > 1e-6 and abs(off.normalized().dot(nor)) > .55 and off.length < .03 and v.co.z < neck_z - .012:
                v.co = loc - outward * .011
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(base.data)
    bm.free()
    gb.free()
    print("skin under garment removed", len(kill))


def fold_garment(ob, amp, seed):
    """Real fabric folds in the mesh: long creases that wander around the torso and bunch toward the hem."""
    from mathutils import noise as nz
    me = ob.data
    zs = [v.co.z for v in me.vertices]
    z0, z1 = min(zs), max(zs)
    offs = []
    for v in me.vertices:
        p = v.co
        ang = math.atan2(p.x, p.y)
        low = 1 - (p.z - z0) / max(z1 - z0, 1e-3)
        a = nz.noise(Vector((ang * 2.2 + seed, p.z * 5.5, seed)))                 # wide drapes
        b = nz.noise(Vector((ang * 5.5, p.z * 13 + ang * 2.5, seed + 4)))         # diagonal pulls
        c_ = nz.noise(Vector((p.x * 34, p.y * 34, p.z * 8 + seed)))               # small creases
        offs.append(v.normal * amp * (a * (.6 + low) + b * .55 + c_ * .16))
    for v, o in zip(me.vertices, offs):
        v.co += o
    me.update()


def hem_loops(ob, neck_radius=.0, edge_radius=.0035):
    """Rolled hems and a ribbed collar, so cloth edges have thickness instead of ending as paper. New rings copy their neighbours' skin weights and UVs."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    dl = bm.verts.layers.deform.verify()
    uvl = bm.loops.layers.uv.active
    boundary = {v for e in bm.edges if e.is_boundary for v in e.verts}
    seen, loops = set(), []
    for start in boundary:
        if start in seen:
            continue
        ring, q = [start], start
        seen.add(start)
        while True:
            nxt = None
            for e in q.link_edges:
                if e.is_boundary and e.other_vert(q) not in seen:
                    nxt = e.other_vert(q)
                    break
            if nxt is None:
                break
            seen.add(nxt)
            ring.append(nxt)
            q = nxt
        if len(ring) >= 6:
            loops.append(ring)
    if not loops:
        bm.free()
        return 0
    neck = max(loops, key=lambda r: sum(v.co.z for v in r) / len(r)) if neck_radius else None
    # Hems take one clean fabric sample: edge UVs can sit on a texture seam and show as dark dashes
    solid = None
    if uvl:
        for f in bm.faces:
            if not any(v in boundary for v in f.verts) and abs(f.calc_center_median().x) < .05:
                solid = f.loops[0][uvl].uv.copy()
                break
    added = 0
    for ring in loops:
        rad = neck_radius if ring is neck else edge_radius
        cen = sum((v.co for v in ring), Vector()) / len(ring)
        rings = []
        for v in ring:
            out = (v.co - cen)
            out = Vector((out.x, out.y, 0)).normalized() if out.length > 1e-6 else Vector((1, 0, 0))
            uv = solid
            sec = []
            for k in range(6):
                a = 2 * math.pi * k / 6
                nv = bm.verts.new(v.co + out * math.cos(a) * rad + Vector((0, 0, 1)) * math.sin(a) * rad)
                for g, w in v[dl].items():
                    nv[dl][g] = w
                sec.append((nv, uv))
                added += 1
            rings.append(sec)
        for i in range(len(rings)):
            a, b = rings[i], rings[(i + 1) % len(rings)]
            for k in range(6):
                m = (k + 1) % 6
                try:
                    f = bm.faces.new((a[k][0], a[m][0], b[m][0], b[k][0]))
                except ValueError:
                    continue
                f.smooth = True
                if uvl:
                    for l, src in zip(f.loops, (a[k], a[m], b[m], b[k])):
                        if src[1] is not None:
                            l[uvl].uv = src[1]
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return added


def tpose_and_apply(rig, meshes):
    """Unity retargets humanoid animation from the rest pose, so the bind pose has to be a true T-pose with straight legs."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.pose.transforms_clear()
    foot_rot = {}
    for side in ("Left", "Right"):
        foot_rot[side] = rig.pose.bones[f"mixamorig:{side}Foot"].matrix.to_3x3().copy()

    def aim(name, target):
        pb = rig.pose.bones["mixamorig:" + name]
        d = (pb.tail - pb.head).normalized()
        q = d.rotation_difference(target.normalized())
        head = pb.head.copy()
        from mathutils import Matrix
        m = q.to_matrix() @ pb.matrix.to_3x3()
        pb.matrix = Matrix.Translation(head) @ m.to_4x4()
        bpy.context.view_layer.update()

    for side, s in (("Left", 1), ("Right", -1)):
        out = Vector((s, 0, 0))
        for b_ in ("Arm", "ForeArm", "Hand"):
            aim(side + b_, out)
        for b_ in ("UpLeg", "Leg"):
            aim(side + b_, Vector((0, 0, -1)))
        from mathutils import Matrix
        pb = rig.pose.bones[f"mixamorig:{side}Foot"]
        pb.matrix = Matrix.Translation(pb.head.copy()) @ foot_rot[side].to_4x4()
        bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        arm = next(m for m in o.modifiers if m.type == "ARMATURE")
        for m in o.modifiers:
            m.show_viewport = m.type == "ARMATURE"
        bpy.ops.object.modifier_apply(modifier=arm.name)
        nm = o.modifiers.new("Armature", "ARMATURE")
        nm.object = rig
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    low = min((o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices)
    rig.location.z -= low
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes + [rig]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True, properties=False)
