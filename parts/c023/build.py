"""
c023 — Checkered Floor Tile Slab
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, ground_scene, link_mesh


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
            add_box(target, (cx, cy, 0.030), (tile - grout, tile - grout, 0.018), bevel=0.0027)
    marble = link_mesh("c023_floor_tiles_marble", bm_light, "marble_countertop", uv_scale=1.1)
    # Bookmatch the veining on adjacent cream tiles. Keep the orientation
    # consistent across all the bevel faces of an individual piece.
    data = marble.data
    for polygon in data.polygons:
        for loop in polygon.loop_indices:
            p = data.vertices[data.loops[loop].vertex_index].co
            ix, iy = int((p.x + .9) / tile), int((p.y + .9) / tile)
            uv = data.uv_layers.active.data[loop].uv
            uv.x = (-1 if ix % 2 else 1) * uv.x + .16 * ix
            uv.y += .12 * iy
    data.update()
    link_mesh("c023_floor_tiles_slate", bm_dark, "chalkboard_slate", uv_scale=1.1)

    # Keep the 1.8 m module and its grout joints clear. Every inlay
    # terminates on one tile, so adjacent slabs can still meet flush.
    border, inlay, centers = bmesh.new(), bmesh.new(), bmesh.new()
    for i in range(6):
        t = (i - 2.5) * tile
        for side in (-1, 1):
            for radius, width in ((.858, .009), (.832, .004)):
                # Leave a small shadow gap at each corner joint.
                half = .139
                low = max(-radius + width / 2, t - half)
                high = min(radius - width / 2, t + half)
                pos, length = (low + high) / 2, high - low
                add_box(border, (pos, radius * side, .03882), (length, width, .00109),
                        bevel=.00031, bevel_segs=1)
                add_box(border, (radius * side, pos, .03882), (width, length, .00109),
                        bevel=.00031, bevel_segs=1)

    # Each corner tile carries a small floral compass rose. The brass
    # points and green lozenges sit level with one another in the stone.
    for sx in (-.720, .720):
        for sy in (-.720, .720):
            add_cyl(centers, (sx, sy, .0382), (sx, sy, .03953), .019)
            add_cyl(inlay, (sx, sy, .0386), (sx, sy, .03968), .008)
            for k in range(8):
                a = k * math.pi / 4
                petals = inlay if k % 2 == 0 else centers
                end = .097 if k % 2 == 0 else .071
                c, s = math.cos(a), math.sin(a)
                shape = ((.022, 0), (.050, -.013), (end, 0), (.050, .013))
                rows = [[petals.verts.new((sx + c * r - s * w, sy + s * r + c * w, z))
                         for r, w in shape] for z in (.03850, .03943)]
                petals.faces.new(list(reversed(rows[0])))
                petals.faces.new(rows[1])
                for j in range(4):
                    petals.faces.new((rows[0][j - 1], rows[0][j], rows[1][j], rows[1][j - 1]))

    # The diagonals continue as small brass corner keys at interior joints.
    for ix in range(1, n):
        for iy in range(1, n):
            cx, cy = (ix - 3) * tile, (iy - 3) * tile
            for sx in (-1, 1):
                for sy in (-1, 1):
                    add_box(inlay, (cx + .022 * sx, cy + .022 * sy, .03884),
                            (.012, .012, .00105), rot_euler=(0, 0, math.pi / 4),
                            bevel=.0003, bevel_segs=1)
    link_mesh("c023_floor_border", border, "brushed_brass", uv_scale=2.4)
    link_mesh("c023_corner_inlay", inlay, "brushed_brass", uv_scale=1.8)
    link_mesh("c023_flower_centers", centers, "sage_glazed_ceramic", uv_scale=1.6)

    ground_scene()


build = build_part
