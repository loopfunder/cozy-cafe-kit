"""
c012 — Ceramic Espresso Cup and Saucer
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, ground_scene, link_mesh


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
    link_mesh("c012_espresso_cup_saucer", bm_cer, "matte_cream_ceramic", uv_scale=4.0, cyl_uv=True)

    # 2. Golden Espresso Crema Liquid Top
    bm_crema = bmesh.new()
    add_cyl(bm_crema, (0.0, 0.0, 0.062), (0.0, 0.0, 0.068), 0.029, 0.0295, segs=36)
    link_mesh("c012_espresso_crema", bm_crema, "baked_pastry_crust", uv_scale=6.0, cyl_uv=True)

    # 3. Brushed Brass Demitasse Spoon Resting on Saucer Rim
    bm_brass = bmesh.new()
    spoon_pts = [
        (-0.044, -0.024, 0.017),
        (-0.022, -0.040, 0.015),
        (0.012, -0.046, 0.015),
        (0.046, -0.036, 0.022),
    ]
    add_sweep_tube(bm_brass, spoon_pts, [0.0032, 0.0028, 0.0028, 0.0038], segs=12)
    add_sphere(bm_brass, (-0.048, -0.020, 0.017), 0.011, scale=(1.3, 0.85, 0.28), segs=32, rings=12)
    link_mesh("c012_espresso_spoon", bm_brass, "brushed_brass", uv_scale=5.0)

    ground_scene()


build = build_part
