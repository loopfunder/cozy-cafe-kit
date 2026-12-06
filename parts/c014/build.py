"""
c014 — Pour-Over Carafe
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    # 1. Hourglass Borosilicate Glass Carafe & Curved Glass Handle
    bm_glass = bmesh.new()
    add_lathe(
        bm_glass,
        [
            (0.056, 0.0),
            (0.072, 0.018),
            (0.076, 0.058),
            (0.064, 0.105),
            (0.044, 0.145),
            (0.042, 0.175),
            (0.052, 0.205),
            (0.056, 0.214),
            (0.051, 0.214),
            (0.038, 0.172),
            (0.040, 0.142),
            (0.068, 0.060),
            (0.050, 0.008),
            (0.005, 0.008),
        ],
        center=(0.0, 0.0, 0.0),
        segs=44,
    )
    h_pts = [
        (0.046, 0.0, 0.192),
        (0.088, 0.0, 0.188),
        (0.098, 0.0, 0.140),
        (0.094, 0.0, 0.086),
        (0.072, 0.0, 0.056),
    ]
    add_sweep_tube(bm_glass, h_pts, 0.0075, segs=16)
    link_mesh("c014_carafe_glass", bm_glass, "clear_cafe_glass", uv_scale=2.2, cyl_uv=True)

    # 2. Brewed Coffee Liquid Inside Lower Bulb
    bm_coffee = bmesh.new()
    add_lathe(
        bm_coffee,
        [(0.048, 0.010), (0.068, 0.025), (0.070, 0.062), (0.062, 0.092), (0.005, 0.092)],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    link_mesh("c014_carafe_coffee", bm_coffee, "warm_walnut_wood", uv_scale=3.0, cyl_uv=True)

    # 3. Sculpted Walnut Thermal Neck Collar
    bm_wood = bmesh.new()
    add_lathe(
        bm_wood,
        [(0.050, 0.125), (0.046, 0.148), (0.046, 0.174), (0.050, 0.185)],
        center=(0.0, 0.0, 0.0),
        segs=40,
        close_bottom=False,
        close_top=False,
    )
    link_mesh("c014_carafe_collar", bm_wood, "aged_oak_wood", uv_scale=3.0, cyl_uv=True)

    # 4. Brushed Brass Collar Tie Band
    bm_brass = bmesh.new()
    add_torus(bm_brass, (0.0, 0.0, 0.156), 0.048, 0.0045, major_segs=36, minor_segs=12)
    link_mesh("c014_carafe_brass_ring", bm_brass, "brushed_brass", uv_scale=4.0, cyl_uv=True)

    # 5. Ribbed Matte Cream Ceramic V60 Dripper Cone Nestled on Top
    bm_dripper = bmesh.new()
    add_lathe(
        bm_dripper,
        [
            (0.060, 0.212),
            (0.062, 0.218),
            (0.040, 0.220),
            (0.066, 0.285),
            (0.062, 0.287),
            (0.032, 0.222),
            (0.016, 0.212),
        ],
        center=(0.0, 0.0, 0.0),
        segs=40,
    )
    link_mesh("c014_carafe_dripper", bm_dripper, "matte_cream_ceramic", uv_scale=3.2, cyl_uv=True)

    ground_scene()


build = build_part
