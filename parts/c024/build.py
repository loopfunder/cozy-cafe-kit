"""
c024 — Wainscoting Wall Panel
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_box, ground_scene, link_mesh


def build_part():
    w, h = 1.60, 2.75

    # 1. Matte Cream Upper Plaster Wall Backing (z = 0.0 .. 2.75)
    bm_wall = bmesh.new()
    add_box(bm_wall, (0.0, 0.025, h * 0.5), (w, 0.09, h), bevel=0.004)
    link_mesh("c024_wall_plaster", bm_wall, "matte_cream_ceramic", uv_scale=0.7)

    # 2. Aged Oak Lower Wainscoting Dado Panels (z = 0.14 .. 1.04)
    bm_oak = bmesh.new()
    add_box(bm_oak, (0.0, -0.026, 0.59), (w, 0.020, 0.90), bevel=0.003)
    # 3 recessed vertical shadow-box wainscoting frames
    for px in (-0.50, 0.0, 0.50):
        add_box(bm_oak, (px, -0.040, 0.59), (0.42, 0.016, 0.68), bevel=0.006)
        add_box(bm_oak, (px, -0.048, 0.59), (0.34, 0.012, 0.58), bevel=0.005)
    link_mesh("c024_wall_wainscot_oak", bm_oak, "aged_oak_wood", uv_scale=1.0)

    # 3. Warm Walnut Baseboard, Molded Chair Rail & Top Crown Cornice
    bm_walnut = bmesh.new()
    # Baseboard plinth grounded at z=0
    add_box(bm_walnut, (0.0, -0.036, 0.075), (w, 0.042, 0.15), bevel=0.006)
    # Chair rail ledge at z = 1.06
    add_box(bm_walnut, (0.0, -0.044, 1.06), (w, 0.056, 0.055), bevel=0.007)
    # Top crown molding cornice
    add_box(bm_walnut, (0.0, -0.048, h - 0.045), (w, 0.075, 0.090), bevel=0.010)
    # Decorative vertical pilaster divider trims
    for px in (-0.77, -0.25, 0.25, 0.77):
        add_box(bm_walnut, (px, -0.038, 0.59), (0.052, 0.022, 0.88), bevel=0.004)
    link_mesh("c024_wall_trim_walnut", bm_walnut, "warm_walnut_wood", uv_scale=1.0)

    # 4. Brushed Brass Picture Rail Accent Strip
    bm_brass = bmesh.new()
    add_box(bm_brass, (0.0, -0.024, 2.38), (w, 0.014, 0.016), bevel=0.003)
    link_mesh("c024_wall_brass_rail", bm_brass, "brushed_brass", uv_scale=2.0)

    ground_scene()


build = build_part
