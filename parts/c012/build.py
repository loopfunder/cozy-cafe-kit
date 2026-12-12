"""
c012 — Ceramic Espresso Cup and Saucer
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix
from kit.lib.geom import add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    # 1. Matte Cream Ceramic Saucer & Thick-Walled Espresso Demitasse Cup
    bm_cer = bmesh.new()
    # Sculpted saucer with foot ring, curved brim, and central cup well
    add_lathe(
        bm_cer,
        [
            (0.036, 0.0),
            (0.044, 0.004),
            (0.066, 0.014),
            (0.072, 0.020),
            (0.068, 0.022),
            (0.042, 0.011),
            (0.026, 0.009),
            (0.004, 0.009),
        ],
        center=(0.0, 0.0, 0.0),
        segs=48,
    )
    # Espresso cup sitting flush inside saucer well (z = 0.010 .. 0.078)
    add_lathe(
        bm_cer,
        [
            (0.021, 0.009),
            (0.025, 0.014),
            (0.031, 0.036),
            (0.035, 0.068),
            (0.035, 0.078),
            (0.030, 0.078),
            (0.029, 0.066),
            (0.024, 0.030),
            (0.016, 0.018),
            (0.003, 0.017),
        ],
        center=(0.0, 0.0, 0.0),
        segs=48,
    )
    # Curved ceramic ear handle
    handle_pts = [
        (0.032, 0.0, 0.066),
        (0.048, 0.0, 0.066),
        (0.055, 0.0, 0.052),
        (0.051, 0.0, 0.036),
        (0.038, 0.0, 0.026),
        (0.026, 0.0, 0.024),
    ]
    add_sweep_tube(bm_cer, handle_pts, 0.0055, segs=16)
    link_mesh("c012_espresso_cup_saucer", bm_cer, "matte_cream_ceramic", uv_scale=4.0)

    # 2. Golden Espresso Crema Liquid Top
    bm_crema = bmesh.new()
    add_cyl(bm_crema, (0.0, 0.0, 0.062), (0.0, 0.0, 0.068), 0.029, 0.0295, segs=36)
    link_mesh("c012_espresso_crema", bm_crema, "baked_pastry_crust", uv_scale=6.0, cyl_uv=True)

    # 3. Brushed Brass Demitasse Spoon Resting on Saucer Rim
    bm_brass = bmesh.new()
    # Draw the spoon bowl with a concave, rolled lip, then ease the handle
    # out over the saucer rim with a gently flared end.
    add_lathe(bm_brass, [
        (.001, 0), (.005, .0015), (.0085, .0051), (.0086, .0057),
        (.0082, .0060), (.0078, .0055), (.0045, .0021), (.001, .00085),
    ], segs=40)
    for vertex in bm_brass.verts:
        u, v, w = vertex.co
        vertex.co = (-.036 + u * 1.65, -.039 + v, .0158 + w - .24 * u - .23 * v)
    rows = []
    for i in range(27):
        t = i / 26
        width = .0023 + .0010 * (1 - t)**3 + .0021 * math.exp(-((t - .91) / .124)**2)
        height = .01785 - .0033 * math.sin(math.pi * t) + .0105 * t**2
        x = -.023 + .086 * t
        y = -.039 - .008 * t
        row = [bm_brass.verts.new((x, y + width * math.cos(j * math.tau / 10),
                                  height + .00095 * math.sin(j * math.tau / 10))) for j in range(10)]
        if rows:
            a = rows[-1]
            for j in range(10):
                bm_brass.faces.new((a[j - 1], a[j], row[j], row[j - 1]))
        rows.append(row)
    end = rows[-1]
    for j in range(1, 5):
        a = j * math.pi / 10
        tip = [bm_brass.verts.new((.063 + .0037 * math.sin(a),
                                   -.047 + .0035 * math.cos(a) * math.cos(k * math.tau / 10),
                                   .02835 + .00095 * math.cos(a) * math.sin(k * math.tau / 10)))
               for k in range(10)]
        for k in range(10):
            bm_brass.faces.new((end[k - 1], end[k], tip[k], tip[k - 1]))
        end = tip
    bm_brass.faces.new(list(reversed(rows[0])))
    bm_brass.faces.new(end)
    link_mesh("c012_espresso_spoon", bm_brass, "brushed_brass", uv_scale=5.0)

    # Painted rings tie the demitasse to the sage latte bowl. A second,
    # much thinner line follows the foot of the cup.
    rim = bmesh.new()
    for radius, width, z in ((.03494, .0012, .0736),
                              (.03494, .0005, .0709),
                              (.02558, .00068, .0161),
                              (.0684, .001, .02165)):
        add_torus(rim, (0, 0, z), radius, width, major_segs=72, minor_segs=12)
    link_mesh("c012_espresso_rim", rim, "sage_glazed_ceramic", uv_scale=4.1)

    # Break up the crema into a darker center and a few irregular whorls.
    coffee, swirls = bmesh.new(), bmesh.new()
    add_lathe(coffee, [(.023, .06765), (.0252, .0682), (.0248, .06846)], segs=64)
    for v in coffee.verts:
        a = math.atan2(v.co.y, v.co.x)
        irregularity = 1 + .036 * math.sin(3 * a) - .043 * math.sin(5 * a + 1) + .014 * math.sin(13 * a)
        v.co.x *= irregularity
        v.co.y *= irregularity
    for a0, span, r0 in ((.25, 4.6, .023), (2.12, 5.1, .019), (.16, 3.1, .0135)):
        stroke, widths = [], []
        for i in range(39):
            t = i / 38
            a = a0 + span * t
            r = r0 - .003 * t + .00167 * math.sin(3 * a + a0)
            stroke.append((r * math.cos(a), r * math.sin(a), .06823))
            widths.append(.0003 + .00066 * math.sin(math.pi * t))
        add_sweep_tube(swirls, stroke, widths, segs=8)
    for j in range(20):
        a = 2.4 * j
        r = .0265 + .0015 * math.sin(j * 6.1)
        p = (r * math.cos(a), r * math.sin(a), .068)
        bmesh.ops.create_icosphere(coffee, subdivisions=1, radius=.00064 + .00025 * math.sin(j),
                                   matrix=Matrix.Translation(p))
    link_mesh("c012_espresso_liquid", coffee, "espresso_leather", uv_scale=3)
    link_mesh("c012_crema_swirls", swirls, "baked_pastry_crust", uv_scale=5)

    ground_scene()


build = build_part
