"""
c009 — Brass Barstool
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    seat_z = 0.68

    # 1. Brushed Brass Splayed Frame, Circular Footrest Ring & Low Curved Back Rail
    bm_brass = bmesh.new()
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_brass, (ca * 0.215, sa * 0.215, 0.015), (ca * 0.145, sa * 0.145, seat_z - 0.015), 0.012, 0.012, segs=32)
    # Circular footrest ring at z = 0.25 and under-seat ring at z = 0.655
    add_torus(bm_brass, (0.0, 0.0, 0.25), 0.190, 0.010, major_segs=36, minor_segs=16)
    add_torus(bm_brass, (0.0, 0.0, seat_z - 0.025), 0.150, 0.010, major_segs=36, minor_segs=14)
    # Brass piping ring around cushion base
    add_torus(bm_brass, (0.0, 0.0, seat_z), 0.184, 0.008, major_segs=36, minor_segs=14)
    # Low curved brass lumbar backrest rail rising from rear legs
    for sx in (-1.0, 1.0):
        add_cyl(bm_brass, (sx * 0.135, 0.135, seat_z - 0.01), (sx * 0.149, 0.130, seat_z + 0.135), 0.010, 0.010, segs=32)
    back_pts = []
    for i in range(13):
        t = i / 12.0
        ang = math.radians(38.0) + t * math.radians(104.0)
        back_pts.append((0.195 * math.cos(ang), 0.02 + 0.175 * math.sin(ang), seat_z + 0.135))
    add_sweep_tube(bm_brass, back_pts, 0.011, segs=16)
    link_mesh("c009_barstool_brass", bm_brass, "brushed_brass", uv_scale=2.2)

    # 2. Dark Espresso Iron Protective Rubber Foot Glides
    bm_iron = bmesh.new()
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_cyl(bm_iron, (ca * 0.215, sa * 0.215, 0.0), (ca * 0.215, sa * 0.215, 0.022), 0.015, 0.013, segs=32)
    link_mesh("c009_barstool_feet", bm_iron, "dark_espresso_iron", uv_scale=3.0)

    # 3. Cognac Espresso Leather Round Tufted Seat Cushion
    bm_leather = bmesh.new()
    add_lathe(
        bm_leather,
        [
            (0.172, seat_z - 0.010),
            (0.185, seat_z + 0.006),
            (0.186, seat_z + 0.048),
            (0.172, seat_z + 0.072),
            (0.120, seat_z + 0.082),
            (.048, seat_z + .085), (.018, seat_z + .082), (.010, seat_z + .075),
        ],
        center=(0.0, 0.0, 0.0),
        segs=64,
    )
    link_mesh("c009_barstool_cushion", bm_leather, "espresso_leather", uv_scale=2.0, cyl_uv=True)

    # The cast saddle touches the frame, brass rim, stays and cushion.
    saddle = bmesh.new()
    add_lathe(saddle, [(.146, .658), (.177, .662), (.185, .667), (.186, .675),
                       (.174, .677)], segs=64)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        c, s = math.cos(a), math.sin(a)
        add_cyl(saddle, (.158 * c, .158 * s, .526), (.147 * c, .147 * s, .63),
                .0132, .015)
        add_cyl(saddle, (.193 * c, .193 * s, .232), (.188 * c, .188 * s, .267),
                .014, .014)
    link_mesh("c009_underseat_plate", saddle, "dark_espresso_iron", uv_scale=2.5)

    # Fine leather piping and a line of spaced saddle stitches around the seat.
    piping, stitching = bmesh.new(), bmesh.new()
    add_torus(piping, (0, 0, .732), .1843, .0034, major_segs=60, minor_segs=12)
    for i in range(64):
        a = math.tau * i / 64
        add_box(stitching, (.147 * math.cos(a), .147 * math.sin(a), .75685),
                (.00145, .008, .0014), rot_euler=(0, .19, a), bevel=0)
    link_mesh("c009_barstool_piping", piping, "terracotta_clay", uv_scale=3.0)
    link_mesh("c009_seat_stitches", stitching, "matte_cream_ceramic", uv_scale=3)

    # A timber hand rest sleeved over the brass back. Keep both ends exposed.
    grip = bmesh.new()
    points = []
    for j in range(33):
        angle = math.radians(54 + 72 * j / 32)
        points.append((.195 * math.cos(angle), .020 + .175 * math.sin(angle), .815))
    add_sweep_tube(grip, points, [.016 + .005 * math.sin(j * math.pi / 32) for j in range(33)], segs=20)
    link_mesh("c009_bentwood_grip", grip, "warm_walnut_wood", uv_scale=1.8)

    bolts = bmesh.new()
    for i in range(12):
        angle = math.tau * i / 12
        u, v = math.cos(angle), math.sin(angle)
        add_cyl(bolts, (.180 * u, .180 * v, .669), (.190 * u, .190 * v, .669), .0048, .0037)
    add_cyl(bolts, (0, 0, .750), (0, 0, .761), .012, .009, bevel_caps=.002)
    for side in (-1, 1):
        add_cyl(bolts, (side * .145, .136, .815), (side * .157, .124, .815), .014, .013)
    for side in (-1, 1):
        add_cyl(bolts, (side * .114, .162, .815), (side * .105, .168, .815), .017, .017)
    link_mesh("c009_seat_bolts", bolts, "brushed_brass", uv_scale=2.4)

    ground_scene()


build = build_part
