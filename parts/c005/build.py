"""
c005 — Chalkboard Menu Easel
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, ground_scene, link_mesh


def build_part():
    tilt = math.radians(11.0)
    # 1. Aged Oak A-Frame Legs, Frame Rails & Chalk Ledge
    bm_oak = bmesh.new()
    # Front pair of slanted stiles (grounded at z=0, y=-0.24 -> top at z=1.18, y=-0.02)
    for sx in (-0.28, 0.28):
        add_cyl(bm_oak, (sx, -0.24, 0.0), (sx, -0.02, 1.18), 0.022, 0.022, segs=32)
        # Rear A-frame kickstand legs
        add_cyl(bm_oak, (sx, 0.25, 0.0), (sx, 0.02, 1.15), 0.020, 0.020, segs=32)
    # Top and bottom crossbars on front frame
    add_box(bm_oak, (0.0, -0.04, 1.09), (0.60, 0.036, 0.052), rot_euler=(-tilt, 0.0, 0.0), bevel=0.005)
    add_box(bm_oak, (0.0, -0.185, 0.31), (0.60, 0.036, 0.052), rot_euler=(-tilt, 0.0, 0.0), bevel=0.005)
    # Rear stabilizer crossbar
    add_box(bm_oak, (0.0, 0.16, 0.42), (0.56, 0.028, 0.036), rot_euler=(tilt, 0.0, 0.0), bevel=0.004)
    # Protruding chalk tray ledge on front
    add_box(bm_oak, (0.0, -0.228, 0.305), (0.58, 0.068, 0.022), rot_euler=(-tilt, 0.0, 0.0), bevel=0.004)
    # Small wooden chalk eraser resting on ledge
    add_box(bm_oak, (0.16, -0.236, 0.326), (0.085, 0.034, 0.026), rot_euler=(-tilt, 0.0, 0.0), bevel=0.004)
    link_mesh("c005_easel_oak", bm_oak, "aged_oak_wood", uv_scale=1.6)

    # 2. Charcoal Chalkboard Slate Panel (Front & Back Backing)
    bm_slate = bmesh.new()
    add_box(bm_slate, (0.0, -0.112, 0.70), (0.54, 0.018, 0.76), rot_euler=(-tilt, 0.0, 0.0), bevel=0.002)
    link_mesh("c005_easel_slate", bm_slate, "chalkboard_slate", uv_scale=1.4)

    # 3. Brushed Brass Top Hinges & Side Stay Struts
    bm_brass = bmesh.new()
    for sx in (-0.28, 0.28):
        add_box(bm_brass, (sx, 0.0, 1.155), (0.032, 0.052, 0.028), bevel=0.003)
        add_cyl(bm_brass, (sx, -0.16, 0.42), (sx, 0.16, 0.42), 0.005, 0.005, segs=32)
    link_mesh("c005_easel_brass", bm_brass, "brushed_brass", uv_scale=2.4)

    # 4. White Chalk Sticks on Tray & Minimalist Chalk Header Lines
    bm_chalk = bmesh.new()
    add_cyl(bm_chalk, (-0.18, -0.238, 0.320), (-0.11, -0.238, 0.320), 0.006, 0.006, segs=32)
    add_cyl(bm_chalk, (-0.09, -0.240, 0.320), (-0.03, -0.236, 0.320), 0.006, 0.006, segs=32)
    link_mesh("c005_easel_chalk", bm_chalk, "matte_cream_ceramic", uv_scale=4.0)

    ground_scene()


build = build_part
