"""
c021 — Arched Paned Window Frame
Real-world meters, grounded at z=0.0 (+Y up in glTF), >=32 radial segments, 1K PBR.
"""
import math
import bmesh
from kit.lib.geom import add_box, add_cyl, add_sweep_tube, ground_scene, link_mesh


def build_part():
    w = 1.46
    arch_r = w * 0.5 - 0.06
    spring_z = 1.56

    # 1. Warm Walnut Outer Jambs, Deep Interior/Exterior Sill & Arched Header Moulding
    bm_wood = bmesh.new()
    # Deep profiled window sill grounded at z=0
    add_box(bm_wood, (0.0, 0.0, 0.036), (w + 0.14, 0.24, 0.072), bevel=0.008)
    # Left & right outer vertical jambs up to arch spring line
    for sx in (-w * 0.5 + 0.045, w * 0.5 - 0.045):
        add_box(bm_wood, (sx, 0.0, spring_z * 0.5 + 0.03), (0.09, 0.16, spring_z), bevel=0.006)
    # Swept semicircular outer arched frame casing
    arch_pts = []
    for i in range(25):
        ang = math.pi * (i / 24.0)
        arch_pts.append(((w * 0.5 - 0.045) * math.cos(ang), 0.0, spring_z + (w * 0.5 - 0.045) * math.sin(ang)))
    add_sweep_tube(bm_wood, arch_pts, 0.056, segs=20)
    # Horizontal transom rail at arch spring line
    add_box(bm_wood, (0.0, 0.0, spring_z), (w - 0.12, 0.11, 0.055), bevel=0.005)
    link_mesh("c021_window_walnut", bm_wood, "warm_walnut_wood", uv_scale=0.9)

    # 2. Dark Espresso Iron Slender Grid Mullions & Sunburst Arch Spokes
    bm_iron = bmesh.new()
    # Two vertical mullions below transom
    for mx in (-0.23, 0.23):
        add_box(bm_iron, (mx, 0.0, spring_z * 0.5 + 0.02), (0.026, 0.052, spring_z - 0.05), bevel=0.003)
    # Two horizontal muntin bars below transom
    for mz in (0.56, 1.06):
        add_box(bm_iron, (0.0, 0.0, mz), (w - 0.16, 0.048, 0.024), bevel=0.003)
    # Fanlight radial iron spokes in arched upper transom
    for deg in (30, 60, 90, 120, 150):
        a = math.radians(deg)
        add_cyl(bm_iron, (0.0, 0.0, spring_z), (arch_r * math.cos(a), 0.0, spring_z + arch_r * math.sin(a)), 0.011, 0.011, segs=32)
    # Inner decorative arch ring
    inner_pts = []
    for i in range(21):
        ang = math.pi * (i / 20.0)
        inner_pts.append((arch_r * 0.48 * math.cos(ang), 0.0, spring_z + arch_r * 0.48 * math.sin(ang)))
    add_sweep_tube(bm_iron, inner_pts, 0.012, segs=14)
    link_mesh("c021_window_mullions", bm_iron, "dark_espresso_iron", uv_scale=1.8)

    # 3. Clear Reflective Cafe Glass Pane (Rectangular Lower + Arched Upper)
    bm_glass = bmesh.new()
    add_box(bm_glass, (0.0, 0.0, spring_z * 0.5 + 0.02), (w - 0.16, 0.010, spring_z - 0.06), bevel=0.001)
    # Semicircular glass disc in arch
    add_cyl(bm_glass, (0.0, -0.005, spring_z), (0.0, 0.005, spring_z), arch_r * 0.96, arch_r * 0.96, segs=40)
    link_mesh("c021_window_glass", bm_glass, "clear_cafe_glass", uv_scale=1.0)

    ground_scene()


build = build_part
