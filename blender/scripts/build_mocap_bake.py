"""Bakes takes from build_mocap.py onto the players' skeleton and exports Idle, Walk and Run. exec after build_mocap.py."""
import shutil

FINGERS = ("Thumb", "Index", "Middle", "Ring", "Pinky")


def rig_copy(src, name):
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = ob.data.name = name
    ob.animation_data_clear()
    bpy.context.scene.collection.objects.link(ob)
    ob.animation_data_create()
    ob.animation_data.action = bpy.data.actions.new(name)
    return ob


def relaxed_fingers(short):
    """Loose, slightly curled fingers in the T-pose frame, instead of the flat bind pose or a clenched fist."""
    for side, s in (("Left", 1), ("Right", -1)):
        for fi, finger in enumerate(FINGERS):
            for joint in (1, 2, 3):
                if short == f"{side}Hand{finger}{joint}":
                    deg = (10, 12, 8)[joint - 1] if finger == "Thumb" else (14 + fi * 2 + (joint - 1) * 14)
                    return Quaternion((0, s, 0), math.radians(deg))
    return None


def bake_pose(ob, deltas_at, hips_at, frames):
    """deltas_at(i) gives each target bone's rotation away from the T-pose; hips_at(i) gives the hip position."""
    rest = {b.name: b.matrix_local.to_quaternion() for b in ob.data.bones}
    hip_rest_rot = rest["mixamorig:Hips"]
    hip_rest = ob.data.bones["mixamorig:Hips"].head_local.copy()
    order = list(ob.pose.bones)
    for pb in order:
        pb.rotation_mode = "QUATERNION"
    for i in frames:
        d = deltas_at(i)
        world = {}
        for pb in order:   # parents come first in armature order
            short = pb.name[10:]
            parent = world.get(pb.parent.name, Quaternion()) if pb.parent else Quaternion()
            own = d.get(short)
            if own is None:
                curl = relaxed_fingers(short)
                own = parent @ curl if curl is not None else parent
            world[pb.name] = own
            r = rest[pb.name]
            pb.rotation_quaternion = r.inverted() @ parent.inverted() @ own @ r
            pb.keyframe_insert("rotation_quaternion", frame=i + 1)
        hp = ob.pose.bones["mixamorig:Hips"]
        hp.location = hip_rest_rot.inverted() @ (Vector(hips_at(i)) - hip_rest)
        hp.keyframe_insert("location", frame=i + 1)


