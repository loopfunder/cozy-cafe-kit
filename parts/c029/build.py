"""
c029 — Coffee Bean Burlap Sack
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_torus, ground_scene, link_mesh


def build_part():
    # 1. Sculpted Plump Slumped Burlap Jute Sack with Rolled Cuff Collar
    bm_sack = bmesh.new()
    add_lathe(
        bm_sack,
        [
            (0.165, 0.0),
            (0.215, 0.045),
            (0.232, 0.140),
            (0.222, 0.270),
            (0.198, 0.385),
            (0.188, 0.440),
            (0.218, 0.452),
            (0.226, 0.488),
            (0.210, 0.515),
            (0.184, 0.512),
            (0.174, 0.460),
            (0.168, 0.390),
        ],
        center=(0.0, 0.0, 0.0),
        segs=44,
    )
    # Soft organic corner ears at sack bottom
    for sx in (-1.0, 1.0):
        add_sphere(bm_sack, (sx * 0.212, 0.0, 0.055), 0.052, scale=(1.1, 0.85, 0.9), segs=32, rings=14)
    link_mesh("c029_sack_burlap", bm_sack, "burlap_jute", uv_scale=1.6, cyl_uv=True)

    # 2. Woven Linen Twine Rope Collar Tied Below Rolled Cuff
    bm_rope = bmesh.new()
    add_torus(bm_rope, (0.0, 0.0, 0.425), 0.196, 0.011, major_segs=36, minor_segs=14)
    add_torus(bm_rope, (0.0, 0.0, 0.412), 0.198, 0.010, major_segs=36, minor_segs=14)
    link_mesh("c029_sack_twine", bm_rope, "woven_linen", uv_scale=3.0)

    # 3. Overflowing Mound of Sculpted Dark Roasted Coffee Beans
    bm_beans = bmesh.new()
    add_sphere(bm_beans, (0.0, 0.0, 0.465), 0.176, scale=(1.0, 1.0, 0.52), segs=36, rings=16)
    for ring_r, count, z_off in [(0.04, 5, 0.545), (0.095, 11, 0.528), (0.145, 16, 0.502)]:
        for i in range(count):
            a = (2.0 * math.pi * i) / count + ring_r * 3.0
            add_sphere(
                bm_beans,
                (ring_r * math.cos(a), ring_r * math.sin(a), z_off + (i % 2) * 0.008),
                0.016,
                scale=(1.25, 0.82, 0.68),
                segs=32,
                rings=10,
            )
    link_mesh("c029_sack_coffee_beans", bm_beans, "warm_walnut_wood", uv_scale=3.2)

    # 4. Aged Oak Wooden Coffee Scoop Tucked Into the Bean Mound
    bm_scoop = bmesh.new()
    add_cyl(bm_scoop, (0.04, -0.02, 0.51), (0.13, -0.08, 0.60), 0.011, 0.013, segs=32, bevel_caps=0.003)
    add_cyl(bm_scoop, (-0.02, 0.02, 0.47), (0.05, -0.025, 0.52), 0.032, 0.028, segs=32, bevel_caps=0.005)
    link_mesh("c029_sack_scoop", bm_scoop, "aged_oak_wood", uv_scale=3.0)

    ground_scene()


build = build_part
