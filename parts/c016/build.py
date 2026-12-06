"""
c016 — Vintage Brass Cash Register
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, add_sweep_tube, ground_scene, link_mesh


def build_part():
    # 1. Warm Walnut Cash Drawer Plinth & Crank Grip
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.050), (0.41, 0.37, 0.10), bevel=0.008)
    # Recessed drawer front face
    add_box(bm_wood, (0.0, -0.184, 0.048), (0.35, 0.016, 0.072), bevel=0.004)
    # Side wooden crank handle grip
    add_cyl(bm_wood, (0.245, 0.04, 0.305), (0.315, 0.04, 0.305), 0.013, 0.015, segs=32, bevel_caps=0.004)
    link_mesh("c016_register_walnut", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Stepped Brushed Brass Register Body, Marquee Hood, Drawer Pull & Crank Arm
    bm_brass = bmesh.new()
    # Lower body over drawer
    add_box(bm_brass, (0.0, 0.02, 0.165), (0.36, 0.31, 0.13), bevel=0.010)
    # Sloped key-bank housing
    add_box(bm_brass, (0.0, -0.05, 0.210), (0.33, 0.20, 0.085), rot_euler=(math.radians(32.0), 0.0, 0.0), bevel=0.008)
    # Upper register turret & top display marquee frame
    add_box(bm_brass, (0.0, 0.075, 0.300), (0.34, 0.17, 0.145), bevel=0.010)
    add_box(bm_brass, (0.0, 0.075, 0.395), (0.28, 0.11, 0.072), bevel=0.008)
    # Crown crest pediment
    add_cyl(bm_brass, (-0.11, 0.075, 0.432), (0.11, 0.075, 0.432), 0.012, 0.012, segs=32)
    add_sphere(bm_brass, (0.0, 0.075, 0.440), 0.020, segs=32, rings=14)
    # Drawer pull handle + keyhole escutcheon
    add_cyl(bm_brass, (-0.055, -0.204, 0.048), (0.055, -0.204, 0.048), 0.007, 0.007, segs=32)
    for sx in (-0.055, 0.055):
        add_cyl(bm_brass, (sx, -0.186, 0.048), (sx, -0.204, 0.048), 0.006, 0.006, segs=32)
    # Side brass crank hub & arm
    add_cyl(bm_brass, (0.178, 0.04, 0.220), (0.232, 0.04, 0.220), 0.022, 0.018, segs=32)
    add_box(bm_brass, (0.232, 0.04, 0.262), (0.016, 0.022, 0.105), bevel=0.004)
    link_mesh("c016_register_brass", bm_brass, "brushed_brass", uv_scale=2.2)

    # 3. Tiered Matte Cream Ceramic Amount Keys & Price Flag Tabs
    bm_keys = bmesh.new()
    for row in range(3):
        ry = -0.125 + row * 0.044
        rz = 0.212 + row * 0.028
        for col in range(5):
            rx = -0.112 + col * 0.056
            add_cyl(bm_keys, (rx, ry, rz - 0.016), (rx, ry, rz), 0.0045, 0.0045, segs=32)
            add_cyl(bm_keys, (rx, ry, rz), (rx, ry, rz + 0.009), 0.014, 0.014, segs=32, bevel_caps=0.002)
    # Pop-up price flags inside marquee
    for fx in (-0.075, -0.025, 0.025, 0.075):
        add_box(bm_keys, (fx, 0.075, 0.395), (0.036, 0.006, 0.042), bevel=0.001)
    link_mesh("c016_register_keys", bm_keys, "matte_cream_ceramic", uv_scale=4.0)

    # 4. Clear Glass Marquee Front & Rear Panes
    bm_glass = bmesh.new()
    add_box(bm_glass, (0.0, 0.022, 0.395), (0.23, 0.008, 0.048), bevel=0.001)
    add_box(bm_glass, (0.0, 0.128, 0.395), (0.23, 0.008, 0.048), bevel=0.001)
    link_mesh("c016_register_glass", bm_glass, "clear_cafe_glass", uv_scale=2.0)

    ground_scene()


build = build_part
