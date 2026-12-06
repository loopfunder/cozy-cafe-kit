"""
c025 — Outdoor Bistro Chalkboard
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sweep_tube, ground_scene, link_mesh


def build_part():
    tilt = math.radians(12.5)
    # 1. Warm Walnut Heavy Double-Sided A-Frame Boards
    bm_wood = bmesh.new()
    for side in (-1.0, 1.0):
        ang = -side * tilt
        cy = side * 0.145
        # Side stiles
        for sx in (-0.275, 0.275):
            add_box(bm_wood, (sx, cy, 0.51), (0.052, 0.036, 1.02), rot_euler=(ang, 0.0, 0.0), bevel=0.006)
        # Top & bottom frame rails
        add_box(bm_wood, (0.0, side * 0.045, 0.96), (0.56, 0.036, 0.068), rot_euler=(ang, 0.0, 0.0), bevel=0.006)
        add_box(bm_wood, (0.0, side * 0.228, 0.16), (0.56, 0.036, 0.064), rot_euler=(ang, 0.0, 0.0), bevel=0.006)
    link_mesh("c025_bistro_board_wood", bm_wood, "warm_walnut_wood", uv_scale=1.5)

    # 2. Dual Matte Charcoal Chalkboard Slate Writing Faces
    bm_slate = bmesh.new()
    for side in (-1.0, 1.0):
        ang = -side * tilt
        add_box(bm_slate, (0.0, side * 0.138, 0.56), (0.50, 0.018, 0.74), rot_euler=(ang, 0.0, 0.0), bevel=0.002)
    link_mesh("c025_bistro_board_slate", bm_slate, "chalkboard_slate", uv_scale=1.5)

    # 3. Dark Iron Weighted Foot Shoes & Decorative Arched Top Crest Scroll
    bm_iron = bmesh.new()
    for side in (-1.0, 1.0):
        for sx in (-0.275, 0.275):
            add_box(bm_iron, (sx, side * 0.255, 0.035), (0.062, 0.050, 0.070), bevel=0.005)
    # Arched decorative iron header crest on top
    crest_pts = []
    for i in range(15):
        t = i / 14.0
        a = math.pi * (1.0 - t)
        crest_pts.append((0.24 * math.cos(a), 0.0, 0.995 + 0.085 * math.sin(a)))
    add_sweep_tube(bm_iron, crest_pts, 0.009, segs=14)
    add_cyl(bm_iron, (-0.25, 0.0, 0.995), (0.25, 0.0, 0.995), 0.009, 0.009, segs=32)
    link_mesh("c025_bistro_board_iron", bm_iron, "dark_espresso_iron", uv_scale=2.2)

    # 4. Brushed Brass Top Hinges & Side Locking Arms
    bm_brass = bmesh.new()
    for sx in (-0.275, 0.275):
        add_cyl(bm_brass, (sx, 0.0, 0.995), (sx, 0.0, 0.995 + 0.015), 0.018, 0.018, segs=32)
        add_cyl(bm_brass, (sx, -0.19, 0.34), (sx, 0.19, 0.34), 0.006, 0.006, segs=32)
    link_mesh("c025_bistro_board_brass", bm_brass, "brushed_brass", uv_scale=2.8)

    ground_scene()


build = build_part
