"""Low-poly customers for Fries in Bag, made from the finished players so they share the rig and the clips.
Run in Blender on blender/Characters.blend after build_characters.py. Leaves the players untouched; the copies are removed once exported.
FibCustomers.cs tints their clothes per person, so the cloth textures here are plain and pale."""
import importlib.util, os
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("build_outfit_v2", os.path.join(HERE, "build_outfit_v2.py"))
outfit = importlib.util.module_from_spec(_s)
_s.loader.exec_module(outfit)
clothes = outfit.clothes
NPC = os.path.join(clothes.UNITY, "Resources", "Npc")
RATIOS = {"Body": .11, "Shirt": .2, "Hood": .3, "Pants": .18, "Shoes": .25, "Hair": .4, "Eyes": 1.0}


def decimated_copy(rig, who):
    new_rig = rig.copy()
    new_rig.data = rig.data.copy()
    new_rig.name = f"Customer_{who}_Rig"
    new_rig.data.name = f"Customer_{who}_Armature"
    root = bpy.context.scene.collection
    root.objects.link(new_rig)
    made = [new_rig]
    for part in rig.children:
        short = part.name.split("_")[-1]
        if part.type != "MESH" or short not in RATIOS:
            continue
        ob = part.copy()
        ob.data = part.data.copy()
        ob.name = f"Customer_{who}_{short}"
        ob.parent = new_rig
        ob.modifiers.clear()
        root.objects.link(ob)
        if RATIOS[short] < 1:
            d = ob.modifiers.new("Less", "DECIMATE")
            d.ratio = RATIOS[short]
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            ob.modifiers.remove(d)
            ob.data = me
        arm = ob.modifiers.new("Armature", "ARMATURE")
        arm.object = new_rig
        for p in ob.data.polygons:
            p.use_smooth = True
        made.append(ob)
    return new_rig, made


def export(rig, made, who):
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=os.path.join(NPC, f"Customer_{who}.fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=False, mesh_smooth_type="FACE", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False,
                             path_mode="STRIP", object_types={"MESH", "ARMATURE"}, primary_bone_axis="Y", secondary_bone_axis="X", armature_nodetype="NULL")


def build():
    os.makedirs(NPC, exist_ok=True)
    pale = dict(clothes.STYLE["Male"], cloth=(.82, .82, .82), clean=True, real_strings=True, hole_tone=(.5, .5, .5))
    clothes.paint.save(clothes.paint_shirt(pale, [], []), os.path.join(NPC, "cloth_shirt.png"))
    clothes.paint.save(outfit.paint_pants(dict(pale, denim=(.8, .8, .82), patch=(.8, .8, .82), clean=True)), os.path.join(NPC, "cloth_pants.png"))
    for who in ("Male", "Female"):
        rig = bpy.data.objects[f"Player_{who}_Rig"]
        for pb in rig.pose.bones:
            pb.matrix_basis.identity()
        new_rig, made = decimated_copy(rig, who)
        faces = {o.name: len(o.data.polygons) for o in made if o.type == "MESH"}
        export(new_rig, made, who)
        print("CUSTOMER", who, "faces", sum(faces.values()), faces)
        for o in made:
            data = o.data
            bpy.data.objects.remove(o)
            if data.users == 0:
                (bpy.data.meshes if isinstance(data, bpy.types.Mesh) else bpy.data.armatures).remove(data)


if __name__ == "__main__":
    build()
