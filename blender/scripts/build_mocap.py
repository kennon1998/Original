"""Real human motion from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu; may ship in commercial products, may not be resold as data).
Each take is measured, cut to its cleanest single stride, and baked onto the players' own T-pose skeleton as in-place loops."""
import math, os
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

MAP = {"Hips": "Hips", "LowerBack": "Spine", "Spine": "Spine1", "Spine1": "Spine2", "Neck": "Neck", "Head": "Head",
       "LeftShoulder": "LeftShoulder", "LeftArm": "LeftArm", "LeftForeArm": "LeftForeArm", "LeftHand": "LeftHand",
       "RightShoulder": "RightShoulder", "RightArm": "RightArm", "RightForeArm": "RightForeArm", "RightHand": "RightHand",
       "LeftUpLeg": "LeftUpLeg", "LeftLeg": "LeftLeg", "LeftFoot": "LeftFoot", "LeftToeBase": "LeftToeBase",
       "RightUpLeg": "RightUpLeg", "RightLeg": "RightLeg", "RightFoot": "RightFoot", "RightToeBase": "RightToeBase"}


def load_take(path):
    """Imports a BVH, reads every bone's armature-space rotation and position per frame, removes the import. Frame 1 of these files is a T-pose."""
    s = bpy.context.scene
    keep = s.frame_current
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=path, global_scale=1.0, rotate_mode="NATIVE", update_scene_fps=False, update_scene_duration=False, use_fps_scale=False, use_cyclic=False)
    ob = next(o for o in set(bpy.data.objects) - before if o.type == "ARMATURE")
    frames = int(ob.animation_data.action.frame_range[1])
    names = list(MAP)
    rot = np.zeros((frames, len(names), 4))
    pos = np.zeros((frames, len(names), 3))
    for f in range(1, frames + 1):
        s.frame_set(f)
        for j, n in enumerate(names):
            pb = ob.pose.bones[n]
            rot[f - 1, j] = pb.matrix.to_quaternion()
            pos[f - 1, j] = pb.head
    act, arm = ob.animation_data.action, ob.data
    bpy.data.objects.remove(ob)
    bpy.data.armatures.remove(arm)
    bpy.data.actions.remove(act)
    s.frame_set(keep)
    return {"names": names, "rot": rot, "pos": pos, "frames": frames, "index": {n: i for i, n in enumerate(names)}}


def qmul(a, b):
    w1, x1, y1, z1 = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    w2, x2, y2, z2 = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack((w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2), axis=-1)


def qinv(q):
    return q * np.array((1, -1, -1, -1))


def find_stride(t, lo, hi, fps=120.0):
    """The stride (start frame, length) whose first and last poses match best, so the loop needs almost no blending."""
    rot, pos = t["rot"], t["pos"]
    h = t["index"]["Hips"]
    best = (1e9, 2, int(lo * fps))
    n = t["frames"]
    for p in range(int(lo * fps), int(hi * fps) + 1, 2):
        for f in range(4, n - p, 2):
            dot = np.abs((rot[f] * rot[f + p]).sum(axis=1))
            c = (1 - np.clip(dot, 0, 1)).sum() * 40 + abs(pos[f, h, 2] - pos[f + p, h, 2])
            if c < best[0]:
                best = (float(c), f, p)
    return best


def measure(t, f, p, scale, fps=120.0):
    ix = t["index"]
    pos = t["pos"][f:f + p + 1] * scale
    hips = pos[:, ix["Hips"]]
    d = hips[-1] - hips[0]
    d[2] = 0
    speed = np.linalg.norm(d) / (p / fps)
    fwd = d / max(np.linalg.norm(d), 1e-6)
    def angle(a, b, c):
        u, v = a - b, c - b
        return np.degrees(np.arccos(np.clip((u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-9), -1, 1)))
    knee = angle(pos[:, ix["LeftUpLeg"]], pos[:, ix["LeftLeg"]], pos[:, ix["LeftFoot"]]).min()
    head = pos[:, ix["Head"]]
    lean = np.degrees(np.arctan2(((head - hips) * fwd).sum(1), (head - hips)[:, 2])).mean()
    foot = pos[:, ix["LeftFoot"]][:, 2]
    return dict(seconds=p / fps, speed=float(speed), knee=float(knee), lean=float(lean), lift=float((foot.max() - foot.min()) * 100), bob=float((hips[:, 2].max() - hips[:, 2].min()) * 100))


def leg_scale(t, target_hip_height):
    ix = t["index"]
    p = t["pos"][0]
    return target_hip_height / (p[ix["Hips"], 2] - min(p[ix["LeftFoot"], 2], p[ix["RightFoot"], 2]))
