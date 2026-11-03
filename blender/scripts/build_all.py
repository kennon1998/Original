"""Rebuilds the whole town in the open Blender file, then refreshes the schematic. Run from Blender with SCRIPTS and PROJECT set.
Poly Haven textures already embedded in the file are reused; nothing is downloaded here."""
import bmesh, os

for _f in ("gs_helpers", "gs_materials", "build_structure", "build_interior", "build_products", "build_finish", "build_terrain",
           "build_neighborhood", "build_damage", "build_houses", "build_schematic", "build_props"):
    exec(open(os.path.join(SCRIPTS, _f + ".py"), encoding="utf-8").read())

BRICK_SIZE = 2.01


def rebuild_town():
    apply_palette()
    worn_paint("shelf_paint", srgb_paint("#cdbf9c"), under=(.25, .22, .17, 1), wear=.72, rough=.5)
    worn_paint("safety_yellow", (.8, .5, .02, 1), wear=.62)
    worn_paint("dumpster", (.035, .16, .08, 1), wear=.6)
    g = G("terracotta"); g.set((.42, .19, .1, 1), .8, 0); g.m.diffuse_color = (.42, .19, .1, 1)
    g = G("gold_trim"); g.set((.55, .4, .12, 1), .35, 1)
    apply_materials()
    neighborhood_materials("brick_wall_09")
    house_type_materials()
    old = bpy.data.objects.get("Lot_Dirt_Patches")
    if old:
        d_ = old.data
        bpy.data.objects.remove(old)
        bpy.data.meshes.remove(d_)
    build_paving()
    build_shell()
    build_canopy()
    build_interior()
    products = build_products(PROJECT, os.path.join(PROJECT, "blender", "textures", "product_labels.png"))
    build_props(PROJECT)
    homes = build_neighborhood()
    build_terrain()
    plant_materials()
    apply_lighting()
    place_yard_trees()
    rebuild_sidewalks()
    rebuild_curbs()
    rebuild_bollards()
    rebuild_fence()
    canopy_panels()
    walls = build_block_walls()
    wobble(("Canopy", "Canopy_Details", "Store_Roof", "Checkout_Counter", "Coffee_Station", "Store_Exterior_Details", "Pump_Island_W", "Pump_Island_E"), .009, .5)
    wobble(("Shelf_Gondola_1", "Shelf_Gondola_2", "Shelf_Gondola_3", "Wall_Back_Shelf", "Snack_Rack", "Stockroom_Shelving"), .004, 1.3)
    total = write_schematic(os.path.join(PROJECT, "docs", "TOWN_SCHEMATIC.svg"))
    return {"homes": homes, "schematic_homes": total, "products": sum(products.values()), "walls": walls}
