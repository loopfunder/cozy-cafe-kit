"""
c007 — Bentwood Cafe Chair
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_sweep_tube, add_torus, ground_scene, link_mesh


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
    seat_z = 0.455
    seat_r = 0.21

    # 1. Warm Walnut Steam-Bent Frame, Legs, Arch Backrest & Ring Stretcher
    bm_wood = bmesh.new()
    # Front tapered slightly splayed legs
    for sx in (-1.0, 1.0):
        add_cyl(bm_wood, (sx * 0.175, -0.175, 0.0), (sx * 0.145, -0.140, seat_z - 0.012), 0.013, 0.015, segs=32)
    # Continuous rear legs curving up into the iconic Thonet outer arch backrest
    arch_pts = []
    # Left rear leg up to seat
    arch_pts.append((-0.178, 0.188, 0.0))
    arch_pts.append((-0.165, 0.162, 0.24))
    arch_pts.append((-0.158, 0.148, seat_z))
    arch_pts.append((-0.162, 0.172, 0.64))
    # Top arch over 13 smooth steps
    for i in range(13):
        t = i / 12.0
        ang = math.pi * (1.0 - t)
        x = 0.162 * math.cos(ang)
        z = 0.72 + 0.155 * math.sin(ang)
        y = 0.185 + 0.032 * math.sin(ang)
        arch_pts.append((x, y, z))
    arch_pts.append((0.162, 0.172, 0.64))
    arch_pts.append((0.158, 0.148, seat_z))
    arch_pts.append((0.165, 0.162, 0.24))
    arch_pts.append((0.178, 0.188, 0.0))
    add_sweep_tube(bm_wood, arch_pts, 0.014, segs=18)

    # Inner U-shaped bentwood backrest loop
    inner_pts = []
    inner_pts.append((-0.108, 0.142, seat_z))
    inner_pts.append((-0.105, 0.162, 0.62))
    for i in range(11):
        t = i / 10.0
        ang = math.pi * (1.0 - t)
        x = 0.105 * math.cos(ang)
        z = 0.68 + 0.115 * math.sin(ang)
        y = 0.175 + 0.025 * math.sin(ang)
        inner_pts.append((x, y, z))
    inner_pts.append((0.105, 0.162, 0.62))
    inner_pts.append((0.108, 0.142, seat_z))
    add_sweep_tube(bm_wood, inner_pts, 0.0115, segs=16)

    # Circular bentwood under-seat apron ring & lower leg stretcher ring
    add_torus(bm_wood, (0.0, 0.0, seat_z - 0.022), 0.185, 0.012, major_segs=36, minor_segs=14)
    add_torus(bm_wood, (0.0, 0.0, 0.175), 0.229, 0.010, major_segs=36, minor_segs=14)
    link_mesh("c007_chair_frame", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 2. Aged oak seat hoop
    bm_seat = bmesh.new()
    # Steam-bent outer ring holds the ends of the reeds.
    turned_band(bm_seat, [
        (seat_r - .008, seat_z - .016), (seat_r, seat_z - .008),
        (seat_r, seat_z + .006), (seat_r - .014, seat_z + .014),
        (.166, seat_z + .013), (.158, seat_z + .009), (.158, seat_z - .015),
    ], segments=64)
    link_mesh("c007_chair_seat", bm_seat, "aged_oak_wood", uv_scale=1.8, cyl_uv=True)

    # 3. Brushed Brass Foot Ferrules
    bm_brass = bmesh.new()
    for fx, fy in ((-0.175, -0.175), (0.175, -0.175), (-0.178, 0.188), (0.178, 0.188)):
        add_cyl(bm_brass, (fx, fy, 0.0), (fx, fy, 0.036), 0.014, 0.015, segs=32)
        add_cyl(bm_brass, (fx, fy, .032), (fx, fy, .038), .0156, .0166, bevel_caps=.001)
    link_mesh("c007_chair_ferrules", bm_brass, "brushed_brass", uv_scale=3.0)

    # Woven cane with real openings. Opposite strips pass over and under
    # one another and drape slightly toward the center of the seat.
    weave, warp = bmesh.new(), bmesh.new()
    pitch = .0162
    for axis, reed in enumerate((weave, warp)):
        for row in range(-9, 10):
            y = row * pitch
            extent = math.sqrt(.167 ** 2 - y * y)
            n = math.floor((extent - .004) / pitch)
            stops = [-extent] + [j * pitch for j in range(-n, n + 1)] + [extent]
            rows = []
            for x in stops:
                deflection = .009 * (x * x + y * y) / (.167 ** 2)
                weave_z = .0023 * math.cos(math.pi * (x / pitch + row + axis))
                height = seat_z - .004 + deflection + weave_z
                ring = []
                for u, v in ((-.00435, -.0007), (.00435, -.0007), (.00435, .0007), (-.00435, .0007)):
                    pt = (x, y + u, height + v) if axis == 0 else (y + u, x, height + v)
                    ring.append(reed.verts.new(pt))
                if rows:
                    for k in range(4):
                        reed.faces.new((rows[-1][k - 1], rows[-1][k], ring[k], ring[k - 1]))
                rows.append(ring)
            reed.faces.new(list(reversed(rows[0])))
            reed.faces.new(rows[-1])
    link_mesh("c007_woven_seat", weave, "aged_oak_wood", uv_scale=2.3)
    link_mesh("c007_cane_warp", warp, "matte_cream_ceramic", uv_scale=2.1)

    # Brackets tie the under-seat ring to each leg. Brass buttons pick up
    # the café's sage palette on the outside face of the back.
    supports, buttons = bmesh.new(), bmesh.new()
    for sign in (-1, 1):
        for end in (-1, 1):
            add_cyl(supports, (sign * .161, end * .154, .353),
                    (sign * .117, end * .113, .445), .010, .013)
        add_cyl(supports, (sign * .160, .154, .568), (sign * .109, .157, .568), .010)
        for z, y in ((.568, .161), (.720, .185)):
            add_cyl(supports, (sign * .157, y, z), (sign * .177, y, z), .0125, .0105)
            add_cyl(buttons, (sign * .175, y, z), (sign * .179, y, z), .0087, .006)
    link_mesh("c007_seat_supports", supports, "brushed_brass", uv_scale=2.5)
    link_mesh("c007_pivot_caps", buttons, "sage_glazed_ceramic", uv_scale=2.8)

    ground_scene()


build = build_part
