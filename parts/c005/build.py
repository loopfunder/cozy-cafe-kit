"""
c005 — Chalkboard Menu Easel
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix, Vector
from kit.lib.geom import add_box, add_cyl, add_sweep_tube, ground_scene, link_mesh


def inscribe(bm, word, center, height, vertical=False):
    """Set a short line of custom, font-independent lettering on a front face."""
    strokes = {
        "3": "05 16 56 65 64 53 23/53 62 61 50 10 01",
        "4": "50 56 02 62",
        "5": "66 06 03 53 62 61 50 00",
        "A": "00 26 46 60/14 54",
        "C": "65 56 16 05 01 10 50 61",
        "E": "66 06 00 60/03 53",
        "H": "06 00/66 60/03 63",
        "L": "06 00 60",
        "M": "00 06 33 66 60",
        "N": "00 06 60 66",
        "O": "10 01 05 16 56 65 61 50 10",
        "P": "00 06 56 65 64 53 03",
        "R": "00 06 56 65 64 53 03/33 60",
        "S": "65 56 16 05 04 13 53 62 61 50 10 01",
        "T": "06 66/36 30",
        "U": "06 01 10 50 61 66",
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
    tilt = math.radians(11.0)
    # 1. Aged Oak A-Frame Legs, Frame Rails & Chalk Ledge
    bm_oak = bmesh.new()
    # Front pair of slanted stiles (grounded at z=0, y=-0.24 -> top at z=1.18, y=-0.02)
    for sx in (-0.28, 0.28):
        add_cyl(bm_oak, (sx, -0.24, 0.0), (sx, -0.02, 1.18), 0.022, 0.022, segs=32)
        # Rear A-frame kickstand legs
        add_cyl(bm_oak, (sx, 0.25, 0.0), (sx, 0.02, 1.15), 0.020, 0.020, segs=32)
    # Top and bottom crossbars on front frame
    add_box(bm_oak, (0.0, -0.04, 1.09), (0.60, 0.036, 0.052), rot_euler=(-tilt, 0.0, 0.0), bevel=0.005)
    add_box(bm_oak, (0.0, -0.185, 0.31), (0.60, 0.036, 0.052), rot_euler=(-tilt, 0.0, 0.0), bevel=0.005)
    # Rear stabilizer crossbar
    add_box(bm_oak, (0.0, 0.16, 0.42), (0.56, 0.028, 0.036), rot_euler=(tilt, 0.0, 0.0), bevel=0.004)
    # Protruding chalk tray ledge on front
    add_box(bm_oak, (0.0, -0.228, 0.305), (0.58, 0.068, 0.022), rot_euler=(-tilt, 0.0, 0.0), bevel=0.004)
    # Small wooden chalk eraser resting on ledge
    add_box(bm_oak, (0.16, -0.236, 0.326), (0.085, 0.034, 0.026), rot_euler=(-tilt, 0.0, 0.0), bevel=0.004)
    link_mesh("c005_easel_oak", bm_oak, "aged_oak_wood", uv_scale=1.6)

    # 2. Charcoal Chalkboard Slate Panel (Front & Back Backing)
    bm_slate = bmesh.new()
    add_box(bm_slate, (0.0, -0.112, 0.70), (0.54, 0.018, 0.76), rot_euler=(-tilt, 0.0, 0.0), bevel=0.002)
    link_mesh("c005_easel_slate", bm_slate, "chalkboard_slate", uv_scale=1.4)

    # 3. Brushed Brass Top Hinges & Side Stay Struts
    bm_brass = bmesh.new()
    for sx in (-0.28, 0.28):
        add_box(bm_brass, (sx, 0.0, 1.155), (0.032, 0.052, 0.028), bevel=0.003)
        add_cyl(bm_brass, (sx, -0.16, 0.42), (sx, 0.16, 0.42), 0.005, 0.005, segs=32)
    link_mesh("c005_easel_brass", bm_brass, "brushed_brass", uv_scale=2.4)

    # 4. White Chalk Sticks on Tray & Minimalist Chalk Header Lines
    bm_chalk = bmesh.new()
    add_cyl(bm_chalk, (-0.18, -0.238, 0.320), (-0.11, -0.238, 0.320), 0.006, 0.006, segs=32)
    add_cyl(bm_chalk, (-0.09, -0.240, 0.320), (-0.03, -0.236, 0.320), 0.006, 0.006, segs=32)
    link_mesh("c005_easel_chalk", bm_chalk, "matte_cream_ceramic", uv_scale=4.0)

    words, prices, sketch = bmesh.new(), bmesh.new(), bmesh.new()
    inscribe(words, "MENU", (0, -.00914, .270), .065)
    cup_sketch(sketch, .079)
    for i, (word, price) in enumerate((("ESPRESSO", "3"), ("LATTE", "4"),
                                       ("MOCHA", "5"), ("TEA", "3"))):
        z = -.052 - .069 * i
        h = .0365
        x = -.197 + (len(word) - 1) * .465 * h
        inscribe(words, word, (x, -.00916, z), h)
        inscribe(prices, price, (.19, -.00916, z), .040)
        for j in range(4):
            add_box(words, (.088 + j * .018, -.0091, z - .012),
                    (.005, .0011, .005), bevel=0)
    for side in (-1, 1):
        add_box(prices, (.182 * side, -.009, .270), (.022, .0013, .022),
                rot_euler=(0, math.pi / 4, 0), bevel=0)
        for j in range(3):
            add_box(sketch, (.168 * side, -.009, .072 + j * .020),
                    (.060 - .011 * j, .0014, .004),
                    rot_euler=(0, side * (.23 - j * .23), 0), bevel=0)
    for z in (-.309, .204):
        add_box(prices, (0, -.0092, z), (.423, .0014, .0047), bevel=0)
    for surface in (words, prices, sketch):
        mount(surface, -1, -tilt, -.112, .70)
    link_mesh("c005_menu_lettering", words, "matte_cream_ceramic", uv_scale=4.4)
    link_mesh("c005_menu_prices", prices, "sage_glazed_ceramic", uv_scale=4.8)
    link_mesh("c005_chalk_cup", sketch, "matte_cream_ceramic", uv_scale=4.6)

    # Twin hinge pins and working brass catches.
    catches = bmesh.new()
    for x in (-.28, .28):
        for y, z in ((-.158, .42), (.161, .42), (0, 1.15)):
            add_cyl(catches, (x - .024, y, z), (x + .024, y, z), .010, .010,
                    bevel_caps=.0015)
        add_box(catches, (x, -.001, 1.121), (.027, .062, .008), bevel=.002)
    link_mesh("c005_hinge_pins", catches, "brushed_brass", uv_scale=3.8)

    # A second drawing on the back of the slate faces departing guests.
    reverse = bmesh.new()
    inscribe(reverse, "OPEN", (0, -.0091, .181), .073)
    cup_sketch(reverse, -.064, 1.65)
    for side in (-1, 1):
        for j in range(3):
            add_box(reverse, (side * (.186 + .008 * j), -.0091, .181 + .022 * (j - 1)),
                    (.042, .0014, .005), rot_euler=(0, side * .28 * (1 - j), 0), bevel=0)
    mount(reverse, 1, -tilt, -.112, .70)
    link_mesh("c005_reverse_chalk", reverse, "matte_cream_ceramic", uv_scale=3.4)

    ground_scene()


build = build_part
