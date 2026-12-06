"""
c027 — Vintage Wall Clock
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix
from kit.lib.geom import add_box, add_cyl, add_sphere, add_torus, ground_scene, link_mesh


def build_part():
    r = 0.21
    cz = r

    # 1. Turned Brushed Brass Drum Case, Stepped Bezel & 12 Raised Hour Markers
    bm_brass = bmesh.new()
    # Main cylindrical clock drum facing -Y
    add_cyl(bm_brass, (0.0, 0.045, cz), (0.0, -0.028, cz), r, r * 0.98, segs=48, bevel_caps=0.006)
    # Front stepped brass bezel torus
    add_torus(bm_brass, (0.0, -0.028, cz), r * 0.94, 0.016, axis="Y", major_segs=48, minor_segs=16)
    # Top hanging suspension ring
    add_torus(bm_brass, (0.0, 0.01, cz + r + 0.022), 0.024, 0.006, axis="Y", major_segs=32, minor_segs=12)
    # 12 raised brass hour baton markers around dial
    for i in range(12):
        a = (2.0 * math.pi * i) / 12.0
        ca, sa = math.cos(a), math.sin(a)
        is_cardinal = (i % 3 == 0)
        mlen = 0.026 if is_cardinal else 0.016
        mw = 0.008 if is_cardinal else 0.005
        mr = r * 0.78
        rot = Matrix.Rotation(-a + math.pi * 0.5, 4, "Y")
        add_box(bm_brass, (mr * ca, -0.032, cz + mr * sa), (mw, 0.006, mlen), rot_mat=rot, bevel=0.001)
    # Center pinion cap
    add_sphere(bm_brass, (0.0, -0.039, cz), 0.011, segs=32, rings=12)
    link_mesh("c027_clock_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 2. Matte Cream Clock Dial Face
    bm_dial = bmesh.new()
    add_cyl(bm_dial, (0.0, -0.026, cz), (0.0, -0.031, cz), r * 0.90, r * 0.90, segs=48)
    link_mesh("c027_clock_dial", bm_dial, "matte_cream_ceramic", uv_scale=2.2)

    # 3. Dark Espresso Iron Sculpted Hour & Minute Hands (Set to 10:10)
    bm_hands = bmesh.new()
    # Hour hand (~10 o'clock = 150 deg from +X)
    ang_h = math.radians(148.0)
    add_cyl(bm_hands, (0.0, -0.036, cz), (0.105 * math.cos(ang_h), -0.036, cz + 0.105 * math.sin(ang_h)), 0.0055, 0.0025, segs=32)
    # Minute hand (~2 o'clock = 32 deg from +X)
    ang_m = math.radians(32.0)
    add_cyl(bm_hands, (0.0, -0.038, cz), (0.145 * math.cos(ang_m), -0.038, cz + 0.145 * math.sin(ang_m)), 0.0042, 0.0020, segs=32)
    link_mesh("c027_clock_hands", bm_hands, "dark_espresso_iron", uv_scale=3.0)

    # 4. Clear Convex Glass Lens Front
    bm_glass = bmesh.new()
    add_cyl(bm_glass, (0.0, -0.041, cz), (0.0, -0.044, cz), r * 0.91, r * 0.90, segs=48)
    link_mesh("c027_clock_glass", bm_glass, "clear_cafe_glass", uv_scale=2.0)

    ground_scene()


build = build_part
