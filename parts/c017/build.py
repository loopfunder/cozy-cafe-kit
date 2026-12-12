"""
c017 — Wooden Bookshelf Wall Unit
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, ground_scene, link_mesh


def inscribe(bm, word, center, height, vertical=False):
    """Set a short line of custom, font-independent lettering on a front face."""
    strokes = {
        "A": "00 26 46 60/14 54",
        "B": "00 06 56 65 64 53 03/53 62 61 50 00",
        "C": "65 56 16 05 01 10 50 61",
        "E": "66 06 00 60/03 53",
        "F": "66 06 00/03 53",
        "K": "00 06/66 03 60",
        "L": "06 00 60",
        "M": "00 06 33 66 60",
        "N": "00 06 60 66",
        "R": "00 06 56 65 64 53 03/33 60",
        "T": "06 66/36 30",
        "W": "06 10 33 50 66",
    }
    x, y, z = center
    weight = height * .126
    pitch = height * .93
    for i, letter in enumerate(word):
        if letter == " ":
            continue
        bias = pitch * (i - (len(word) - 1) / 2)
        for stroke in strokes[letter].split("/"):
            points = []
            for pair in stroke.split():
                u = (int(pair[0]) - 3) * height * .108 + bias
                v = (int(pair[1]) - 3) * height / 6
                points.append((-v, u) if vertical else (u, v))
            for (u, v), (s, t) in zip(points, points[1:]):
                length = math.hypot(s - u, t - v)
                add_box(bm, (x + (u + s) / 2, y, z + (v + t) / 2),
                        (length + weight * .45, min(.0014, weight), weight),
                        rot_euler=(0, -math.atan2(t - v, s - u), 0), bevel=0)


def build_part():
    w, d, h = 1.22, 0.35, 1.94

    # 1. Warm Walnut Carcass, Lower Cabinet, Shelves & Crown Cornice
    bm_wood = bmesh.new()
    # Base plinth + lower credenza body
    add_box(bm_wood, (0.0, 0.0, 0.04), (w - 0.04, d - 0.03, 0.08), bevel=0.005)
    add_box(bm_wood, (0.0, 0.01, 0.32), (w, d, 0.48), bevel=0.007)
    # Recessed lower cabinet doors (left and right)
    for sx in (-0.29, 0.29):
        add_box(bm_wood, (sx, -d * 0.5 - 0.003, 0.32), (0.54, 0.030, 0.42), bevel=0.004)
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

    # Leather spines, visible page blocks and gilt-ruled titles. Small
    # differences in height and binding keep the sets legible from the room.
    bm_books_a, pages, title, bindings = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    for start, z, series in (
        (-.520, .584, (("BEAN", .038, .24), ("TEA", .032, .22), ("BREW", .044, .26),
                       ("CAFE", .034, .23), ("BAKE", .040, .25), ("MALT", .036, .21))),
        (.140, 1.244, (("BEAN", .040, .25), ("CAFE", .034, .23), ("TEA", .046, .26),
                       ("BREW", .038, .22), ("BAKE", .036, .24))),
    ):
        bx = start
        for i, (text, width, height) in enumerate(series):
            x = bx + width * .5
            covers = bm_books_a if i % 3 else bindings
            add_box(covers, (x, -.087, z + height / 2), (width - .002, .010, height),
                    bevel=.002, bevel_segs=1)
            for side in (-1, 1):
                add_box(covers, (x + side * (width / 2 - .003), .012, z + height / 2),
                        (.003, .190, height), bevel=0)
            add_box(pages, (x, .010, z + height / 2),
                    (width - .008, .188, height - .007), bevel=0)
            inscribe(title, text, (x, -.09206, z + height * .607), .016, vertical=True)
            for h in (.034, height - .030):
                add_box(title, (x, -.0922, z + h), (width - .006, .001, .004), bevel=0)
            bx += width
    # Leaning volume and shelf-three stack.
    add_box(bm_books_a, (-.239, .01, .688), (.036, .19, .22),
            rot_euler=(0, math.radians(-22), 0), bevel=.003)
    for x, y, z, width, thickness in ((-.36, -.095, 1.262, .24, .036), (-.35, -.085, 1.296, .21, .032)):
        add_box(bm_books_a, (x, 0, z), (width, -2 * y, thickness), bevel=.003)
        add_box(pages, (x, y, z), (width - .014, .003, thickness - .009), bevel=.0007)
    link_mesh("c017_bookshelf_books_leather", bm_books_a, "espresso_leather", uv_scale=2.2)
    link_mesh("c017_book_titles", title, "brushed_brass", uv_scale=3.4)
    link_mesh("c017_page_blocks", pages, "matte_cream_ceramic", uv_scale=2.6)
    link_mesh("c017_cloth_bindings", bindings, "sage_glazed_ceramic", uv_scale=2.7)

    # 4. Ceramic Coffee Canisters & Terracotta Accents on Shelves 2 & 4
    bm_cer = bmesh.new()
    # Shelf 2 (z = 0.914): 3 stoneware coffee canisters
    for cx, ch in ((-0.38, 0.17), (-0.21, 0.21), (-0.04, 0.15)):
        add_cyl(bm_cer, (cx, 0.0, 0.914), (cx, 0.0, 0.914 + ch), 0.062, 0.062, segs=32, bevel_caps=0.006)
    # Pitchers with real openings and pulled handles.
    for cx, size in ((-.32, .89), (0, 1.16), (.32, 1.0)):
        profile = [(.047, 0), (.058, .009), (.061, .071), (.041, .137),
                   (.042, .176), (.048, .184), (.044, .188), (.036, .176),
                   (.034, .136), (.054, .071), (.048, .013)]
        add_lathe(bm_cer, [(r, z * size) for r, z in profile], center=(cx, 0, 1.574))
        add_sweep_tube(bm_cer, [(cx + r, 0, 1.574 + z * size) for r, z in
                               ((.04, .16), (.083, .14), (.089, .089), (.056, .063))], .007, segs=9)
    # A nested stack of breakfast bowls sits at the right of the books.
    for j in range(4):
        add_lathe(bm_cer, [(.052, 0), (.076, .011), (.106, .053), (.110, .071),
                           (.105, .072), (.098, .055), (.070, .018), (.05, .010)],
                  center=(.31, -.028, .584 + j * .017), segs=32)
    link_mesh("c017_bookshelf_ceramics", bm_cer, "matte_cream_ceramic", uv_scale=2.4)

    # 5. Sage-Glazed Accent Books & Coffee Bags
    bm_sage = bmesh.new()
    for bx in (0.16, 0.30, 0.44):
        add_box(bm_sage, (bx, 0.0, 0.914 + 0.115), (0.10, 0.075, 0.23), bevel=0.012)
    link_mesh("c017_bookshelf_coffee_bags", bm_sage, "sage_glazed_ceramic", uv_scale=2.2)

    # Button lids on the canisters and a folded clip on each coffee bag.
    lids, fittings = bmesh.new(), bmesh.new()
    for cx, ch in ((-.38, .17), (-.21, .21), (-.04, .15)):
        z = .914 + ch
        add_lathe(lids, [(.062, z - .004), (.064, z), (.064, z + .009), (.056, z + .013)],
                  center=(cx, 0, 0), segs=32)
        add_cyl(fittings, (cx, 0, z + .010), (cx, 0, z + .028), .011, .016)
    for x in (.16, .30, .44):
        add_box(lids, (x, 0, 1.144), (.095, .024, .013), bevel=.003)
        add_box(fittings, (x, -.038, 1.05), (.043, .003, .043),
                rot_euler=(0, math.pi / 4, 0), bevel=.0008)
    # Two brass straps, a slim cornice reveal and shallow door trim.
    for z in (.57, .90, 1.23, 1.56):
        add_box(fittings, (0, -.160, z), (1.152, .006, .005), bevel=.001)
    for side in (-1, 1):
        for z in (.16, .477):
            add_box(fittings, (side * .551, -.194, z), (.068, .007, .019), bevel=.002)
            add_box(lids, (side * .29, -.194, z), (.409, .010, .011), bevel=.002)
    add_box(fittings, (0, -.181, 1.909), (1.222, .024, .011), bevel=.002)
    for dx in (-.515, -.090, .090, .515):
        add_box(fittings, (dx, -.194, .32), (.004, .004, .34), bevel=.001)
    for x in (-.38, -.21, -.04):
        add_box(fittings, (x, -.062, .988), (.046, .007, .026), bevel=.002)
    link_mesh("c017_canister_lids", lids, "warm_walnut_wood", uv_scale=2.0)
    link_mesh("c017_brass_hardware", fittings, "brushed_brass", uv_scale=2.5)

    ground_scene()


build = build_part
