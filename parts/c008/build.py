"""
c008 — Tufted Booth Bench
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_rounded_cushion, add_sweep_tube, ground_scene, link_mesh


def build_part():
    w = 1.48
    # 1. Warm Walnut Paneled Plinth, Back Shell & Side Wings
    bm_wood = bmesh.new()
    # Recessed plinth base
    add_box(bm_wood, (0.0, 0.02, 0.055), (w - 0.06, 0.56, 0.11), bevel=0.006)
    # Lower apron carcass
    add_box(bm_wood, (0.0, 0.0, 0.22), (w, 0.62, 0.24), bevel=0.008)
    # Full rear walnut back panel
    add_box(bm_wood, (0.0, 0.295, 0.52), (w, 0.055, 0.88), bevel=0.008)
    # Top crown molding rail
    add_box(bm_wood, (0.0, 0.285, 0.968), (w + 0.02, 0.09, 0.038), bevel=0.006)
    # Side sculpted walnut cheek panels
    for sx in (-w * 0.5 + 0.024, w * 0.5 - 0.024):
        add_box(bm_wood, (sx, 0.03, 0.42), (0.046, 0.62, 0.64), bevel=0.008)
        add_box(bm_wood, (sx, 0.19, 0.72), (0.046, 0.26, 0.48), bevel=0.008)
    link_mesh("c008_booth_wood", bm_wood, "warm_walnut_wood", uv_scale=1.0)

    # 2. Cognac Espresso Leather Seat Cushion & 6 Channel-Tufted Backrest Bolsters
    bm_leather = bmesh.new()
    # Plush main seat cushion
    add_rounded_cushion(bm_leather, (0.0, -0.02, 0.415), (w - 0.10, 0.54, 0.165), bevel=0.042, segs=3)
    # 6 vertical channel-tufted backrest cushions
    n_channels = 6
    cw = (w - 0.12) / n_channels
    # Soften the channel edges and pull the upholstery in around every
    # button. Cross sections follow the real button heights.
    tuft_z = (.575, .706, .841)
    bolsters = [-.5 * (w - .12) + (i + .5) * cw for i in range(n_channels)]
    def rounded(v):
        return math.copysign(abs(v) ** .75, v)

    heights = [.461, .475, .498] + [z + dz for z in tuft_z
                                        for dz in (-.041, -.017, 0, .017, .041)] + [.900, .920, .930]
    for x in bolsters:
        rows = []
        for z in heights:
            row = []
            dz = min(z - .461, .930 - z)
            taper = .86 + .14 * math.sin(min(1, dz / .041) * math.pi / 2)
            for i in range(20):
                a = math.tau * i / 20
                dx = (cw / 2 - .003) * taper * rounded(math.sin(a))
                y = .205 - .077 * taper * rounded(math.cos(a))
                if y < .205:
                    d = min(abs(z - h) for h in tuft_z)
                    y += .014 * math.exp(-(dx * dx + d * d) / .00066)
                row.append(bm_leather.verts.new((x + dx, y, z)))
            if rows:
                previous = rows[-1]
                for i in range(20):
                    bm_leather.faces.new((previous[i - 1], previous[i], row[i], row[i - 1]))
            rows.append(row)
        bm_leather.faces.new(list(reversed(rows[0])))
        bm_leather.faces.new(rows[-1])
    # Padded side armrests
    for sx in (-w * 0.5 + 0.024, w * 0.5 - 0.024):
        add_rounded_cushion(bm_leather, (sx, -0.06, 0.745), (0.068, 0.40, 0.055), bevel=0.018, segs=3)
    link_mesh("c008_booth_leather", bm_leather, "espresso_leather", uv_scale=1.5)

    # 3. Brushed Brass Kickplate Trim & Upholstery Tuft Buttons
    bm_brass = bmesh.new()
    add_box(bm_brass, (0.0, -0.265, 0.045), (w - 0.06, 0.012, 0.078), bevel=0.002)
    # Front corner brass leg caps
    for sx in (-w * 0.5 + 0.05, w * 0.5 - 0.05):
        add_cyl(bm_brass, (sx, -0.24, 0.0), (sx, -0.24, 0.09), 0.018, 0.018, segs=32)
    link_mesh("c008_booth_brass", bm_brass, "brushed_brass", uv_scale=2.4)

    studs = bmesh.new()
    for x in bolsters:
        for z in tuft_z:
            add_cyl(studs, (x, .146, z), (x, .132, z), .012, .0095)
    link_mesh("c008_brass_studs", studs, "brushed_brass", uv_scale=3.2)

    # Terracotta welt around the seat, padded arms and each channel cap.
    piping = bmesh.new()
    for z in (.371, .458):
        add_sweep_tube(piping, [
            (-.664, .144, z), (-.687, -.201, z), (-.681, -.271, z),
            (-.656, -.289, z), (-.475, -.290, z), (0, -.290, z),
            (.475, -.290, z), (.656, -.289, z), (.681, -.271, z),
            (.687, -.201, z), (.664, .144, z),
        ], .0044, segs=9, smooth_curve=False)
    for x in bolsters:
        path = []
        for k in range(19):
            a = math.pi * (k / 18 - .5) * .82
            z = .887 + .027 * math.cos(a)
            tip = .86 + .14 * math.sin((.930 - z) * math.pi / .082)
            dx = (cw / 2 - .003) * tip * math.copysign(abs(math.sin(a)) ** .75, a)
            y = .205 - .077 * tip * math.cos(a) ** .75
            path.append((x + dx, y, z))
        add_sweep_tube(piping, path, .0029, segs=8)
    for side in (-1, 1):
        add_cyl(piping, (side * .747, -.246, .754), (side * .747, .122, .754), .004)
    link_mesh("c008_welt_piping", piping, "terracotta_clay", uv_scale=2.5)

    # Recessed rear panels and a three-piece enamel ornament on the apron.
    panels, trim = bmesh.new(), bmesh.new()
    for x in (-.478, 0, .478):
        add_box(panels, (x, .322, .535), (.444, .013, .730), bevel=.004)
        for z in (.192, .878):
            add_box(trim, (x, .328, z), (.400, .004, .006), bevel=.001)
    for x in (-.619, .619):
        add_box(trim, (x, -.310, .220), (.065, .009, .065),
                rot_euler=(0, math.pi / 4, 0), bevel=.003)
        add_box(panels, (x, -.315, .220), (.045, .006, .045),
                rot_euler=(0, math.pi / 4, 0), bevel=.0017)
    for z in (.202, .238):
        add_box(trim, (0, -.309, z), (1.132, .008, .005), bevel=.001)
    link_mesh("c008_enamel_insets", panels, "sage_glazed_ceramic", uv_scale=1.5)
    link_mesh("c008_apron_fillets", trim, "brushed_brass", uv_scale=2.3)

    ground_scene()


build = build_part
