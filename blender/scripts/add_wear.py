"""Paint helpers for worn starter clothes: holes with frayed rims, grime and ragged hems. Used by build_starter_clothes.py.
Sources stay untouched in textures/char_clean, so every run starts from the unworn map."""
import os
import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAN = os.path.join(ROOT, "blender", "textures", "char_clean")
SKIN = np.array((.36, .21, .14), dtype=np.float32)      # raw sRGB tone seen through a hole


def load(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    h, w = im.size[1], im.size[0]
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return a[::-1].copy()


def save(a, path):
    h, w = a.shape[:2]
    im = bpy.data.images.new("wear_tmp", w, h, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.clip(a[::-1], 0, 1).ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def smooth_noise(rng, h, w, cells):
    g = rng.random((cells + 2, cells + 2)).astype(np.float32)
    ys = np.linspace(0, cells, h, dtype=np.float32)
    xs = np.linspace(0, cells, w, dtype=np.float32)
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[y0][:, x0], g[y0][:, x0 + 1]
    c, d = g[y0 + 1][:, x0], g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def island_mask(a, bg_dist):
    bg = a[2, a.shape[1] - 3, :3]
    return np.abs(a[..., :3] - bg).sum(axis=2) > bg_dist


def wear(a, rng, holes, radius, island, fray_w, grime):
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rough = smooth_noise(rng, h, w, 24) + .5 * smooth_noise(rng, h, w, 70)
    low = np.clip((yy / h - .35) / .65, 0, 1)[..., None]
    dirt = (smooth_noise(rng, h, w, 9) * .6 + smooth_noise(rng, h, w, 40) * .4)[..., None]
    tone = np.array((.86, .80, .70), dtype=np.float32)
    k = np.clip(grime * (.35 + dirt + low * .4), 0, .7) * island[..., None]
    out = a.copy()
    out[..., :3] = a[..., :3] * (1 - k) + a[..., :3] * tone * k
    for cx, cy, r in holes:
        r = r * radius
        dx, dy = xx - cx * w, yy - cy * h
        ang = np.arctan2(dy, dx)
        wob = 1 + .12 * np.sin(ang * 2 + rng.random() * 6) + .1 * np.sin(ang * 5 + rng.random() * 6) + .3 * (rough - .75)
        d = np.sqrt(dx * dx + dy * dy) / (r * wob)
        inside = (d < 1) & island
        rim = (d >= 1) & (d < 1 + fray_w) & island
        if not inside.any():
            continue
        thread = (smooth_noise(rng, h, w, 260) > .5)
        shadow = np.clip(1 - d, 0, 1)[..., None]
        out[inside, :3] = (SKIN * (.45 + .45 * (1 - shadow[inside])))
        fade = np.clip((d - 1) / fray_w, 0, 1)
        bleach = (1 - fade)[..., None] * rim[..., None]
        light = out[..., :3] * 1.35 + .05
        out[..., :3] = np.where(rim[..., None] & thread[..., None], out[..., :3] * (1 - bleach) + light * bleach, out[..., :3])
        out[..., :3] = np.where(rim[..., None] & ~thread[..., None], out[..., :3] * (1 - .35 * bleach), out[..., :3])
    return out


def ragged_hem(a, rng, island, band_rows, frac):
    h, w = a.shape[:2]
    rows = np.where(island.any(axis=1))[0]
    bottom = rows.max()
    yy = np.arange(h)[:, None]
    near = (yy > bottom - band_rows) & island
    n = rng.random((h, w)) < frac
    out = a.copy()
    out[near & n, :3] = np.clip(out[near & n, :3] * 1.5 + .06, 0, 1)
    out[near & ~n, :3] *= .85
    return out


def worn_pants(tag, seed):
    a = load(os.path.join(CLEAN, f"{tag}_pants.png"))
    rng = np.random.default_rng(seed)
    island = island_mask(a, .12)
    holes = [(.50, .62, .07), (.46, .70, .045), (.58, .56, .022), (.44, .50, .018), (.60, .80, .04), (.52, .88, .018), (.40, .40, .015)]
    a = wear(a, rng, holes, radius=2048 * .5, island=island, fray_w=.45, grime=.8)
    return ragged_hem(a, rng, island, 70, .38)
