"""
c002 — Burr Coffee Grinder
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sphere, ground_scene, link_mesh


def build_part():
    # 1. Dark Espresso Iron Cast Body & Base Plate
    bm_iron = bmesh.new()
    add_box(bm_iron, (0.0, 0.0, 0.022), (0.21, 0.29, 0.044), bevel=0.008)
    # Tapered cylindrical-square motor column
    add_lathe(
        bm_iron,
        [(0.088, 0.042), (0.084, 0.14), (0.076, 0.24), (0.082, 0.305), (0.072, 0.320)],
        center=(0.0, 0.03, 0.0),
        segs=36,
    )
    # Front grounds dispenser chute housing
    add_box(bm_iron, (0.0, -0.072, 0.215), (0.086, 0.095, 0.115), bevel=0.010)
    # Angled spout exit
    add_cyl(bm_iron, (0.0, -0.09, 0.175), (0.0, -0.115, 0.125), 0.020, 0.014, segs=32)
    # Hopper lid rim
    add_cyl(bm_iron, (0.0, 0.03, 0.542), (0.0, 0.03, 0.560), 0.102, 0.098, segs=36, bevel_caps=0.004)
    link_mesh("c002_grinder_body", bm_iron, "dark_espresso_iron", uv_scale=2.2, cyl_uv=True)

    # 2. Brushed Brass Burr Adjustment Collar, Portafilter Fork & Power Switch
    bm_brass = bmesh.new()
    add_lathe(
        bm_brass,
        [(0.078, 0.318), (0.088, 0.326), (0.088, 0.352), (0.070, 0.362)],
        center=(0.0, 0.03, 0.0),
        segs=36,
    )
    # Knurled adjustment grip pegs around collar
    for i in range(12):
        a = (2.0 * math.pi * i) / 12.0
        px, py = 0.086 * math.cos(a), 0.03 + 0.086 * math.sin(a)
        add_cyl(bm_brass, (px, py, 0.339), (px * 1.12, 0.03 + (py - 0.03) * 1.12, 0.339), 0.005, 0.004, segs=32)
    # Portafilter support fork + base grounds tray
    add_box(bm_brass, (0.0, -0.085, 0.082), (0.068, 0.085, 0.010), bevel=0.003)
    for sx in (-0.026, 0.026):
        add_box(bm_brass, (sx, -0.118, 0.090), (0.012, 0.038, 0.014), bevel=0.003)
    add_box(bm_brass, (0.0, -0.075, 0.047), (0.145, 0.105, 0.008), bevel=0.002)
    # Top lid brass knob
    add_cyl(bm_brass, (0.0, 0.03, 0.558), (0.0, 0.03, 0.578), 0.016, 0.020, segs=32, bevel_caps=0.004)
    # Side toggle switch plate
    add_box(bm_brass, (0.082, 0.03, 0.105), (0.012, 0.044, 0.052), bevel=0.003)
    link_mesh("c002_grinder_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 3. Clear Conical Bean Hopper
    bm_glass = bmesh.new()
    add_lathe(
        bm_glass,
        [(0.046, 0.358), (0.056, 0.388), (0.084, 0.448), (0.099, 0.544)],
        center=(0.0, 0.03, 0.0),
        segs=36,
        close_top=True,
    )
    link_mesh("c002_grinder_hopper", bm_glass, "clear_cafe_glass", uv_scale=2.0, cyl_uv=True)

    # 4. Roasted Coffee Bean Fill Inside Hopper + Walnut Accent Tamper Base
    bm_beans = bmesh.new()
    add_lathe(
        bm_beans,
        [(0.042, 0.362), (0.052, 0.392), (0.078, 0.445), (0.084, 0.478), (0.035, 0.492)],
        center=(0.0, 0.03, 0.0),
        segs=36,
    )
    # Sculpted individual beans crowning the top
    for i in range(14):
        a = (2.0 * math.pi * i) / 14.0
        r = 0.026 + (i % 3) * 0.018
        add_sphere(bm_beans, (r * math.cos(a), 0.03 + r * math.sin(a), 0.478 + (i % 2) * 0.008), 0.011, scale=(1.2, 0.85, 0.72), segs=32, rings=12)
    link_mesh("c002_grinder_beans", bm_beans, "warm_walnut_wood", uv_scale=3.0)

    ground_scene()


build = build_part
