"""
c028 — Warm Illuminated Open Sign
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Vector
from kit.lib.geom import add_box, add_cyl, add_torus, ground_scene, link_mesh


def build_part():
    w, h = 0.56, 0.24

    # 1. Warm Walnut Outer Sign Frame & Backing Shadowbox
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.025, h * 0.5), (w, 0.055, h), bevel=0.008)
    # Perimeter shadowbox bezel rails
    add_box(bm_wood, (0.0, -0.010, h - 0.014), (w, 0.028, 0.028), bevel=0.004)
    add_box(bm_wood, (0.0, -0.010, 0.014), (w, 0.028, 0.028), bevel=0.004)
    add_box(bm_wood, (-w * 0.5 + 0.014, -0.010, h * 0.5), (0.028, 0.028, h - .054), bevel=0.004)
    add_box(bm_wood, (w * 0.5 - 0.014, -0.010, h * 0.5), (0.028, 0.028, h - .054), bevel=0.004)
    link_mesh("c028_sign_frame", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Dark Charcoal Matte Backing Plate Inside Sign Box
    bm_back = bmesh.new()
    add_box(bm_back, (0.0, -0.003, h * 0.5), (w - 0.05, 0.008, h - 0.05), bevel=0.002)
    link_mesh("c028_sign_backing", bm_back, "chalkboard_slate", uv_scale=2.0)

    # 3. Brushed Brass Top Hanging Eyelets & Tube Standoff Posts
    bm_brass = bmesh.new()
    for sx in (-0.19, 0.19):
        add_torus(bm_brass, (sx, 0.015, h + 0.018), 0.018, 0.0045, axis="Y", major_segs=32, minor_segs=12)
        add_cyl(bm_brass, (sx, 0.015, h - 0.004), (sx, 0.015, h + 0.004), 0.008, 0.008, segs=32)
    link_mesh("c028_sign_brass", bm_brass, "brushed_brass", uv_scale=3.0)

    # 4. Glowing Warm Amber Glass Tube Letters ("O P E N") & Perimeter Accent Border
    bm_glow = bmesh.new()
    ly = -.026
    radius = .0075

    def arc(x, z, r, start, end, n=10):
        angles = [math.radians(start + (end - start) * k / n) for k in range(n + 1)]
        return [(x + r * math.cos(a), z + r * math.sin(a)) for a in angles]

    def tube(bm, path, y=ly, thickness=radius, loop=False):
        # All bends lie in one plane. Keeping the section normal to the
        # centerline gives an even bore at the tight return bends in N.
        rows = []
        n = len(path)
        for i, (x, z) in enumerate(path):
            a = path[(i - 1) % n if loop else max(i - 1, 0)]
            b = path[(i + 1) % n if loop else min(i + 1, n - 1)]
            along = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
            radial = Vector((along.z, 0, -along.x))
            ring = []
            for k in range(14):
                angle = math.tau * k / 14
                offset = radial * math.cos(angle) + Vector((0, math.sin(angle), 0))
                ring.append(bm.verts.new(Vector((x, y, z)) + offset * thickness))
            rows.append(ring)
        for i in range(n if loop else n - 1):
            a, b = rows[i], rows[(i + 1) % n]
            for k in range(14):
                bm.faces.new((a[k - 1], a[k], b[k], b[k - 1]))
        if not loop:
            bm.faces.new(list(reversed(rows[0])))
            bm.faces.new(rows[-1])

    # Rounded O, single continuous P, bent E and a radiused N.
    oval = [(-.186 + .037 * math.cos(i * math.tau / 52),
             .120 + .054 * math.sin(i * math.tau / 52)) for i in range(52)]
    tube(bm_glow, oval, loop=True)
    bowl = [(-.105, .066)] + arc(-.093, .162, .012, 180, 90)
    bowl += arc(-.065, .146, .028, 90, -90, 20) + [(-.0985, .118)]
    tube(bm_glow, bowl)
    e = [(.085, .174)] + arc(.029, .161, .013, 90, 180)
    e += arc(.029, .079, .013, 180, 270) + [(.085, .066)]
    tube(bm_glow, e)
    tube(bm_glow, [(.019, .120), (.071, .120)])
    # The diagonal must leave and enter both bends tangentially.
    turn = math.degrees(math.acos(.020 / .110) - math.atan2(.088, .066))
    top = arc(.140, .164, .010, 180, turn, 18)
    lower = [(.346 - x, .240 - z) for x, z in reversed(top)]
    tube(bm_glow, [(.130, .066)] + top + lower + [(.216, .174)])
    link_mesh("c028_sign_glow_letters", bm_glow, "warm_amber_glow", uv_scale=2.4)

    # Every letter has two stand-offs at points on its own centerline.
    supports, edge, pins = bmesh.new(), bmesh.new(), bmesh.new()
    for x, z in ((-.223, .120), (-.149, .120), (-.105, .088), (-.037, .146),
                 (.016, .120), (.083, .174), (.130, .098), (.216, .142)):
        add_cyl(supports, (x, -.005, z), (x, -.023, z), .0047)
        add_cyl(pins, (x, -.006, z), (x, -.010, z), .0085, .0075)
    outline = []
    for x, z, start in ((.219, .174, 0), (-.219, .174, 90),
                        (-.219, .066, 180), (.219, .066, 270)):
        outline.extend(arc(x, z, .023, start, start + 90))
    tube(edge, outline, y=-.014, thickness=.00225, loop=True)
    for side in (-1, 1):
        for z in (.043, .197):
            add_cyl(supports, (side * .176, -.006, z), (side * .176, -.014, z), .0035)
        for z in (.014, .226):
            add_cyl(pins, (side * .263, -.022, z), (side * .263, -.026, z), .0055, .0048)
    # A rear ceramic rocker can be reached without taking the sign down.
    add_box(supports, (.198, .053, .054), (.054, .004, .036), bevel=.0017)
    add_box(pins, (.198, .056, .054), (.025, .005, .015),
            rot_euler=(0, 0, -.12), bevel=.001)
    for x in (-.244, .244):
        for z in (.027, .213):
            add_cyl(supports, (x, .051, z), (x, .054, z), .0055, .0049)
    link_mesh("c028_tube_supports", supports, "brushed_brass", uv_scale=3.2)
    link_mesh("c028_halo_border", edge, "warm_amber_glow", uv_scale=2.9)
    link_mesh("c028_pole_insulators", pins, "matte_cream_ceramic", uv_scale=3.5)

    ground_scene()


build = build_part
