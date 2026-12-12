"""
c027 — Vintage Wall Clock
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sphere, add_torus, ground_scene, link_mesh


def build_part():
    r = 0.21
    cz = r

    # 1. Turned Brushed Brass Drum Case, Stepped Bezel & 12 Raised Hour Markers
    bm_brass = bmesh.new()
    # Main cylindrical clock drum facing -Y
    add_cyl(bm_brass, (0.0, 0.045, cz), (0.0, -0.028, cz), r, r * 0.98, segs=48, bevel_caps=0.006)
    # Front stepped brass bezel torus
    add_torus(bm_brass, (0.0, -0.028, cz), r * 0.94, 0.016, axis="Y", major_segs=48, minor_segs=16)
    # Top hanging suspension ring
    add_torus(bm_brass, (0.0, 0.01, cz + r + 0.022), 0.024, 0.006, axis="Y", major_segs=32, minor_segs=12)
    # 12 raised brass hour baton markers around dial
    for i in range(12):
        a = (2.0 * math.pi * i) / 12.0
        ca, sa = math.cos(a), math.sin(a)
        is_cardinal = (i % 3 == 0)
        mlen = 0.017 if is_cardinal else 0.010
        mw = 0.006 if is_cardinal else 0.004
        mr = r * .799
        rot = Matrix.Rotation(-a + math.pi * 0.5, 4, "Y")
        add_box(bm_brass, (mr * ca, -0.032, cz + mr * sa), (mw, 0.006, mlen), rot_mat=rot, bevel=0.001)
    # Center pinion cap
    add_sphere(bm_brass, (0.0, -.036, cz), .011, scale=(1, .42, 1), segs=32, rings=12)
    link_mesh("c027_clock_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 2. Matte Cream Clock Dial Face
    bm_dial = bmesh.new()
    add_cyl(bm_dial, (0.0, -0.026, cz), (0.0, -0.031, cz), r * 0.90, r * 0.90, segs=48)
    link_mesh("c027_clock_dial", bm_dial, "matte_cream_ceramic", uv_scale=2.2)

    # 3. Dark Espresso Iron Sculpted Hour & Minute Hands (Set to 10:10)
    bm_hands = bmesh.new()
    # Both hands are below the domed lens. At ten minutes past the
    # hour, the short hand has advanced five degrees toward eleven.
    for angle, length, y, width in ((145, .092, -.0343, .0037), (30, .120, -.0383, .00265)):
        a = math.radians(angle)
        dx, dz = math.cos(a), math.sin(a)
        add_cyl(bm_hands, (-.016 * dx, y, cz - .016 * dz),
                (length * dx, y, cz + length * dz), width, width * .55)
        add_box(bm_hands, ((length - .015) * dx, y, cz + (length - .015) * dz),
                (width * 3.2, .0021, width * 3.2),
                rot_euler=(0, -a + math.pi / 4, 0), bevel=.00065, bevel_segs=1)
    link_mesh("c027_clock_hands", bm_hands, "dark_espresso_iron", uv_scale=3.0)

    # 4. Clear Convex Glass Lens Front
    bm_glass = bmesh.new()
    add_lathe(bm_glass, [(.191, .041), (.190, .044), (.155, .048),
                         (.090, .051), (.018, .0523)], segs=60)
    for vert in bm_glass.verts:
        x, y, z = vert.co
        vert.co = (x, -z, cz + y)
    link_mesh("c027_clock_glass", bm_glass, "clear_cafe_glass", uv_scale=2.0)

    # Narrow iron tick marks alternate with the twelve raised brass batons.
    minutes, numerals = bmesh.new(), bmesh.new()
    for i in range(60):
        if i % 5 == 0:
            continue
        a = math.tau * i / 60
        add_box(minutes, (.169 * math.cos(a), -.0312, cz + .169 * math.sin(a)),
                (.007, .00125, .00185), rot_euler=(0, -a, 0), bevel=0)
    link_mesh("c027_minute_track", minutes, "dark_espresso_iron", uv_scale=3.5)

    # Upright Roman numerals, spaced optically to keep VIII and XII
    # clear of the batons. One cream-colored dial needs no font files.
    roman = ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for i, label in enumerate(roman):
        angle = math.pi / 2 - i * math.pi / 6
        x, z = .135 * math.cos(angle), cz + .135 * math.sin(angle)
        widths = [.007 if c == "I" else .018 for c in label]
        bias = x - sum(widths) / 2
        for c, width in zip(label, widths):
            mid = bias + width / 2
            if c == "I":
                add_box(numerals, (mid, -.03125, z), (.0031, .00155, .025), bevel=0)
            else:
                for sign in (-1, 1):
                    slope = sign * (.228 if c == "V" else .445)
                    x0 = mid + (sign * .003 if c == "V" else 0)
                    add_box(numerals, (x0, -.03125, z), (.003, .00155, .025 / math.cos(slope)),
                            rot_euler=(0, slope, 0), bevel=0)
            bias += width
    link_mesh("c027_clock_numerals", numerals, "dark_espresso_iron", uv_scale=3.0)

    seconds, key = bmesh.new(), bmesh.new()
    a = math.radians(-80)
    c, s = math.cos(a), math.sin(a)
    add_cyl(seconds, (-.038 * c, -.039, cz - .038 * s),
            (.148 * c, -.039, cz + .148 * s), .0015, .00086)
    add_cyl(seconds, (-.031 * c, -.038, cz - .031 * s), (-.031 * c, -.040, cz - .031 * s), .0054)
    add_cyl(key, (0, .044, cz), (0, .048, cz), .043, .037, bevel_caps=.002)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        x, z = .178 * math.cos(a), cz + .178 * math.sin(a)
        add_cyl(key, (x, .043, z), (x, .047, z), .0068, .0056)
    link_mesh("c027_seconds_hand", seconds, "terracotta_clay", uv_scale=3.4)
    link_mesh("c027_rear_winding_plate", key, "dark_espresso_iron", uv_scale=2.8)

    # A thin gilt chapter ring and a rear winding key with a broad flat wing.
    trim = bmesh.new()
    add_torus(trim, (0, -.0313, cz), .155, .0011, axis="Y", major_segs=80, minor_segs=8)
    add_cyl(trim, (0, .047, cz), (0, .051, cz), .012, .011)
    add_box(trim, (0, .051, cz), (.051, .003, .012), bevel=.001)
    for side in (-1, 1):
        x = side * .021
        add_cyl(trim, (x, .049, cz), (x, .053, cz), .010, .010, bevel_caps=.001)
    link_mesh("c027_chapter_ring_and_key", trim, "brushed_brass", uv_scale=3.5)

    ground_scene()


build = build_part
