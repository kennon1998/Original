"""Exports just the Area 1 fence, now running round Fries in Bag, without rebuilding the town.
Run on a copy of the town: blender -b blender/GasStation_Blockout.blend --python blender/scripts/build_border_v2.py. It does not save the file.
Unity's Area1Border.cs loads the result in place of the old fence inside GasStation.fbx."""
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(HERE, "build_area1.py"), encoding="utf-8").read()
area = {"__file__": os.path.join(HERE, "build_area1.py"), "__name__": "build_area1_parts"}
exec(source[:source.rindex("build()")], area)      # everything but its own final call, which rebuilds the whole town

for old in [o for o in bpy.data.objects if o.name.startswith("Area1_Border")]:
    bpy.data.objects.remove(old)
panels, faces = area["border"](area["Ground"]())
fence = bpy.data.objects["Area1_Border"]
bpy.context.scene.collection.objects.link(fence) if fence.name not in bpy.context.scene.collection.objects else None
bpy.context.view_layer.update()
out = os.path.join(area["UNITY"], "Resources", "Areas", "Area1Border")
os.makedirs(out, exist_ok=True)
area["load_exporter"]().export_selected([fence], os.path.join(out, "Area1_Border.fbx"))
print("BORDER panels", panels, "faces", faces, "materials", [m.name for m in fence.data.materials])
