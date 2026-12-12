"""
c022 — Paneled Cafe Door
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sphere, ground_scene, link_mesh


def build_part():
    w, h = 0.98, 2.18

    # 1. Warm Walnut Door Jamb Frame, Stiles, Rails & Recessed Lower Panel
    bm_wood = bmesh.new()
    # Outer jamb posts + header
    for sx in (-w * 0.5 + 0.03, w * 0.5 - 0.03):
        add_box(bm_wood, (sx, 0.0, (h - .056) * .5), (.060, .128, h - .056), bevel=0.005)
    add_box(bm_wood, (0.0, 0.0, h - 0.03), (w, 0.13, 0.06), bevel=0.005)
    # Door leaf perimeter stiles & rails
    leaf_w = w - 0.12
    for sx in (-leaf_w * 0.5 + 0.055, leaf_w * 0.5 - 0.055):
        add_box(bm_wood, (sx, 0.0, h * 0.5 - 0.015), (0.11, 0.052, h - 0.07), bevel=0.005)
    # Bottom rail, lock rail (mid), top rail
    add_box(bm_wood, (0.0, 0.0, 0.13), (leaf_w - 0.16, 0.052, 0.22), bevel=0.004)
    add_box(bm_wood, (0.0, 0.0, 0.92), (leaf_w - 0.16, 0.052, 0.14), bevel=0.004)
    add_box(bm_wood, (0.0, 0.0, h - 0.11), (leaf_w - 0.16, 0.052, 0.12), bevel=0.004)
    # Lower raised decorative inset panel
    add_box(bm_wood, (0.0, 0.0, 0.54), (leaf_w - 0.20, 0.030, 0.62), bevel=0.004)
    add_box(bm_wood, (0.0, 0.0, 0.54), (leaf_w - 0.30, 0.044, 0.50), bevel=0.008)
    # Upper glass window muntin bars (2x3 grid)
    add_box(bm_wood, (0.0, 0.0, 1.50), (0.028, 0.038, 1.04), bevel=0.003)
    for mz in (1.32, 1.68):
        add_box(bm_wood, (0.0, 0.0, mz), (leaf_w - 0.20, 0.038, 0.028), bevel=0.003)
    link_mesh("c022_door_walnut", bm_wood, "warm_walnut_wood", uv_scale=1.28)

    # 2. Clear Upper Door Window Glass
    bm_glass = bmesh.new()
    add_box(bm_glass, (0.0, 0.0, 1.50), (leaf_w - 0.20, 0.009, 1.02), bevel=0.001)
    link_mesh("c022_door_glass", bm_glass, "clear_cafe_glass", uv_scale=1.1)

    # 3. Brushed Brass Kickplate, Twin Push/Pull Handles, Hinges & Threshold
    bm_brass = bmesh.new()
    # Low threshold sill strip grounded at z=0
    add_box(bm_brass, (0.0, 0.0, 0.008), (w - 0.02, 0.11, 0.016), bevel=0.003)
    # Front and back brass kickplates
    for sy in (-0.029, 0.029):
        add_box(bm_brass, (0.0, sy, 0.12), (leaf_w - 0.06, 0.006, 0.18), bevel=0.002)
    # Twin long cafe brass pull handles on both sides
    hx = leaf_w * 0.5 - 0.062
    for sy in (-1.0, 1.0):
        add_box(bm_brass, (hx, sy * 0.029, 1.02), (0.052, 0.006, 0.34), bevel=0.002)
        add_cyl(bm_brass, (hx, sy * 0.072, 0.89), (hx, sy * 0.072, 1.15), 0.011, 0.011, segs=32)
        for hz in (0.89, 1.15):
            add_cyl(bm_brass, (hx, sy * 0.028, hz), (hx, sy * 0.072, hz), 0.009, 0.009, segs=32)
            add_sphere(bm_brass, (hx, sy * 0.072, hz), 0.012, segs=32, rings=9)
    # 3 hinge barrels on left edge
    for hz in (0.36, 1.08, 1.80):
        add_cyl(bm_brass, (-leaf_w * 0.5, -0.028, hz - 0.045), (-leaf_w * 0.5, -0.028, hz + 0.045), 0.009, 0.009, segs=32)
    link_mesh("c022_door_brass", bm_brass, "brushed_brass", uv_scale=2.0)

    # A framed mail flap, recessed shadow and visible hinge pintles.
    slot, shadow = bmesh.new(), bmesh.new()
    for side in (-1, 1):
        y = side * .028
        for z in (.622, .702):
            add_box(slot, (0, y, z), (.311, .017, .021), bevel=.004)
        for x in (-.146, .146):
            add_box(slot, (x, y, .662), (.019, .016, .067), bevel=.003)
        add_box(shadow, (0, .024 * side, .662), (.279, .011, .062), bevel=.002)
        add_box(slot, (0, .031 * side, .664), (.265, .009, .048),
                rot_euler=(side * -.055, 0, 0), bevel=.002)
        for x in (-.092, .092):
            add_cyl(slot, (x - .022, .036 * side, .69), (x + .022, .036 * side, .69), .006)
        # Cast escutcheon under the pull with dark inset keyway.
        add_cyl(slot, (.368, side * .025, .785), (.368, side * .033, .785), .028, .024)
        add_cyl(shadow, (.368, side * .032, .791), (.368, side * .034, .791), .006, .006)
        add_box(shadow, (.368, side * .033, .780), (.007, .0023, .015), bevel=.0008)
    link_mesh("c022_mail_slot", slot, "brushed_brass", uv_scale=2.5)
    link_mesh("c022_recess", shadow, "dark_espresso_iron", uv_scale=1.9)

    # A pair of reeded escutcheons above and below the enamel handgrip.
    rosette, grip, molding = bmesh.new(), bmesh.new(), bmesh.new()
    for side in (-1, 1):
        add_lathe(grip, [(.011, .912), (.0145, .918), (.0145, 1.121), (.011, 1.128)],
                  center=(hx, .072 * side, 0), segs=36)
        for z in (.890, 1.15):
            add_cyl(rosette, (hx, side * .025, z), (hx, side * .037, z), .033, .029)
            add_cyl(grip, (hx, side * .036, z), (hx, side * .041, z), .022, .019)
            for i in range(12):
                a = math.tau * i / 12
                x, zz = hx + .025 * math.cos(a), z + .025 * math.sin(a)
                add_box(rosette, (x, side * .0368, zz), (.006, .002, .002),
                        rot_euler=(0, -a, 0), bevel=0)
        # Raised beading frames the lower panel and both sides of the light.
        for x in (-.295, .295):
            add_box(molding, (x, side * .017, .54), (.023, .018, .531), bevel=.004)
        for z in (.276, .804):
            add_box(molding, (0, side * .017, z), (.607, .019, .020), bevel=.004)
        for x in (-.313, .313):
            add_box(molding, (x, side * .021, 1.50), (.025, .016, 1.056), bevel=.004)
        for z in (1.32, 1.68):
            add_box(rosette, (0, side * .020, z), (.049, .007, .049),
                    rot_euler=(0, math.pi / 4, 0), bevel=.002)
            add_box(grip, (0, side * .0235, z), (.035, .006, .035),
                    rot_euler=(0, math.pi / 4, 0), bevel=.0016)
        for x in (-.365, 0, .365):
            for z in (.051, .188):
                add_cyl(rosette, (x, side * .030, z), (x, side * .035, z), .006, .004)
    link_mesh("c022_door_rosette", rosette, "brushed_brass", uv_scale=2.5)
    link_mesh("c022_enameled_pulls", grip, "sage_glazed_ceramic", uv_scale=2.4)
    link_mesh("c022_applied_molding", molding, "aged_oak_wood", uv_scale=1.2)

    ground_scene()


build = build_part
