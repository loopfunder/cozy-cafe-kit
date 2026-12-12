"""
c019 — Hanging Pothos Planter
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Vector
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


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


def blade(bm, rows, thickness=.0013, windows=()):
    """Give a folded leaf a closed underside, including the rims of its holes."""
    sides = []
    for dz in (0, -thickness):
        sides.append([[bm.verts.new(pos + Vector((0, 0, dz))) for pos in row] for row in rows])
    top, bottom = sides
    edges = {}
    for j in range(len(rows) - 1):
        for i in range(len(rows[0]) - 1):
            if (j, i) in windows:
                continue
            cell = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            bm.faces.new([top[y][x] for y, x in cell])
            bm.faces.new([bottom[y][x] for y, x in reversed(cell)])
            for a, b in zip(cell, cell[1:] + cell[:1]):
                if (b, a) in edges:
                    del edges[b, a]
                else:
                    edges[a, b] = True
    for (j, i), (y, x) in edges:
        bm.faces.new((top[j][i], bottom[j][i], bottom[y][x], top[y][x]))


def build_part():
    pot_z = 0.26

    # 1. Sage-Glazed Ribbed Ceramic Bowl Planter
    bm_pot = bmesh.new()
    add_lathe(
        bm_pot,
        [
            (0.055, pot_z),
            (0.115, pot_z + 0.028),
            (0.145, pot_z + 0.092),
            (0.142, pot_z + 0.165),
            (0.148, pot_z + 0.180),
            (0.132, pot_z + 0.180),
            (0.128, pot_z + 0.145),
            (0.095, pot_z + 0.040),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c019_pothos_pot", bm_pot, "sage_glazed_ceramic", uv_scale=2.2, cyl_uv=True)

    # 2. Three Brushed Brass Suspension Rods, Cradle Ring & Top Ceiling Hook
    bm_brass = bmesh.new()
    # Upper rim collar and connecting rods
    add_torus(bm_brass, (0.0, 0.0, pot_z + 0.172), 0.150, 0.006, major_segs=36, minor_segs=12)
    hook_z = 0.88
    for i in range(3):
        a = (2.0 * math.pi * i) / 3.0
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_brass, (ca * 0.150, sa * 0.150, pot_z + 0.172), (ca * 0.015, sa * 0.015, hook_z), 0.0042, 0.0042, segs=32)
        add_sphere(bm_brass, (ca * 0.150, sa * 0.150, pot_z + 0.172), 0.009, segs=32, rings=8)
    add_torus(bm_brass, (0.0, 0.0, hook_z + 0.022), 0.022, 0.0055, axis="X", major_segs=32, minor_segs=12)
    add_lathe(bm_brass, [(.019, .871), (.021, .877), (.021, .887), (.012, .896)], segs=32)
    link_mesh("c019_pothos_brass", bm_brass, "brushed_brass", uv_scale=3.0)

    # 3. Soil Mound
    bm_soil = bmesh.new()
    add_lathe(bm_soil, [(.084, .298), (.126, .395), (.130, .420), (.089, .439), (.034, .443)],
              segs=40)
    link_mesh("c019_pothos_soil", bm_soil, "espresso_leather", uv_scale=3.0)

    # 4. Crown Foliage + 6 Cascading Trailing Pothos Vines Reaching z = 0.0
    bm_fol = bmesh.new()
    leaves, veins = bmesh.new(), bmesh.new()
    up = Vector((0, 0, 1))

    def heart(base, angle, tilt, size, seed):
        arm = Vector((math.cos(angle), math.sin(angle), 0))
        side = Vector((-arm.y, arm.x, 0))
        d = arm * math.cos(tilt) + up * math.sin(tilt)
        n = up * math.cos(tilt) - arm * math.sin(tilt)
        rows = []
        for t, width in ((0, .06), (.055, .60), (.16, .94), (.32, 1), (.55, .76),
                         (.76, .43), (.93, .15), (1, .018)):
            row = []
            for u in (-1, 0, 1):
                spread = u * width
                offset = t - .27 * abs(spread) * (1 - t)**5
                arch = .155 * math.sin(t * math.pi) - .15 * t * t
                curl = .078 * abs(spread) + .094 * math.sin(seed) * spread
                p = base + size * (d * offset + side * spread * .40 + n * (arch + curl))
                row.append(p)
            rows.append(row)
        blade(leaves, rows, thickness=.00145)
        if seed % 3:
            add_sweep_tube(veins, [row[1] for row in rows[:6]],
                           [.0008, .00075, .00070, .0006, .0005, .00028], segs=6)

    for i in range(14):
        a = i * 2.39996
        direction = Vector((math.cos(a), math.sin(a), 0))
        origin = direction * .03 + up * .42
        base = origin + direction * .022 + up * (.060 + .032 * math.sin(i * 7))
        add_sweep_tube(bm_fol, [origin, base], [.0038, .0027], segs=7)
        heart(base, a, .26 + .58 * math.cos(i * 3.3), .121 + .017 * math.sin(i), i)
    # Seven runners with alternating petioles. Each path starts in the soil,
    # curls over the rim and falls a different distance down the vessel.
    for i, drop in enumerate((.071, .225, .158, .025, .214, .039, .094)):
        a = i * math.tau / 7 + .30
        arm = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-arm.y, arm.x, 0))
        path = [arm * .062 + up * .421, arm * .103 + up * .474,
                arm * .159 + up * .466]
        for j in range(7):
            t = j / 6
            r = .172 + .009 * math.sin(t * 6.66 + i * 3.70)
            path.append(r * arm + side * (.026 * math.sin(5.6 * t + i)) +
                        up * (.423 - (.423 - drop) * t))
        add_sweep_tube(bm_fol, path, [.0041 - .00020 * k for k in range(len(path))], segs=8)
        for j, p in enumerate(path[2:]):
            sign = -1 if j % 2 else 1
            yaw = a + sign * (.70 + .39 * math.sin(i + j * 1.87))
            base = p + arm * .009 + sign * side * .013
            add_sweep_tube(bm_fol, [p, base], [.0027, .0016], segs=6)
            heart(base, yaw, -.75 + .23 * math.sin(j * 1.5 + i),
                  .103 - j * .0028 + .008 * math.sin(j + 5 * i), i + j)
    link_mesh("c019_pothos_midribs", veins, "sage_glazed_ceramic", uv_scale=3.5)
    link_mesh("c019_heart_leaves", leaves, "botanical_foliage", uv_scale=4.6)
    link_mesh("c019_pothos_vines", bm_fol, "botanical_foliage", uv_scale=3.0)

    # Twin slip lines and an open brass cradle under the bowl.
    bands, cradle = bmesh.new(), bmesh.new()
    for z, r in ((.382, .1438), (.393, .1433)):
        turned_band(bands, [(r - .001, z), (r + .0006, z), (r + .0006, z + .005),
                            (r - .001, z + .005)], segments=48)
    add_torus(cradle, (0, 0, .286), .111, .004, major_segs=40, minor_segs=12)
    for i in range(3):
        a = i * math.tau / 3
        points = [(r * math.cos(a), r * math.sin(a), z) for r, z in
                  ((.109, .285), (.135, .325), (.149, .358), (.15, .432))]
        add_sweep_tube(cradle, points, .0031, segs=9)
    link_mesh("c019_ceramic_banding", bands, "matte_cream_ceramic", uv_scale=2.3)
    link_mesh("c019_basket_cradle", cradle, "brushed_brass", uv_scale=3)

    ground_scene()


build = build_part
