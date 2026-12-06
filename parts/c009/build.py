"""
c009 — Brass Barstool
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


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
        add_cyl(bm_brass, (sx * 0.135, 0.135, seat_z - 0.01), (sx * 0.148, 0.165, seat_z + 0.135), 0.010, 0.010, segs=32)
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
            (0.010, seat_z + 0.085),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c009_barstool_cushion", bm_leather, "espresso_leather", uv_scale=2.0, cyl_uv=True)

    ground_scene()


build = build_part
