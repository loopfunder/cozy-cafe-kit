"""
c014 — Pour-Over Carafe
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, add_torus, ground_scene, link_mesh


def turned_band(bm, profile, center=(0.0, 0.0), segments=40):
    """A turned lip with an open center and a sealed, continuous inner wall."""
    rows = []
    for r, z in profile:
        ring = []
        for i in range(segments):
            a = math.tau * i / segments
            ring.append(bm.verts.new((center[0] + r * math.cos(a), center[1] + r * math.sin(a), z)))
        rows.append(ring)
    for upper, lower in zip(rows, rows[1:] + rows[:1]):
        for i in range(segments):
            bm.faces.new((upper[i - 1], upper[i], lower[i], lower[i - 1]))


def build_part():
    # 1. Hourglass Borosilicate Glass Carafe & Curved Glass Handle
    bm_glass = bmesh.new()
    add_lathe(
        bm_glass,
        [
            (0.056, 0.0),
            (0.072, 0.018),
            (0.076, 0.058),
            (0.064, 0.105),
            (0.044, 0.145),
            (0.042, 0.175),
            (0.052, 0.205),
            (0.056, 0.214),
            (0.051, 0.214),
            (0.038, 0.172),
            (0.040, 0.142),
            (0.068, 0.060),
            (0.050, 0.008),
            (0.005, 0.008),
        ],
        center=(0.0, 0.0, 0.0),
        segs=44,
    )
    h_pts = [
        (0.046, 0.0, 0.192),
        (0.088, 0.0, 0.188),
        (0.098, 0.0, 0.140),
        (0.094, 0.0, 0.086),
        (0.072, 0.0, 0.056),
    ]
    add_sweep_tube(bm_glass, h_pts, 0.0075, segs=16)
    link_mesh("c014_carafe_glass", bm_glass, "clear_cafe_glass", uv_scale=2.2)

    # 2. Brewed Coffee Liquid Inside Lower Bulb
    bm_coffee = bmesh.new()
    add_lathe(
        bm_coffee,
        [(.0502, .0079), (.056, .025), (.0684, .060), (.0574, .092), (.052, .091)],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    link_mesh("c014_carafe_coffee", bm_coffee, "espresso_leather", uv_scale=3.0, cyl_uv=True)

    # 3. Sculpted Walnut Thermal Neck Collar
    bm_wood = bmesh.new()
    turned_band(bm_wood, [
        (.0555, .125), (.057, .128), (.050, .148), (.050, .174),
        (.052, .182), (.050, .185), (.044, .185), (.041, .174),
        (.043, .145), (.053, .125),
    ])
    link_mesh("c014_carafe_collar", bm_wood, "aged_oak_wood", uv_scale=3.0, cyl_uv=True)

    # 4. Brushed Brass Collar Tie Band
    bm_brass = bmesh.new()
    add_torus(bm_brass, (0.0, 0.0, 0.156), 0.051, 0.0032, major_segs=36, minor_segs=12)
    link_mesh("c014_carafe_brass_ring", bm_brass, "brushed_brass", uv_scale=4.0, cyl_uv=True)

    # 5. Ribbed Matte Cream Ceramic V60 Dripper Cone Nestled on Top
    bm_dripper = bmesh.new()
    # The cone empties through an actual 26 mm bore, with a retaining
    # foot that locates inside the glass lip.
    turned_band(bm_dripper, [
        (.041, .203), (.041, .212), (.060, .212), (.062, .214),
        (.062, .218), (.040, .220), (.066, .285), (.065, .287),
        (.062, .287), (.032, .222), (.013, .215), (.013, .203),
    ], segments=48)
    add_sweep_tube(bm_dripper, [
        (.060, 0, .275), (.083, 0, .275), (.087, 0, .256),
        (.071, 0, .240), (.048, 0, .241),
    ], .0046, segs=14)
    link_mesh("c014_carafe_dripper", bm_dripper, "matte_cream_ceramic", uv_scale=3.2, cyl_uv=True)

    # Curving relief on the outside of the porcelain cone. A matching
    # spiral inside holds the filter paper away from the wall.
    ribs = bmesh.new()
    for side in (1, -1):
        for i in range(18):
            points, widths = [], []
            for k in range(12):
                t = k / 11
                a = i * math.tau / 18 + t * .54
                z = .224 + .057 * t
                r = .040 + (z - .220) * .4 if side > 0 else .032 + (z - .222) * (30 / 65)
                points.append((r * math.cos(a), r * math.sin(a), z))
                widths.append(.0008 + .0013 * math.sin(t * math.pi) ** .65)
            add_sweep_tube(ribs, points, widths, segs=8)
    link_mesh("c014_dripper_ribs", ribs, "matte_cream_ceramic", uv_scale=3.6)

    # Follow the taper with each printed graduation. The major ticks span
    # three short marks so the fill remains readable through the glass.
    marks = bmesh.new()
    for j in range(13):
        z = .029 + j * .006
        slope = .10 if z < .058 else -12 / 47
        r = .076 + slope * (z - .058)
        width = .024 if j % 3 == 0 else .011
        add_box(marks, (-.011 + width / 2, -r + .00005, z), (width, .00135, .0017),
                rot_euler=(math.atan(slope), 0, 0), bevel=.00041, bevel_segs=1)
    for vertex in marks.verts:
        x, y, z = vertex.co
        vertex.co.y = -math.sqrt(y * y - x * x)
    link_mesh("c014_graduations", marks, "matte_cream_ceramic", uv_scale=5)

    # Leather tag captured under the collar, with a small brass rivet.
    tie, stud = bmesh.new(), bmesh.new()
    add_box(tie, (0, -.052, .147), (.021, .005, .044),
            rot_euler=(-.135, 0, 0), bevel=.0015)
    add_cyl(stud, (0, -.049, .143), (0, -.056, .143), .0054, .0044, bevel_caps=.001)
    add_torus(stud, (0, 0, .176), .0501, .0014, major_segs=52, minor_segs=12)
    link_mesh("c014_collar_tab", tie, "espresso_leather", uv_scale=3.5)
    link_mesh("c014_collar_rivet", stud, "brushed_brass", uv_scale=4)

    ground_scene()


build = build_part
