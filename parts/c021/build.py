"""
c021 — Arched Paned Window Frame
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sweep_tube, ground_scene, link_mesh


def build_part():
    w = 1.46
    arch_r = w * 0.5 - 0.06
    spring_z = 1.56

    # 1. Warm Walnut Outer Jambs, Deep Interior/Exterior Sill & Arched Header Moulding
    bm_wood = bmesh.new()
    # Deep profiled window sill grounded at z=0
    add_box(bm_wood, (0.0, 0.0, 0.036), (w + 0.14, 0.24, 0.072), bevel=0.008)
    # Left & right outer vertical jambs up to arch spring line
    for sx in (-w * 0.5 + 0.045, w * 0.5 - 0.045):
        add_box(bm_wood, (sx, 0.0, spring_z * 0.5 + 0.03), (0.09, 0.16, spring_z), bevel=0.006)
    # Swept semicircular outer arched frame casing
    arch_pts = []
    for i in range(25):
        ang = math.pi * (i / 24.0)
        arch_pts.append(((w * 0.5 - 0.045) * math.cos(ang), 0.0, spring_z + (w * 0.5 - 0.045) * math.sin(ang)))
    add_sweep_tube(bm_wood, arch_pts, 0.056, segs=20)
    # Horizontal transom rail at arch spring line
    add_box(bm_wood, (0.0, 0.0, spring_z), (w - 0.12, 0.11, 0.055), bevel=0.005)
    link_mesh("c021_window_walnut", bm_wood, "warm_walnut_wood", uv_scale=1.24)

    # 2. Dark Espresso Iron Slender Grid Mullions & Sunburst Arch Spokes
    bm_iron = bmesh.new()
    # Two vertical mullions below transom
    for mx in (-0.23, 0.23):
        add_box(bm_iron, (mx, 0.0, spring_z * 0.5 + 0.02), (0.026, 0.052, spring_z - 0.05), bevel=0.003)
    # Two horizontal muntin bars below transom
    for mz in (0.56, 1.06):
        add_box(bm_iron, (0.0, 0.0, mz), (w - 0.16, 0.048, 0.024), bevel=0.003)
    # Fanlight radial iron spokes in arched upper transom
    for deg in (30, 60, 90, 120, 150):
        a = math.radians(deg)
        add_cyl(bm_iron, (.051 * math.cos(a), 0, spring_z + .051 * math.sin(a)), (arch_r * math.cos(a), 0.0, spring_z + arch_r * math.sin(a)), 0.011, 0.011, segs=32)
    # Inner decorative arch ring
    inner_pts = []
    for i in range(21):
        ang = math.pi * (i / 20.0)
        inner_pts.append((arch_r * 0.48 * math.cos(ang), 0.0, spring_z + arch_r * 0.48 * math.sin(ang)))
    add_sweep_tube(bm_iron, inner_pts, 0.012, segs=14)
    link_mesh("c021_window_mullions", bm_iron, "dark_espresso_iron", uv_scale=1.8)

    # 3. Clear Reflective Cafe Glass Pane (Rectangular Lower + Arched Upper)
    bm_glass = bmesh.new()
    add_box(bm_glass, (0.0, 0.0, spring_z * 0.5 + 0.02), (w - 0.16, 0.010, spring_z - 0.06), bevel=0.001)
    # A true half-disc terminates inside the transom. No doubled glass
    # over the panes below the arch.
    rows = []
    for y in (-.005, .005):
        rows.append([bm_glass.verts.new((.649 * math.cos(i * math.pi / 48), y,
                                           spring_z + .649 * math.sin(i * math.pi / 48)))
                     for i in range(49)])
    bm_glass.faces.new(list(reversed(rows[0])))
    bm_glass.faces.new(rows[1])
    for j in range(49):
        a, b = rows
        bm_glass.faces.new((a[j - 1], a[j], b[j], b[j - 1]))
    link_mesh("c021_window_glass", bm_glass, "clear_cafe_glass", uv_scale=1.0)

    # Radial leading picks up the hinge brass. Each lozenge is set in a
    # narrow metal channel at the center of its own arch panel.
    fan, jewels = bmesh.new(), bmesh.new()
    add_cyl(fan, (0, .026, spring_z), (0, -.057, spring_z), .071, .069, segs=48)
    add_cyl(jewels, (0, -.055, spring_z), (0, -.063, spring_z), .052, .045, segs=40)
    for radius, y, bead in ((.328, -.009, .007), (.642, -.033, .010), (.494, -.005, .005)):
        arc = [(radius * math.cos(math.pi * i / 52), y,
                spring_z + radius * math.sin(math.pi * i / 52)) for i in range(53)]
        add_sweep_tube(fan, arc, bead, segs=10)
    for i in range(6):
        a = math.radians(15 + i * 30)
        x, z = .494 * math.cos(a), spring_z + .494 * math.sin(a)
        add_box(fan, (x, -.009, z), (.073, .014, .073),
                rot_euler=(0, -a + math.pi / 4, 0), bevel=.004)
        add_box(jewels, (x, -.016, z), (.055, .009, .055),
                rot_euler=(0, -a + math.pi / 4, 0), bevel=.002)
        add_box(fan, (x, .009, z), (.073, .014, .073),
                rot_euler=(0, -a + math.pi / 4, 0), bevel=.004)
        add_box(jewels, (x, .016, z), (.055, .009, .055),
                rot_euler=(0, -a + math.pi / 4, 0), bevel=.002)
    add_cyl(fan, (0, .024, spring_z), (0, .057, spring_z), .062, .069, segs=48)
    add_cyl(jewels, (0, .055, spring_z), (0, .063, spring_z), .052, .045, segs=40)
    link_mesh("c021_fanlight", fan, "brushed_brass", uv_scale=2.8)
    link_mesh("c021_glazed_diamonds", jewels, "sage_glazed_ceramic", uv_scale=2.2)

    # A rotating catch with an offset thumb grip and two hinge barrels.
    catch, beading = bmesh.new(), bmesh.new()
    add_box(catch, (.230, -.028, .312), (.041, .015, .147), bevel=.004)
    add_cyl(catch, (.230, -.035, .341), (.230, -.074, .341), .016, .013)
    add_sweep_tube(catch, [(.233, -.072, .341), (.207, -.074, .333),
                           (.197, -.074, .297), (.167, -.074, .294)], .010, segs=12)
    for z in (.27, 1.35):
        add_cyl(catch, (-.633, -.047, z), (-.633, -.047, z + .093), .013, .013)
    for x in (-.646, .646):
        add_box(beading, (x, -.078, .805), (.026, .013, 1.478), bevel=.003)
    add_box(beading, (0, -.051, spring_z - .020), (1.305, .015, .012), bevel=.003)
    link_mesh("c021_window_catch", catch, "brushed_brass", uv_scale=2.5)
    link_mesh("c021_window_beading", beading, "aged_oak_wood", uv_scale=1.3)

    ground_scene()


build = build_part
