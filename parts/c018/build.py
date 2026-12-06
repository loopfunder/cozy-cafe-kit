"""
c018 — Potted Monstera Plant
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_leaf_blade, add_sphere, add_sweep_tube, ground_scene, link_mesh


def build_part():
    # 1. Warm Walnut Low Cross-Legged Plant Stand (z = 0.0 .. 0.32)
    bm_wood = bmesh.new()
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_wood, (ca * 0.168, sa * 0.168, 0.0), (ca * 0.168, sa * 0.168, 0.30), 0.015, 0.015, segs=32, bevel_caps=0.003)
    # Crossbars holding pot at z = 0.11
    add_cyl(bm_wood, (-0.168, -0.168, 0.11), (0.168, 0.168, 0.11), 0.014, 0.014, segs=32)
    add_cyl(bm_wood, (-0.168, 0.168, 0.11), (0.168, -0.168, 0.11), 0.014, 0.014, segs=32)
    link_mesh("c018_monstera_stand", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Ribbed Terracotta Planter Pot & Saucer
    bm_pot = bmesh.new()
    add_lathe(
        bm_pot,
        [
            (0.118, 0.120),
            (0.145, 0.160),
            (0.165, 0.265),
            (0.172, 0.345),
            (0.184, 0.365),
            (0.184, 0.405),
            (0.162, 0.405),
            (0.156, 0.360),
            (0.120, 0.140),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c018_monstera_pot", bm_pot, "terracotta_clay", uv_scale=1.8, cyl_uv=True)

    # 3. Dark Potting Soil Mound
    bm_soil = bmesh.new()
    add_sphere(bm_soil, (0.0, 0.0, 0.355), 0.152, scale=(1.0, 1.0, 0.24), segs=32, rings=12)
    link_mesh("c018_monstera_soil", bm_soil, "espresso_leather", uv_scale=3.0)

    # 4. Lush Sculpted Monstera Stems & 10 Broad Arched Tropical Leaves
    bm_fol = bmesh.new()
    leaf_specs = [
        # (azimuth_deg, stem_h, reach, leaf_len, leaf_w, roll)
        (0, 0.72, 0.22, 0.30, 0.24, 0.08),
        (52, 0.66, 0.25, 0.28, 0.22, -0.12),
        (108, 0.78, 0.20, 0.32, 0.25, 0.10),
        (162, 0.62, 0.26, 0.27, 0.22, -0.08),
        (218, 0.74, 0.23, 0.30, 0.24, 0.14),
        (275, 0.68, 0.24, 0.29, 0.23, -0.10),
        (320, 0.56, 0.27, 0.25, 0.20, 0.06),
        (28, 0.88, 0.14, 0.28, 0.22, -0.06),
        (145, 0.86, 0.15, 0.27, 0.21, 0.08),
        (255, 0.84, 0.16, 0.26, 0.20, -0.08),
    ]
    for deg, sh, reach, llen, lw, roll in leaf_specs:
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        stem_pts = [
            (ca * 0.03, sa * 0.03, 0.35),
            (ca * (reach * 0.38), sa * (reach * 0.38), 0.35 + (sh - 0.35) * 0.55),
            (ca * reach, sa * reach, sh),
        ]
        add_sweep_tube(bm_fol, stem_pts, [0.009, 0.007, 0.0055], segs=12)
        direction = (ca * 0.86, sa * 0.86, 0.26)
        add_leaf_blade(bm_fol, stem_pts[-1], direction, llen, lw, arch=0.22, roll=roll, thickness=0.006)
    link_mesh("c018_monstera_foliage", bm_fol, "botanical_foliage", uv_scale=2.4)

    ground_scene()


build = build_part
