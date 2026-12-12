"""
c004 — L-Shaped Espresso Counter
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sweep_tube, ground_scene, link_mesh


def build_part():
    # L-shape footprint centered roughly around origin:
    # Main front run: X in [-1.25, +1.25], Y in [-0.70, 0.05] (2.50m x 0.75m)
    # Side return wing: X in [0.55, +1.25], Y in [0.05, +0.78] (0.70m x 0.73m)
    counter_h = 0.90

    # 1. Warm Walnut Main Carcass, Vertical Decorative Fluted Slats & Interior Shelves
    bm_wood = bmesh.new()
    # Kickplate recessed base
    add_box(bm_wood, (0.0, -0.32, 0.05), (2.42, 0.66, 0.10), bevel=0.004)
    add_box(bm_wood, (0.89, 0.38, 0.05), (0.62, 0.76, 0.10), bevel=0.004)
    # Main cabinet body (front run)
    add_box(bm_wood, (0.0, -0.32, 0.49), (2.46, 0.70, 0.80), bevel=0.008)
    # Return wing body
    add_box(bm_wood, (0.89, 0.39, 0.49), (0.68, 0.74, 0.80), bevel=0.008)
    # Vertical decorative oak/walnut fluted slats along front face (Y = -0.68)
    for i in range(31):
        sx = -1.20 + i * 0.08
        add_box(bm_wood, (sx, -0.678, 0.49), (0.042, 0.022, 0.74), bevel=0.004, bevel_segs=1)
    # Vertical slats along right outer face (X = +1.238)
    for i in range(18):
        sy = -0.62 + i * 0.08
        add_box(bm_wood, (1.238, sy, 0.49), (0.022, 0.042, 0.74), bevel=0.004, bevel_segs=1)
    # Left end decorative frame panel
    add_box(bm_wood, (-1.235, -0.32, 0.49), (0.026, 0.68, 0.78), bevel=0.005)
    # Interior barista shelves on rear face
    add_box(bm_wood, (-0.34, 0.06, 0.34), (1.72, 0.12, 0.028), bevel=0.004)
    add_box(bm_wood, (-0.34, 0.06, 0.62), (1.72, 0.12, 0.028), bevel=0.004)
    link_mesh("c004_counter_walnut", bm_wood, "warm_walnut_wood", uv_scale=0.9)

    # 2. Honed Carrara Marble L-Shaped Countertop Slab & Waterfall Trim
    bm_marble = bmesh.new()
    # One continuous L-shaped marble work surface. Sweeping the eased
    # edge around six corner arcs avoids overlapping faces at the elbow.
    corners = [(-1.25, -.70, 180, 1), (1.25, -.70, 270, 1), (1.25, .75, 0, 1),
               (.53, .75, 90, 1), (.47, .10, 0, -1), (-1.25, .04, 90, 1)]
    rows = []
    for z, inset in ((0, .006), (.002, .002), (.006, 0), (.038, 0), (.042, .002), (.044, .006)):
        row = []
        for x, y, start, turn in corners:
            radius = .030 - inset * turn
            for step in range(7):
                a = math.radians(start + turn * 15 * step)
                row.append(bm_marble.verts.new((x + radius * math.cos(a),
                                               y + radius * math.sin(a), counter_h + z)))
        if rows:
            prev = rows[-1]
            for i in range(len(row)):
                bm_marble.faces.new((prev[i - 1], prev[i], row[i], row[i - 1]))
        rows.append(row)
    bm_marble.faces.new(list(reversed(rows[0])))
    bm_marble.faces.new(rows[-1])
    # Raised customer order pass ledge on left half
    add_box(bm_marble, (-0.58, -0.60, counter_h + 0.135), (1.36, 0.26, 0.032), bevel=0.006)
    link_mesh("c004_counter_marble", bm_marble, "marble_countertop", uv_scale=0.85)

    # 3. Brushed Brass Customer Footrail, Stanchions & Order-Ledge Risers
    bm_brass = bmesh.new()
    # Main front footrail bar (Y = -0.80, Z = 0.17)
    add_cyl(bm_brass, (-1.20, -0.80, 0.17), (1.20, -0.80, 0.17), 0.018, 0.018, segs=32)
    # Side footrail return
    add_cyl(bm_brass, (1.36, -0.66, 0.17), (1.36, 0.72, 0.17), 0.018, 0.018, segs=32)
    # Mitred corner return
    add_cyl(bm_brass, (1.20, -0.80, 0.17), (1.36, -0.66, 0.17), 0.018, 0.018, segs=32)
    # Floor-anchored footrail brackets along front
    for bx in (-1.10, -0.38, 0.38, 1.10):
        add_cyl(bm_brass, (bx, -0.80, 0.0), (bx, -0.80, 0.17), 0.014, 0.014, segs=32)
        add_cyl(bm_brass, (bx, -0.80, 0.0), (bx, -0.80, 0.016), 0.036, 0.032, segs=32)
        add_cyl(bm_brass, (bx, -0.80, 0.17), (bx, -0.67, 0.17), 0.013, 0.013, segs=32)
    # Side footrail brackets
    for by in (-0.50, 0.10, 0.65):
        add_cyl(bm_brass, (1.36, by, 0.0), (1.36, by, 0.17), 0.014, 0.014, segs=32)
        add_cyl(bm_brass, (1.36, by, 0.0), (1.36, by, 0.016), 0.036, 0.032, segs=32)
        add_cyl(bm_brass, (1.36, by, 0.17), (1.23, by, 0.17), 0.013, 0.013, segs=32)
    # Brass risers supporting the customer order pass ledge
    for rx in (-1.16, -0.58, 0.0):
        add_cyl(bm_brass, (rx, -0.60, counter_h + 0.04), (rx, -0.60, counter_h + 0.125), 0.016, 0.016, segs=32)
    # Upper brass reveal trim strip under marble slab
    add_box(bm_brass, (0.0, -0.678, counter_h - 0.012), (2.48, 0.018, 0.020), bevel=0.003)
    link_mesh("c004_counter_brass", bm_brass, "brushed_brass", uv_scale=1.6)

    # A dark recessed shadow line supports the two marble slabs.
    reveal, trim = bmesh.new(), bmesh.new()
    add_box(reveal, (0, -.32, .895), (2.46, .70, .014), bevel=.003)
    add_box(reveal, (.89, .397, .895), (.672, .736, .014), bevel=.003)
    for x, y in ((1.226, .086), (1.226, .68)):
        add_box(reveal, (x, y, .49), (.021, .019, .795), bevel=.003)
    for z in (.134, .852):
        add_box(trim, (0, -.687, z), (2.456, .010, .012), bevel=.002)
        add_box(trim, (1.248, .065, z), (.009, 1.354, .012), bevel=.002)
    # Stiffening brackets and grippable shelf lips.
    for z in (.34, .62):
        for x in (-1.10, -.52, .02, .42):
            add_cyl(reveal, (x, .023, z - .107), (x, .104, z - .012), .008)
        add_box(trim, (-.34, .119, z), (1.714, .007, .018), bevel=.002)
    link_mesh("c004_counter_reveal", reveal, "dark_espresso_iron", uv_scale=1.4)

    # Stacks of demitasses and saucers on the working side.
    cups = bmesh.new()
    for x in (-1.070, -.947, -.824, .145, .268):
        for j in range(2):
            add_lathe(cups, [(.034, 0), (.035, .004), (.030, .043), (.024, .053),
                             (.020, .054), (.020, .059)],
                      center=(x, .076, .634 + .058 * j), segs=32)
            add_sweep_tube(cups, [
                (x + .031, .076, .646 + .058 * j), (x + .048, .076, .647 + .058 * j),
                (x + .050, .076, .664 + .058 * j), (x + .028, .076, .675 + .058 * j),
            ], .0046, segs=10)
    for j in range(6):
        add_lathe(cups, [(.038, 0), (.062, .012), (.065, .017), (.062, .019), (.036, .007)],
                  center=(-.677, .094, .354 + .0066 * j), segs=32)
    link_mesh("c004_cup_stock", cups, "matte_cream_ceramic", uv_scale=3)

    # Speakeasy-style porcelain roundel with raised, steam-bent brass linework.
    enamel = bmesh.new()
    add_cyl(trim, (0, -.682, .492), (0, -.707, .492), .269, .263, segs=80, bevel_caps=.004)
    add_cyl(enamel, (0, -.703, .492), (0, -.711, .492), .249, segs=80)
    for j in range(3):
        for side in (-1, 1):
            width = .568 - j * .091
            add_box(trim, ((.29 + width / 2) * side, -.691, .505 - .035 * j),
                    (width, .012, .011), bevel=.003)
    add_sweep_tube(trim, [(-.126, -.711, .511), (-.103, -.711, .436),
                          (-.047, -.711, .390), (.016, -.711, .390),
                          (.078, -.711, .436), (.10, -.711, .511)], .009, segs=12)
    add_sweep_tube(trim, [(.094, -.711, .494), (.143, -.711, .493),
                          (.143, -.711, .452), (.074, -.711, .436)], .008, segs=12)
    for width, z in ((.237, .510), (.23, .357)):
        add_cyl(trim, (-width / 2 - .013, -.711, z), (width / 2 - .013, -.711, z), .009)
    for x in (-.064, -.011, .042):
        add_sweep_tube(trim, [
            (x, -.711, .555), (x + .012, -.711, .580),
            (x - .009, -.711, .616), (x, -.711, .642),
        ], .0072, segs=12)
    link_mesh("c004_counter_roundel", enamel, "sage_glazed_ceramic", uv_scale=1.8)
    link_mesh("c004_gilt_linework", trim, "brushed_brass", uv_scale=1.7)

    ground_scene()


build = build_part
