"""
c006 — Round Bistro Table
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    top_z = 0.74
    top_r = 0.38

    # 1. Honed Carrara Marble Circular Tabletop
    bm_marble = bmesh.new()
    add_cyl(bm_marble, (0.0, 0.0, top_z - 0.026), (0.0, 0.0, top_z), top_r - 0.004, top_r - 0.004, segs=48, bevel_caps=0.004)
    link_mesh("c006_bistro_marble_top", bm_marble, "marble_countertop", uv_scale=1.4, cyl_uv=True)

    # 2. Brushed Brass Perimeter Band & Column Accent Collar
    bm_brass = bmesh.new()
    add_lathe(
        bm_brass,
        [(top_r - 0.006, top_z - 0.030), (top_r + 0.004, top_z - 0.028), (top_r + 0.005, top_z - 0.002), (top_r - 0.006, top_z)],
        center=(0.0, 0.0, 0.0),
        segs=48,
        close_bottom=False,
        close_top=False,
    )
    add_torus(bm_brass, (0.0, 0.0, 0.24), 0.044, 0.008, major_segs=36, minor_segs=16)
    add_torus(bm_brass, (0.0, 0.0, 0.66), 0.038, 0.007, major_segs=36, minor_segs=16)
    link_mesh("c006_bistro_brass_rim", bm_brass, "brushed_brass", uv_scale=2.0, cyl_uv=True)

    # 3. Dark Espresso Iron Turned Pedestal, Spider Bracket & 4 Scrolled Feet
    bm_iron = bmesh.new()
    add_lathe(
        bm_iron,
        [
            (0.068, 0.04),
            (0.062, 0.10),
            (0.046, 0.16),
            (0.040, 0.24),
            (0.032, 0.44),
            (0.036, 0.64),
            (0.055, 0.69),
            (0.080, 0.714),
        ],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # 4 sweeping cast-iron scrolled legs + under-top spider arms
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        leg_pts = [
            (ca * 0.055, sa * 0.055, 0.14),
            (ca * 0.13, sa * 0.13, 0.115),
            (ca * 0.22, sa * 0.22, 0.068),
            (ca * 0.285, sa * 0.285, 0.022),
            (ca * 0.305, sa * 0.305, 0.015),
        ]
        add_sweep_tube(bm_iron, leg_pts, [0.020, 0.018, 0.016, 0.015, 0.016], segs=16)
        # Foot pad flush on z=0
        add_cyl(bm_iron, (ca * 0.305, sa * 0.305, 0.0), (ca * 0.305, sa * 0.305, 0.018), 0.022, 0.018, segs=32)
        # Under-top cast spider arm
        add_cyl(bm_iron, (ca * 0.05, sa * 0.05, 0.706), (ca * 0.28, sa * 0.28, 0.710), 0.013, 0.011, segs=32)
    link_mesh("c006_bistro_iron_base", bm_iron, "dark_espresso_iron", uv_scale=1.8, cyl_uv=True)

    ground_scene()


build = build_part
