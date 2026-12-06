"""
c030 — Wooden Coat Rack
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    # 1. Turned Warm Walnut Central Column, 4 Arched Feet & 8 Curved Bentwood Coat Hooks
    bm_wood = bmesh.new()
    # Turned central spindle pole (z = 0.06 .. 1.78)
    add_lathe(
        bm_wood,
        [
            (0.036, 0.06),
            (0.042, 0.14),
            (0.034, 0.24),
            (0.030, 0.55),
            (0.036, 0.64),
            (0.026, 0.72),
            (0.025, 1.48),
            (0.034, 1.56),
            (0.028, 1.70),
            (0.036, 1.74),
            (0.012, 1.78),
        ],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # 4 gracefully curved splayed bentwood legs
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        leg_pts = [
            (ca * 0.032, sa * 0.032, 0.44),
            (ca * 0.095, sa * 0.095, 0.34),
            (ca * 0.175, sa * 0.175, 0.17),
            (ca * 0.232, sa * 0.232, 0.03),
            (ca * 0.240, sa * 0.240, 0.014),
        ]
        add_sweep_tube(bm_wood, leg_pts, [0.017, 0.016, 0.015, 0.014, 0.015], segs=16)
    # 4 upper tall crown hooks + 4 mid-tier hooks
    for tier_z, count, offset_a, reach, rise in [
        (1.56, 4, 0.0, 0.175, 0.17),
        (1.38, 4, math.pi * 0.25, 0.135, 0.11),
    ]:
        for i in range(count):
            a = (2.0 * math.pi * i) / count + offset_a
            ca, sa = math.cos(a), math.sin(a)
            hook_pts = [
                (ca * 0.026, sa * 0.026, tier_z),
                (ca * (reach * 0.58), sa * (reach * 0.58), tier_z + rise * 0.25),
                (ca * reach, sa * reach, tier_z + rise * 0.85),
                (ca * (reach * 0.88), sa * (reach * 0.88), tier_z + rise),
            ]
            add_sweep_tube(bm_wood, hook_pts, [0.012, 0.010, 0.009, 0.008], segs=14)
    link_mesh("c030_coatrack_walnut", bm_wood, "warm_walnut_wood", uv_scale=1.6)

    # 2. Brushed Brass Umbrella Ring, Drip Pan, Hook Tip Knobs & Collar Trim
    bm_brass = bmesh.new()
    # Umbrella ring + 4 radial spokes at z = 0.52
    add_torus(bm_brass, (0.0, 0.0, 0.52), 0.155, 0.008, major_segs=36, minor_segs=14)
    for i in range(4):
        a = (math.pi * 0.5) * i
        add_cyl(bm_brass, (0.0, 0.0, 0.52), (0.155 * math.cos(a), 0.155 * math.sin(a), 0.52), 0.006, 0.006, segs=32)
    # Low brass umbrella drip pan resting flush at z = 0.065
    add_lathe(
        bm_brass,
        [(0.11, 0.065), (0.148, 0.072), (0.154, 0.105), (0.144, 0.105), (0.138, 0.080), (0.036, 0.078)],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # Brass hook finial knobs & top finial ball
    for tier_z, count, offset_a, reach, rise in [
        (1.56, 4, 0.0, 0.175, 0.17),
        (1.38, 4, math.pi * 0.25, 0.135, 0.11),
    ]:
        for i in range(count):
            a = (2.0 * math.pi * i) / count + offset_a
            ca, sa = math.cos(a), math.sin(a)
            add_sphere(bm_brass, (ca * (reach * 0.88), sa * (reach * 0.88), tier_z + rise), 0.015, segs=32, rings=12)
    add_sphere(bm_brass, (0.0, 0.0, 1.79), 0.022, segs=32, rings=14)
    # Foot glides at z = 0.0
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_brass, (ca * 0.240, sa * 0.240, 0.0), (ca * 0.240, sa * 0.240, 0.016), 0.017, 0.016, segs=32)
    link_mesh("c030_coatrack_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    ground_scene()


build = build_part