def bake_take(src_rig, t, f, p, name, step=2):
    rig = rig_copy(src_rig, name)
    b = src_rig.data.bones
    ix = t["index"]
    hip_h = b["mixamorig:Hips"].head_local.z - b["mixamorig:LeftFoot"].head_local.z
    scale = leg_scale(t, hip_h)
    pos, rot = t["pos"], t["rot"]
    hsrc = pos[f:f + p + 1, ix["Hips"]] * scale
    travel = hsrc[-1] - hsrc[0]
    z_err = travel[2]
    flat = Vector((travel[0], travel[1], 0))
    speed = flat.length / (p / 120.0)
    yaw = flat.normalized().rotation_difference(Vector((0, -1, 0)))     # travel direction onto -Y, the way the T-pose faces
    t_rot = {n: Quaternion(rot[0, ix[n]]) for n in t["names"]}
    foot_low = min(pos[f:f + p + 1, ix["LeftFoot"]][:, 2].min(), pos[f:f + p + 1, ix["RightFoot"]][:, 2].min()) * scale
    foot_t = min(pos[0, ix["LeftFoot"], 2], pos[0, ix["RightFoot"], 2]) * scale
    hip_rest = b["mixamorig:Hips"].head_local
    drop = foot_low - foot_t
    keys = list(range(0, p // step + 1))

    def delta(j, srcf):
        return yaw @ Quaternion(rot[srcf, ix[j]]) @ t_rot[j].inverted()

    # Whatever pose error remains between stride start and end is spread over the whole loop
    err = {j: delta(j, f) @ delta(j, f + p).inverted() for j in t["names"]}

    def deltas_at(i):
        srcf = f + i * step
        u = (i * step) / p
        return {MAP[j]: Quaternion().slerp(err[j], u) @ delta(j, srcf) for j in t["names"]}

    def hips_at(i):
        k = i * step
        u = k / p
        v = yaw @ (Vector(hsrc[k] - hsrc[0]) - Vector((travel[0], travel[1], 0)) * u)
        z = hsrc[k, 2] - z_err * u
        rel = z - pos[0, ix["Hips"], 2] * scale - drop
        return (hip_rest.x + v.x, hip_rest.y + v.y, hip_rest.z + rel)

    bake_pose(rig, deltas_at, hips_at, keys)
    return rig, speed, p / 120.0


def bake_idle(src_rig, name, seconds=4.0, fps=30):
    """A relaxed stand: arms down, soft knees, slow breathing and weight drift. Authored here, not captured."""
    rig = rig_copy(src_rig, name)
    hip = src_rig.data.bones["mixamorig:Hips"].head_local.copy()
    n = int(seconds * fps)
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    rad = math.radians

    def deltas_at(i):
        u = 2 * math.pi * i / n
        breath = math.sin(u * 2)
        drift = math.sin(u)
        d = {}
        d["Hips"] = Quaternion(Y, rad(.5 * drift)) @ Quaternion(X, rad(1.2))
        d["Spine"] = Quaternion(X, rad(1.0))
        d["Spine1"] = Quaternion(X, rad(1.4 + .25 * breath))
        d["Spine2"] = Quaternion(X, rad(1.6 + .45 * breath))
        d["Neck"] = Quaternion(X, rad(-.8))
        d["Head"] = Quaternion(Z, rad(1.6 * math.sin(u + .8))) @ Quaternion(X, rad(-1.5 + .4 * math.sin(u * 3)))
        for side, s in (("Left", 1), ("Right", -1)):
            arm = Quaternion(Y, s * rad(79 + .5 * breath)) @ Quaternion(X, rad(-2))
            fore = Quaternion(X, rad(-15)) @ arm
            d[side + "Shoulder"] = Quaternion(Y, s * rad(6 - .35 * breath))
            d[side + "Arm"] = arm
            d[side + "ForeArm"] = fore
            d[side + "Hand"] = Quaternion(X, rad(-5)) @ fore
            bend = 3.5 + s * 1.2 * drift
            d[side + "UpLeg"] = Quaternion(X, rad(-bend))
            d[side + "Leg"] = Quaternion(X, rad(bend))
            d[side + "Foot"] = Quaternion()
            d[side + "ToeBase"] = Quaternion()
        return d

    def hips_at(i):
        u = 2 * math.pi * i / n
        return (hip.x + .004 * math.sin(u), hip.y, hip.z - .003 + .001 * math.sin(u * 2))

    bake_pose(rig, deltas_at, hips_at, list(range(0, n + 1)))
    return rig, 0.0, seconds


def export_clip(rig, path, fps):
    s = bpy.context.scene
    keep = (s.render.fps, s.frame_start, s.frame_end)
    action = rig.animation_data.action
    s.render.fps = fps
    s.frame_start, s.frame_end = int(action.frame_range[0]), int(action.frame_range[1])
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                             add_leaf_bones=False, object_types={"ARMATURE"}, primary_bone_axis="Y", secondary_bone_axis="X", armature_nodetype="NULL",
                             bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)
    s.render.fps, s.frame_start, s.frame_end = keep


def remove_rig(rig):
    a, d = rig.animation_data.action, rig.data
    bpy.data.objects.remove(rig)
    bpy.data.armatures.remove(d)
    bpy.data.actions.remove(a)


def build_all_clips(take_dir, unity_root, keep_dir):
    out = os.path.join(unity_root, "Animation", "Mocap")
    os.makedirs(out, exist_ok=True)
    os.makedirs(keep_dir, exist_ok=True)
    src = bpy.data.objects["Player_Male_Rig"]
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    report, gait = [], {}
    for clip, take, lo, hi in (("Walk", "07_12", .8, 1.4), ("Run", "09_01", .5, .95)):
        bvh = os.path.join(take_dir, take + ".bvh")
        shutil.copy(bvh, os.path.join(keep_dir, take + ".bvh"))
        t = load_take(bvh)
        c, f, p = find_stride(t, lo, hi)
        rig, speed, sec = bake_take(src, t, f, p, clip)
        export_clip(rig, os.path.join(out, clip + ".fbx"), 60)
        gait[clip] = speed
        report.append(f"{clip} from CMU {take}: {sec:.2f}s stride, {speed:.2f} m/s, loop error {c:.2f}")
        remove_rig(rig)
    rig, _, sec = bake_idle(src, "Idle")
    export_clip(rig, os.path.join(out, "Idle.fbx"), 30)
    remove_rig(rig)
    with open(os.path.join(unity_root, "Editor", "gs_gait.txt"), "w") as f:
        f.write(f"{gait['Walk']:.3f} {gait['Run']:.3f}")
    return report
