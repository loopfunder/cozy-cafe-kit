"""
c001 — Commercial Espresso Machine
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_lathe, add_sphere, add_sweep_tube, ground_scene, link_mesh


def build_part():
    # 1. Dark Espresso Iron Chassis, Side Panels & Drip Tray Frame
    bm_iron = bmesh.new()
    # 4 sturdy rubber/iron feet
    for sx in (-0.30, 0.30):
        for sy in (-0.20, 0.20):
            add_cyl(bm_iron, (sx, sy, 0.0), (sx, sy, 0.032), 0.022, 0.018, segs=32, bevel_caps=0.003)
    # Main base plinth and drip tray housing
    add_box(bm_iron, (0.0, 0.0, 0.068), (0.68, 0.48, 0.072), bevel=0.008)
    # Rear boiler tower
    add_box(bm_iron, (0.0, 0.09, 0.275), (0.66, 0.30, 0.345), bevel=0.012)
    # Sculpted overhanging group-head canopy
    add_box(bm_iron, (0.0, -0.075, 0.385), (0.64, 0.21, 0.12), bevel=0.010)
    # Rear sculpted vent louvers
    for i in range(6):
        z = 0.14 + i * 0.038
        add_box(bm_iron, (0.0, 0.242, z), (0.48, 0.014, 0.014), bevel=0.003)
    # Side accent cheeks
    for sx in (-0.335, 0.335):
        add_box(bm_iron, (sx, 0.04, 0.26), (0.022, 0.40, 0.36), bevel=0.006)
    link_mesh("c001_espresso_chassis", bm_iron, "dark_espresso_iron", uv_scale=1.6)

    # 2. Brushed Brass Boiler Trim, Group Heads, Steam Wands, Gauges, Cup Rail & Drip Grate
    bm_brass = bmesh.new()
    # Top tray lip and 6-post cup warmer gallery rail
    add_box(bm_brass, (0.0, 0.06, 0.452), (0.62, 0.34, 0.014), bevel=0.004)
    rail_posts = [(-0.29, -0.09), (0.0, -0.09), (0.29, -0.09), (-0.29, 0.21), (0.0, 0.21), (0.29, 0.21)]
    for px, py in rail_posts:
        add_cyl(bm_brass, (px, py, 0.455), (px, py, 0.520), 0.008, 0.007, segs=32)
        add_sphere(bm_brass, (px, py, 0.525), 0.011, segs=32, rings=9)
    # Horizontal gallery rails
    add_cyl(bm_brass, (-0.29, -0.09, 0.505), (0.29, -0.09, 0.505), 0.006, 0.006, segs=32)
    add_cyl(bm_brass, (-0.29, 0.21, 0.505), (0.29, 0.21, 0.505), 0.006, 0.006, segs=32)
    add_cyl(bm_brass, (-0.29, -0.09, 0.505), (-0.29, 0.21, 0.505), 0.006, 0.006, segs=32)
    add_cyl(bm_brass, (0.29, -0.09, 0.505), (0.29, 0.21, 0.505), 0.006, 0.006, segs=32)
    # Front decorative brass fascia badge
    add_box(bm_brass, (0.0, -0.181, 0.390), (0.58, 0.012, 0.068), bevel=0.003)
    # Slotted brass drip tray grate bars
    for i in range(15):
        gx = -0.28 + i * 0.04
        add_box(bm_brass, (gx, -0.145, 0.106), (0.014, 0.15, 0.008), bevel=0.002)
    add_box(bm_brass, (0.0, -0.222, 0.104), (0.64, 0.016, 0.016), bevel=0.004)
    # Twin sculpted E61-style group heads & portafilter baskets
    for gx in (-0.16, 0.16):
        add_lathe(
            bm_brass,
            [(0.046, 0.0), (0.048, 0.025), (0.040, 0.045), (0.044, 0.072), (0.038, 0.088)],
            center=(gx, -0.135, 0.255),
            segs=36,
        )
        # Dual spout under portafilter
        add_cyl(bm_brass, (gx, -0.135, 0.217), (gx, -0.135, 0.258), 0.012, 0.018, segs=32)
        add_cyl(bm_brass, (gx - 0.016, -0.135, 0.220), (gx + 0.016, -0.135, 0.220), 0.007, 0.007, segs=32)
        # Group brew lever collar
        add_cyl(bm_brass, (gx + 0.036, -0.135, 0.31), (gx + 0.072, -0.135, 0.31), 0.010, 0.008, segs=32)
    # Twin curved brass steam wands
    for sx in (-1.0, 1.0):
        pts = [
            (sx * 0.27, -0.11, 0.34),
            (sx * 0.28, -0.16, 0.28),
            (sx * 0.26, -0.18, 0.21),
            (sx * 0.24, -0.165, 0.155),
        ]
        add_sweep_tube(bm_brass, pts, 0.0065, segs=16)
        add_sphere(bm_brass, (sx * 0.27, -0.11, 0.345), 0.018, segs=32, rings=9)
    # Twin pressure gauge bezels on front face
    for px in (-0.055, 0.055):
        add_cyl(bm_brass, (px, -0.175, 0.390), (px, -0.194, 0.390), 0.026, 0.024, segs=32)
    # Steam valve knobs (brass stems)
    for sx in (-0.27, 0.27):
        add_cyl(bm_brass, (sx, -0.175, 0.390), (sx, -0.205, 0.390), 0.012, 0.010, segs=32)
    link_mesh("c001_espresso_brass", bm_brass, "brushed_brass", uv_scale=2.2)

    # 3. Warm Walnut Portafilter Handles & Steam Knobs
    bm_wood = bmesh.new()
    for gx in (-0.16, 0.16):
        add_cyl(bm_wood, (gx, -0.182, 0.272), (gx, -0.315, 0.258), 0.012, 0.017, segs=32, bevel_caps=0.004)
        # Side walnut panel inlays
        add_box(bm_wood, (gx * 2.18, 0.04, 0.26), (0.012, 0.31, 0.28), bevel=0.004)
    for sx in (-0.27, 0.27):
        add_cyl(bm_wood, (sx, -0.202, 0.390), (sx, -0.232, 0.390), 0.024, 0.020, segs=32, bevel_caps=0.005)
    link_mesh("c001_espresso_walnut", bm_wood, "warm_walnut_wood", uv_scale=2.0)

    # 4. Cream Ceramic Gauge Dials & Two Pre-warmed Cups on Top
    bm_cer = bmesh.new()
    for px in (-0.055, 0.055):
        add_cyl(bm_cer, (px, -0.192, 0.390), (px, -0.196, 0.390), 0.021, 0.021, segs=32)
    # Two inverted warming espresso cups sitting flush on top tray
    for cx in (-0.15, -0.02):
        add_lathe(bm_cer, [(0.032, 0), (0.033, 0.003), (0.030, 0.030), (0.024, 0.050), (0.019, 0.051), (0.019, 0.055)], center=(cx, 0.05, 0.459), segs=32)

        add_sweep_tube(bm_cer, [
            (cx + .030, .05, .470), (cx + .046, .05, .468),
            (cx + .052, .05, .479), (cx + .045, .05, .491),
            (cx + .027, .05, .494),
        ], .0042, segs=12)
    link_mesh("c001_espresso_ceramic", bm_cer, "matte_cream_ceramic", uv_scale=2.5)

    # Two pressure dials read at different points in the brewing cycle.
    scales, needles, enamel = bmesh.new(), bmesh.new(), bmesh.new()
    for x, angle in ((-.055, math.radians(63)), (.055, math.radians(125))):
        for i in range(25):
            a = math.radians(-40 + 260 * i / 24)
            length = .0048 if i % 4 == 0 else .0027
            r = .019 - .5 * length
            add_box(scales, (x + r * math.cos(a), -.1962, .390 + r * math.sin(a)),
                    (length, .0007, .00086), rot_euler=(0, -a, 0), bevel=0)
        add_box(needles, (x + .004 * math.cos(angle), -.1966, .390 + .004 * math.sin(angle)),
                (.0225, .0015, .0017), rot_euler=(0, -angle, 0), bevel=.00032, bevel_segs=1)
        add_cyl(scales, (x, -.1958, .390), (x, -.198, .390), .0023, .0019)

    # Independent controls for each group. A thumb lever sits above the basket.
    hardware = bmesh.new()
    for x in (-.16, .16):
        add_box(scales, (x, -.187, .390), (.126, .009, .043), bevel=.003)
        for k in range(4):
            center = x + (k - 1.5) * .029
            add_box(enamel, (center, -.192, .388), (.023, .009, .023), bevel=.003)
            add_box(hardware, (center, -.1959, .389), (.008 + .003 * k, .002, .0022), bevel=.0005)
        add_cyl(hardware, (x, -.172, .273), (x, -.207, .269), .016, .014)
        add_cyl(hardware, (x, -.291, .2604), (x, -.297, .2598), .0173)
        for dx in (-.014, .014):
            add_cyl(hardware, (x + dx, -.135, .221), (x + dx, -.135, .207), .0054, .0042)
        add_cyl(scales, (x + .065, -.135, .31), (x + .065, -.198, .305), .0052, .0072)
        add_cyl(enamel, (x + .065, -.18, .306), (x + .065, -.222, .302), .009, .0105)
    for side in (-1, 1):
        add_cyl(scales, (.24 * side, -.165, .157), (.232 * side, -.157, .137), .0087, .0068)
        # Machine screws, a fine border and a narrow vent in each walnut cheek.
        for y in (-.093, .173):
            for z in (.145, .375):
                add_cyl(hardware, (.353 * side, y, z), (.358 * side, y, z), .0062, .0047)
        for z in (.166, .354):
            add_box(hardware, (.3548 * side, .040, z), (.002, .262, .003), bevel=.0005)
        for j in range(-2, 3):
            add_box(scales, (.3548 * side, .04, .260 + .018 * j),
                    (.007, .208 - .022 * abs(j), .010), bevel=.002)
    # Glazed lining returns light underneath the overhang.
    add_box(enamel, (0, -.061, .215), (.574, .009, .204), bevel=.003)
    # Removable rear service plate sits around the boiler louvers.
    add_box(enamel, (0, .240, .251), (.548, .009, .266), bevel=.003)
    for z in (.127, .374):
        add_box(hardware, (0, .245, z), (.518, .004, .004), bevel=.001)
    link_mesh("c001_gauge_scales", scales, "dark_espresso_iron", uv_scale=3)
    link_mesh("c001_gauge_needles", needles, "dark_espresso_iron", uv_scale=5)
    link_mesh("c001_control_enamel", enamel, "sage_glazed_ceramic", uv_scale=2.4)
    link_mesh("c001_portafilter_trim", hardware, "brushed_brass", uv_scale=2.8)

    ground_scene()


build = build_part
