"""
c002 — Burr Coffee Grinder
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Matrix, Vector
from kit.lib.geom import add_box, add_cyl, add_lathe, ground_scene, link_mesh


def build_part():
    # 1. Dark Espresso Iron Cast Body & Base Plate
    bm_iron = bmesh.new()
    add_box(bm_iron, (0.0, 0.0, 0.022), (0.21, 0.29, 0.044), bevel=0.008)
    # Tapered cylindrical-square motor column
    add_lathe(
        bm_iron,
        [(0.088, 0.042), (0.084, 0.14), (0.076, 0.24), (0.082, 0.305), (0.072, 0.320)],
        center=(0.0, 0.03, 0.0),
        segs=36,
    )
    # Front grounds dispenser chute housing
    add_box(bm_iron, (0.0, -0.072, 0.215), (0.086, 0.095, 0.115), bevel=0.010)
    # Angled spout exit
    add_cyl(bm_iron, (0.0, -0.09, 0.175), (0.0, -0.115, 0.125), 0.020, 0.014, segs=32)
    # Hopper lid rim
    add_cyl(bm_iron, (0.0, 0.03, 0.542), (0.0, 0.03, 0.560), 0.102, 0.098, segs=36, bevel_caps=0.004)
    link_mesh("c002_grinder_body", bm_iron, "dark_espresso_iron", uv_scale=2.2)

    # 2. Brushed Brass Burr Adjustment Collar, Portafilter Fork & Power Switch
    bm_brass = bmesh.new()
    add_lathe(
        bm_brass,
        [(0.078, 0.318), (0.088, 0.326), (0.088, 0.352), (0.070, 0.362)],
        center=(0.0, 0.03, 0.0),
        segs=36,
    )
    # Knurled adjustment grip pegs around collar
    for i in range(12):
        a = (2.0 * math.pi * i) / 12.0
        px, py = 0.086 * math.cos(a), 0.03 + 0.086 * math.sin(a)
        add_cyl(bm_brass, (px, py, 0.339), (px * 1.12, 0.03 + (py - 0.03) * 1.12, 0.339), 0.005, 0.004, segs=32)
    # Portafilter support fork + base grounds tray
    add_box(bm_brass, (0.0, -0.085, 0.082), (0.068, 0.085, 0.010), bevel=0.003)
    for sx in (-0.026, 0.026):
        add_box(bm_brass, (sx, -0.118, 0.090), (0.012, 0.038, 0.014), bevel=0.003)
    add_box(bm_brass, (0.0, -0.075, 0.047), (0.145, 0.105, 0.008), bevel=0.002)
    # Top lid brass knob
    add_cyl(bm_brass, (0.0, 0.03, 0.558), (0.0, 0.03, 0.578), 0.016, 0.020, segs=32, bevel_caps=0.004)
    # Side toggle switch plate
    add_box(bm_brass, (0.082, 0.03, 0.105), (0.012, 0.044, 0.052), bevel=0.003)
    link_mesh("c002_grinder_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 3. Clear Conical Bean Hopper
    bm_glass = bmesh.new()
    add_lathe(
        bm_glass,
        [(0.046, 0.358), (0.056, 0.388), (0.084, 0.448), (0.099, 0.544)],
        center=(0.0, 0.03, 0.0),
        segs=36,
        close_top=True,
    )
    link_mesh("c002_grinder_hopper", bm_glass, "clear_cafe_glass", uv_scale=2.0, cyl_uv=True, cyl_center=(0, .03))

    # 4. Roasted coffee in the hopper
    bm_beans = bmesh.new()
    add_lathe(
        bm_beans,
        [(0.042, 0.362), (0.052, 0.392), (0.078, 0.445), (0.084, 0.478), (0.035, 0.492)],
        center=(0.0, 0.03, 0.0),
        segs=36,
    )

    # The top layer of beans follows the slope of the loose grounds. Two halves
    # meet on either side of a shallow dark groove.
    coffee = bmesh.new()
    for i in range(28):
        a = 2.39996 * i
        r = .068 * math.sqrt((i + 1) / 28)
        z = .493 - max(0, r - .035) * (14 / 49)
        center = Vector((r * math.cos(a), .03 + r * math.sin(a), z))
        twist = Matrix.Rotation(a * 3.92, 4, 'Z')
        for side in (-1, 1):
            pos = center + twist @ Vector((0, side * .0021, 0))
            world = (Matrix.Translation(pos) @ twist
                     @ Matrix.Diagonal((.0095, .004, .0046, 1)))
            bmesh.ops.create_icosphere(coffee, subdivisions=2, radius=1.0, matrix=world)
    # More beans show along the sides of the sloping hopper.
    for j in range(5):
        z = .409 + j * .015
        r = (.052 + (z - .392) * 26 / 53 if z < .445 else .078 + (z - .445) * 6 / 33)
        count = 21 + j * 3
        for i in range(count):
            a = math.tau * (i + j * .47 + .18 * math.sin(i * 6.77 + j)) / count
            p = ((r - .001) * math.cos(a), .03 + (r - .001) * math.sin(a),
                 z + .004 * math.sin(14 * a + j))
            world = (Matrix.Translation(p) @ Matrix.Rotation(a, 4, 'Z')
                     @ Matrix.Rotation(.38 * math.sin(i * 3 + j), 4, 'X')
                     @ Matrix.Diagonal((.0032, .0081, .0052, 1)))
            bmesh.ops.create_icosphere(coffee, subdivisions=1, radius=1, matrix=world)
    link_mesh("c002_grinder_beans", bm_beans, "espresso_leather", uv_scale=3.0)
    link_mesh("c002_dark_roast", coffee, "warm_walnut_wood", uv_scale=5.3)

    # Indexed adjustment collar, fixed pointer and a flush, removable catch tray.
    marks, plate = bmesh.new(), bmesh.new()
    for i in range(36):
        a = math.tau * i / 36
        height = .013 if i % 3 == 0 else .007
        add_box(marks, (.08785 * math.sin(a), .03 - .08785 * math.cos(a), .326 + height / 2),
                (.002, .0016, height), rot_euler=(0, 0, a), bevel=.00028, bevel_segs=1)
    add_box(plate, (0, -.049, .306), (.009, .007, .017), bevel=.001)
    for k in range(-5, 6):
        add_box(marks, (k * .011, -.103, .051),
                (.0048, .039, .003), bevel=.0007, bevel_segs=1)
    # Striated case, stepped medallion and dispensing lever on the chute.
    for side in (-1, 1):
        for k in range(3):
            add_box(plate, (.042 * side, -.076, .199 + .011 * k),
                    (.004, .060, .004), bevel=.001)
    add_cyl(plate, (0, -.116, .222), (0, -.123, .222), .033, .030, bevel_caps=.001)
    add_cyl(marks, (0, -.122, .222), (0, -.126, .222), .025)
    add_cyl(plate, (0, -.123, .222), (0, -.130, .222), .011)
    add_box(plate, (0, -.131, .206), (.008, .008, .049), rot_euler=(.02, .64, 0), bevel=.002)
    for i in range(-3, 4):
        a = i * .38
        add_box(plate, (.021 * math.sin(a), -.126, .222 + .021 * math.cos(a)),
                (.0016, .001, .0037), rot_euler=(0, a, 0), bevel=0)
    link_mesh("c002_grind_index", marks, "dark_espresso_iron", uv_scale=3.0)
    link_mesh("c002_chute_trim", plate, "brushed_brass", uv_scale=2.6)

    # Side power toggle, rocker surround and a sage enamel band at the base.
    switch = bmesh.new()
    add_box(switch, (.089, .030, .105), (.013, .029, .041), bevel=.003)
    add_box(switch, (.098, .030, .104), (.014, .020, .031),
            rot_euler=(0, -.235, 0), bevel=.003)
    add_lathe(switch, [(.086, .051), (.089, .053), (.089, .066), (.086, .068)], center=(0, .03, 0))
    link_mesh("c002_power_switch", switch, "sage_glazed_ceramic", uv_scale=2.8)

    ground_scene()


build = build_part
