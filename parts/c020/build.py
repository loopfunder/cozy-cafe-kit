"""
c020 — Striped Cafe Storefront Awning
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, add_sweep_tube, ground_scene, link_mesh


def build_part():
    w = 2.32
    # Awning slopes from wall back (y = +0.46, z = 0.86) down to front eave (y = -0.50, z = 0.24)
    slope_dy = 0.96
    slope_dz = 0.62
    slope_len = math.hypot(slope_dy, slope_dz)
    slope_ang = math.atan2(slope_dz, slope_dy)

    # 1. Forest-Green & Cream Striped Woven Canvas Canopy & Scalloped Valance
    bm_canvas = bmesh.new()
    # Main sloped canopy sheet
    add_box(bm_canvas, (0.0, -0.02, 0.55), (w, slope_len, 0.024), rot_euler=(slope_ang, 0.0, 0.0), bevel=0.006)
    # Front hanging valance strip (z = 0.04 .. 0.24)
    add_box(bm_canvas, (0.0, -0.50, 0.145), (w, 0.018, 0.19), bevel=0.004)
    # 11 rounded decorative valance scallops along bottom edge
    n_scallops = 11
    sc_w = w / n_scallops
    for i in range(n_scallops):
        sx = -w * 0.5 + (i + 0.5) * sc_w
        add_cyl(bm_canvas, (sx, -0.509, 0.052), (sx, -0.491, 0.052), sc_w * 0.46, sc_w * 0.46, segs=32)
    # Triangular side fabric gussets closing left & right ends
    for sx in (-w * 0.5 + 0.012, w * 0.5 - 0.012):
        add_box(bm_canvas, (sx, 0.04, 0.46), (0.016, 0.72, 0.42), rot_euler=(slope_ang * 0.5, 0.0, 0.0), bevel=0.003)
    link_mesh("c020_awning_canvas", bm_canvas, "awning_stripe_canvas", uv_scale=0.85)

    # 2. Dark Espresso Iron Wall Ledger, Side Scroll Brackets & Front Eave Bar
    bm_iron = bmesh.new()
    # Rear wall mounting header bar
    add_box(bm_iron, (0.0, 0.47, 0.86), (w + 0.06, 0.045, 0.065), bevel=0.005)
    # Front horizontal support roller tube
    add_cyl(bm_iron, (-w * 0.5 - 0.03, -0.48, 0.24), (w * 0.5 + 0.03, -0.48, 0.24), 0.016, 0.016, segs=32)
    # 3 structural side/center iron wall support arms + curved scroll braces
    for sx in (-w * 0.5 + 0.03, 0.0, w * 0.5 - 0.03):
        add_cyl(bm_iron, (sx, 0.47, 0.24), (sx, -0.48, 0.24), 0.014, 0.014, segs=32)
        add_cyl(bm_iron, (sx, 0.47, 0.02), (sx, 0.47, 0.86), 0.016, 0.016, segs=32)
        # Diagonal knee brace
        add_cyl(bm_iron, (sx, 0.47, 0.04), (sx, -0.18, 0.24), 0.011, 0.011, segs=32)
        # Wall mounting plates
        add_box(bm_iron, (sx, 0.485, 0.05), (0.055, 0.016, 0.09), bevel=0.003)
    link_mesh("c020_awning_iron", bm_iron, "dark_espresso_iron", uv_scale=1.6)

    # 3. Brushed Brass Roller Finials & Tie-Rod Bolts
    bm_brass = bmesh.new()
    for sx in (-w * 0.5 - 0.035, w * 0.5 + 0.035):
        add_sphere(bm_brass, (sx, -0.48, 0.24), 0.026, segs=32, rings=16)
    link_mesh("c020_awning_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    ground_scene()


build = build_part
