"""
c019 — Hanging Pothos Planter
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_leaf_blade, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    pot_z = 0.26

    # 1. Sage-Glazed Ribbed Ceramic Bowl Planter
    bm_pot = bmesh.new()
    add_lathe(
        bm_pot,
        [
            (0.055, pot_z),
            (0.115, pot_z + 0.028),
            (0.145, pot_z + 0.092),
            (0.142, pot_z + 0.165),
            (0.148, pot_z + 0.180),
            (0.132, pot_z + 0.180),
            (0.128, pot_z + 0.145),
            (0.095, pot_z + 0.040),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c019_pothos_pot", bm_pot, "sage_glazed_ceramic", uv_scale=2.2, cyl_uv=True)

    # 2. Three Brushed Brass Suspension Rods, Cradle Ring & Top Ceiling Hook
    bm_brass = bmesh.new()
    # Bottom ring under pot + upper rim collar
    add_torus(bm_brass, (0.0, 0.0, pot_z + 0.172), 0.150, 0.006, major_segs=36, minor_segs=12)
    hook_z = 0.88
    for i in range(3):
        a = (2.0 * math.pi * i) / 3.0
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_brass, (ca * 0.150, sa * 0.150, pot_z + 0.172), (ca * 0.015, sa * 0.015, hook_z), 0.0042, 0.0042, segs=32)
        add_sphere(bm_brass, (ca * 0.150, sa * 0.150, pot_z + 0.172), 0.009, segs=32, rings=12)
    add_torus(bm_brass, (0.0, 0.0, hook_z + 0.022), 0.022, 0.0055, axis="X", major_segs=32, minor_segs=12)
    link_mesh("c019_pothos_brass", bm_brass, "brushed_brass", uv_scale=3.0)

    # 3. Soil Mound
    bm_soil = bmesh.new()
    add_sphere(bm_soil, (0.0, 0.0, pot_z + 0.150), 0.126, scale=(1.0, 1.0, 0.25), segs=32, rings=12)
    link_mesh("c019_pothos_soil", bm_soil, "espresso_leather", uv_scale=3.0)

    # 4. Crown Foliage + 6 Cascading Trailing Pothos Vines Reaching z = 0.0
    bm_fol = bmesh.new()
    # Full crown leaves on top of pot
    for i in range(8):
        a = (2.0 * math.pi * i) / 8.0
        ca, sa = math.cos(a), math.sin(a)
        add_leaf_blade(bm_fol, (ca * 0.03, sa * 0.03, pot_z + 0.175), (ca * 0.85, sa * 0.85, 0.52), 0.13, 0.095, arch=0.18, thickness=0.004)

    # 6 lush draping vines cascading down around pot sides
    for i in range(6):
        a = (2.0 * math.pi * i) / 6.0 + 0.3
        ca, sa = math.cos(a), math.sin(a)
        drop_end = 0.03 + (i % 3) * 0.055
        vine_pts = [
            (ca * 0.07, sa * 0.07, pot_z + 0.175),
            (ca * 0.155, sa * 0.155, pot_z + 0.185),
            (ca * 0.178, sa * 0.178, pot_z + 0.08),
            (ca * 0.168, sa * 0.168, (pot_z + drop_end) * 0.5),
            (ca * 0.152, sa * 0.152, drop_end),
        ]
        add_sweep_tube(bm_fol, vine_pts, 0.0038, segs=10)
        # Attach 4 alternating heart leaves along each trailing vine
        for k in range(1, 5):
            pt = vine_pts[k]
            side_sign = 1.0 if (k % 2 == 0) else -1.0
            tx, ty = -sa * side_sign * 0.35 + ca * 0.78, ca * side_sign * 0.35 + sa * 0.78
            add_leaf_blade(bm_fol, pt, (tx, ty, -0.45), 0.095, 0.072, arch=0.14, roll=side_sign * 0.2, thickness=0.004)
    link_mesh("c019_pothos_vines", bm_fol, "botanical_foliage", uv_scale=3.0)

    ground_scene()


build = build_part
