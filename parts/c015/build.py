"""
c015 — Croissant and Muffin Tray
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, ground_scene, link_mesh


def crescent(bm, origin, rotation, size=1.0, lamination=None):
    """Roll the triangular dough around a bent axis, showing the folded seams."""
    ox, oy, oz = origin
    cr, sr = math.cos(rotation), math.sin(rotation)
    folds = [(.00, 1.03), (.20, .97), (.235, .87), (.25, .97),
             (.46, .93), (.49, .83), (.53, .94), (.66, .935),
             (.71, .80), (.74, .92), (.85, .91), (.91, .76), (1, .45)]

    def section(t, puff, a):
        arc = t * 1.22
        depth = .007 + .020 * (1 - t * t)
        height = .006 + .019 * (1 - t * t)
        radius = .061 + depth * puff * math.cos(a)
        x = radius * math.sin(arc)
        y = radius * math.cos(arc) - .049
        z = height * (.98 + puff * math.sin(a)) - .00028
        return (ox + size * (x * cr - y * sr), oy + size * (x * sr + y * cr), oz + size * z)

    rows = []
    for t, puff in [(-t, puff) for t, puff in folds[:0:-1]] + folds:
        row = [bm.verts.new(section(t, puff, math.tau * i / 32)) for i in range(32)]
        if rows:
            previous = rows[-1]
            for i in range(32):
                bm.faces.new((previous[i - 1], previous[i], row[i], row[i - 1]))
        rows.append(row)
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    if lamination is not None:
        for sign in (-1, 1):
            for t, puff in ((.20, .972), (.46, .933), (.66, .937)):
                ridge = [section(sign * t, puff, .03 + math.pi * j / 9) for j in range(10)]
                add_sweep_tube(lamination, ridge, .00049 * size, segs=5, smooth_curve=False)


def build_part():
    # 1. Warm Walnut Beveled Serving Tray with Raised Gallery Rim
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.009), (0.40, 0.26, 0.018), bevel=0.004)
    # 4 perimeter rim walls
    add_box(bm_wood, (0.0, -0.122, 0.024), (0.40, 0.016, 0.022), bevel=0.003, bevel_segs=1)
    add_box(bm_wood, (0.0, 0.122, 0.024), (0.40, 0.016, 0.022), bevel=0.003, bevel_segs=1)
    add_box(bm_wood, (-0.192, 0.0, 0.024), (0.016, 0.229, 0.022), bevel=0.003, bevel_segs=1)
    add_box(bm_wood, (0.192, 0.0, 0.024), (0.016, 0.229, 0.022), bevel=0.003, bevel_segs=1)
    link_mesh("c015_tray_walnut", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Brushed Brass Side Carry Handles
    bm_brass = bmesh.new()
    for sx in (-1.0, 1.0):
        pts = [
            (sx * 0.196, -0.055, 0.026),
            (sx * 0.222, -0.048, 0.036),
            (sx * 0.225, 0.0, 0.040),
            (sx * 0.222, 0.048, 0.036),
            (sx * 0.196, 0.055, 0.026),
        ]
        add_sweep_tube(bm_brass, pts, 0.0045, segs=14)
    link_mesh("c015_tray_handles", bm_brass, "brushed_brass", uv_scale=3.0)

    # 3. Woven Linen Serving Doily + Muffin Paper Cups
    bm_linen = bmesh.new()
    add_box(bm_linen, (0.0, 0.0, 0.0195), (0.35, 0.21, 0.004), bevel=0.001)
    # The folded paper tapers from the foot to a softly scalloped edge.
    muffins = ((.108, -.045), (.110, .047))
    for x, y in muffins:
        rows = []
        for r, z in ((.026, .021), (.028, .024), (.0365, .059), (.0368, .062)):
            row = []
            for i in range(56):
                a = math.tau * i / 56
                fold = r + (.0014 if i % 2 else -.0012)
                row.append(bm_linen.verts.new((x + fold * math.cos(a), y + fold * math.sin(a), z)))
            if rows:
                prev = rows[-1]
                for j in range(len(row)):
                    bm_linen.faces.new((prev[j - 1], prev[j], row[j], row[j - 1]))
            rows.append(row)
        bm_linen.faces.new(list(reversed(rows[0])))
        bm_linen.faces.new(rows[-1])
    link_mesh("c015_tray_linen", bm_linen, "woven_linen", uv_scale=3.0)

    # 4. Three Curved Laminated Croissants & Two Domed Bakery Muffins
    bm_pastry = bmesh.new()
    folds, chunks = bmesh.new(), bmesh.new()
    for x, y, angle, scale in ((-.097, -.049, .04, 1.02), (-.089, .042, -.11, .99),
                               (.017, .001, 1.63, 1.07)):
        crescent(bm_pastry, (x, y, .02145), angle, scale, folds)
    for x, y in muffins:
        add_lathe(bm_pastry, [(.031, .057), (.040, .062), (.0415, .068), (.037, .079),
                              (.029, .087), (.017, .091), (.006, .093)], center=(x, y, 0), segs=40)
        for j in range(18):
            a = 2.39996 * j + 39 * y
            r = .036 * math.sqrt((j + .35) / 18)
            z = .0925 - .0118 * (r / .035) ** 2
            p = (x + r * math.cos(a), y + r * math.sin(a), z)
            size = .0067 + .00255 * math.cos(j * 7.11)
            add_box(chunks, p, (size, .76 * size, .006), rot_euler=(.38, -.47, a),
                    bevel=0)
    link_mesh("c015_tray_pastries", bm_pastry, "baked_pastry_crust", uv_scale=4.0)

    link_mesh("c015_pastry_lamination", folds, "espresso_leather", uv_scale=1.25)
    link_mesh("c015_chocolate_chunks", chunks, "espresso_leather", uv_scale=4.5)

    # Narrow gilt edging around the walnut, with two handle sockets on each end.
    trim = bmesh.new()
    for side in (-1, 1):
        add_box(trim, (0, side * .130, .029), (.387, .002, .003), bevel=.0006, bevel_segs=1)
        for y in (-.055, .055):
            add_cyl(trim, (side * .197, y, .027), (side * .203, y, .027), .007, .005)
    link_mesh("c015_tray_ferrules", trim, "brushed_brass", uv_scale=3)

    ground_scene()


build = build_part
