"""
c029 — Coffee Bean Burlap Sack
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Vector
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sphere, add_sweep_tube, ground_scene, link_mesh


def inscribe(bm, word, center, height, vertical=False):
    """Set a short line of custom, font-independent lettering on a front face."""
    strokes = {
        "A": "00 26 46 60/14 54",
        "C": "65 56 16 05 01 10 50 61",
        "E": "66 06 00 60/03 53",
        "F": "66 06 00/03 53",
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
    # 1. Sculpted Plump Slumped Burlap Jute Sack with Rolled Cuff Collar
    bm_sack = bmesh.new()
    add_lathe(
        bm_sack,
        [
            (0.165, 0.0),
            (0.215, 0.045),
            (0.232, 0.140),
            (0.222, 0.270),
            (0.198, 0.385),
            (0.188, 0.440),
            (0.218, 0.452),
            (0.226, 0.488),
            (0.210, 0.515),
            (0.184, 0.512),
            (0.174, 0.460),
            (0.168, 0.390),
        ],
        center=(0.0, 0.0, 0.0),
        segs=64,
    )
    # Crumple the rolled mouth without changing the footprint.
    for v in bm_sack.verts:
        x, y, z = v.co
        a = math.atan2(y, x)
        amount = min(1, max(0, (z - .418) / .064))
        v.co.z += amount * (.008 * math.sin(3 * a) + .005 * math.cos(7 * a + 1.2))
        v.co.x += amount * .009 * math.cos(4 * a)
        v.co.y += amount * .005 * math.sin(3 * a)

    # Soft organic corner ears at sack bottom
    for sx in (-1.0, 1.0):
        add_sphere(bm_sack, (sx * 0.212, 0.0, 0.055), 0.052, scale=(1.1, 0.85, 0.9), segs=32, rings=8)
    link_mesh("c029_sack_burlap", bm_sack, "burlap_jute", uv_scale=1.6, cyl_uv=True)

    # 2. Cord wrapped twice, knotted by the left hip.
    bm_rope = bmesh.new()
    for side in (-1, 1):
        path = []
        for j in range(72):
            a = math.tau * j / 72
            r = .195 + .003 * math.cos(a * 3 + .68)
            path.append((r * math.cos(a), r * math.sin(a),
                         .415 + side * .006 + .004 * math.sin(a * 2)))
        add_sweep_tube(bm_rope, path, .006, segs=8, closed=True)
    knot = Vector((-.146, -.136, .414))
    for j in (-1, 1):
        cord = [knot, knot + Vector((-.019, -.023, .019)),
                knot + Vector((-.030 + .009 * j, -.022, -.010)),
                knot + Vector((-.009 + .015 * j, -.040, -.047)),
                knot + Vector((-.020 + .022 * j, -.030, -.105 + .031 * j))]
        add_sweep_tube(bm_rope, cord, .0056, segs=8)
    add_sweep_tube(bm_rope, [knot + Vector(v) for v in ((0, 0, 0), (-.018, -.012, -.015),
                                                         (-.026, -.016, .006), (0, .003, .010))],
                   .008, segs=8)
    link_mesh("c029_sack_twine", bm_rope, "baked_pastry_crust", uv_scale=3.0)

    # 3. Overflowing Mound of Sculpted Dark Roasted Coffee Beans
    bm_beans = bmesh.new()
    mound, groove = bmesh.new(), bmesh.new()

    def layer(r):
        return .552 - .065 * (r / .177) ** 2

    profile = [(.166, .389), (.175, .458)] + [(r, layer(r)) for r in (.178, .14, .10, .063, .035, .008)]
    add_lathe(mound, profile, segs=44)
    link_mesh("c029_roast_shadows", mound, "dark_espresso_iron", uv_scale=1.6)
    # Follow the slope of the mound. Stagger and rotate each split bean
    # individually so the crown reads clearly all the way around.
    bean_uv = {}
    for i in range(153):
        a = i * 2.399963
        r = .167 * math.sqrt((i + .5) / 153)
        ca, sa = math.cos(a), math.sin(a)
        center = Vector((r * ca, r * sa, layer(r) + .0008 * math.sin(5 * i)))
        normal = Vector((4.15 * r * ca, 4.15 * r * sa, 1)).normalized()
        tilt = i * 1.773 + math.cos(i * 1.75)
        long = Vector((math.cos(tilt), math.sin(tilt), 0))
        cross = normal.cross(long).normalized()
        long = cross.cross(normal).normalized()
        scale = 1 + .099 * math.sin(i * 4.71)

        def point(u, v, w):
            return center + scale * (long * u * .0166 + cross * v * .0117 + normal * w * .0094)

        profile = ((1, .04), (.69, .79), (.27, 1), (0, .71), (-.31, .98),
                   (-.84, .65), (-1, -.12), (-.42, -.85), (.54, -.84))
        rows = []
        for u, width in ((-.81, .62), (0, 1), (.81, .64)):
            row = [bm_beans.verts.new(point(u, v * width, w * width)) for v, w in profile]
            for j, vert in enumerate(row):
                bean_uv[tuple(vert.co)] = (i, u, j)
            if rows:
                prev = rows[-1]
                for j in range(len(row)):
                    bm_beans.faces.new((prev[j - 1], prev[j], row[j], row[j - 1]))
            rows.append(row)
        for end, row in ((-1, rows[0]), (1, rows[-1])):
            pole = bm_beans.verts.new(point(end, 0, 0))
            bean_uv[tuple(pole.co)] = (i, end, None)
            for j in range(len(row)):
                bm_beans.faces.new((pole, row[j - 1], row[j]))
        # Inset dark line along the split in the roast.
        ends = []
        for u in (-.69, .69):
            ends.append([groove.verts.new(point(u, v, z))
                         for v, z in ((-.060, .704), (.060, .704), (.003, .18))])
        for row in ends:
            groove.faces.new(row)
        for j in range(3):
            groove.faces.new((ends[0][j - 1], ends[0][j], ends[1][j], ends[1][j - 1]))
    beans = link_mesh("c029_sack_coffee_beans", bm_beans, "espresso_leather", uv_scale=3.3)
    # Each bean unwraps around its own axis. One clean seam replaces the
    # texture splits a box projection would introduce across its curved sides.
    mesh = beans.data
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        values = [bean_uv[tuple(mesh.vertices[v].co)] for v in face.vertices]
        seam = any(j == 0 for _, _, j in values) and any(j == 8 for _, _, j in values)
        for loop, (i, t, j) in zip(face.loop_indices, values):
            v = 9 if seam and j == 0 else (4 if j is None else j)
            uv[loop].uv = (.022 * t + i * .0157, v * .0067 + i * .019)
    mesh.update()
    link_mesh("c029_roast_grooves", groove, "dark_espresso_iron", uv_scale=3.8)

    # 4. A hollow oak scoop pushed into one side of the pile.
    bm_scoop = bmesh.new()
    add_lathe(bm_scoop, [(.013, .510), (.032, .516), (.043, .532),
                         (.045, .554), (.042, .557), (.038, .553),
                         (.037, .534), (.029, .523), (.013, .517)],
              center=(.085, -.051, 0), segs=36)
    add_cyl(bm_scoop, (.102, -.023, .543), (.160, .070, .598), .011, .016, bevel_caps=.003)
    link_mesh("c029_sack_scoop", bm_scoop, "aged_oak_wood", uv_scale=2.5)

    # Stencilled sack mark bends around the actual cloth profile.
    stamp = bmesh.new()
    inscribe(stamp, "CAFE", (0, 0, .205), .053)
    for z in (.155, .253):
        for j in range(-6, 7):
            add_box(stamp, (.017 * j, 0, z), (.016, .002, .005), bevel=0)
    for vert in stamp.verts:
        x, y, z = vert.co
        r = .232 - (z - .140) * .010 / .130
        vert.co.y = 2.3 * y + .00027 - math.sqrt(r * r - x * x)
    link_mesh("c029_sack_stamp", stamp, "dark_espresso_iron", uv_scale=3.1)

    ground_scene()


build = build_part
