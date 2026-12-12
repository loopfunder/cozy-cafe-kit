"""
c011 — Warm Wall Sconce
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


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
    # Backplate rests against Y = +0.12, extending forward toward -Y
    # 1. Brushed Brass Backplate, Gooseneck Arm & Shade Holder
    bm_brass = bmesh.new()
    # Turned wall rosette backplate (vertical disc facing -Y)
    add_cyl(bm_brass, (0.0, 0.12, 0.19), (0.0, 0.095, 0.19), 0.068, 0.062, segs=36, bevel_caps=0.005)
    add_cyl(bm_brass, (0.0, 0.098, 0.19), (0.0, 0.072, 0.19), 0.024, 0.018, segs=32)
    # Curved gooseneck arm sweeping forward and up then down to shade
    arm_pts = [
        (0.0, 0.080, 0.190),
        (0.0, 0.015, 0.215),
        (0.0, -0.055, 0.275),
        (0.0, -0.105, 0.305),
        (0.0, -0.130, 0.285),
        (0.0, -0.130, 0.230),
    ]
    add_sweep_tube(bm_brass, arm_pts, 0.009, segs=18)
    # Socket collar + stepped brass gallery above shade
    add_lathe(
        bm_brass,
        [(0.022, 0.210), (0.036, 0.200), (0.044, 0.185), (0.020, 0.182)],
        center=(0.0, -0.130, 0.0),
        segs=36,
    )
    # Lower wall bracket finial stem so backplate sits cleanly grounded at z=0
    add_cyl(bm_brass, (0.0, 0.105, 0.0), (0.0, 0.105, 0.135), 0.012, 0.008, segs=32)
    add_sphere(bm_brass, (0.0, 0.105, 0.014), 0.016, segs=32, rings=16)
    link_mesh("c011_sconce_brass", bm_brass, "brushed_brass", uv_scale=2.5)

    # 2. Fluted Clear/Opal Cafe Glass Tulip Shade
    bm_glass = bmesh.new()
    # Closed double wall around an unobstructed lower opening.
    shade = [(.095, .065), (.088, .095), (.072, .138), (.052, .172), (.040, .192)]
    turned_band(bm_glass, shade + [(r - .0035, z) for r, z in reversed(shade)],
                center=(0, -.130), segments=60)
    add_torus(bm_glass, (0.0, -0.130, 0.068), 0.094, 0.004, major_segs=36, minor_segs=12)
    link_mesh("c011_sconce_shade", bm_glass, "clear_cafe_glass", uv_scale=2.0, cyl_uv=True, cyl_center=(0.0, -0.130))

    # 3. Warm Glowing Edison Bulb Inside Shade
    bm_glow = bmesh.new()
    add_lathe(
        bm_glow,
        [(.004, .095), (.011, .097), (.019, .102), (.024, .109),
         (.028, .118), (.030, .130), (.029, .140), (.026, .150),
         (.021, .159), (.018, .166), (.018, .176)],
        center=(0.0, -0.130, 0.0),
        segs=32,
    )
    link_mesh("c011_sconce_bulb", bm_glow, "warm_amber_glow", uv_scale=2.2, cyl_uv=True, cyl_center=(0.0, -0.130))

    # A stepped porcelain lampholder bridges the arm, gallery and bulb neck.
    socket, glaze = bmesh.new(), bmesh.new()
    add_lathe(socket, [(.019, .164), (.021, .168), (.021, .190), (.017, .202)],
              center=(0, -.130, 0), segs=40)
    add_lathe(glaze, [(.017, .201), (.020, .209), (.017, .225), (.012, .235), (.012, .241)],
              center=(0, -.130, 0), segs=40)
    add_cyl(glaze, (0, .100, .190), (0, .090, .190), .055, .052, bevel_caps=.002)
    link_mesh("c011_sconce_socket", socket, "matte_cream_ceramic", uv_scale=3.5)
    add_lathe(glaze, [(.010, .026), (.016, .032), (.016, .044), (.011, .050)],
              center=(0, .105, 0), segs=36)
    link_mesh("c011_sage_rosette", glaze, "sage_glazed_ceramic", uv_scale=3.0)

    ribs, details = bmesh.new(), bmesh.new()
    for i in range(10):
        a = math.tau * i / 10
        path = [(r * math.cos(a), -.130 + r * math.sin(a), z) for r, z in shade]
        add_sweep_tube(ribs, path, .0018, segs=9)
        p = (.040 * math.cos(a), -.130 + .040 * math.sin(a), .187)
        add_cyl(details, p, (p[0], p[1], .194), .0031)
    add_torus(ribs, (0, -.130, .069), .097, .002, major_segs=64, minor_segs=12)
    add_torus(ribs, (0, .091, .19), .050, .0024, axis="Y", major_segs=48, minor_segs=12)
    for side in (-1, 1):
        add_cyl(details, (side * .039, .092, .19), (side * .039, .085, .19), .004)
    add_cyl(details, (0, -.130, .206), (0, -.130, .211), .024, .022)
    link_mesh("c011_shade_ribs", ribs, "brushed_brass", uv_scale=2.8)
    link_mesh("c011_socket_fittings", details, "dark_espresso_iron", uv_scale=2.9)

    ground_scene()


build = build_part
