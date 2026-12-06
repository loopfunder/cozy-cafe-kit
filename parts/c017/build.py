"""
c017 — Wooden Bookshelf Wall Unit
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, ground_scene, link_mesh


def build_part():
    w, d, h = 1.22, 0.35, 1.94

    # 1. Warm Walnut Carcass, Lower Cabinet, Shelves & Crown Cornice
    bm_wood = bmesh.new()
    # Base plinth + lower credenza body
    add_box(bm_wood, (0.0, 0.0, 0.04), (w - 0.04, d - 0.03, 0.08), bevel=0.005)
    add_box(bm_wood, (0.0, 0.01, 0.32), (w, d, 0.48), bevel=0.007)
    # Recessed lower cabinet doors (left and right)
    for sx in (-0.29, 0.29):
        add_box(bm_wood, (sx, -d * 0.5 - 0.008, 0.32), (0.54, 0.020, 0.42), bevel=0.004)
    # Full vertical side panels and solid back panel
    for sx in (-w * 0.5 + 0.018, w * 0.5 - 0.018):
        add_box(bm_wood, (sx, 0.0, 1.22), (0.036, d - 0.02, 1.38), bevel=0.005)
    add_box(bm_wood, (0.0, d * 0.5 - 0.012, 1.22), (w - 0.04, 0.022, 1.38), bevel=0.003)
    # 4 open shelves + overhanging top crown cornice
    shelf_zs = (0.57, 0.90, 1.23, 1.56, 1.90)
    for sz in shelf_zs:
        add_box(bm_wood, (0.0, 0.0, sz), (w - 0.04, d - 0.03, 0.028), bevel=0.004)
    add_box(bm_wood, (0.0, -0.01, h - 0.015), (w + 0.06, d + 0.04, 0.038), bevel=0.006)
    link_mesh("c017_bookshelf_walnut", bm_wood, "warm_walnut_wood", uv_scale=0.9)

    # 2. Brushed Brass Door Pulls & Shelf Label Plates
    bm_brass = bmesh.new()
    for sx in (-0.055, 0.055):
        add_cyl(bm_brass, (sx, -d * 0.5 - 0.032, 0.28), (sx, -d * 0.5 - 0.032, 0.38), 0.007, 0.007, segs=32)
        for sz in (0.28, 0.38):
            add_cyl(bm_brass, (sx, -d * 0.5 - 0.016, sz), (sx, -d * 0.5 - 0.032, sz), 0.005, 0.005, segs=32)
    link_mesh("c017_bookshelf_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 3. Stocked Books (Aged Oak & Leather Covers)
    bm_books_a = bmesh.new()
    # Shelf 1 (z = 0.584): row of standing books on left
    bx = -0.52
    for bw, bh in [(0.038, 0.24), (0.032, 0.22), (0.044, 0.26), (0.034, 0.23), (0.040, 0.25), (0.036, 0.21)]:
        add_box(bm_books_a, (bx + bw * 0.5, 0.01, 0.584 + bh * 0.5), (bw - 0.003, 0.20, bh), bevel=0.003)
        bx += bw
    # Leaning book on shelf 1
    add_box(bm_books_a, (bx + 0.055, 0.01, 0.584 + 0.105), (0.036, 0.19, 0.22), rot_euler=(0.0, math.radians(-22.0), 0.0), bevel=0.003)
    # Shelf 3 (z = 1.244): horizontal book stack + vertical row
    add_box(bm_books_a, (-0.36, 0.0, 1.244 + 0.018), (0.24, 0.19, 0.036), bevel=0.003)
    add_box(bm_books_a, (-0.35, 0.0, 1.244 + 0.052), (0.21, 0.17, 0.032), bevel=0.003)
    bx = 0.14
    for bw, bh in [(0.040, 0.25), (0.034, 0.23), (0.046, 0.26), (0.038, 0.22), (0.036, 0.24)]:
        add_box(bm_books_a, (bx + bw * 0.5, 0.01, 1.244 + bh * 0.5), (bw - 0.003, 0.20, bh), bevel=0.003)
        bx += bw
    link_mesh("c017_bookshelf_books_leather", bm_books_a, "espresso_leather", uv_scale=2.2)

    # 4. Ceramic Coffee Canisters & Terracotta Accents on Shelves 2 & 4
    bm_cer = bmesh.new()
    # Shelf 2 (z = 0.914): 3 stoneware coffee canisters
    for cx, ch in ((-0.38, 0.17), (-0.21, 0.21), (-0.04, 0.15)):
        add_cyl(bm_cer, (cx, 0.0, 0.914), (cx, 0.0, 0.914 + ch), 0.062, 0.062, segs=32, bevel_caps=0.006)
    # Shelf 4 (z = 1.574): ceramic bowls & jugs
    for cx in (-0.32, 0.0, 0.32):
        add_cyl(bm_cer, (cx, 0.0, 1.574), (cx, 0.0, 1.574 + 0.18), 0.058, 0.044, segs=32, bevel_caps=0.006)
    link_mesh("c017_bookshelf_ceramics", bm_cer, "matte_cream_ceramic", uv_scale=2.4, cyl_uv=True)

    # 5. Sage-Glazed Accent Books & Coffee Bags
    bm_sage = bmesh.new()
    for bx in (0.16, 0.30, 0.44):
        add_box(bm_sage, (bx, 0.0, 0.914 + 0.115), (0.10, 0.075, 0.23), bevel=0.012)
    link_mesh("c017_bookshelf_coffee_bags", bm_sage, "sage_glazed_ceramic", uv_scale=2.2)

    ground_scene()


build = build_part
