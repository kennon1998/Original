"""Writes docs/TOWN_SCHEMATIC.svg from the actual Blender scene, so the map can't drift from what is built.
Re-run after any town change; build_all.py does this automatically."""
import datetime, html, math, os


def _ext(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def write_schematic(path):
    x0, y0, x1, y1 = EXT
    k = 5.0
    pad_l, pad_t, pad_r, pad_b = 34, 74, 266, 44
    W = (x1 - x0) * k + pad_l + pad_r
    H_ = (y1 - y0) * k + pad_t + pad_b
    X = lambda v: pad_l + (v - x0) * k
    Y = lambda v: pad_t + (y1 - v) * k
    out = []
    a = out.append

    def rect(r, fill, stroke="none", sw=0, extra=""):
        rx0, ry0, rx1, ry1 = r
        a(f'<rect x="{X(rx0):.1f}" y="{Y(ry1):.1f}" width="{(rx1 - rx0) * k:.1f}" height="{(ry1 - ry0) * k:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def label(x, y, s, size=13, fill="#242a30", anchor="middle", weight="600", rot=None):
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
        a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{tr}>{html.escape(s)}</text>')

    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H_:.0f}" width="{W:.0f}" height="{H_:.0f}" font-family="Segoe UI, Arial, sans-serif">')
    a(f'<rect width="{W:.0f}" height="{H_:.0f}" fill="#f4f2ec"/>')
    label(pad_l, 34, "Little City: town schematic", 24, anchor="start", weight="700")
    label(pad_l, 56, f"Generated from the Blender scene on {datetime.date.today().isoformat()}. North is up. 1 grid square = 25 m.", 13, "#59616a", "start", "400")
    rect(EXT, "#dfe4cf")
    # Grid
    gx = math.ceil(x0 / 25) * 25
    while gx <= x1:
        a(f'<line x1="{X(gx):.1f}" y1="{Y(y0):.1f}" x2="{X(gx):.1f}" y2="{Y(y1):.1f}" stroke="#000" stroke-opacity=".05"/>')
        gx += 25
    gy = math.ceil(y0 / 25) * 25
    while gy <= y1:
        a(f'<line x1="{X(x0):.1f}" y1="{Y(gy):.1f}" x2="{X(x1):.1f}" y2="{Y(gy):.1f}" stroke="#000" stroke-opacity=".05"/>')
        gy += 25
    for r in LOT_RECTS:
        rect(r, "#c5d6a6")
    # Paved surfaces, sidewalks under roads
    for r in SIDEWALK_RECTS:
        rect(r, "#cfcabc")
    for r in ((x0, SW_S0, x1, LOT_S), (PINE0 - 2, LOT_S, PINE0, y1)):
        rect(r, "#cfcabc")
    rect((-17, LOT_S, LOT_E, -12), "#9c9c9a")
    rect((LOT_W, -12, LOT_E, LOT_N), "#9c9c9a")
    # Dirt patches through the lot, from the real geometry
    dirt = bpy.data.objects.get("Lot_Dirt_Patches")
    if dirt:
        m = dirt.matrix_world
        for pg in dirt.data.polygons:
            pts = " ".join(f"{X((m @ dirt.data.vertices[i].co).x):.1f},{Y((m @ dirt.data.vertices[i].co).y):.1f}" for i in pg.vertices)
            a(f'<polygon points="{pts}" fill="#8c6f4d"/>')
    rect((LOT_W, LOT_N, PINE0, LOT_N + 9), "#b9ad98")
    rect((ALLEY[0], SW_S0, ALLEY[1], y1), "#8d8d8b")
    roads = [(x0, ROAD_S0, x1, ROAD_S1), (PINE0, y0, PINE1, y1), (ELM[0], ROAD_S1, ELM[1], y1), (ASH[0], ROAD_S1, ASH[1], y1), (ELM[1], OAK[0], PINE0, OAK[1]), (ELM[1], BIRCH[0], PINE0, BIRCH[1])]
    for r in roads:
        rect(r, "#5b5e62")
    # Ditch
    ys_ = [LOT_S + i * (45.5 - LOT_S) / 40 for i in range(41)]
    pts = " ".join(f"{X(-24.5 + 1.3 * math.sin(v / 13.0) + .5 * math.sin(v / 4.7 + 1.0)):.1f},{Y(v):.1f}" for v in ys_)
    a(f'<polyline points="{pts}" fill="none" stroke="#5f8aa8" stroke-width="5" stroke-linecap="round"/>')
    a(f'<line x1="{X(-28):.1f}" y1="{Y(LOT_S):.1f}" x2="{X(-28):.1f}" y2="{Y(LOT_N + 15):.1f}" stroke="#7a5b3c" stroke-width="2"/>')
    # Trees
    for o in bpy.data.collections["GS_Context"].objects:
        if o.name.startswith("Tree_"):
            a(f'<circle cx="{X(o.location.x):.1f}" cy="{Y(o.location.y):.1f}" r="11" fill="#5f8d4e" fill-opacity=".55"/>')
    # Homes
    colours = {"ranch": "#b5583f", "colonial": "#5f7fa3", "split": "#c6a35f"}
    counts = {}
    for o in sorted(bpy.data.collections["GS_Neighborhood"].objects, key=lambda q: q.name):
        if "house_type" in o:
            r = _ext(o)
            t = o["house_type"]
            counts[t] = counts.get(t, 0) + 1
            rect(r, colours[t], "#fff", 1, 'rx="2"')
            label(X((r[0] + r[2]) / 2), Y((r[1] + r[3]) / 2) + 4, o.name.split("_")[1], 11, "#fff")
    # Gas station
    rect((CAN_X * -1, CAN_Y0, CAN_X, CAN_Y1), "#c9443a", "#fff", 1, 'fill-opacity=".82"')
    rect((-HW, 0, HW, D), "#e8dcc0", "#6e5a35", 2)
    yp = D - T - STOCK
    a(f'<line x1="{X(-HW):.1f}" y1="{Y(yp):.1f}" x2="{X(HW):.1f}" y2="{Y(yp):.1f}" stroke="#6e5a35" stroke-width="1.5"/>')
    label(X(0), Y(D / 2 + 1.5), "GAS STATION", 15)
    label(X(0), Y(yp + 1), "stockroom", 11, "#5a4c2f", weight="400")
    label(X(0), Y((CAN_Y0 + CAN_Y1) / 2) + 5, "Canopy, 4 pumps", 13, "#fff")
    a(f'<rect x="{X(-1.1):.1f}" y="{Y(.6):.1f}" width="{2.2 * k:.1f}" height="7" fill="#2a9d8f"/>')
    label(X(0), Y(-1.7), "automatic doors", 11, "#135e55")
    label(X(-1), Y(LOT_S + 2), "Parking lot", 14, "#fff")
    rect((-20.1, LOT_S + 4.3, -16.9, LOT_S + 4.7), "#b3201c", "#222", 1)
    label(X(-18.5), Y(LOT_S + 6), "Price sign", 11, "#242a30")
    label(X(25.2), Y(3), "Parking", 13, "#fff", rot=90)
    label(X(7), Y(LOT_N + 4.5) + 4, "Rear gravel lane", 13, "#3e3729")
    # Street names
    label(X(-30), Y((ROAD_S0 + ROAD_S1) / 2) + 5, "MAIN ST", 17, "#fff", weight="700")
    label(X((PINE0 + PINE1) / 2) + 5, Y(40), "PINE ST", 17, "#fff", weight="700", rot=-90)
    label(X((ELM[0] + ELM[1]) / 2) + 5, Y(80), "ELM ST", 17, "#fff", weight="700", rot=-90)
    label(X((ASH[0] + ASH[1]) / 2) + 5, Y(80), "ASH ST", 17, "#fff", weight="700", rot=-90)
    label(X(-8), Y((OAK[0] + OAK[1]) / 2) + 5, "OAK ST", 16, "#fff", weight="700")
    label(X(-8), Y((BIRCH[0] + BIRCH[1]) / 2) + 5, "BIRCH ST", 16, "#fff", weight="700")
    label(X((ALLEY[0] + ALLEY[1]) / 2) + 4, Y(52), "ALLEY", 12, "#fff", rot=-90)
    label(X(-29.6), Y(-18), "Fence", 11, "#6a4d30", rot=-90)
    label(X(-21), Y(-18), "Ditch", 11, "#3f6a86", rot=-90)
    # Player spawn
    a(f'<circle cx="{X(13):.1f}" cy="{Y(-24):.1f}" r="7" fill="#f5b700" stroke="#222" stroke-width="1.5"/>')
    # Key panel
    px = W - pad_r + 20
    py = pad_t + 6
    label(px, py + 8, "Key", 17, anchor="start", weight="700")
    py += 26
    key = [("#b5583f", f"Brick ranch ({counts.get('ranch', 0)})"), ("#5f7fa3", f"Colonial ({counts.get('colonial', 0)})"), ("#c6a35f", f"Split-level ({counts.get('split', 0)})"),
           ("#c5d6a6", "Mowed lawn"), ("#dfe4cf", "Rough ground"), ("#5b5e62", "Street"), ("#8d8d8b", "Alley"), ("#cfcabc", "Sidewalk"), ("#9c9c9a", "Asphalt lot"),
           ("#b9ad98", "Gravel"), ("#5f8d4e", "Tree"), ("#5f8aa8", "Ditch"), ("#2a9d8f", "Automatic doors"), ("#f5b700", "Player start")]
    for col, text in key:
        a(f'<rect x="{px}" y="{py - 12}" width="18" height="14" fill="{col}" stroke="#555" stroke-width=".5"/>')
        label(px + 26, py, text, 13, anchor="start", weight="400")
        py += 23
    py += 12
    label(px, py, "Facts", 17, anchor="start", weight="700")
    py += 22
    total = sum(counts.values())
    facts = [f"Homes: {total}, no interiors", f"Store: {W_STORE():.0f} x {D:.0f} m", f"Canopy: {CAN_X * 2:.0f} x {CAN_Y1 - CAN_Y0:.0f} m",
             f"Town: {x1 - x0:.0f} x {y1 - y0:.0f} m", f"Trees: {sum(1 for o in bpy.data.collections['GS_Context'].objects if o.name.startswith('Tree_'))}"]
    for f_ in facts:
        label(px, py, f_, 13, anchor="start", weight="400")
        py += 20
    # Scale bar and north arrow
    bx, by = px, H_ - pad_b - 8
    a(f'<rect x="{bx}" y="{by}" width="{25 * k:.0f}" height="6" fill="#222"/>')
    label(bx, by - 6, "25 m", 12, anchor="start", weight="400")
    a(f'<polygon points="{px + 165},{by - 62} {px + 176},{by - 30} {px + 165},{by - 37} {px + 154},{by - 30}" fill="#222"/>')
    label(px + 165, by - 68, "N", 15)
    a("</svg>")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return total


def W_STORE():
    return W
