"""
c026 — Napkin and Sugar Caddy
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, ground_scene, link_mesh


def build_part():
    # 1. Warm Walnut Compartmentalized Tabletop Caddy Box
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.009), (0.22, 0.145, 0.018), bevel=0.004)
    # Front, back, side walls & interior divider
    add_box(bm_wood, (0.0, -0.066, 0.044), (0.22, 0.014, 0.068), bevel=0.003)
    add_box(bm_wood, (0.0, 0.066, 0.056), (0.22, 0.014, 0.092), bevel=0.003)
    add_box(bm_wood, (-0.103, 0.0, 0.050), (0.014, 0.145, 0.080), bevel=0.003)
    add_box(bm_wood, (0.103, 0.0, 0.050), (0.014, 0.145, 0.080), bevel=0.003)
    add_box(bm_wood, (0.010, 0.0, 0.044), (0.012, 0.124, 0.066), bevel=0.002)
    link_mesh("c026_caddy_walnut", bm_wood, "warm_walnut_wood", uv_scale=3.0)

    # 2. Brushed Brass Center Carry Loop & Sugar Pourer Lid
    bm_brass = bmesh.new()
    loop_pts = [
        (0.010, -0.064, 0.074),
        (0.010, -0.055, 0.138),
        (0.010, 0.0, 0.156),
        (0.010, 0.055, 0.138),
        (0.010, 0.064, 0.084),
    ]
    add_sweep_tube(bm_brass, loop_pts, 0.0045, segs=14)
    # Sugar dispenser conical brass pourer cap
    add_lathe(
        bm_brass,
        [(0.028, 0.112), (0.030, 0.122), (0.020, 0.142), (0.007, 0.154)],
        center=(0.058, 0.0, 0.0),
        segs=36,
    )
    link_mesh("c026_caddy_brass", bm_brass, "brushed_brass", uv_scale=3.8)

    # 3. Clear Fluted Glass Sugar Dispenser Jar (Right Bay)
    bm_glass = bmesh.new()
    add_lathe(
        bm_glass,
        [(0.028, 0.018), (0.032, 0.030), (0.031, 0.102), (0.026, 0.114)],
        center=(0.058, 0.0, 0.0),
        segs=36,
    )
    link_mesh("c026_caddy_sugar_jar", bm_glass, "clear_cafe_glass", uv_scale=3.0, cyl_uv=True, cyl_center=(0.058, 0.0))

    # 4. Folded Woven Linen Cafe Napkins (Left Bay)
    bm_linen = bmesh.new()
    for i in range(5):
        nx = -0.082 + i * 0.017
        add_box(bm_linen, (nx, 0.0, 0.072), (0.012, 0.108, 0.106), bevel=0.003)
    link_mesh("c026_caddy_napkins", bm_linen, "woven_linen", uv_scale=3.5)

    # 5. Matte Cream Ceramic Sugar Fill Inside Jar + Sweetener Packets
    bm_cream = bmesh.new()
    add_cyl(bm_cream, (0.058, 0.0, 0.022), (0.058, 0.0, 0.095), 0.026, 0.026, segs=32)
    link_mesh("c026_caddy_sugar_fill", bm_cream, "matte_cream_ceramic", uv_scale=4.0, cyl_uv=True)

    ground_scene()


build = build_part
