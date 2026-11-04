"""Clean station work clothes for the shift manager, on the male player's texture layout.
Run after any change to the hoodie layout: blender -b --python blender/scripts/build_manager_textures.py"""
import importlib.util, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "BigCity", "Assets", "GasStation", "Resources", "Manager")
_s = importlib.util.spec_from_file_location("build_starter_clothes", os.path.join(ROOT, "blender", "scripts", "build_starter_clothes.py"))
clothes = importlib.util.module_from_spec(_s)
_s.loader.exec_module(clothes)
paint = clothes.paint
os.makedirs(OUT, exist_ok=True)

shirt = clothes.paint_shirt(dict(tag="m", cloth=(.075, .23, .25), seed=5, clean=True), [], [])
S = shirt.shape[0]
u, v = clothes.to_region(clothes.TORSO, .585, .70)     # name badge on the chest
x, y = int(u * S), int((1 - v) * S)
shirt[y:y + 26, x:x + 58, :3] = (.92, .9, .84)
shirt[y:y + 8, x:x + 58, :3] = (.56, .16, .13)
paint.save(shirt, os.path.join(OUT, "shirt.png"))

pants = paint.load(os.path.join(paint.CLEAN, "m_pants.png"))
grey = pants[..., :3].mean(axis=2, keepdims=True)
pants[..., :3] = np.clip(grey * 2.1, 0, 1) * np.array((.74, .62, .44), dtype=np.float32)
paint.save(pants, os.path.join(OUT, "pants.png"))

print("MANAGER textures written to", OUT)
