"""Renders one player from the reference sheet's four angles, with identical neutral light, camera and scale every time.
Call turnaround(who, out_dir, label), or head_turnaround for the same four angles framed on the head."""
import math, os
import bpy
from mathutils import Matrix, Vector

ANGLES = (("front", 0), ("three_quarter", 35), ("side", 90), ("back", 180))
ARMS_DOWN = 58
TMP = "TA_"


def _clear():
    for o in [o for o in bpy.data.objects if o.name.startswith(TMP)]:
        bpy.data.objects.remove(o)


def _rig(scene, centre, dist, lens, height):
    _clear()
    cam_d = bpy.data.cameras.new(TMP + "cam")
    cam_d.lens = lens
    cam = bpy.data.objects.new(TMP + "cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for name, power, size, loc in (("key", 130, 3, (-2.2, -3.2, 3.2)), ("fill", 45, 4, (3.0, -2.2, 1.6)), ("rim", 70, 3, (1.0, 3.5, 3.0)), ("rim2", 50, 3, (-2.5, 3, 1.5))):
        d = bpy.data.lights.new(TMP + name, "AREA")
        d.energy, d.size = power, size
        o = bpy.data.objects.new(TMP + name, d)
        scene.collection.objects.link(o)
        o.location = Vector(loc) + Vector((centre.x, centre.y, 0))
        o.rotation_euler = (Vector((centre.x, centre.y, height)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return cam


def _world(scene):
    w = scene.world or bpy.data.worlds.new("TA_world")
    scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (.22, .22, .22, 1)
    bg.inputs[1].default_value = 1.0


def _show(who):
    for o in bpy.data.objects:
        if o.name.startswith("Player_"):
            o.hide_render = not o.name.startswith(f"Player_{who}")
            o.hide_viewport = o.hide_render


def arms_down(who, deg):
    """Poses both arms down like the sheet, without touching the rest pose, so shoulders are judged as they appear in play."""
    rig = bpy.data.objects[f"Player_{who}_Rig"]
    for side, sign in (("Left", 1), ("Right", -1)):
        pb = rig.pose.bones[f"mixamorig:{side}Arm"]
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    for side, sign in (("Left", 1), ("Right", -1)):
        pb = rig.pose.bones[f"mixamorig:{side}Arm"]
        h = pb.matrix.to_translation()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg * sign), 4, "Y") @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def _render(who, out_dir, label, centre, dist, lens, res):
    scene = bpy.context.scene
    _show(who)
    bpy.context.view_layer.update()
    arms_down(who, ARMS_DOWN)
    _world(scene)
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    cam = _rig(scene, centre, dist, lens, centre.z)
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for name, deg in ANGLES:
        a = math.radians(deg)
        cam.location = centre + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0))
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, f"{label}_{who}_{name}.png")
        bpy.ops.render.render(write_still=True)
        paths.append(scene.render.filepath)
    _clear()
    return paths


def montage(paths, out):
    """Lays the renders side by side, so a pass can be judged from one image."""
    import numpy as np
    rows = []
    for p in paths:
        im = bpy.data.images.load(p)
        w, h = im.size
        rows.append(np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4))
        bpy.data.images.remove(im)
    a = np.concatenate(rows, axis=1)
    im = bpy.data.images.new("TA_montage", a.shape[1], a.shape[0], alpha=True)
    im.pixels[:] = a.ravel()
    im.filepath_raw, im.file_format = out, "PNG"
    im.save()
    bpy.data.images.remove(im)
    return out


def turnaround(who, out_dir, label="body"):
    return _render(who, out_dir, label, Vector((0, 0, .9)), 6.0, 85, (450, 800))


def head_turnaround(who, out_dir, label="head"):
    eyes = bpy.data.objects[f"Player_{who}_Eyes"]
    pts = [v.co for v in eyes.data.vertices]
    z = sum(p.z for p in pts) / len(pts)
    return _render(who, out_dir, label, Vector((0, -.02, z + .01)), 1.5, 85, (500, 600))


def rest(who):
    """Back to the rest pose with everything visible, as the export needs."""
    rig = bpy.data.objects[f"Player_{who}_Rig"]
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    for o in bpy.data.objects:
        if o.name.startswith("Player_"):
            o.hide_render = o.hide_viewport = False
    bpy.context.view_layer.update()
