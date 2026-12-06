"""
c003 — Glass Pastry Display Case
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, ground_scene, link_mesh


def build_part():
    w, d, h = 0.94, 0.56, 0.60
    # 1. Warm Walnut Plinth Base, Side Rails & Interior Shelves
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.038), (w, d, 0.076), bevel=0.008)
    # Top cornice cap
    add_box(bm_wood, (0.0, 0.11, h - 0.018), (w, 0.34, 0.036), bevel=0.006)
    # Rear corner stiles
    for sx in (-w * 0.5 + 0.024, w * 0.5 - 0.024):
        add_box(bm_wood, (sx, d * 0.5 - 0.022, h * 0.5), (0.044, 0.044, h - 0.04), bevel=0.005)
        # Sloped front walnut rails
        add_cyl(bm_wood, (sx, -d * 0.5 + 0.022, 0.072), (sx, -0.055, h - 0.02), 0.019, 0.019, segs=32)
    # Two interior removable display trays/shelves
    add_box(bm_wood, (0.0, 0.04, 0.255), (w - 0.10, 0.38, 0.020), bevel=0.004)
    add_box(bm_wood, (0.0, 0.08, 0.425), (w - 0.10, 0.31, 0.020), bevel=0.004)
    # Rear sliding door wooden frame rails
    add_box(bm_wood, (0.0, d * 0.5 - 0.022, 0.095), (w - 0.08, 0.026, 0.032), bevel=0.003)
    add_box(bm_wood, (0.0, d * 0.5 - 0.022, h - 0.05), (w - 0.08, 0.026, 0.032), bevel=0.003)
    link_mesh("c003_vitrine_wood", bm_wood, "warm_walnut_wood", uv_scale=1.4)

    # 2. Honed Marble Lower Display Deck
    bm_marble = bmesh.new()
    add_box(bm_marble, (0.0, 0.0, 0.084), (w - 0.08, d - 0.08, 0.018), bevel=0.003)
    link_mesh("c003_vitrine_marble", bm_marble, "marble_countertop", uv_scale=1.5)

    # 3. Brushed Brass Shelf Brackets, Trim Strips & Rear Door Handles
    bm_brass = bmesh.new()
    for sx in (-w * 0.5 + 0.055, w * 0.5 - 0.055):
        for sz in (0.242, 0.412):
            add_box(bm_brass, (sx, 0.08, sz), (0.018, 0.30, 0.014), bevel=0.003)
    # Front bottom brass rail & rear handles
    add_box(bm_brass, (0.0, -d * 0.5 + 0.012, 0.076), (w - 0.04, 0.014, 0.014), bevel=0.003)
    for hx in (-0.12, 0.12):
        add_cyl(bm_brass, (hx, d * 0.5 - 0.005, 0.28), (hx, d * 0.5 - 0.005, 0.38), 0.007, 0.007, segs=32)
    link_mesh("c003_vitrine_brass", bm_brass, "brushed_brass", uv_scale=2.0)

    # 4. Clear Sloped Glass Enclosure Panels
    bm_glass = bmesh.new()
    # Sloped front glass pane
    slope_angle = math.atan2(0.225, 0.51)
    add_box(bm_glass, (0.0, -0.165, 0.33), (w - 0.07, 0.009, 0.55), rot_euler=(-slope_angle, 0.0, 0.0), bevel=0.001)
    # Side glass panes
    for sx in (-w * 0.5 + 0.025, w * 0.5 - 0.025):
        add_box(bm_glass, (sx, 0.06, 0.33), (0.009, 0.42, 0.49), bevel=0.001)
    # Top glass window insert
    add_box(bm_glass, (0.0, 0.11, h - 0.018), (w - 0.10, 0.26, 0.010), bevel=0.001)
    link_mesh("c003_vitrine_glass", bm_glass, "clear_cafe_glass", uv_scale=1.2)

    # 5. Baked Pastries Displayed on All 3 Tiers
    bm_pastry = bmesh.new()
    # Bottom marble tier: 4 golden croissants
    for ix in (-0.30, -0.10, 0.10, 0.30):
        add_sphere(bm_pastry, (ix, -0.04, 0.120), 0.044, scale=(1.55, 0.92, 0.65), segs=32, rings=14)
        add_sphere(bm_pastry, (ix - 0.042, -0.015, 0.114), 0.026, scale=(1.1, 0.9, 0.6), segs=32, rings=12)
        add_sphere(bm_pastry, (ix + 0.042, -0.015, 0.114), 0.026, scale=(1.1, 0.9, 0.6), segs=32, rings=12)
    # Middle shelf: 4 domed bakery muffins
    for ix in (-0.28, -0.095, 0.095, 0.28):
        add_cyl(bm_pastry, (ix, 0.03, 0.265), (ix, 0.03, 0.315), 0.034, 0.042, segs=32)
        add_sphere(bm_pastry, (ix, 0.03, 0.320), 0.046, scale=(1.0, 1.0, 0.72), segs=32, rings=14)
    # Top shelf: 3 artisanal cinnamon rolls / brioches
    for ix in (-0.22, 0.0, 0.22):
        add_cyl(bm_pastry, (ix, 0.08, 0.435), (ix, 0.08, 0.482), 0.048, 0.044, segs=32, bevel_caps=0.012)
    link_mesh("c003_vitrine_pastries", bm_pastry, "baked_pastry_crust", uv_scale=3.0)

    ground_scene()


build = build_part
