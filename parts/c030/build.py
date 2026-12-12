"""
c030 — Wooden Coat Rack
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


def build_part():
    # 1. Turned Warm Walnut Central Column, 4 Arched Feet & 8 Curved Bentwood Coat Hooks
    bm_wood = bmesh.new()
    # Turned central spindle pole (z = 0.06 .. 1.78)
    add_lathe(
        bm_wood,
        [
            (0.036, 0.06),
            (0.042, 0.14),
            (0.034, 0.24),
            (0.030, 0.55),
            (0.036, 0.64),
            (0.026, 0.72),
            (0.025, 1.48),
            (0.034, 1.56),
            (0.028, 1.70),
            (0.036, 1.74),
            (0.012, 1.78),
        ],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # 4 gracefully curved splayed bentwood legs
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        leg_pts = [
            (ca * 0.032, sa * 0.032, 0.44),
            (ca * 0.095, sa * 0.095, 0.34),
            (ca * 0.175, sa * 0.175, 0.17),
            (ca * 0.232, sa * 0.232, 0.03),
            (ca * 0.240, sa * 0.240, 0.014),
        ]
        add_sweep_tube(bm_wood, leg_pts, .0155, segs=14)
    # 4 upper tall crown hooks + 4 mid-tier hooks
    for tier_z, count, offset_a, reach, rise in [
        (1.56, 4, 0.0, 0.175, 0.17),
        (1.38, 4, math.pi * 0.25, 0.135, 0.11),
    ]:
        for i in range(count):
            a = (2.0 * math.pi * i) / count + offset_a
            ca, sa = math.cos(a), math.sin(a)
            hook_pts = [
                (ca * 0.026, sa * 0.026, tier_z),
                (ca * (reach * 0.58), sa * (reach * 0.58), tier_z + rise * 0.25),
                (ca * reach, sa * reach, tier_z + rise * 0.85),
                (ca * (reach * 0.88), sa * (reach * 0.88), tier_z + rise),
            ]
            add_sweep_tube(bm_wood, hook_pts, .0102, segs=12)
    link_mesh("c030_coatrack_walnut", bm_wood, "warm_walnut_wood", uv_scale=1.6)

    # 2. Brushed Brass Umbrella Ring, Drip Pan, Hook Tip Knobs & Collar Trim
    bm_brass = bmesh.new()
    # Umbrella ring + 4 radial spokes at z = 0.52
    add_torus(bm_brass, (0.0, 0.0, 0.52), 0.155, 0.008, major_segs=36, minor_segs=14)
    for i in range(4):
        a = (math.pi * 0.5) * i
        add_cyl(bm_brass, (0.023 * math.cos(a), 0.023 * math.sin(a), 0.52), (0.155 * math.cos(a), 0.155 * math.sin(a), 0.52), 0.006, 0.006, segs=32)
    # Low brass umbrella drip pan resting flush at z = 0.065
    add_lathe(
        bm_brass,
        [(0.11, 0.065), (0.148, 0.072), (0.154, 0.105), (0.144, 0.105), (0.138, 0.080), (0.036, 0.078)],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # Brass hook finial knobs & top finial ball
    for tier_z, count, offset_a, reach, rise in [
        (1.56, 4, 0.0, 0.175, 0.17),
        (1.38, 4, math.pi * 0.25, 0.135, 0.11),
    ]:
        for i in range(count):
            a = (2.0 * math.pi * i) / count + offset_a
            ca, sa = math.cos(a), math.sin(a)
            add_sphere(bm_brass, (ca * (reach * 0.88), sa * (reach * 0.88), tier_z + rise), 0.015, segs=32, rings=8)
    add_sphere(bm_brass, (0.0, 0.0, 1.79), 0.022, segs=32, rings=14)
    # Foot glides at z = 0.0
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_brass, (ca * 0.240, sa * 0.240, 0.0), (ca * 0.240, sa * 0.240, 0.016), 0.017, 0.016, segs=32)
    link_mesh("c030_coatrack_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # Enamel liner with raised concentric drainage ribs. Its center is
    # bored out to take the spindle, and its lip rests inside the brass pan.
    liner = bmesh.new()
    turned_band(liner, [(.038, .076), (.137, .079), (.144, .101), (.142, .103),
                        (.136, .102), (.131, .083), (.038, .081)], segments=48)
    for radius in (.066, .091, .116):
        turned_band(liner, [(radius, .081), (radius + .004, .081),
                            (radius + .004, .085), (radius, .085)])
    link_mesh("c030_drip_tray", liner, "dark_espresso_iron", uv_scale=2.0)

    # The umbrella leans against the ring in the free space between two
    # spokes. A returned wooden crook and brass ferrule finish its shaft.
    pole, trim, crook = bmesh.new(), bmesh.new(), bmesh.new()
    angle = math.radians(-33)
    radial = Vector((math.cos(angle), math.sin(angle), 0))
    tangent = Vector((-radial.y, radial.x, 0))
    up = Vector((0, 0, 1))

    def axis(z):
        return radial * (.098 + .050 * z) + up * z

    add_cyl(pole, axis(.080), axis(.872), .006, .009)
    add_cyl(trim, axis(.080), axis(.153), .005, .009)
    add_cyl(trim, axis(.841), axis(.880), .011, .012)
    hook = []
    for j in range(25):
        a = math.pi * j / 24
        hook.append(axis(.872) + .044 * (tangent * (1 - math.cos(a)) + up * math.sin(a)))
    hook.extend((hook[-1] - up * .012, hook[-1] - up * .021))
    add_sweep_tube(crook, hook, .0112, segs=13)
    link_mesh("c030_umbrella_shaft", pole, "dark_espresso_iron", uv_scale=2.7)
    link_mesh("c030_crook_handle", crook, "warm_walnut_wood", uv_scale=2.3)

    # Alternating valleys and raised ribs wind around the closed canopy.
    cloth, strap = bmesh.new(), bmesh.new()
    rows = []
    for z, radius in ((.14, .009), (.188, .017), (.341, .023), (.53, .027),
                      (.59, .024), (.613, .024), (.71, .039), (.744, .040)):
        row = []
        for j in range(32):
            a = math.tau * j / 32 + z * .72
            fold = (1, .84, .73, .83)[j % 4]
            dz = (.010 * math.cos(8 * a) + .008 * math.sin(3 * a)) if z > .74 else 0
            p = axis(z + dz) + radius * fold * Vector((math.cos(a), math.sin(a), 0))
            row.append(cloth.verts.new(p))
        if rows:
            prev = rows[-1]
            for j in range(32):
                cloth.faces.new((prev[j - 1], prev[j], row[j], row[j - 1]))
        rows.append(row)
    top, bottom = cloth.verts.new(axis(.762)), cloth.verts.new(axis(.139))
    for j in range(32):
        cloth.faces.new((top, rows[-1][j - 1], rows[-1][j]))
        cloth.faces.new((bottom, rows[0][j], rows[0][j - 1]))
    link_mesh("c030_folded_umbrella", cloth, "sage_glazed_ceramic", uv_scale=3)

    add_cyl(strap, axis(.585), axis(.614), .0248, .025, bevel_caps=.0015)
    add_cyl(trim, axis(.599) + radial * .020, axis(.599) + radial * .027, .0055)
    link_mesh("c030_umbrella_strap", strap, "espresso_leather", uv_scale=3)
    for z, r in ((.230, .036), (.626, .0365), (1.523, .032), (1.678, .030)):
        add_cyl(trim, (0, 0, z - .007), (0, 0, z + .007), r + .002, r + .002, bevel_caps=.002)
    link_mesh("c030_spindle_bands", trim, "brushed_brass", uv_scale=2.3)

    # Optional folded scarf draped across the left hook. The hems fall at
    # different heights, with fringe following the folds at each end.
    scarf, binding = bmesh.new(), bmesh.new()
    path = [(-.052, .984), (-.048, 1.056), (-.055, 1.19), (-.038, 1.36),
            (-.039, 1.526), (-.032, 1.591), (-.026, 1.615), (-.014, 1.624),
            (0, 1.629), (.015, 1.624), (.025, 1.612), (.032, 1.573),
            (.042, 1.488), (.049, 1.372), (.040, 1.253), (.052, 1.130)]
    rows = []
    for j, (y, z) in enumerate(path):
        slope = max(0, min(1, (z - 1.45) * 6))
        center = -.106 + .014 * math.sin(6 * z)
        before, after = path[max(0, j - 1)], path[min(j + 1, len(path) - 1)]
        normal = Vector((0, before[1] - after[1], after[0] - before[0])).normalized()
        row = []
        for f in (-1, 1):
            for k in range(10):
                u = (k / 9 - .5) if f < 0 else (.5 - k / 9)
                x = center + u * .080
                edge = z - u * .053 * slope
                curl = .006 * math.sin(u * 14 + .36 * j) * (1 - slope * .70)
                point = Vector((x, y, edge)) + normal * (f * .0024 + curl)
                row.append(scarf.verts.new(point))
        if rows:
            prev = rows[-1]
            for k in range(20):
                scarf.faces.new((prev[k - 1], prev[k], row[k], row[k - 1]))
        rows.append(row)
    for row in (rows[0], rows[-1]):
        for k in range(9):
            scarf.faces.new((row[k], row[k + 1], row[18 - k], row[19 - k]))
    for row in (rows[0], rows[-1]):
        for i in range(9):
            point = (row[i].co + row[19 - i].co + row[i + 1].co + row[18 - i].co) / 4
            add_sweep_tube(binding, [point + up * .002, point - up * .022],
                           [.0017, .0012], segs=6)
    link_mesh("c030_scarf", scarf, "baked_pastry_crust", uv_scale=2.9)
    link_mesh("c030_scarf_fringe", binding, "espresso_leather", uv_scale=3.5)

    ground_scene()


build = build_part
