"""
c010 — Pendant Globe Lamp
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_cyl, add_lathe, add_sphere, add_sweep_tube, add_torus, ground_scene, link_mesh


def build_part():
    globe_r = 0.145
    globe_cz = globe_r + 0.005

    # 1. Clear / Opal Cafe Glass Globe
    bm_glass = bmesh.new()
    add_sphere(bm_glass, (0.0, 0.0, globe_cz), globe_r, segs=40, rings=24)
    link_mesh("c010_pendant_globe", bm_glass, "clear_cafe_glass", uv_scale=1.8, cyl_uv=True)

    # 2. Warm Amber Tungsten Edison Bulb Inside Globe
    bm_glow = bmesh.new()
    add_lathe(
        bm_glow,
        [
            (.005, globe_cz - .045),
            (.014, globe_cz - .043),
            (.023, globe_cz - .039),
            (.031, globe_cz - .031),
            (.036, globe_cz - .020),
            (.037, globe_cz - .009),
            (.036, globe_cz + .003),
            (.029, globe_cz + .024),
            (.020, globe_cz + .043),
            (.016, globe_cz + .056),
            (.016, globe_cz + .068),
        ],
        center=(0.0, 0.0, 0.0),
        segs=32,
    )
    link_mesh("c010_pendant_bulb", bm_glow, "warm_amber_glow", uv_scale=2.0, cyl_uv=True)

    # 3. Stepped Brushed Brass Gallery Fitter, Socket, Stem & Ceiling Canopy
    bm_brass = bmesh.new()
    # Bottom decorative brass finial nut so lamp also sits stably at z=0
    add_cyl(bm_brass, (0.0, 0.0, 0.0), (0.0, 0.0, 0.012), 0.026, 0.018, segs=32)
    # Upper stepped brass gallery cup hugging top of globe
    add_lathe(
        bm_brass,
        [
            (0.072, globe_cz + 0.122),
            (0.078, globe_cz + 0.136),
            (0.056, globe_cz + 0.158),
            (0.038, globe_cz + 0.185),
            (0.026, globe_cz + 0.215),
            (0.014, globe_cz + 0.235),
        ],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    # Internal socket collar connecting gallery to bulb
    add_cyl(bm_brass, (0.0, 0.0, globe_cz + 0.065), (0.0, 0.0, globe_cz + 0.145), 0.020, 0.022, segs=32)
    # Slender brass downrod stem
    add_cyl(bm_brass, (0.0, 0.0, globe_cz + 0.230), (0.0, 0.0, 0.84), 0.009, 0.009, segs=32)
    # Decorative mid-rod brass ring
    add_torus(bm_brass, (0.0, 0.0, 0.56), 0.014, 0.0053, major_segs=32, minor_segs=12)
    # Ceiling canopy rose at top
    add_lathe(
        bm_brass,
        [(0.016, 0.825), (0.028, 0.842), (0.068, 0.865), (0.072, 0.880)],
        center=(0.0, 0.0, 0.0),
        segs=36,
    )
    link_mesh("c010_pendant_brass", bm_brass, "brushed_brass", uv_scale=2.2, cyl_uv=True)

    # Eight meridians rise from a turned finial and meet below the fitter.
    # A slight twist keeps the wire silhouette legible from oblique angles.
    cage = bmesh.new()
    for i in range(8):
        path = []
        for k in range(29):
            t = k / 28
            theta = math.radians(10 + 139 * t)
            a = i * math.tau / 8 + .27 * math.sin(math.pi * t)
            r = globe_r * math.sin(theta)
            path.append((r * math.cos(a), r * math.sin(a), globe_cz - globe_r * math.cos(theta)))
        add_sweep_tube(cage, path, .0026, segs=9)
    add_torus(cage, (0, 0, globe_cz), globe_r, .0028, major_segs=72, minor_segs=12)
    add_lathe(cage, [(.027, .002), (.032, .007), (.041, .011), (.038, .014)], segs=40)
    link_mesh("c010_globe_ribs", cage, "brushed_brass", uv_scale=2.8)

    # Porcelain socket extends inside the globe. Thin iron breaks set off
    # the insulating collar, the joint in the stem and the ceiling plate.
    socket, iron = bmesh.new(), bmesh.new()
    add_lathe(socket, [(.021, .214), (.025, .219), (.025, .243),
                       (.029, .245), (.029, .252), (.024, .257), (.024, .274)], segs=40)
    for z in (.221, .230, .239):
        add_cyl(iron, (0, 0, z), (0, 0, z + .003), .0258)
    for z, r, h in ((.287, .078, .007), (.549, .012, .021), (.871, .072, .008)):
        add_cyl(iron, (0, 0, z), (0, 0, z + h), r, r, bevel_caps=.0014)
    link_mesh("c010_lamp_socket", socket, "matte_cream_ceramic", uv_scale=3.1)
    for x in (-.052, .052):
        add_cyl(iron, (x, 0, .861), (x, 0, .856), .005, .004, bevel_caps=.0008)
    link_mesh("c010_enamel_accents", iron, "dark_espresso_iron", uv_scale=2.5)

    # A sage spindle above the shade matches the adjoining wall fitting.
    spindle = bmesh.new()
    add_lathe(spindle, [(.014, .376), (.021, .389), (.022, .405),
                        (.015, .422), (.011, .432)], segs=48)
    add_lathe(spindle, [(.011, .792), (.016, .803), (.016, .827), (.013, .832)], segs=40)
    link_mesh("c010_sage_spindle", spindle, "sage_glazed_ceramic", uv_scale=3.0)

    ground_scene()


build = build_part
