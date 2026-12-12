"""
c018 — Potted Monstera Plant
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Vector
from kit.lib.geom import add_cyl, add_lathe, add_sweep_tube, ground_scene, link_mesh


def blade(bm, rows, thickness=.0013, windows=()):
    """Give a folded leaf a closed underside, including the rims of its holes."""
    sides = []
    for dz in (0, -thickness):
        sides.append([[bm.verts.new(pos + Vector((0, 0, dz))) for pos in row] for row in rows])
    top, bottom = sides
    # Convert selected cells to eight-sided, tapered fenestrations.
    for j, i in windows:
        rings = []
        for side, surface in enumerate((top, bottom)):
            a, b, c, d = (surface[j][i], surface[j][i + 1],
                           surface[j + 1][i + 1], surface[j + 1][i])
            ring = []
            for q in range(8):
                angle = math.pi * (q - 3) / 4
                u = .5 + .327 * math.cos(angle)
                v = .5 + .42 * math.sin(angle)
                p = a.co.lerp(b.co, u).lerp(d.co.lerp(c.co, u), v)
                ring.append(bm.verts.new(p))
            corners = (a, b, c, d)
            for q, x in enumerate(corners):
                y = corners[(q + 1) % 4]
                left, middle, right = ring[2 * q], ring[2 * q + 1], ring[(2 * q + 2) % 8]
                for tri in ((x, y, middle), (y, right, middle), (x, middle, left)):
                    bm.faces.new(tri if side == 0 else tuple(reversed(tri)))
            rings.append(ring)
        for q in range(8):
            bm.faces.new((rings[0][q - 1], rings[0][q], rings[1][q], rings[1][q - 1]))

    edges = {}
    for j in range(len(rows) - 1):
        for i in range(len(rows[0]) - 1):
            cell = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            if (j, i) not in windows:
                bm.faces.new([top[y][x] for y, x in cell])
                bm.faces.new([bottom[y][x] for y, x in reversed(cell)])
            for a, b in zip(cell, cell[1:] + cell[:1]):
                if (b, a) in edges:
                    del edges[b, a]
                else:
                    edges[a, b] = True
    for (j, i), (y, x) in edges:
        bm.faces.new((top[j][i], bottom[j][i], bottom[y][x], top[y][x]))


def turned_band(bm, profile, center=(0.0, 0.0), segments=40):
    """A turned lip with an open center and a sealed, continuous inner wall."""
    rows = []
    for r, z in profile:
        ring = []
        for i in range(segments):
            a = math.tau * i / segments
            ring.append(bm.verts.new((center[0] + r * math.cos(a), center[1] + r * math.sin(a), z)))
        rows.append(ring)
    for upper, lower in zip(rows, rows[1:] + rows[:1]):
        for i in range(segments):
            bm.faces.new((upper[i - 1], upper[i], lower[i], lower[i - 1]))


def build_part():
    # 1. Warm Walnut Low Cross-Legged Plant Stand (z = 0.0 .. 0.32)
    bm_wood = bmesh.new()
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_wood, (ca * 0.178, sa * 0.178, 0.0), (ca * 0.178, sa * 0.178, 0.30), 0.015, 0.015, segs=32, bevel_caps=0.003)
    # Crossbars holding pot at z = 0.11
    add_cyl(bm_wood, (-0.137, -0.137, 0.11), (0.137, 0.137, 0.11), 0.014, 0.014, segs=32)
    add_cyl(bm_wood, (-0.137, 0.137, 0.11), (0.137, -0.137, 0.11), 0.014, 0.014, segs=32)
    link_mesh("c018_monstera_stand", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Ribbed Terracotta Planter Pot & Saucer
    bm_pot = bmesh.new()
    add_lathe(
        bm_pot,
        [
            (0.118, 0.120),
            (0.145, 0.160),
            (0.165, 0.265),
            (0.172, 0.345),
            (0.184, 0.365),
            (0.184, 0.405),
            (0.162, 0.405),
            (0.156, 0.360),
            (0.120, 0.140),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c018_monstera_pot", bm_pot, "terracotta_clay", uv_scale=1.8, cyl_uv=True)

    # 3. Dark Potting Soil Mound
    bm_soil = bmesh.new()
    add_lathe(bm_soil, [(.117, .139), (.155, .343), (.159, .368), (.125, .379),
                        (.074, .387), (.019, .390)], segs=40)
    link_mesh("c018_monstera_soil", bm_soil, "espresso_leather", uv_scale=3.0)

    # 4. Lush Sculpted Monstera Stems & 10 Broad Arched Tropical Leaves
    bm_fol = bmesh.new()
    leaf_specs = [
        # (azimuth_deg, stem_h, reach, leaf_len, leaf_w, roll)
        (0, 0.72, 0.22, 0.30, 0.24, 0.08),
        (52, 0.66, 0.25, 0.28, 0.22, -0.12),
        (108, 0.78, 0.20, 0.32, 0.25, 0.10),
        (162, 0.62, 0.26, 0.27, 0.22, -0.08),
        (218, 0.74, 0.23, 0.30, 0.24, 0.14),
        (275, 0.68, 0.24, 0.29, 0.23, -0.10),
        (320, 0.56, 0.27, 0.25, 0.20, 0.06),
        (28, 0.88, 0.14, 0.28, 0.22, -0.06),
        (145, 0.86, 0.15, 0.27, 0.21, 0.08),
        (255, 0.84, 0.16, 0.26, 0.20, -0.08),
    ]
    # Half-widths at successive distances up a leaf. Sharp returns in
    # the margin create deep slits and separate the mature lateral lobes.
    outline = [
        (0, .105), (.028, .54), (.085, .85), (.138, .91), (.178, .87),
        (.199, .52), (.215, .44), (.243, .96), (.313, 1), (.358, .93),
        (.379, .25), (.395, .26), (.418, .92), (.487, .94), (.534, .86),
        (.552, .27), (.57, .285), (.597, .785), (.652, .75), (.703, .65),
        (.723, .26), (.739, .28), (.767, .53), (.819, .434),
        (.90, .281), (.965, .083), (1, .016),
    ]
    laminae, veins = bmesh.new(), bmesh.new()
    for i, (deg, height, reach, length, width, roll) in enumerate(leaf_specs):
        angle = math.radians(deg)
        arm = Vector((math.cos(angle), math.sin(angle), 0))
        side = Vector((-arm.y, arm.x, 0))
        up = Vector((0, 0, 1))
        start = arm * .03 + up * .350
        base = arm * reach + up * height
        stem = []
        for k in range(9):
            t = k / 8
            stem.append(start.lerp(base, t) - arm * (.047 * math.sin(math.pi * t))
                        + side * (.018 * math.sin(i + .32) * math.sin(math.pi * t)))
        add_sweep_tube(bm_fol, stem, [.0086 - .0036 * k / 8 for k in range(9)], segs=9)

        rows = []
        for t, span in outline:
            row = []
            for u in (-1, -.48, -.21, 0, .21, .48, 1):
                lateral = u * span * (1 + .102 * math.sin(i + u * 1.73 + t * 10))
                tip = t + abs(lateral) * (t * .220 - .064)
                # Arch, twist and curl are independent on each leaf.
                arch = .259 * math.sin(tip * math.pi) - (.194 + .213 * math.sin(i * 3.8)) * tip ** 2
                curl = -.094 * abs(lateral) + roll * lateral * 1.85 + .038 * lateral * math.sin(17 * t + i)
                d = arm * (length * tip) + side * (width * .52 * lateral)
                row.append(base + d + up * length * (arch + curl))
            rows.append(row)
        windows = {(j, 1 if (j + i) % 2 else 4) for j in (2, 7, 12, 17)}
        blade(laminae, rows, .0018, windows)
        midrib = [row[3] for row in rows[::2]]
        add_sweep_tube(veins, midrib, [.00175 - .00134 * j / (len(midrib) - 1)
                                      for j in range(len(midrib))], segs=7)
    link_mesh("c018_split_laminae", laminae, "botanical_foliage", uv_scale=2.1)
    link_mesh("c018_leaf_veins", veins, "sage_glazed_ceramic", uv_scale=4.6)
    link_mesh("c018_monstera_foliage", bm_fol, "botanical_foliage", uv_scale=2.4)

    # A narrow young leaf unfurls inside the older stems.
    fresh = bmesh.new()
    spine = [(.032, .013, .362), (.043, .014, .612), (.031, .041, .794)]
    add_sweep_tube(fresh, spine, .0047, segs=9)
    rows = []
    for j in range(15):
        t = j / 14
        width = .035 * (.045 + math.sin(t * math.pi) ** .72)
        rows.append([Vector((.031 + t * .073 + u * width, .041 + .063 * t + .012 * abs(u),
                             .794 + .192 * t - .018 * t * t)) for u in (-1, 0, 1)])
    blade(fresh, rows)
    link_mesh("c018_unfurling_leaf", fresh, "botanical_foliage", uv_scale=3.7)

    # Slip-painted bands around the rim of the planter.
    bands = bmesh.new()
    for z, h in ((.374, .004), (.385, .009)):
        turned_band(bands, [(.1835, z), (.1844, z), (.1844, z + h), (.1835, z + h)], segments=48)
    link_mesh("c018_planter_rings", bands, "matte_cream_ceramic", uv_scale=2.8)

    ground_scene()


build = build_part
