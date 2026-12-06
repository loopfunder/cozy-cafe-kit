"""
c008 — Tufted Booth Bench
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_box, add_cyl, add_rounded_cushion, add_sphere, ground_scene, link_mesh


def build_part():
    w = 1.48
    # 1. Warm Walnut Paneled Plinth, Back Shell & Side Wings
    bm_wood = bmesh.new()
    # Recessed plinth base
    add_box(bm_wood, (0.0, 0.02, 0.055), (w - 0.06, 0.56, 0.11), bevel=0.006)
    # Lower apron carcass
    add_box(bm_wood, (0.0, 0.0, 0.22), (w, 0.62, 0.24), bevel=0.008)
    # Full rear walnut back panel
    add_box(bm_wood, (0.0, 0.295, 0.52), (w, 0.055, 0.88), bevel=0.008)
    # Top crown molding rail
    add_box(bm_wood, (0.0, 0.285, 0.968), (w + 0.02, 0.09, 0.038), bevel=0.006)
    # Side sculpted walnut cheek panels
    for sx in (-w * 0.5 + 0.024, w * 0.5 - 0.024):
        add_box(bm_wood, (sx, 0.03, 0.42), (0.046, 0.62, 0.64), bevel=0.008)
        add_box(bm_wood, (sx, 0.19, 0.72), (0.046, 0.26, 0.48), bevel=0.008)
    link_mesh("c008_booth_wood", bm_wood, "warm_walnut_wood", uv_scale=1.0)

    # 2. Cognac Espresso Leather Seat Cushion & 6 Channel-Tufted Backrest Bolsters
    bm_leather = bmesh.new()
    # Plush main seat cushion
    add_rounded_cushion(bm_leather, (0.0, -0.02, 0.415), (w - 0.10, 0.54, 0.165), bevel=0.042, segs=3)
    # 6 vertical channel-tufted backrest cushions
    n_channels = 6
    cw = (w - 0.12) / n_channels
    for i in range(n_channels):
        cx = -0.5 * (w - 0.12) + (i + 0.5) * cw
        add_rounded_cushion(bm_leather, (cx, 0.205, 0.695), (cw - 0.008, 0.145, 0.47), bevel=0.036, segs=3)
    # Padded side armrests
    for sx in (-w * 0.5 + 0.024, w * 0.5 - 0.024):
        add_rounded_cushion(bm_leather, (sx, -0.06, 0.745), (0.068, 0.40, 0.055), bevel=0.018, segs=3)
    link_mesh("c008_booth_leather", bm_leather, "espresso_leather", uv_scale=1.5)

    # 3. Brushed Brass Kickplate Trim & Upholstery Tuft Buttons
    bm_brass = bmesh.new()
    add_box(bm_brass, (0.0, -0.265, 0.045), (w - 0.06, 0.012, 0.078), bevel=0.002)
    # Decorative brass studs along backrest seams
    for i in range(n_channels - 1):
        bx = -0.5 * (w - 0.12) + (i + 1) * cw
        for bz in (0.58, 0.72, 0.85):
            add_sphere(bm_brass, (bx, 0.142, bz), 0.009, segs=32, rings=12)
    # Front corner brass leg caps
    for sx in (-w * 0.5 + 0.05, w * 0.5 - 0.05):
        add_cyl(bm_brass, (sx, -0.24, 0.0), (sx, -0.24, 0.09), 0.018, 0.018, segs=32)
    link_mesh("c008_booth_brass", bm_brass, "brushed_brass", uv_scale=2.4)

    ground_scene()


build = build_part
