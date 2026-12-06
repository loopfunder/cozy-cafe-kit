"""
c023 — Checkered Floor Tile Slab
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import bmesh
from kit.lib.geom import add_box, ground_scene, link_mesh


def build_part():
    slab = 1.80
    n = 6
    tile = slab / n
    grout = 0.006

    # 1. Grout Sub-Base Slab (z = 0.0 .. 0.022)
    bm_base = bmesh.new()
    add_box(bm_base, (0.0, 0.0, 0.011), (slab, slab, 0.022), bevel=0.002)
    link_mesh("c023_floor_subbase", bm_base, "warm_walnut_wood", uv_scale=0.8)

    # 2. Cream Honed Marble Checker Tiles
    bm_light = bmesh.new()
    # 3. Charcoal Slate Checker Tiles
    bm_dark = bmesh.new()
    for ix in range(n):
        for iy in range(n):
            cx = -slab * 0.5 + (ix + 0.5) * tile
            cy = -slab * 0.5 + (iy + 0.5) * tile
            target = bm_light if (ix + iy) % 2 == 0 else bm_dark
            add_box(target, (cx, cy, 0.030), (tile - grout, tile - grout, 0.018), bevel=0.004)
    link_mesh("c023_floor_tiles_marble", bm_light, "marble_countertop", uv_scale=1.1)
    link_mesh("c023_floor_tiles_slate", bm_dark, "chalkboard_slate", uv_scale=1.1)

    ground_scene()


build = build_part
