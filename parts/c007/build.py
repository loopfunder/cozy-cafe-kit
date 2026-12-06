"""
c007 — Bentwood Cafe Chair
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    seat_z = 0.455
    seat_r = 0.21

    # 1. Warm Walnut Steam-Bent Frame, Legs, Arch Backrest & Ring Stretcher
    bm_wood = bmesh.new()
    # Front tapered slightly splayed legs
    for sx in (-1.0, 1.0):
        add_cyl(bm_wood, (sx * 0.175, -0.175, 0.0), (sx * 0.145, -0.140, seat_z - 0.012), 0.013, 0.015, segs=32)
    # Continuous rear legs curving up into the iconic Thonet outer arch backrest
    arch_pts = []
    # Left rear leg up to seat
    arch_pts.append((-0.178, 0.188, 0.0))
    arch_pts.append((-0.165, 0.162, 0.24))
    arch_pts.append((-0.158, 0.148, seat_z))
    arch_pts.append((-0.162, 0.172, 0.64))
    # Top arch over 13 smooth steps
    for i in range(13):
        t = i / 12.0
        ang = math.pi * (1.0 - t)
        x = 0.162 * math.cos(ang)
        z = 0.72 + 0.155 * math.sin(ang)
        y = 0.185 + 0.032 * math.sin(ang)
        arch_pts.append((x, y, z))
    arch_pts.append((0.162, 0.172, 0.64))
    arch_pts.append((0.158, 0.148, seat_z))
    arch_pts.append((0.165, 0.162, 0.24))
    arch_pts.append((0.178, 0.188, 0.0))
    add_sweep_tube(bm_wood, arch_pts, 0.014, segs=18)

    # Inner U-shaped bentwood backrest loop
    inner_pts = []
    inner_pts.append((-0.108, 0.142, seat_z))
    inner_pts.append((-0.105, 0.162, 0.62))
    for i in range(11):
        t = i / 10.0
        ang = math.pi * (1.0 - t)
        x = 0.105 * math.cos(ang)
        z = 0.68 + 0.115 * math.sin(ang)
        y = 0.175 + 0.025 * math.sin(ang)
        inner_pts.append((x, y, z))
    inner_pts.append((0.105, 0.162, 0.62))
    inner_pts.append((0.108, 0.142, seat_z))
    add_sweep_tube(bm_wood, inner_pts, 0.0115, segs=16)

    # Circular bentwood under-seat apron ring & lower leg stretcher ring
    add_torus(bm_wood, (0.0, 0.0, seat_z - 0.022), 0.185, 0.012, major_segs=36, minor_segs=14)
    add_torus(bm_wood, (0.0, 0.0, 0.175), 0.175, 0.010, major_segs=36, minor_segs=14)
    link_mesh("c007_chair_frame", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Aged Oak Contoured Round Veneer Seat
    bm_seat = bmesh.new()
    add_lathe(
        bm_seat,
        [
            (seat_r - 0.008, seat_z - 0.016),
            (seat_r, seat_z - 0.008),
            (seat_r, seat_z + 0.006),
            (seat_r - 0.014, seat_z + 0.014),
            (0.09, seat_z + 0.006),
            (0.01, seat_z + 0.005),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c007_chair_seat", bm_seat, "aged_oak_wood", uv_scale=1.8, cyl_uv=True)

    # 3. Brushed Brass Foot Ferrules
    bm_brass = bmesh.new()
    for fx, fy in ((-0.175, -0.175), (0.175, -0.175), (-0.178, 0.188), (0.178, 0.188)):
        add_cyl(bm_brass, (fx, fy, 0.0), (fx, fy, 0.036), 0.014, 0.0145, segs=32)
    link_mesh("c007_chair_ferrules", bm_brass, "brushed_brass", uv_scale=3.0)

    ground_scene()


build = build_part
