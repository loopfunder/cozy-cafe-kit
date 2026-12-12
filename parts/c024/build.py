"""
c024 — Wainscoting Wall Panel
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, ground_scene, link_mesh


def build_part():
    w, h = 1.60, 2.75

    # 1. Matte Cream Upper Plaster Wall Backing (z = 0.0 .. 2.75)
    bm_wall = bmesh.new()
    add_box(bm_wall, (0.0, 0.025, h * 0.5), (w, 0.09, h), bevel=0.004)
    link_mesh("c024_wall_plaster", bm_wall, "matte_cream_ceramic", uv_scale=0.7)

    # 2. Aged Oak Lower Wainscoting Dado Panels (z = 0.14 .. 1.04)
    bm_oak = bmesh.new()
    add_box(bm_oak, (0.0, -0.026, 0.59), (w, 0.020, 0.90), bevel=0.003)
    # 3 recessed vertical shadow-box wainscoting frames
    for px in (-0.50, 0.0, 0.50):
        add_box(bm_oak, (px, -0.040, 0.59), (0.42, 0.016, 0.68), bevel=0.006)
        add_box(bm_oak, (px, -0.048, 0.59), (0.34, 0.012, 0.58), bevel=0.005)
    link_mesh("c024_wall_wainscot_oak", bm_oak, "aged_oak_wood", uv_scale=1.0)

    # 3. Warm Walnut Baseboard, Molded Chair Rail & Top Crown Cornice
    bm_walnut = bmesh.new()
    # Baseboard plinth grounded at z=0
    add_box(bm_walnut, (0.0, -0.036, 0.075), (w, 0.042, 0.15), bevel=0.006)
    # Chair rail ledge at z = 1.06
    add_box(bm_walnut, (0.0, -0.044, 1.06), (w, 0.056, 0.055), bevel=0.007)
    # Top crown molding cornice
    add_box(bm_walnut, (0.0, -0.048, h - 0.045), (w, 0.075, 0.090), bevel=0.010)
    # Decorative vertical pilaster divider trims
    for px in (-0.77, -0.25, 0.25, 0.77):
        add_box(bm_walnut, (px, -0.038, 0.59), (0.052, 0.022, 0.88), bevel=0.004)
    link_mesh("c024_wall_trim_walnut", bm_walnut, "warm_walnut_wood", uv_scale=1.0)

    # 4. Brushed Brass Picture Rail Accent Strip
    bm_brass = bmesh.new()
    add_box(bm_brass, (0.0, -0.024, 2.38), (w, 0.014, 0.016), bevel=0.003)
    link_mesh("c024_wall_brass_rail", bm_brass, "brushed_brass", uv_scale=2.0)

    # Full-width cove profile beneath the original crown. Both ends
    # remain square to the module edges for continuous wall runs.
    molding = bmesh.new()
    rows = []
    for x in (-.8, .8):
        profile = ((-.016, 2.51), (-.031, 2.51), (-.035, 2.52), (-.035, 2.552),
                   (-.043, 2.563), (-.052, 2.580), (-.064, 2.588), (-.076, 2.590),
                   (-.079, 2.598), (-.079, 2.635), (-.064, 2.663), (-.016, 2.664))
        rows.append([molding.verts.new((x, y, z)) for y, z in profile])
    molding.faces.new(list(reversed(rows[0])))
    molding.faces.new(rows[1])
    a, b = rows
    for j in range(len(a)):
        molding.faces.new((a[j - 1], a[j], b[j], b[j - 1]))
    for i in range(20):
        x = -.76 + i * .08
        add_box(molding, (x, -.065, 2.580), (.044, .043, .079), bevel=.003)
    for z in (.132, 1.026, 1.098):
        add_box(molding, (0, -.043, z), (1.60, .049, .024), bevel=.005)
    link_mesh("c024_dentil_crown", molding, "aged_oak_wood", uv_scale=1.6)

    # Applied panel molding and a continuous gilt filet echo the brass
    # picture rail. The upper plaster field is free for hanging artwork.
    beads, trim, relief = bmesh.new(), bmesh.new(), bmesh.new()
    for center in (-.50, 0, .50):
        for side in (-1, 1):
            x = center + side * .182
            z = .59 + side * .302
            add_box(beads, (x, -.05, .59), (.020, .017, .624), bevel=.005)
            add_box(beads, (center, -.05, z), (.346, .017, .019), bevel=.005)
            add_box(trim, (x - side * .020, -.054, .59), (.004, .005, .546), bevel=.001)
            add_box(trim, (center, -.054, z - side * .027), (.326, .005, .004), bevel=.001)
        add_box(relief, (center, -.055, .59), (.098, .011, .098),
                rot_euler=(0, math.pi / 4, 0), bevel=.003)
        add_box(trim, (center, -.061, .59), (.047, .005, .047),
                rot_euler=(0, math.pi / 4, 0), bevel=.0015)
        for sign in (-1, 1):
            for j in range(3):
                x = center + .021 * (j - 1)
                add_box(trim, (x, -.055, .59 + sign * .128), (.0038, .004, .125 - abs(j - 1) * .028),
                        bevel=.001, bevel_segs=1)
    for x in (-.77, -.25, .25, .77):
        for z in (.212, .951):
            add_box(beads, (x, -.049, z), (.071, .019, .067), bevel=.004)
            add_cyl(trim, (x, -.056, z), (x, -.061, z), .011, .009, bevel_caps=.001)
    for z in (.068, 1.059, 2.703):
        y = -.057 if z < 1 else (-.072 if z < 2 else -.085)
        add_box(trim, (0, y, z), (w, .004, .006), bevel=.001)
    # Shallow inset studs and two narrow brass fillets beneath the dentils.
    for z in (2.533, 2.552):
        add_box(trim, (0, -.035, z), (w, .004, .004), bevel=.001)
    for center in (-.50, 0, .50):
        for sx in (-1, 1):
            for sz in (-1, 1):
                add_box(relief, (center + .142 * sx, -.054, .59 + .255 * sz),
                        (.017, .006, .017), rot_euler=(0, math.pi / 4, 0), bevel=.0018)
    link_mesh("c024_panel_beading", beads, "warm_walnut_wood", uv_scale=1.9)
    link_mesh("c024_gilt_fillets", trim, "brushed_brass", uv_scale=2.3)
    link_mesh("c024_inset_lozenges", relief, "sage_glazed_ceramic", uv_scale=1.9)

    ground_scene()


build = build_part
