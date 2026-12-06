"""
c013 — Latte Art Mug
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, ground_scene, link_mesh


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
    link_mesh("c013_latte_mug_body", bm_sage, "sage_glazed_ceramic", uv_scale=3.2, cyl_uv=True)

    # 2. Warm Espresso Latte Crema Surface
    bm_crema = bmesh.new()
    add_cyl(bm_crema, (0.0, 0.0, 0.086), (0.0, 0.0, 0.094), 0.047, 0.0475, segs=40)
    link_mesh("c013_latte_crema", bm_crema, "baked_pastry_crust", uv_scale=5.0, cyl_uv=True)

    # 3. Sculpted Cream Steamed-Milk Rosetta Foam Relief
    bm_foam = bmesh.new()
    # Center rosetta stem and fanned heart petals sitting flush on crema
    add_cyl(bm_foam, (0.0, -0.022, 0.0945), (0.0, 0.022, 0.0945), 0.0032, 0.0022, segs=32)
    for i, (py, rx, ry) in enumerate([(-0.016, 0.018, 0.009), (-0.003, 0.024, 0.009), (0.010, 0.020, 0.008), (0.022, 0.012, 0.011)]):
        add_sphere(bm_foam, (0.0, py, 0.0945), 1.0, scale=(rx, ry, 0.0025), segs=32, rings=10)
    link_mesh("c013_latte_foam_art", bm_foam, "matte_cream_ceramic", uv_scale=5.0)

    ground_scene()


build = build_part
