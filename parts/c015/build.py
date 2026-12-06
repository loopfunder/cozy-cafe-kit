"""
c015 — Croissant and Muffin Tray
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, add_sweep_tube, ground_scene, link_mesh


def build_part():
    # 1. Warm Walnut Beveled Serving Tray with Raised Gallery Rim
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.009), (0.40, 0.26, 0.018), bevel=0.004)
    # 4 perimeter rim walls
    add_box(bm_wood, (0.0, -0.122, 0.024), (0.40, 0.016, 0.022), bevel=0.003)
    add_box(bm_wood, (0.0, 0.122, 0.024), (0.40, 0.016, 0.022), bevel=0.003)
    add_box(bm_wood, (-0.192, 0.0, 0.024), (0.016, 0.26, 0.022), bevel=0.003)
    add_box(bm_wood, (0.192, 0.0, 0.024), (0.016, 0.26, 0.022), bevel=0.003)
    link_mesh("c015_tray_walnut", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Brushed Brass Side Carry Handles
    bm_brass = bmesh.new()
    for sx in (-1.0, 1.0):
        pts = [
            (sx * 0.196, -0.055, 0.026),
            (sx * 0.222, -0.048, 0.036),
            (sx * 0.225, 0.0, 0.040),
            (sx * 0.222, 0.048, 0.036),
            (sx * 0.196, 0.055, 0.026),
        ]
        add_sweep_tube(bm_brass, pts, 0.0045, segs=14)
    link_mesh("c015_tray_handles", bm_brass, "brushed_brass", uv_scale=3.0)

    # 3. Woven Linen Serving Doily + Muffin Paper Cups
    bm_linen = bmesh.new()
    add_box(bm_linen, (0.0, 0.0, 0.0195), (0.35, 0.21, 0.004), bevel=0.001)
    for mx, my in ((0.105, -0.042), (0.105, 0.048)):
        add_cyl(bm_linen, (mx, my, 0.021), (mx, my, 0.062), 0.028, 0.036, segs=32)
    link_mesh("c015_tray_linen", bm_linen, "woven_linen", uv_scale=3.0)

    # 4. Three Curved Laminated Croissants & Two Domed Bakery Muffins
    bm_pastry = bmesh.new()
    for cx, cy, rot_z in ((-0.105, -0.045, 0.15), (-0.095, 0.048, -0.20), (-0.005, 0.0, 0.05)):
        # Curved crescent built from 5 overlapping laminated lobes
        for k, (lx, ly, rad, sc) in enumerate([
            (-0.044, -0.016, 0.014, (1.1, 0.8, 0.7)),
            (-0.024, -0.004, 0.022, (1.15, 0.9, 0.8)),
            (0.0, 0.004, 0.028, (1.2, 0.95, 0.85)),
            (0.024, -0.004, 0.022, (1.15, 0.9, 0.8)),
            (0.044, -0.016, 0.014, (1.1, 0.8, 0.7)),
        ]):
            cr, sr = math.cos(rot_z), math.sin(rot_z)
            px = cx + lx * cr - ly * sr
            py = cy + lx * sr + ly * cr
            add_sphere(bm_pastry, (px, py, 0.021 + rad * 0.75), rad, scale=sc, segs=32, rings=12)
    for mx, my in ((0.105, -0.042), (0.105, 0.048)):
        add_sphere(bm_pastry, (mx, my, 0.068), 0.040, scale=(1.0, 1.0, 0.76), segs=32, rings=14)
    link_mesh("c015_tray_pastries", bm_pastry, "baked_pastry_crust", uv_scale=4.0)

    ground_scene()


build = build_part
