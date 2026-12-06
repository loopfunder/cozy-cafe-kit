"""
c010 — Pendant Globe Lamp
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_torus, ground_scene, link_mesh


def build_part():
    globe_r = 0.145
    globe_cz = globe_r + 0.005

    # 1. Clear / Opal Cafe Glass Globe
    bm_glass = bmesh.new()
    add_sphere(bm_glass, (0.0, 0.0, globe_cz), globe_r, segs=40, rings=24)
    link_mesh("c010_pendant_globe", bm_glass, "clear_cafe_glass", uv_scale=1.8, cyl_uv=True)

    # 2. Warm Amber Tungsten Edison Bulb Inside Globe
    bm_glow = bmesh.new()
    add_lathe(
        bm_glow,
        [
            (0.008, globe_cz - 0.045),
            (0.030, globe_cz - 0.032),
            (0.036, globe_cz - 0.004),
            (0.026, globe_cz + 0.038),
            (0.016, globe_cz + 0.068),
        ],
        center=(0.0, 0.0, 0.0),
        segs=32,
    )
    link_mesh("c010_pendant_bulb", bm_glow, "warm_amber_glow", uv_scale=2.0, cyl_uv=True)

    # 3. Stepped Brushed Brass Gallery Fitter, Socket, Stem & Ceiling Canopy
    bm_brass = bmesh.new()
    # Bottom decorative brass finial nut so lamp also sits stably at z=0
    add_cyl(bm_brass, (0.0, 0.0, 0.0), (0.0, 0.0, 0.012), 0.026, 0.018, segs=32)
    # Upper stepped brass gallery cup hugging top of globe
    add_lathe(
        bm_brass,
        [
            (0.072, globe_cz + 0.122),
            (0.078, globe_cz + 0.136),
            (0.056, globe_cz + 0.158),
            (0.038, globe_cz + 0.185),
            (0.026, globe_cz + 0.215),
            (0.014, globe_cz + 0.235),
        ],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # Internal socket collar connecting gallery to bulb
    add_cyl(bm_brass, (0.0, 0.0, globe_cz + 0.065), (0.0, 0.0, globe_cz + 0.145), 0.020, 0.022, segs=32)
    # Slender brass downrod stem
    add_cyl(bm_brass, (0.0, 0.0, globe_cz + 0.230), (0.0, 0.0, 0.84), 0.009, 0.009, segs=32)
    # Decorative mid-rod brass ring
    add_torus(bm_brass, (0.0, 0.0, 0.56), 0.015, 0.005, major_segs=32, minor_segs=12)
    # Ceiling canopy rose at top
    add_lathe(
        bm_brass,
        [(0.016, 0.825), (0.028, 0.842), (0.068, 0.865), (0.072, 0.880)],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    link_mesh("c010_pendant_brass", bm_brass, "brushed_brass", uv_scale=2.2, cyl_uv=True)

    ground_scene()


build = build_part
