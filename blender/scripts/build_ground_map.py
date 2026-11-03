"""Paints one non-repeating colour map for the whole town's ground, plus a seamless close-up grass detail texture. Replaces 3D grass blades."""
import os
import bpy
import numpy as np

EXT = (-150.0, -80.0, 75.0, 150.0)
SIZE = 4096


def _pixels(name):
    im = bpy.data.images[name]
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3]


def _up(a, h, w):
    if a.ndim == 3:
        return np.dstack([_up(a[..., c], h, w) for c in range(a.shape[2])])
    ys, xs = np.linspace(0, a.shape[0] - 1.001, h), np.linspace(0, a.shape[1] - 1.001, w)
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (a[y0][:, x0] * (1 - fx) + a[y0][:, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1][:, x0] * (1 - fx) + a[y0 + 1][:, x0 + 1] * fx) * fy


def _noise(rng, cells, octaves=4):
    out, amp, tot = np.zeros((SIZE, SIZE), np.float32), 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        out += _up(rng.random((c + 1, c + 1), dtype=np.float32), SIZE, SIZE).astype(np.float32) * amp
        tot += amp
        amp *= .55
    out /= tot
    lo, hi = np.percentile(out[::8, ::8], (2, 98))
    return np.clip((out - lo) / (hi - lo), 0, 1)


def _smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _save(rgb, path):
    h, w = rgb.shape[:2]
    o = np.ones((h, w, 4), np.float32)
    o[..., :3] = np.clip(rgb, 0, 1)
    im = bpy.data.images.new("gs_map", w, h, alpha=False)
    im.pixels.foreach_set(o.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def build(out_dir):
    me = bpy.data.objects["Terrain_Rough"].data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    lawn_v = np.empty(n, np.float32)
    me.attributes["lawn"].data.foreach_get("value", lawn_v)
    xs, ys = np.unique(np.round(co[:, 0], 3)), np.unique(np.round(co[:, 1], 3))
    ix, iy = np.searchsorted(xs, np.round(co[:, 0], 3)), np.searchsorted(ys, np.round(co[:, 1], 3))
    lawn, height = np.zeros((len(ys), len(xs)), np.float32), np.zeros((len(ys), len(xs)), np.float32)
    lawn[iy, ix], height[iy, ix] = lawn_v, co[:, 2]
    lawn, height = _up(lawn, SIZE, SIZE).astype(np.float32), _up(height, SIZE, SIZE).astype(np.float32)

    rng = np.random.default_rng(11)
    broad, mid, fine, tuft = _noise(rng, 7, 3), _noise(rng, 22, 4), _noise(rng, 90, 3), _noise(rng, 260, 2)
    C = lambda *c: np.array(c, np.float32)
    # Rough ground: patchy green with dry straw and bare dirt, as on the site sheet
    green, olive, straw, dirt = C(.37, .45, .2), C(.46, .47, .23), C(.62, .55, .34), C(.42, .33, .22)
    rough = green + (olive - green) * _smooth(.3, .7, broad)[..., None]
    rough += (straw - rough) * (_smooth(.48, .78, mid) * .75)[..., None]
    rough += (dirt - rough) * (_smooth(.62, .85, broad * .45 + mid * .55 - tuft * .12) * .9)[..., None]
    rough *= (.84 + .32 * fine * .6 + .32 * tuft * .4)[..., None]
    # Mowed lawns: even and greener, with faint wear
    l1, l2 = C(.3, .42, .16), C(.38, .48, .2)
    mown = l1 + (l2 - l1) * _smooth(.25, .75, mid * .6 + fine * .4)[..., None]
    mown *= (.93 + .14 * tuft)[..., None]
    k = _smooth(.35, .65, lawn + (fine - .5) * .18)[..., None]
    rgb = rough * (1 - k) + mown * k
    # Damp and darker down in the ditch
    rgb *= (1 - .45 * _smooth(-.2, -.75, height))[..., None]
    _save(rgb, os.path.join(out_dir, "ground_world.png"))

    # Close-up detail: real grass photos, centred on mid-grey so they add texture without changing the map's colour
    d = _pixels("leafy_grass_Diffuse")
    g = _up(_pixels("grass_ground_Diffuse"), d.shape[0], d.shape[1]).astype(np.float32)
    d = d * .7 + g / g.mean((0, 1), keepdims=True) * d.mean((0, 1), keepdims=True) * .3
    lum = d.mean(2, keepdims=True)
    detail = .5 * (lum / lum.mean()) ** 1.5 * .65 + .5 * (d / d.mean((0, 1), keepdims=True)) ** 1.5 * .35
    _save(detail, os.path.join(out_dir, "ground_detail.png"))
