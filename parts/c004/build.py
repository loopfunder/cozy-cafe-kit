"""
c004 — L-Shaped Espresso Counter
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_box, add_cyl, ground_scene, link_mesh


def build_part():
    # L-shape footprint centered roughly around origin:
    # Main front run: X in [-1.25, +1.25], Y in [-0.70, 0.05] (2.50m x 0.75m)
    # Side return wing: X in [0.55, +1.25], Y in [0.05, +0.78] (0.70m x 0.73m)
    counter_h = 0.90

    # 1. Warm Walnut Main Carcass, Vertical Decorative Fluted Slats & Interior Shelves
    bm_wood = bmesh.new()
    # Kickplate recessed base
    add_box(bm_wood, (0.0, -0.32, 0.05), (2.42, 0.66, 0.10), bevel=0.004)
    add_box(bm_wood, (0.89, 0.38, 0.05), (0.62, 0.76, 0.10), bevel=0.004)
    # Main cabinet body (front run)
    add_box(bm_wood, (0.0, -0.32, 0.49), (2.46, 0.70, 0.80), bevel=0.008)
    # Return wing body
    add_box(bm_wood, (0.89, 0.39, 0.49), (0.68, 0.74, 0.80), bevel=0.008)
    # Vertical decorative oak/walnut fluted slats along front face (Y = -0.68)
    for i in range(31):
        sx = -1.20 + i * 0.08
        add_box(bm_wood, (sx, -0.678, 0.49), (0.042, 0.022, 0.74), bevel=0.004)
    # Vertical slats along right outer face (X = +1.238)
    for i in range(18):
        sy = -0.62 + i * 0.08
        add_box(bm_wood, (1.238, sy, 0.49), (0.022, 0.042, 0.74), bevel=0.004)
    # Left end decorative frame panel
    add_box(bm_wood, (-1.235, -0.32, 0.49), (0.026, 0.68, 0.78), bevel=0.005)
    # Interior barista shelves on rear face
    add_box(bm_wood, (-0.34, 0.06, 0.34), (1.72, 0.12, 0.028), bevel=0.004)
    add_box(bm_wood, (-0.34, 0.06, 0.62), (1.72, 0.12, 0.028), bevel=0.004)
    link_mesh("c004_counter_walnut", bm_wood, "warm_walnut_wood", uv_scale=0.9)

    # 2. Honed Carrara Marble L-Shaped Countertop Slab & Waterfall Trim
    bm_marble = bmesh.new()
    add_box(bm_marble, (0.0, -0.33, counter_h + 0.022), (2.56, 0.80, 0.044), bevel=0.008)
    add_box(bm_marble, (0.89, 0.41, counter_h + 0.022), (0.78, 0.74, 0.044), bevel=0.008)
    # Raised customer order pass ledge on left half
    add_box(bm_marble, (-0.58, -0.60, counter_h + 0.135), (1.36, 0.26, 0.032), bevel=0.006)
    link_mesh("c004_counter_marble", bm_marble, "marble_countertop", uv_scale=0.85)

    # 3. Brushed Brass Customer Footrail, Stanchions & Order-Ledge Risers
    bm_brass = bmesh.new()
    # Main front footrail bar (Y = -0.80, Z = 0.17)
    add_cyl(bm_brass, (-1.20, -0.80, 0.17), (1.20, -0.80, 0.17), 0.018, 0.018, segs=32)
    # Side footrail return
    add_cyl(bm_brass, (1.36, -0.66, 0.17), (1.36, 0.72, 0.17), 0.018, 0.018, segs=32)
    # Corner elbow sphere
    add_cyl(bm_brass, (1.20, -0.80, 0.17), (1.36, -0.66, 0.17), 0.018, 0.018, segs=32)
    # Floor-anchored footrail brackets along front
    for bx in (-1.10, -0.38, 0.38, 1.10):
        add_cyl(bm_brass, (bx, -0.80, 0.0), (bx, -0.80, 0.17), 0.014, 0.014, segs=32)
        add_cyl(bm_brass, (bx, -0.80, 0.0), (bx, -0.80, 0.016), 0.036, 0.032, segs=32)
        add_cyl(bm_brass, (bx, -0.80, 0.17), (bx, -0.67, 0.17), 0.013, 0.013, segs=32)
    # Side footrail brackets
    for by in (-0.50, 0.10, 0.65):
        add_cyl(bm_brass, (1.36, by, 0.0), (1.36, by, 0.17), 0.014, 0.014, segs=32)
        add_cyl(bm_brass, (1.36, by, 0.0), (1.36, by, 0.016), 0.036, 0.032, segs=32)
        add_cyl(bm_brass, (1.36, by, 0.17), (1.23, by, 0.17), 0.013, 0.013, segs=32)
    # Brass risers supporting the customer order pass ledge
    for rx in (-1.16, -0.58, 0.0):
        add_cyl(bm_brass, (rx, -0.60, counter_h + 0.04), (rx, -0.60, counter_h + 0.125), 0.016, 0.016, segs=32)
    # Upper brass reveal trim strip under marble slab
    add_box(bm_brass, (0.0, -0.678, counter_h - 0.012), (2.48, 0.018, 0.020), bevel=0.003)
    link_mesh("c004_counter_brass", bm_brass, "brushed_brass", uv_scale=1.6)

    ground_scene()


build = build_part
