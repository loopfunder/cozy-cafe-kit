"""
c003 — Glass Pastry Display Case
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, add_sweep_tube, ground_scene, link_mesh


def crescent(bm, origin, rotation, size=1.0, lamination=None):
    """Roll the triangular dough around a bent axis, showing the folded seams."""
    ox, oy, oz = origin
    cr, sr = math.cos(rotation), math.sin(rotation)
    folds = [(.00, 1.03), (.20, .97), (.235, .87), (.25, .97),
             (.46, .93), (.49, .83), (.53, .94), (.66, .935),
             (.71, .80), (.74, .92), (.90, .73), (.94, .84), (1, .45)]

    def section(t, puff, a):
        arc = t * 1.22
        depth = .007 + .020 * (1 - t * t)
        height = .006 + .019 * (1 - t * t)
        radius = .061 + depth * puff * math.cos(a)
        x = radius * math.sin(arc)
        y = radius * math.cos(arc) - .049
        z = height * (.98 + puff * math.sin(a)) - .00028
        return (ox + size * (x * cr - y * sr), oy + size * (x * sr + y * cr), oz + size * z)

    rows = []
    for t, puff in [(-t, puff) for t, puff in folds[:0:-1]] + folds:
        row = [bm.verts.new(section(t, puff, math.tau * i / 32)) for i in range(32)]
        if rows:
            previous = rows[-1]
            for i in range(32):
                bm.faces.new((previous[i - 1], previous[i], row[i], row[i - 1]))
        rows.append(row)
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    if lamination is not None:
        for sign in (-1, 1):
            for t, puff in ((.20, .975), (.46, .936), (.66, .943), (.85, .918)):
                ridge = [section(sign * t, puff, .03 + math.pi * j / 16) for j in range(17)]
                add_sweep_tube(lamination, ridge, .00085 * size, segs=7, smooth_curve=False)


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
    w, d, h = 0.94, 0.56, 0.60
    # 1. Warm Walnut Plinth Base, Side Rails & Interior Shelves
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.038), (w, d, 0.076), bevel=0.008)
    # Four mortised rails leave a daylight opening above the buns.
    for x in (-.445, .445):
        add_box(bm_wood, (x, .110, .582), (.050, .34, .036), bevel=.005)
    for y in (-.042, .262):
        add_box(bm_wood, (0, y, .582), (.844, .036, .036), bevel=.004)
    # Rear corner stiles
    for sx in (-w * 0.5 + 0.024, w * 0.5 - 0.024):
        add_box(bm_wood, (sx, d * 0.5 - 0.022, h * 0.5), (0.044, 0.044, h - 0.04), bevel=0.005)
        # Sloped front walnut rails
        add_cyl(bm_wood, (sx, -d * 0.5 + 0.022, 0.072), (sx, -0.055, h - 0.02), 0.019, 0.019, segs=32)
    # Two interior removable display trays/shelves
    add_box(bm_wood, (0.0, 0.04, 0.255), (w - 0.10, 0.38, 0.020), bevel=0.004)
    add_box(bm_wood, (0.0, 0.08, 0.425), (w - 0.10, 0.31, 0.020), bevel=0.004)
    # Rear sliding door wooden frame rails
    add_box(bm_wood, (0.0, d * 0.5 - 0.022, 0.095), (w - 0.08, 0.026, 0.032), bevel=0.003)
    add_box(bm_wood, (0.0, d * 0.5 - 0.022, h - 0.05), (w - 0.08, 0.026, 0.032), bevel=0.003)
    link_mesh("c003_vitrine_wood", bm_wood, "warm_walnut_wood", uv_scale=1.4)

    # 2. Honed Marble Lower Display Deck
    bm_marble = bmesh.new()
    add_box(bm_marble, (0.0, 0.0, 0.084), (w - 0.08, d - 0.08, 0.018), bevel=0.003)
    link_mesh("c003_vitrine_marble", bm_marble, "marble_countertop", uv_scale=1.5)

    # 3. Brushed Brass Shelf Brackets, Trim Strips & Rear Door Handles
    bm_brass = bmesh.new()
    for sx in (-w * 0.5 + 0.055, w * 0.5 - 0.055):
        for sz in (0.242, 0.412):
            add_box(bm_brass, (sx, 0.08, sz), (0.018, 0.34, 0.014), bevel=0.003)
    # Front bottom brass rail & rear handles
    add_box(bm_brass, (0.0, -d * 0.5 + 0.012, 0.076), (w - 0.04, 0.014, 0.014), bevel=0.003)
    for hx in (-0.12, 0.12):
        add_cyl(bm_brass, (hx, d * 0.5 - 0.005, 0.28), (hx, d * 0.5 - 0.005, 0.38), 0.007, 0.007, segs=32)
    link_mesh("c003_vitrine_brass", bm_brass, "brushed_brass", uv_scale=2.0)

    # 4. Clear Sloped Glass Enclosure Panels
    bm_glass = bmesh.new()
    # Raked pane follows the front rails exactly. Each end panel is a
    # trapezoid in its own right, closed on all four edges.
    slope = math.atan2(.203, .508)
    add_box(bm_glass, (0, -.1565, .326), (.876, .008, .547),
            rot_euler=(-slope, 0, 0), bevel=.001)
    for x in (-.446, .446):
        rows = []
        for side in (-.004, .004):
            rows.append([bm_glass.verts.new((x + side, y, z)) for y, z in (
                (-.255, .075), (.241, .075), (.241, .570), (-.056, .570))])
        for row in rows:
            bm_glass.faces.new(row)
        a, b = rows
        for i in range(4):
            bm_glass.faces.new((a[i - 1], a[i], b[i], b[i - 1]))
    add_box(bm_glass, (0, .11, .582), (.848, .275, .010), bevel=.001)
    # Sliding doors run on two tracks. The leaves overlap at the meeting rail.
    for side in (-1, 1):
        add_box(bm_glass, (side * .210, .257 + side * .005, .322),
                (.434, .006, .435), bevel=.001)
    link_mesh("c003_vitrine_glass", bm_glass, "clear_cafe_glass", uv_scale=1.2)

    # 5. Baked Pastries Displayed on All 3 Tiers
    bm_pastry = bmesh.new()
    # Bottom marble tier carries staggered, laminated crescents.
    for x in (-.30, -.10, .10, .30):
        crescent(bm_pastry, (x, -.04, .093), -.095 + .42 * x, 1.12)
    # Middle shelf: 4 domed bakery muffins
    for ix in (-0.28, -0.095, 0.095, 0.28):
        add_cyl(bm_pastry, (ix, 0.03, 0.265), (ix, 0.03, 0.315), 0.034, 0.042, segs=32)
        add_sphere(bm_pastry, (ix, 0.03, 0.320), 0.046, scale=(1.0, 1.0, 0.72), segs=32, rings=8)
    # Top shelf with three glazed buns. Flatten the crust outward from
    # the crown by its profile distance for a continuous radial texture.
    crust = {}
    for ix in (-0.22, 0.0, 0.22):
        # Round the risen dough into a continuous shoulder under the glaze.
        profile = [(.040, .4345), (.046, .437), (.049, .443), (.0475, .450), (.050, .458),
                   (.049, .467), (.046, .474), (.041, .478), (.035, .4805),
                   (.026, .4815), (.012, .482)]
        rings = []
        radial = [profile[-1][0]]
        for j in range(len(profile) - 2, -1, -1):
            radial.append(radial[-1] + math.dist(profile[j], profile[j + 1]))
        for (r, z), flat_radius in zip(profile, reversed(radial)):
            rim = []
            for i in range(32):
                a = math.tau * i / 32
                radius = r * (1 + .018 * math.sin(3 * a + 9 * ix) + .010 * math.sin(7 * a))
                rise = .00068 * math.sin(2 * a + 5 * ix) if .44 < z < .481 else 0
                if .44 < z < .471:
                    rise += .0025 * math.sin(a + ix * 11)
                rim.append(bm_pastry.verts.new((ix + radius * math.cos(a),
                                                 .08 + radius * math.sin(a), z + rise)))
                key = tuple(rim[-1].co)
                crust[key] = (3 * (ix + flat_radius * math.cos(a)), 3 * flat_radius * math.sin(a))
            if rings:
                base = rings[-1]
                for i in range(32):
                    bm_pastry.faces.new((base[i - 1], base[i], rim[i], rim[i - 1]))
            rings.append(rim)
        bm_pastry.faces.new(list(reversed(rings[0])))
        bm_pastry.faces.new(rings[-1])
    buns = link_mesh("c003_vitrine_pastries", bm_pastry, "baked_pastry_crust", uv_scale=3.0)
    uv = buns.data.uv_layers.active.data
    for loop in buns.data.loops:
        key = tuple(buns.data.vertices[loop.vertex_index].co)
        if key in crust:
            uv[loop.index].uv = crust[key]

    # Cantilever standards carry both shelves. Door pulls bridge the offset
    # tracks, with enough clearance to wrap fingertips around the rods.
    standards = bmesh.new()
    for side in (-1, 1):
        add_box(standards, (side * .416, .226, .318), (.022, .022, .482), bevel=.003)
        for z in (.288, .372):
            x = side * .120
            add_cyl(standards, (x, .257 + side * .005, z), (x, .277, z), .008, .005)
        for z in (.242, .412):
            add_cyl(standards, (side * .416, .227, z - .060),
                    (side * .416, .105, z), .006)
    for y, z in ((-.150, .255), (-.075, .425)):
        add_box(standards, (0, y, z), (.835, .008, .014), bevel=.002)
    link_mesh("c003_shelf_standards", standards, "brushed_brass", uv_scale=2.7)

    # A low profile light under each shelf helps the layers read through the glass.
    lamps = bmesh.new()
    for y, z in ((-.114, .245), (-.052, .415), (-.042, .564)):
        add_box(lamps, (0, y, z), (.772, .014, .008), bevel=.002)
    link_mesh("c003_case_lighting", lamps, "warm_amber_glow", uv_scale=2.1)

    icing = bmesh.new()
    for ix in (-.22, 0, .22):
        coil = []
        for j in range(49):
            a = j * .321 + ix * 5
            r = .0037 + j * .000632
            coil.append((ix + math.cos(a) * r, .08 + math.sin(a) * r, .482 - .001 * (j / 48) ** 2))
        add_sweep_tube(icing, coil, .0032, segs=7)
    # Folded ivory cake liners and small shelf tickets.
    for x in (-.28, -.095, .095, .28):
        add_cyl(icing, (x, .03, .2648), (x, .03, .305), .0355, .042)
        add_box(icing, (x, -.154, .254), (.077, .005, .028), bevel=.0015, bevel_segs=1)
    for x in (-.22, 0, .22):
        add_box(icing, (x, -.079, .424), (.077, .005, .028), bevel=.0015, bevel_segs=1)
    link_mesh("c003_icing", icing, "matte_cream_ceramic", uv_scale=3.5)

    # Chocolate fragments sit on the dome of each muffin.
    chocolate = bmesh.new()
    for x in (-.28, -.095, .095, .28):
        for j in range(7):
            a = j * 2.40 + 9 * x
            r = math.sqrt(j + 1) * .012
            p = (x + r * math.cos(a), .03 + r * math.sin(a),
                 .319 + .033 * math.sqrt(1 - (r / .046) ** 2))
            add_box(chocolate, p, (.008, .009, .006),
                    rot_euler=(.24, -.40, a), bevel=0)
    for y, z, xs, price in ((-.15655, .254, (-.28, -.095, .095, .28), (2, 7, 5)),
                            (-.08155, .424, (-.22, 0, .22), (3, 5, 0))):
        for x in xs:
            for dx, digit in zip((-.017, .003, .017), price):
                numeral(chocolate, digit, (x + dx, y, z), .016)
            add_box(chocolate, (x - .0085, y, z - .0076), (.0026, .0008, .0026), bevel=0)
    link_mesh("c003_dark_chocolate", chocolate, "espresso_leather", uv_scale=4.0)

    ground_scene()


build = build_part
