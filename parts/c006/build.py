"""
c006 — Round Bistro Table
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
    top_z = 0.74
    top_r = 0.38

    # 1. Honed Carrara Marble Circular Tabletop
    bm_marble = bmesh.new()
    add_cyl(bm_marble, (0.0, 0.0, top_z - 0.026), (0.0, 0.0, top_z), top_r - 0.004, top_r - 0.004, segs=80, bevel_caps=0.004)
    link_mesh("c006_bistro_marble_top", bm_marble, "marble_countertop", uv_scale=1.4, cyl_uv=True)

    # 2. Brushed Brass Perimeter Band & Column Accent Collar
    bm_brass = bmesh.new()
    turned_band(bm_brass, [
        (top_r - .010, top_z - .030), (top_r + .004, top_z - .028),
        (top_r + .005, top_z - .004), (top_r + .003, top_z),
        (top_r - .008, top_z), (top_r - .009, top_z - .004),
    ], segments=80)
    add_torus(bm_brass, (0.0, 0.0, 0.24), 0.044, 0.008, major_segs=36, minor_segs=16)
    add_torus(bm_brass, (0.0, 0.0, 0.66), 0.038, 0.007, major_segs=36, minor_segs=16)
    link_mesh("c006_bistro_brass_rim", bm_brass, "brushed_brass", uv_scale=2.0, cyl_uv=True)

    # 3. Dark Espresso Iron Turned Pedestal, Spider Bracket & 4 Scrolled Feet
    bm_iron = bmesh.new()
    add_lathe(
        bm_iron,
        [
            (0.068, 0.04),
            (0.062, 0.10),
            (0.046, 0.16),
            (0.040, 0.24),
            (0.032, 0.44),
            (0.036, 0.64),
            (0.055, 0.69),
            (0.080, 0.714),
        ],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # 4 sweeping cast-iron scrolled legs + under-top spider arms
    for i in range(4):
        a = (math.pi * 0.5) * i + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        leg_pts = [
            (ca * 0.055, sa * 0.055, 0.14),
            (ca * 0.13, sa * 0.13, 0.115),
            (ca * 0.22, sa * 0.22, 0.068),
            (ca * 0.285, sa * 0.285, 0.022),
            (ca * 0.305, sa * 0.305, 0.015),
        ]
        add_sweep_tube(bm_iron, leg_pts, [0.020, 0.018, 0.016, 0.015, 0.016], segs=16)
        # Foot pad flush on z=0
        add_cyl(bm_iron, (ca * 0.305, sa * 0.305, 0.0), (ca * 0.305, sa * 0.305, 0.018), 0.022, 0.018, segs=32)
        # Under-top cast spider arm
        add_cyl(bm_iron, (ca * 0.05, sa * 0.05, 0.706), (ca * 0.28, sa * 0.28, 0.710), 0.013, 0.011, segs=32)
    link_mesh("c006_bistro_iron_base", bm_iron, "dark_espresso_iron", uv_scale=1.8)

    # Twelve tapered reeds follow the waist of the column between the collars.
    flutes = bmesh.new()
    for j in range(12):
        angle = math.tau * j / 12
        c, s = math.cos(angle), math.sin(angle)
        profile = ((.040, .245), (.0397, .258), (.032, .44), (.036, .64), (.041, .657))
        add_sweep_tube(flutes, [(r * c, r * s, z) for r, z in profile],
                       [.0016, .0037, .003, .0037, .0016], segs=10)
    # Slim ferrules finish each pad and tie into the reeds above.
    for j in range(4):
        a = math.tau * (j + .5) / 4
        x, y = .305 * math.cos(a), .305 * math.sin(a)
        add_cyl(flutes, (x, y, .004), (x, y, .010), .0219, .0205)
    link_mesh("c006_pedestal_flutes", flutes, "brushed_brass", uv_scale=2.6)

    # Cast scrolls brace the feet and double back under the table apron.
    scrolls = bmesh.new()
    for j in range(4):
        a = math.tau * (j + .5) / 4
        c, s = math.cos(a), math.sin(a)
        low = ((.041, .183), (.094, .170), (.154, .111), (.196, .093),
               (.231, .121), (.216, .148), (.194, .135))
        high = ((.035, .614), (.087, .633), (.148, .686), (.209, .706))
        for profile in (low, high):
            add_sweep_tube(scrolls, [(r * c, r * s, z) for r, z in profile], .0075, segs=11)
    link_mesh("c006_cast_scrolls", scrolls, "dark_espresso_iron", uv_scale=2.1)

    # The inlay sits just proud of the marble, leaving a clear service area.
    inlay, fillet, stone = bmesh.new(), bmesh.new(), bmesh.new()
    for r, width in ((.334, .0026), (.359, .0047)):
        turned_band(inlay, [(r, .7395), (r + width, .7395), (r + width, .74033),
                            (r, .74033)], segments=104)
    for r in (.328, .365):
        turned_band(fillet, [(r, .73955), (r + .002, .73955),
                             (r + .002, .74018), (r, .74018)], segments=104)
    for k in range(24):
        a = math.tau * k / 24
        c, s = math.cos(a), math.sin(a)
        enamel = stone if k % 3 == 0 else inlay
        add_box(enamel, (.3475 * c, .3475 * s, .74002),
                (.0126, .0126, .00082), rot_euler=(0, 0, a + math.pi / 4), bevel=0)
        for sign in (-1, 1):
            b = a + sign * .058
            add_box(fillet, (.3475 * math.cos(b), .3475 * math.sin(b), .74002),
                    (.0028, .017, .0006), rot_euler=(0, 0, b), bevel=0)
    link_mesh("c006_table_inlay", inlay, "chalkboard_slate", uv_scale=1.8)
    link_mesh("c006_edge_fillets", fillet, "brushed_brass", uv_scale=2.8)
    link_mesh("c006_sage_lozenges", stone, "sage_glazed_ceramic", uv_scale=2.1)

    ground_scene()


build = build_part
