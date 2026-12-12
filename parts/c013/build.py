"""
c013 — Latte Art Mug
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    # 1. Sage-Glazed Stoneware Wide Latte Bowl Mug
    bm_sage = bmesh.new()
    add_lathe(
        bm_sage,
        [
            (0.031, 0.0),
            (0.034, 0.006),
            (0.046, 0.028),
            (0.054, 0.068),
            (0.056, 0.098),
            (0.054, 0.104),
            (0.049, 0.104),
            (0.047, 0.092),
            (0.043, 0.045),
            (0.028, 0.016),
            (0.004, 0.014),
        ],
        center=(0.0, 0.0, 0.0),
        segs=48,
    )
    # Generous rounded strap handle
    h_pts = [
        (0.052, 0.0, 0.088),
        (0.074, 0.0, 0.086),
        (0.084, 0.0, 0.066),
        (0.079, 0.0, 0.042),
        (0.062, 0.0, 0.026),
        (0.044, 0.0, 0.025),
    ]
    add_sweep_tube(bm_sage, h_pts, 0.0072, segs=16)
    link_mesh("c013_latte_mug_body", bm_sage, "sage_glazed_ceramic", uv_scale=3.2)

    # 2. Warm Espresso Latte Crema Surface
    bm_crema = bmesh.new()
    add_cyl(bm_crema, (0.0, 0.0, 0.086), (0.0, 0.0, 0.094), 0.047, 0.0475, segs=40)
    link_mesh("c013_latte_crema", bm_crema, "baked_pastry_crust", uv_scale=5.0, cyl_uv=True)

    # 3. Sculpted Cream Steamed-Milk Rosetta Foam Relief
    bm_foam = bmesh.new()
    # The stream draws paired plumes. Each starts near the stem, fans
    # outward, then curls into a hairline tip. A final pull makes the spine.
    for side in (-1, 1):
        for layer in range(8):
            points, radii = [], []
            for k in range(29):
                t = k / 28
                theta = 1.94 * t
                x = (.0365 - .00260 * layer) * math.sin(theta)
                y = -.030 + layer * .00665 + (.034 - layer * .00285) * (1 - math.cos(theta))
                points.append((x * side + .0005 * math.sin(layer), y, .09405))
                radii.append(.00036 + .00205 * math.sin(t * math.pi) ** .64)
            add_sweep_tube(bm_foam, points, radii, segs=9)
    add_sweep_tube(bm_foam, [(0, -.039, .094), (0, -.028, .094), (0, .005, .094), (0, .027, .094)],
                   [.00035, .00089, .00155, .00189], segs=12)
    # Small heart where the pitcher lifts. Flatten the relief into the crema.
    for side in (-1, 1):
        add_sphere(bm_foam, (.0058 * side, .030, .094), .0077, scale=(.95, .94, .30), rings=9)
        add_sweep_tube(bm_foam, [(0, .017, .094), (.0035 * side, .024, .094),
                                 (.005 * side, .030, .094)], [.0007, .0052, .0061], segs=14)
    for v in bm_foam.verts:
        v.co.x += .0015 * math.sin(82 * v.co.y + .51)
        v.co.y += .00053 * math.sin(201 * v.co.x + 1.2)
        v.co.z = .094 + (v.co.z - .094) * .155
    link_mesh("c013_latte_foam_art", bm_foam, "matte_cream_ceramic", uv_scale=5.0)

    # Slightly darker coffee clinging to the bowl and flecks between the leaves.
    edge = bmesh.new()
    add_torus(edge, (0, 0, .0933), .0438, .00165, major_segs=80, minor_segs=12)
    for i in range(32):
        a = 2.39996 * i
        r = .041 + .00056 * math.sin(i * 1.96)
        p = (r * math.cos(a), r * math.sin(a), .094)
        bmesh.ops.create_icosphere(edge, subdivisions=1, radius=.00049 + .00025 * math.sin(i),
                                   matrix=Matrix.Translation(p))
    link_mesh("c013_crema_ring", edge, "espresso_leather", uv_scale=3.2)

    # An unglazed foot and a two-line slip decoration follow the thrown wall.
    clay, slip = bmesh.new(), bmesh.new()
    add_lathe(clay, [(.029, 0), (.032, .001), (.0338, .004), (.0335, .006)], segs=56)
    for r, z in ((.0559, .097), (.0556, .093)):
        add_torus(slip, (0, 0, z), r, .00079, major_segs=72, minor_segs=12)
    link_mesh("c013_stoneware_foot", clay, "terracotta_clay", uv_scale=3.4)
    link_mesh("c013_cream_slip", slip, "matte_cream_ceramic", uv_scale=4.2)

    ground_scene()


build = build_part
