"""
c016 — Vintage Brass Cash Register
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, ground_scene, link_mesh


def numeral(bm, digit, center, height, plane="front", ink=.0009):
    """Small straight-sided figures engraved in a sign, dial or keycap."""
    strokes = ("abcdef", "bc", "abged", "abcgd", "fgbc", "afgcd", "afgcde", "abc", "abcdefg", "abcfgd")
    segments = {
        "a": (0, .5, 1), "g": (0, 0, 1), "d": (0, -.5, 1),
        "f": (-.29, .25, 0), "b": (.29, .25, 0),
        "e": (-.29, -.25, 0), "c": (.29, -.25, 0),
    }
    x, y, z = center
    for code in strokes[digit]:
        u, v, horizontal = segments[code]
        width = height * (.56 if horizontal else .125)
        length = height * (.12 if horizontal else .47)
        if plane == "top":
            point, dims = (x + u * height, y + v * height, z), (width, length, ink)
        else:
            dx = u * height * (-1 if plane == "back" else 1)
            point, dims = (x + dx, y, z + v * height), (width, ink, length)
        add_box(bm, point, dims, bevel=0)


def build_part():
    # 1. Warm Walnut Cash Drawer Plinth & Crank Grip
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.050), (0.41, 0.37, 0.10), bevel=0.008)
    # Recessed drawer front face
    add_box(bm_wood, (0.0, -0.184, 0.048), (0.35, 0.016, 0.072), bevel=0.004)
    # Side wooden crank handle grip
    add_cyl(bm_wood, (0.237, 0.04, 0.305), (0.315, 0.04, 0.305), 0.013, 0.015, segs=32, bevel_caps=0.004)
    link_mesh("c016_register_walnut", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Stepped Brushed Brass Register Body, Marquee Hood, Drawer Pull & Crank Arm
    bm_brass = bmesh.new()
    # Lower body over drawer
    add_box(bm_brass, (0.0, 0.02, 0.147), (0.36, 0.31, 0.096), bevel=0.010)
    add_box(bm_brass, (0, .087, .210), (.350, .155, .047), bevel=.005)
    # Sloped key-bank housing
    add_box(bm_brass, (0.0, -0.05, 0.210), (0.33, 0.20, 0.085), rot_euler=(math.radians(32.0), 0.0, 0.0), bevel=0.008)
    # Upper register turret & top display marquee frame
    add_box(bm_brass, (0.0, 0.075, 0.300), (0.34, 0.17, 0.145), bevel=0.010)
    add_box(bm_brass, (0.0, 0.075, 0.395), (0.28, 0.11, 0.072), bevel=0.008)
    # Crown crest pediment
    add_cyl(bm_brass, (-0.11, 0.075, 0.432), (0.11, 0.075, 0.432), 0.012, 0.012, segs=32)
    add_sphere(bm_brass, (0.0, 0.075, 0.440), 0.020, segs=32, rings=14)
    # Drawer pull handle + keyhole escutcheon
    add_cyl(bm_brass, (-0.055, -0.204, 0.048), (0.055, -0.204, 0.048), 0.007, 0.007, segs=32)
    for sx in (-0.055, 0.055):
        add_cyl(bm_brass, (sx, -0.186, 0.048), (sx, -0.204, 0.048), 0.006, 0.006, segs=32)
    # Side brass crank hub & arm
    add_cyl(bm_brass, (0.146, 0.04, 0.220), (0.232, 0.04, 0.220), 0.022, 0.018, segs=32)
    add_box(bm_brass, (0.232, 0.04, 0.262), (0.016, 0.022, 0.105), bevel=0.004)
    link_mesh("c016_register_brass", bm_brass, "brushed_brass", uv_scale=2.2)

    # 3. Tiered Matte Cream Ceramic Amount Keys & Price Flag Tabs
    bm_keys = bmesh.new()
    for row in range(3):
        ry = -0.125 + row * 0.044
        rz = 0.232 + row * 0.028
        for col in range(5):
            rx = -0.112 + col * 0.056
            add_cyl(bm_keys, (rx, ry, rz - 0.034), (rx, ry, rz), 0.0045, 0.0045, segs=32)
            add_cyl(bm_keys, (rx, ry, rz), (rx, ry, rz + 0.009), 0.014, 0.014, segs=32, bevel_caps=0.002)

    # Glazed price flags face both the customer and the operator. The
    # numeral order and the segments themselves are mirrored independently.
    flags, figures, glass = bmesh.new(), bmesh.new(), bmesh.new()
    for side in (-1, 1):
        add_box(flags, (0, .075 + side * .059, .395), (.237, .012, .053), bevel=.002)
        for i, digit in enumerate((1, 2, 7, 5)):
            x = -side * (.050 * i - .075)
            add_box(bm_keys, (x, .075 + side * .066, .395), (.036, .004, .042), bevel=.001)
            numeral(figures, digit, (x, .075 + side * .0682, .395), .028,
                    plane="front" if side < 0 else "back")
        add_box(bm_keys, (0, .075 + side * .0666, .379), (.006, .004, .006), bevel=.001)
        add_box(glass, (0, .075 + side * .070, .395), (.229, .0045, .050), bevel=.001)
    link_mesh("c016_register_keys", bm_keys, "matte_cream_ceramic", uv_scale=4.0)
    link_mesh("c016_register_glass", glass, "clear_cafe_glass", uv_scale=2.0)
    link_mesh("c016_flag_carriers", flags, "dark_espresso_iron", uv_scale=2.2)
    link_mesh("c016_till_numerals", figures, "dark_espresso_iron", uv_scale=3.2)

    # Readable ceramic keycaps and horizontal stops at the key bank.
    legends, panel, ornament = bmesh.new(), bmesh.new(), bmesh.new()
    for row in range(3):
        y, z = -.125 + .044 * row, .241 + .028 * row
        for col in range(5):
            x = -.112 + col * .056
            h = (.0135, .011, .0082)[row]
            for j in range(row + 1):
                digit = col + 1 if j == 0 else 0
                numeral(legends, digit, (x + (j - row / 2) * h * .89, y, z + .0001), h, plane="top")
        add_box(panel, (0, y, z - .030), (.312, .028, .007),
                rot_euler=(math.radians(32), 0, 0), bevel=.002)
    # Inlaid fan motif behind the keys and on the customer side.
    for side in (-1, 1):
        y = .075 + .085 * side
        add_box(panel, (0, y, .334), (.305, .009, .062), bevel=.003)
        for k in range(-8, 9):
            a = math.radians(k * 9)
            dy = y + .0045 * side
            height = .049 - .020 * abs(k) / 8
            x, z = .014 * k, .308
            x1 = x + .022 * math.sin(a)
            z1 = z + height
            add_box(ornament, ((x + x1) / 2, dy, (z + z1) / 2),
                    (.004, .003, math.hypot(x1 - x, height)),
                    rot_euler=(0, math.atan2(x1 - x, height), 0), bevel=.0009, bevel_segs=1)
        for z in (.305, .363):
            add_box(ornament, (0, y + .0044 * side, z), (.295, .005, .004), bevel=.001)
    # A dark recessed keyhole and raised brass escutcheon on the till.
    add_cyl(ornament, (.123, -.190, .048), (.123, -.197, .048), .017, .015)
    add_cyl(legends, (.123, -.196, .052), (.123, -.198, .052), .0042)
    add_box(legends, (.123, -.197, .046), (.004, .0024, .011), bevel=.0006)
    for x in (-.174, .174):
        add_box(panel, (x, .066, .299), (.013, .115, .114), bevel=.004)
        for k in range(-3, 4):
            add_box(ornament, (x * 1.038, .066, .299 + .012 * k),
                    (.0035, .094 - .012 * abs(k), .004), bevel=.0009, bevel_segs=1)
    link_mesh("c016_key_legends", legends, "dark_espresso_iron", uv_scale=4.1)
    link_mesh("c016_register_enamel", panel, "sage_glazed_ceramic", uv_scale=2.4)
    for z in (.019, .076):
        add_box(ornament, (0, -.192, z), (.316, .002, .0026), bevel=.0007)
    add_cyl(ornament, (.163, .040, .22), (.184, .040, .22), .028, .026, bevel_caps=.002)
    link_mesh("c016_register_inlay", ornament, "brushed_brass", uv_scale=2.8)

    ground_scene()


build = build_part
