"""
c026 — Napkin and Sugar Caddy
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from mathutils import Vector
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
    # 1. Warm Walnut Compartmentalized Tabletop Caddy Box
    bm_wood = bmesh.new()
    add_box(bm_wood, (0.0, 0.0, 0.009), (0.22, 0.145, 0.018), bevel=0.004)
    # Front, back, side walls & interior divider
    add_box(bm_wood, (0.0, -0.066, 0.044), (0.22, 0.014, 0.068), bevel=0.003)
    add_box(bm_wood, (0.0, 0.066, 0.056), (0.22, 0.014, 0.092), bevel=0.003)
    add_box(bm_wood, (-0.103, 0.0, 0.050), (0.014, 0.145, 0.080), bevel=0.003)
    add_box(bm_wood, (0.103, 0.0, 0.050), (0.014, 0.145, 0.080), bevel=0.003)
    add_box(bm_wood, (0.010, 0.0, 0.044), (0.012, 0.124, 0.066), bevel=0.002)
    link_mesh("c026_caddy_walnut", bm_wood, "warm_walnut_wood", uv_scale=3.0)

    # 2. Brushed Brass Center Carry Loop & Sugar Pourer Lid
    bm_brass = bmesh.new()
    loop_pts = [(.010, -.064, .074)]
    for i in range(33):
        t = i * math.pi / 32
        loop_pts.append((.010, -.064 * math.cos(t), .106 + .050 * math.sin(t)))
    loop_pts.append((.010, .064, .084))
    add_sweep_tube(bm_brass, loop_pts, .0045, segs=18)
    # Threaded cap and a rolled lip around the shaker plate.
    turned_band(bm_brass, [
        (.0295, .112), (.031, .113), (.031, .124), (.026, .136),
        (.023, .139), (.022, .139), (.022, .134), (.028, .122), (.027, .112),
    ], center=(.058, 0), segments=64)
    for z in (.114, .123):
        add_torus(bm_brass, (.058, 0, z), .0308, .00095, minor_segs=12)
    link_mesh("c026_caddy_brass", bm_brass, "brushed_brass", uv_scale=3.8)

    # 3. Clear Fluted Glass Sugar Dispenser Jar (Right Bay)
    bm_glass = bmesh.new()
    add_lathe(bm_glass, [
        (.027, .018), (.031, .021), (.032, .030), (.031, .102), (.026, .114),
        (.023, .114), (.027, .101), (.028, .029), (.025, .022),
    ], center=(.058, 0, 0), segs=64)
    for v in bm_glass.verts:
        x, y, z = v.co
        if .025 < z < .106 and math.hypot(x - .058, y) > .030:
            a = math.atan2(y, x - .058)
            fluting = .00082 * math.sin(16 * a)
            v.co.x += fluting * math.cos(a)
            v.co.y += fluting * math.sin(a)
    link_mesh("c026_caddy_sugar_jar", bm_glass, "clear_cafe_glass", uv_scale=3.0, cyl_uv=True, cyl_center=(0.058, 0.0))

    # 4. Folded Woven Linen Cafe Napkins (Left Bay)
    bm_linen = bmesh.new()
    # Staggered folds taper toward the base of the napkin rack.
    folded = bmesh.new()
    for i in range(5):
        x = -.081 + i * .0168
        y = .0036 * math.sin(i * 1.97)
        z = .126 + .007 * math.sin(i * 1.73)
        for side in (-1, 1):
            add_box(bm_linen, (x + side * .003, y, (.0177 + z) / 2),
                    (.0059, .106, z - .0177), bevel=.0018)
        add_cyl(folded, (x, y - .0525, z), (x, y + .0525, z), .0054)
        # A smaller turned-under edge makes the two layers readable from above.
        add_cyl(folded, (x + .0051, y - .052, z - .007),
                (x + .0051, y + .052, z - .007), .0018)
    link_mesh("c026_fold_edges", folded, "woven_linen", uv_scale=3.8)
    link_mesh("c026_caddy_napkins", bm_linen, "woven_linen", uv_scale=3.5)

    # 5. Granulated sugar seated on the inside of the dispenser
    bm_cream = bmesh.new()
    add_cyl(bm_cream, (0.058, 0.0, 0.0219), (0.058, 0.0, 0.093), 0.0255, 0.026, segs=32)
    link_mesh("c026_caddy_sugar_fill", bm_cream, "matte_cream_ceramic", uv_scale=4.0, cyl_uv=True, cyl_center=(.058, 0))

    # Eight through-holes and a central pouring aperture. Each sector of the circular plate has one
    # continuous inner wall and a top and bottom annulus around its hole.
    plate = bmesh.new()
    for i in range(8):
        a = math.tau * i / 8
        ax = Vector((math.cos(a), math.sin(a), 0))
        ay = Vector((-math.sin(a), math.cos(a), 0))
        contour = []
        for j in range(8):
            angle = math.pi * (j / 32 - 1 / 8)
            contour.append((.0225 * math.cos(angle), .0225 * math.sin(angle)))
        for j in range(8):
            radius = .0225 - .016 * j / 8
            contour.append((radius * math.cos(math.pi / 8), radius * math.sin(math.pi / 8)))
        for j in range(8):
            angle = math.pi * (1 / 8 - j / 32)
            contour.append((.0065 * math.cos(angle), .0065 * math.sin(angle)))
        for j in range(8):
            radius = .0065 + .016 * j / 8
            contour.append((radius * math.cos(math.pi / 8), -radius * math.sin(math.pi / 8)))
        walls = []
        for z in (.135, .137):
            p = Vector((.058, 0, z))
            outer = [plate.verts.new(p + ax * x + ay * y) for x, y in contour]
            hole = []
            for j in range(32):
                theta = math.tau * (j - 4) / 32
                hole.append(plate.verts.new(p + ax * (.014 + .0024 * math.cos(theta))
                                            + ay * (.0024 * math.sin(theta))))
            for j in range(32):
                plate.faces.new((outer[j - 1], outer[j], hole[j], hole[j - 1]))
            walls.append((outer, hole))
        for j in range(32):
            # Adjacent sectors share the two radial seams.
            for k in (0, 1):
                if k == 0 and (j - 1) % 32 // 8 in (1, 3):
                    continue
                b, t = walls[0][k], walls[1][k]
                plate.faces.new((b[j - 1], b[j], t[j], t[j - 1]))
    bmesh.ops.remove_doubles(plate, verts=list(plate.verts), dist=.000001)
    link_mesh("c026_jar_perforations", plate, "brushed_brass", uv_scale=4.4)

    trim = bmesh.new()
    for side in (-1, 1):
        add_cyl(trim, (.010, side * .071, .070), (.010, side * .076, .070), .008, .007)
        add_box(trim, (side * .055, -.0732, .050), (.083, .002, .0024), bevel=.00055)
    for dx in (-.085, -.048, -.011):
        add_cyl(trim, (dx, -.071, .025), (dx, -.074, .025), .0024)
    link_mesh("c026_caddy_trim", trim, "brushed_brass", uv_scale=4)

    ground_scene()


build = build_part
