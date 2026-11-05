"""Sends both built players to the Unity project: the rigs as FBX, and every character texture beside them."""
import importlib.util, glob, os, shutil
import bpy

SCRIPTS = os.path.dirname(os.path.abspath(__file__))


def load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def export():
    clothes, rt = load("build_starter_clothes"), load("render_turnaround")
    for who in ("Male", "Female"):
        rt.rest(who)
    for who in ("Male", "Female"):
        rig = bpy.data.objects[f"Player_{who}_Rig"]
        kept = [(o, list(o.users_collection)) for o in [rig] + list(rig.children)]
        for o, cols in kept:       # export_player links them to the scene root itself
            for c in cols:
                c.objects.unlink(o)
        clothes.export_player(who)
        for o, cols in kept:
            for c in cols:
                c.objects.link(o)
    for path in glob.glob(os.path.join(clothes.TEX, "*.png")):
        shutil.copy(path, os.path.join(clothes.UNITY, "Textures", "Char", os.path.basename(path)))
    print("EXPORTED")


if __name__ == "__main__":
    export()
