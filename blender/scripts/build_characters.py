"""Rebuilds both players into the open file from the pristine ones in GasStation_Blockout.blend: faces and hair, then the outfit.
Run in Blender on blender/Characters.blend. The town file is only read."""
import os, runpy
import bpy

SCRIPTS = r"C:\Users\kenno\OneDrive\Desktop\cLAUDEEEE\LittleCity\blender\scripts"
TOWN = os.path.join(os.path.dirname(SCRIPTS), "GasStation_Blockout.blend")


def fresh_players():
    for o in [o for o in bpy.data.objects if o.name.startswith("Player_")]:
        bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.meshes if m.name.startswith("orig_") or m.name.startswith("Player_")]:
        m.use_fake_user = False
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.orphans_purge(do_recursive=True)
    col = bpy.data.collections.get("Players") or bpy.data.collections.new("Players")
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    with bpy.data.libraries.load(TOWN, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("Player_")]
    for o in dst.objects:
        col.objects.link(o)


def build():
    fresh_players()
    for im in bpy.data.images:
        if im.filepath and im.source == "FILE":
            im.reload()
    runpy.run_path(os.path.join(SCRIPTS, "build_faces.py"), run_name="__main__")
    runpy.run_path(os.path.join(SCRIPTS, "build_outfit_v2.py"), run_name="__main__")


if __name__ == "__main__":
    build()
