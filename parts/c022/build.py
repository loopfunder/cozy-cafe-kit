"""
c022 — Paneled Cafe Door
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, ground_scene, link_mesh


def build_part():
    w, h = 0.98, 2.18

    # 1. Warm Walnut Door Jamb Frame, Stiles, Rails & Recessed Lower Panel
    bm_wood = bmesh.new()
    # Outer jamb posts + header
    for sx in (-w * 0.5 + 0.03, w * 0.5 - 0.03):
        add_box(bm_wood, (sx, 0.0, h * 0.5), (0.06, 0.13, h), bevel=0.005)
    add_box(bm_wood, (0.0, 0.0, h - 0.03), (w, 0.13, 0.06), bevel=0.005)
    # Door leaf perimeter stiles & rails
    leaf_w = w - 0.12
    for sx in (-leaf_w * 0.5 + 0.055, leaf_w * 0.5 - 0.055):
        add_box(bm_wood, (sx, 0.0, h * 0.5 - 0.015), (0.11, 0.052, h - 0.07), bevel=0.005)
    # Bottom rail, lock rail (mid), top rail
    add_box(bm_wood, (0.0, 0.0, 0.13), (leaf_w - 0.16, 0.052, 0.22), bevel=0.004)
    add_box(bm_wood, (0.0, 0.0, 0.92), (leaf_w - 0.16, 0.052, 0.14), bevel=0.004)
    add_box(bm_wood, (0.0, 0.0, h - 0.11), (leaf_w - 0.16, 0.052, 0.12), bevel=0.004)
    # Lower raised decorative inset panel
    add_box(bm_wood, (0.0, 0.0, 0.54), (leaf_w - 0.20, 0.030, 0.62), bevel=0.004)
    add_box(bm_wood, (0.0, 0.0, 0.54), (leaf_w - 0.30, 0.044, 0.50), bevel=0.008)
    # Upper glass window muntin bars (2x3 grid)
    add_box(bm_wood, (0.0, 0.0, 1.50), (0.028, 0.038, 1.04), bevel=0.003)
    for mz in (1.32, 1.68):
        add_box(bm_wood, (0.0, 0.0, mz), (leaf_w - 0.20, 0.038, 0.028), bevel=0.003)
    link_mesh("c022_door_walnut", bm_wood, "warm_walnut_wood", uv_scale=0.9)

    # 2. Clear Upper Door Window Glass
    bm_glass = bmesh.new()
    add_box(bm_glass, (0.0, 0.0, 1.50), (leaf_w - 0.20, 0.009, 1.02), bevel=0.001)
    link_mesh("c022_door_glass", bm_glass, "clear_cafe_glass", uv_scale=1.1)

    # 3. Brushed Brass Kickplate, Twin Push/Pull Handles, Hinges & Threshold
    bm_brass = bmesh.new()
    # Low threshold sill strip grounded at z=0
    add_box(bm_brass, (0.0, 0.0, 0.008), (w - 0.02, 0.11, 0.016), bevel=0.003)
    # Front and back brass kickplates
    for sy in (-0.029, 0.029):
        add_box(bm_brass, (0.0, sy, 0.12), (leaf_w - 0.06, 0.006, 0.18), bevel=0.002)
    # Twin long cafe brass pull handles on both sides
    hx = leaf_w * 0.5 - 0.062
    for sy in (-1.0, 1.0):
        add_box(bm_brass, (hx, sy * 0.029, 1.02), (0.052, 0.006, 0.34), bevel=0.002)
        add_cyl(bm_brass, (hx, sy * 0.072, 0.89), (hx, sy * 0.072, 1.15), 0.011, 0.011, segs=32)
        for hz in (0.89, 1.15):
            add_cyl(bm_brass, (hx, sy * 0.028, hz), (hx, sy * 0.072, hz), 0.009, 0.009, segs=32)
            add_sphere(bm_brass, (hx, sy * 0.072, hz), 0.012, segs=32, rings=12)
    # 3 hinge barrels on left edge
    for hz in (0.36, 1.08, 1.80):
        add_cyl(bm_brass, (-leaf_w * 0.5, -0.028, hz - 0.045), (-leaf_w * 0.5, -0.028, hz + 0.045), 0.009, 0.009, segs=32)
    link_mesh("c022_door_brass", bm_brass, "brushed_brass", uv_scale=2.0)

    ground_scene()


build = build_part
