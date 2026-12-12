"""
c025 — Outdoor Bistro Chalkboard
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix, Vector
from kit.lib.geom import add_box, add_cyl, add_sweep_tube, ground_scene, link_mesh


def inscribe(bm, word, center, height, vertical=False):
    """Set a short line of custom, font-independent lettering on a front face."""
    strokes = {
        "A": "00 26 46 60/14 54",
        "B": "00 06 56 65 64 53 03/53 62 61 50 00",
        "C": "65 56 16 05 01 10 50 61",
        "D": "00 06 46 64 62 40 00",
        "E": "66 06 00 60/03 53",
        "F": "66 06 00/03 53",
        "H": "06 00/66 60/03 63",
        "I": "16 56/36 30/10 50",
        "K": "00 06/66 03 60",
        "L": "06 00 60",
        "O": "10 01 05 16 56 65 61 50 10",
        "R": "00 06 56 65 64 53 03/33 60",
        "S": "65 56 16 05 04 13 53 62 61 50 10 01",
        "Y": "06 33 66/33 30",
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
                        (length + weight * .45, min(.0026, weight), weight),
                        rot_euler=(0, -math.atan2(t - v, s - u), 0),
                        bevel=0)


def cup_sketch(bm, z, size=1.0):
    """A curved demitasse and steam, drawn flat before tilting onto the board."""
    def draw(points, r):
        path = [(x * size, -.0092, z + h * size) for x, h in points]
        add_sweep_tube(bm, path, r * size, segs=8)
    draw([(-.091, .017), (-.084, -.022), (-.060, -.053),
          (-.015, -.065), (.036, -.055), (.062, -.022), (.069, .017)], .0051)
    draw([(-.093, .017), (-.012, .011), (.073, .017)], .0042)
    draw([(.069, .006), (.097, .006), (.104, -.017),
          (.086, -.034), (.060, -.037)], .0043)
    draw([(-.114, -.066), (-.056, -.077), (.032, -.077), (.095, -.066)], .004)
    for x in (-.048, -.012, .024):
        draw([(x, .040), (x + .010, .057), (x - .008, .078), (x, .099)], .0034)


def mount(bm, side, angle, y, z):
    """Map a local chalk drawing onto the correct face of the sloping panel."""
    roll = Matrix.Rotation(angle, 3, "X")
    offset = Vector((0, y, z))
    for vertex in bm.verts:
        u, v, w = vertex.co
        vertex.co = offset + roll @ Vector((-side * u, -side * v, w))


def build_part():
    tilt = math.radians(12.5)
    # 1. Warm Walnut Heavy Double-Sided A-Frame Boards
    bm_wood = bmesh.new()
    for side in (-1.0, 1.0):
        ang = side * tilt
        cy = side * 0.145
        # Side stiles
        for sx in (-0.275, 0.275):
            add_box(bm_wood, (sx, cy, 0.51), (0.052, 0.036, 1.02), rot_euler=(ang, 0.0, 0.0), bevel=0.006)
        # Top & bottom frame rails
        add_box(bm_wood, (0.0, side * 0.045, 0.96), (0.56, 0.036, 0.068), rot_euler=(ang, 0.0, 0.0), bevel=0.006)
        add_box(bm_wood, (0.0, side * 0.228, 0.16), (0.56, 0.036, 0.064), rot_euler=(ang, 0.0, 0.0), bevel=0.006)
    link_mesh("c025_bistro_board_wood", bm_wood, "warm_walnut_wood", uv_scale=1.5)

    # 2. Dual Matte Charcoal Chalkboard Slate Writing Faces
    bm_slate = bmesh.new()
    for side in (-1.0, 1.0):
        ang = side * tilt
        add_box(bm_slate, (0.0, side * 0.134, 0.56), (0.508, 0.018, 0.77), rot_euler=(ang, 0.0, 0.0), bevel=0.002)
    link_mesh("c025_bistro_board_slate", bm_slate, "chalkboard_slate", uv_scale=1.5)

    # 3. Dark Iron Weighted Foot Shoes & Decorative Arched Top Crest Scroll
    bm_iron = bmesh.new()
    for side in (-1.0, 1.0):
        for sx in (-0.275, 0.275):
            add_box(bm_iron, (sx, side * 0.255, 0.035), (0.062, 0.050, 0.070), bevel=0.005)
    # Arched decorative iron header crest on top
    crest_pts = []
    for i in range(15):
        t = i / 14.0
        a = math.pi * (1.0 - t)
        crest_pts.append((0.24 * math.cos(a), 0.0, 0.995 + 0.085 * math.sin(a)))
    add_sweep_tube(bm_iron, crest_pts, 0.009, segs=14)
    add_cyl(bm_iron, (-0.277, 0.0, 0.995), (0.277, 0.0, 0.995), 0.009, 0.009, segs=32)
    link_mesh("c025_bistro_board_iron", bm_iron, "dark_espresso_iron", uv_scale=2.2)

    # 4. Brushed Brass Top Hinges & Side Locking Arms
    bm_brass = bmesh.new()
    for sx in (-0.275, 0.275):
        add_cyl(bm_brass, (sx, 0.0, 0.995), (sx, 0.0, 0.995 + 0.015), 0.018, 0.018, segs=32)
        add_cyl(bm_brass, (sx, -0.19, 0.34), (sx, 0.19, 0.34), 0.006, 0.006, segs=32)
        add_cyl(bm_brass, (sx, -.063, .988), (sx, .063, .988), .012, .012, bevel_caps=.002)
        for y in (-.182, .182):
            add_cyl(bm_brass, (sx - .030, y, .34), (sx + .030, y, .34), .011, .011)
    link_mesh("c025_bistro_board_brass", bm_brass, "brushed_brass", uv_scale=2.8)

    # Separate two-sided artwork so the slate can be relettered.
    words, coffee, pastry = bmesh.new(), bmesh.new(), bmesh.new()
    inscribe(words, "FRESH", (0, -.00908, .244), .070)
    inscribe(words, "BAKED", (0, -.00908, -.139), .067)
    inscribe(words, "DAILY", (0, -.00908, -.256), .043)
    mount(words, -1, -tilt, -.134, .56)
    link_mesh("c025_board_lettering", words, "matte_cream_ceramic", uv_scale=4.2)

    inscribe(coffee, "COFFEE", (0, -.00908, .232), .060)
    inscribe(coffee, "ALL DAY", (0, -.00908, -.220), .046)
    cup_sketch(coffee, -.014, size=1.52)
    # Lay out the artwork in the plane of the slate before mounting.
    back = link_mesh("c025_board_reverse", coffee, "matte_cream_ceramic", uv_scale=4.4)
    back.data.transform(Matrix.Translation((0, .134, .56))
                        @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(math.pi, 4, "Z"))
    back.data.update()

    # Hand-drawn crescent. The two contour strokes sweep around a set
    # of tapered dough rolls and meet near the pointed ends.
    def draw(pts, r=.004):
        path = [(x, -.00918, z) for x, z in pts]
        add_sweep_tube(pastry, path, r, segs=8)

    draw([(-.159, -.036), (-.152, .018), (-.126, .068), (-.080, .104),
          (-.041, .116), (0, .132), (.042, .116), (.083, .106),
          (.126, .068), (.152, .017), (.159, -.036)])
    draw([(-.158, -.036), (-.113, -.017), (-.058, .005), (0, .017),
          (.057, .006), (.112, -.017), (.158, -.036)])
    for side in (-1, 1):
        for x, z, dx, dz in ((.042, .117, .022, .010),
                             (.100, .095, .061, .004), (.135, .052, .099, -.013)):
            draw([(x * side, z), ((x - .025) * side, (z + dz) * .51), (dx * side, dz)])
        draw([(.124 * side, -.256), (.189 * side, -.256)], .0031)
        for j in range(3):
            draw([((.143 + .019 * j) * side, .113 - .036 * j),
                  ((.162 + .022 * j) * side, .137 - .043 * j)], .0031)
    mount(pastry, -1, -tilt, -.134, .56)
    link_mesh("c025_board_croissant", pastry, "baked_pastry_crust", uv_scale=3.6)

    ground_scene()


build = build_part
