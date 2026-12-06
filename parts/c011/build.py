"""
c011 — Warm Wall Sconce
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    # Backplate rests against Y = +0.12, extending forward toward -Y
    # 1. Brushed Brass Backplate, Gooseneck Arm & Shade Holder
    bm_brass = bmesh.new()
    # Turned wall rosette backplate (vertical disc facing -Y)
    add_cyl(bm_brass, (0.0, 0.12, 0.19), (0.0, 0.095, 0.19), 0.068, 0.062, segs=36, bevel_caps=0.005)
    add_cyl(bm_brass, (0.0, 0.098, 0.19), (0.0, 0.072, 0.19), 0.024, 0.018, segs=32)
    # Curved gooseneck arm sweeping forward and up then down to shade
    arm_pts = [
        (0.0, 0.080, 0.190),
        (0.0, 0.015, 0.215),
        (0.0, -0.055, 0.275),
        (0.0, -0.105, 0.305),
        (0.0, -0.130, 0.285),
        (0.0, -0.130, 0.230),
    ]
    add_sweep_tube(bm_brass, arm_pts, 0.009, segs=18)
    # Socket collar + stepped brass gallery above shade
    add_lathe(
        bm_brass,
        [(0.022, 0.210), (0.036, 0.200), (0.044, 0.185), (0.020, 0.182)],
        center=(0.0, -0.130, 0.0),
        segs=36,
    )
    # Lower wall bracket finial stem so backplate sits cleanly grounded at z=0
    add_cyl(bm_brass, (0.0, 0.105, 0.0), (0.0, 0.105, 0.135), 0.012, 0.008, segs=32)
    add_sphere(bm_brass, (0.0, 0.105, 0.014), 0.016, segs=32, rings=16)
    link_mesh("c011_sconce_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 2. Fluted Clear/Opal Cafe Glass Tulip Shade
    bm_glass = bmesh.new()
    add_lathe(
        bm_glass,
        [
            (0.095, 0.065),
            (0.088, 0.095),
            (0.072, 0.138),
            (0.052, 0.172),
            (0.040, 0.192),
        ],
        center=(0.0, -0.130, 0.0),
        segs=36,
        close_bottom=False,
        close_top=True,
    )
    add_torus(bm_glass, (0.0, -0.130, 0.068), 0.094, 0.004, major_segs=36, minor_segs=12)
    link_mesh("c011_sconce_shade", bm_glass, "clear_cafe_glass", uv_scale=2.0, cyl_uv=True, cyl_center=(0.0, -0.130))

    # 3. Warm Glowing Edison Bulb Inside Shade
    bm_glow = bmesh.new()
    add_lathe(
        bm_glow,
        [(0.006, 0.095), (0.024, 0.112), (0.028, 0.140), (0.018, 0.176)],
        center=(0.0, -0.130, 0.0),
        segs=32,
    )
    link_mesh("c011_sconce_bulb", bm_glow, "warm_amber_glow", uv_scale=2.2, cyl_uv=True, cyl_center=(0.0, -0.130))

    ground_scene()


build = build_part
