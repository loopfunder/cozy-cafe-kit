"""
c020 — Striped Cafe Storefront Awning
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sphere, add_sweep_tube, ground_scene, link_mesh


def build_part():
    w = 2.32
    # Awning slopes from wall back (y = +0.46, z = 0.86) down to front eave (y = -0.50, z = 0.24)
    slope_dy = 0.96
    slope_dz = 0.62
    stripes = 16
    stripe = w / stripes
    # The approved cloth contains eight stripes in one horizontal repeat.
    texture_scale = stripes / (8 * w)

    def canopy(t):
        return -.50 + slope_dy * t, .24 + slope_dz * t - .026 * math.sin(math.pi * t)

    def sew(bm, rows):
        for bottom, top in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((bottom[k - 1], bottom[k], top[k], top[k - 1]))
        bm.faces.new(list(reversed(rows[0])))
        bm.faces.new(rows[-1])

    # 1. Forest-Green & Cream Striped Woven Canvas Canopy & Scalloped Valance
    bm_canvas = bmesh.new()
    # Give the canvas a little catenary sag under tension.
    roof = []
    for i in range(25):
        y, z = canopy(i / 24)
        roof.append([bm_canvas.verts.new((x, y, z + dz))
                     for x, dz in ((-w / 2, -.010), (w / 2, -.010),
                                   (w / 2, .010), (-w / 2, .010))])
    sew(bm_canvas, roof)
    # Tailored side gussets follow the canopy instead of piercing it.
    for side in (-1, 1):
        rows = []
        for j in range(25):
            y, z = canopy(.025 + .965 * j / 24)
            rows.append([bm_canvas.verts.new((side * (w / 2 - inset), y, level))
                         for inset, level in ((.002, .239), (.016, .239),
                                              (.016, z - .004), (.002, z - .004))])
        sew(bm_canvas, rows)
    link_mesh("c020_awning_canvas", bm_canvas, "awning_stripe_canvas", uv_scale=texture_scale)

    # Cut a single continuous valance. Each scallop follows one stripe
    # exactly, including at the two edges of the cloth.
    valance, piping = bmesh.new(), bmesh.new()
    hem = []
    for j in range(stripes):
        arc = []
        for k in range(17):
            angle = math.pi * k / 16
            x = -w / 2 + stripe * (j + .5 - .5 * math.cos(angle))
            z = .047 - .084 * math.sin(angle)
            arc.append((x, -.510, z + .006))
            if j > 0 and k == 0:
                continue
            hem.append([valance.verts.new((x, y, level)) for y, level in
                        ((-.511, z), (-.493, z), (-.493, .245), (-.511, .245))])
        add_sweep_tube(piping, arc, .0046, segs=8, smooth_curve=False)
    sew(valance, hem)
    add_cyl(piping, (-w / 2, -.508, .211), (w / 2, -.508, .211), .007)
    link_mesh("c020_valance_scallops", valance, "awning_stripe_canvas", uv_scale=texture_scale)
    link_mesh("c020_awning_piping", piping, "matte_cream_ceramic", uv_scale=2.1)

    # 2. Dark Espresso Iron Wall Ledger, Side Scroll Brackets & Front Eave Bar
    bm_iron = bmesh.new()
    # Rear wall mounting header bar
    add_box(bm_iron, (0.0, 0.47, 0.86), (w + 0.06, 0.045, 0.065), bevel=0.005)
    # Front horizontal support roller tube
    add_cyl(bm_iron, (-w * 0.5 - 0.03, -0.48, 0.24), (w * 0.5 + 0.03, -0.48, 0.24), 0.016, 0.016, segs=32)
    # 3 structural side/center iron wall support arms + curved scroll braces
    for sx in (-w * 0.5 + 0.03, 0.0, w * 0.5 - 0.03):
        add_cyl(bm_iron, (sx, 0.47, 0.24), (sx, -0.48, 0.24), 0.014, 0.014, segs=32)
        add_cyl(bm_iron, (sx, 0.47, 0.02), (sx, 0.47, 0.86), 0.016, 0.016, segs=32)
        # Diagonal knee brace
        add_cyl(bm_iron, (sx, 0.47, 0.04), (sx, -0.18, 0.24), 0.011, 0.011, segs=32)
        # Wall mounting plates
        add_box(bm_iron, (sx, 0.485, 0.05), (0.055, 0.016, 0.09), bevel=0.003)
    link_mesh("c020_awning_iron", bm_iron, "dark_espresso_iron", uv_scale=1.6)

    # 3. Brushed Brass Roller Finials & Tie-Rod Bolts
    bm_brass = bmesh.new()
    for sx in (-w * 0.5 - 0.035, w * 0.5 + 0.035):
        add_sphere(bm_brass, (sx, -0.48, 0.24), 0.026, segs=32, rings=16)
    # Brass end caps on the ledger, matching the two finials.
    for x in (-1.16, 1.16):
        add_cyl(bm_brass, (x, .447, .86), (x, .440, .86), .018, .016)
    link_mesh("c020_awning_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # Cast scroll brackets under the two end gussets, with captive bolt
    # heads at the wall and ceramic bushings behind the roller finials.
    brackets, fittings = bmesh.new(), bmesh.new()
    for side in (-1, 1):
        x = side * 1.13
        add_cyl(fittings, (x, -.48, .24), (side * 1.173, -.48, .24), .025, .025)
        for y, z in ((.47, .051), (.47, .24), (.47, .80)):
            add_cyl(fittings, (x, y, z), (x, y - .027, z), .017, .014)
        pts = [(x, y, z) for y, z in ((.47, .044), (.33, .046), (.203, .102),
                                        (.127, .184), (.048, .218), (-.002, .193),
                                        (.014, .150), (.053, .157))]
        add_sweep_tube(brackets, pts, .008, segs=12)
    link_mesh("c020_scroll_braces", brackets, "dark_espresso_iron", uv_scale=1.6)
    link_mesh("c020_roller_collars", fittings, "sage_glazed_ceramic", uv_scale=2.2)

    ground_scene()


build = build_part
