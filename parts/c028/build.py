"""
c028 — Warm Illuminated Open Sign
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    w, h = 0.56, 0.24

    # 1. Warm Walnut Outer Sign Frame & Backing Shadowbox
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.025, h * 0.5), (w, 0.055, h), bevel=0.008)
    # Perimeter shadowbox bezel rails
    add_box(bm_wood, (0.0, -0.010, h - 0.014), (w, 0.028, 0.028), bevel=0.004)
    add_box(bm_wood, (0.0, -0.010, 0.014), (w, 0.028, 0.028), bevel=0.004)
    add_box(bm_wood, (-w * 0.5 + 0.014, -0.010, h * 0.5), (0.028, 0.028, h), bevel=0.004)
    add_box(bm_wood, (w * 0.5 - 0.014, -0.010, h * 0.5), (0.028, 0.028, h), bevel=0.004)
    link_mesh("c028_sign_frame", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Dark Charcoal Matte Backing Plate Inside Sign Box
    bm_back = bmesh.new()
    add_box(bm_back, (0.0, -0.003, h * 0.5), (w - 0.05, 0.008, h - 0.05), bevel=0.002)
    link_mesh("c028_sign_backing", bm_back, "chalkboard_slate", uv_scale=2.0)

    # 3. Brushed Brass Top Hanging Eyelets & Tube Standoff Posts
    bm_brass = bmesh.new()
    for sx in (-0.19, 0.19):
        add_torus(bm_brass, (sx, 0.015, h + 0.018), 0.018, 0.0045, axis="Y", major_segs=32, minor_segs=12)
        add_cyl(bm_brass, (sx, 0.015, h - 0.004), (sx, 0.015, h + 0.004), 0.008, 0.008, segs=32)
    # Small brass tube standoff pins supporting letters
    for px in (-0.185, -0.065, 0.055, 0.180):
        add_cyl(bm_brass, (px, -0.004, h * 0.5), (px, -0.024, h * 0.5), 0.004, 0.004, segs=32)
    link_mesh("c028_sign_brass", bm_brass, "brushed_brass", uv_scale=3.0)

    # 4. Glowing Warm Amber Glass Tube Letters ("O P E N") & Perimeter Accent Border
    bm_glow = bmesh.new()
    ly = -0.026
    r_tube = 0.0085
    # "O" centered at x = -0.185
    o_pts = []
    for i in range(24):
        a = (2.0 * math.pi * i) / 24.0
        o_pts.append((-0.185 + 0.040 * math.cos(a), ly, 0.12 + 0.058 * math.sin(a)))
    add_sweep_tube(bm_glow, o_pts, r_tube, segs=14, closed=True)

    # "P" at x = -0.095 .. -0.035
    add_sweep_tube(bm_glow, [(-0.095, ly, 0.062), (-0.095, ly, 0.178)], r_tube, segs=14)
    p_loop = [
        (-0.095, ly, 0.178),
        (-0.052, ly, 0.178),
        (-0.036, ly, 0.162),
        (-0.036, ly, 0.136),
        (-0.052, ly, 0.120),
        (-0.095, ly, 0.120),
    ]
    add_sweep_tube(bm_glow, p_loop, r_tube, segs=14)

    # "E" at x = 0.025 .. 0.095
    add_sweep_tube(bm_glow, [(0.092, ly, 0.178), (0.028, ly, 0.178), (0.028, ly, 0.062), (0.092, ly, 0.062)], r_tube, segs=14, smooth_curve=False)
    add_sweep_tube(bm_glow, [(0.028, ly, 0.120), (0.080, ly, 0.120)], r_tube, segs=14, smooth_curve=False)

    # "N" at x = 0.145 .. 0.215
    add_sweep_tube(bm_glow, [(0.145, ly, 0.062), (0.145, ly, 0.178), (0.215, ly, 0.062), (0.215, ly, 0.178)], r_tube, segs=14, smooth_curve=False)
    link_mesh("c028_sign_glow_letters", bm_glow, "warm_amber_glow", uv_scale=2.4)

    ground_scene()


build = build_part
