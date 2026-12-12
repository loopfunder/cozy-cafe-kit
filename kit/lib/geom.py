"""
High-craft procedural geometry helpers for cozy-cafe-kit.
All curved primitives default to >= 32 radial segments, boxes support clean
multi-segment bevels, meshes get weighted/smooth normals + seamless UVs, and
ground_all() ensures every prop rests flush on z = 0.0 in Blender (+Y up in glTF).
"""

import math
import bpy
import bmesh
from mathutils import Matrix, Vector
from kit.lib.materials import load_material, apply_box_uv, apply_cyl_uv


def link_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    mat_name: str,
    uv_scale: float = 1.2,
    smooth: bool = True,
    cyl_uv: bool = False,
    cyl_center=(0.0, 0.0),
):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    # Blender can emit beveled caps in different face and corner orders.
    # Use a canonical loop start without reversing the winding. The kit
    # assigns UVs, shading and material to this geometry below.
    verts = sorted(bm.verts, key=lambda v: tuple(v.co))
    indices = {vert: i for i, vert in enumerate(verts)}
    faces = []
    for face in bm.faces:
        ring = [indices[v] for v in face.verts]
        start = ring.index(min(ring))
        faces.append(ring[start:] + ring[:start])
    mesh.from_pydata([v.co[:] for v in verts], [], sorted(faces))
    bm.free()

    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True

    if cyl_uv:
        apply_cyl_uv(mesh, scale=uv_scale, center=cyl_center)
    else:
        apply_box_uv(mesh, scale=uv_scale)

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(load_material(mat_name))

    if smooth:
        # WeightedNormal modifier gives crisp chamfered/curved shading without faceted artifacts
        try:
            mod = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
            mod.keep_sharp = True
            mod.weight = 50
        except Exception:
            pass
    return obj


def add_box(bm, center, size, rot_euler=None, rot_mat=None, bevel=0.005, bevel_segs=2):
    sx, sy, sz = size
    mat = Matrix.Translation(Vector(center))
    if rot_mat is not None:
        mat = mat @ rot_mat
    elif rot_euler is not None:
        rx, ry, rz = rot_euler
        mat = mat @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    mat = mat @ Matrix.Diagonal((sx, sy, sz, 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    if bevel > 0.0:
        max_b = min(sx, sy, sz) * 0.35
        b = min(bevel, max_b)
        if b > 1e-5:
            verts = res["verts"]
            # BMesh hashes use addresses. Bevel in mesh order so fresh
            # Blender processes produce the same triangles and normals.
            bm.edges.index_update()
            edges = sorted({e for v in verts for e in v.link_edges}, key=lambda e: e.index)
            bmesh.ops.bevel(bm, geom=edges, offset=b, segments=bevel_segs, affect="EDGES", clamp_overlap=True)


def add_cyl(bm, p0, p1, r0, r1=None, segs=32, cap=True, bevel_caps=0.0):
    if r1 is None:
        r1 = r0
    segs = max(32, int(segs))
    v0 = Vector(p0)
    v1 = Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-6:
        return
    z_axis = diff.normalized()
    up = Vector((0.0, 0.0, 1.0))
    rot = up.rotation_difference(z_axis).to_matrix().to_4x4()
    mid = (v0 + v1) * 0.5
    mat = Matrix.Translation(mid) @ rot
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=segs,
        radius1=r0,
        radius2=r1,
        depth=length,
        matrix=mat,
    )
    if bevel_caps > 0.0 and cap:
        verts = res["verts"]
        b = min(bevel_caps, min(r0, r1) * 0.35, length * 0.25)
        if b > 1e-5:
            # Bevel only rim edges (those belonging to an n-gon cap face)
            bm.edges.index_update()
            rim_edges = sorted({
                e for v in verts for e in v.link_edges
                if any(len(f.verts) > 4 for f in e.link_faces)
            }, key=lambda e: e.index)
            if rim_edges:
                bmesh.ops.bevel(bm, geom=rim_edges, offset=b, segments=2, affect="EDGES", clamp_overlap=True)


def add_sphere(bm, center, radius, scale=(1.0, 1.0, 1.0), segs=32, rings=20):
    segs = max(32, int(segs))
    mat = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius, matrix=mat)


def add_lathe(bm, profile, center=(0.0, 0.0, 0.0), segs=36, close_bottom=True, close_top=True):
    """Revolve a list of (radius, z) pairs around Z axis at center=(cx, cy, cz)."""
    segs = max(32, int(segs))
    cx, cy, cz = center
    rings = []
    for r, z in profile:
        rr = max(1e-5, float(r))
        ring = []
        for i in range(segs):
            a = (2.0 * math.pi * i) / segs
            ring.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + z)))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r0 = rings[k]
        r1 = rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    if close_bottom and len(rings) >= 1 and profile[0][0] > 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if close_top and len(rings) >= 1 and profile[-1][0] > 1e-4:
        bm.faces.new(rings[-1])


def add_torus(bm, center, major_r, minor_r, axis="Z", major_segs=36, minor_segs=16, rot_mat=None):
    major_segs = max(32, int(major_segs))
    minor_segs = max(12, int(minor_segs))
    if rot_mat is None:
        if axis == "X":
            rot_mat = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        elif axis == "Y":
            rot_mat = Matrix.Rotation(math.pi * 0.5, 4, "X")
        else:
            rot_mat = Matrix.Identity(4)
    xf = Matrix.Translation(Vector(center)) @ rot_mat
    rings = []
    for i in range(major_segs):
        theta = (2.0 * math.pi * i) / major_segs
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(minor_segs):
            phi = (2.0 * math.pi * j) / minor_segs
            cp, sp = math.cos(phi), math.sin(phi)
            x = (major_r + minor_r * cp) * ct
            y = (major_r + minor_r * cp) * st
            z = minor_r * sp
            ring.append(bm.verts.new(xf @ Vector((x, y, z))))
        rings.append(ring)
    for i in range(major_segs):
        ni = (i + 1) % major_segs
        for j in range(minor_segs):
            nj = (j + 1) % minor_segs
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))


def _catmull_rom_subdivide(pts, subdivs=4, closed=False):
    if len(pts) < 3 or subdivs <= 1:
        return pts
    out = []
    n = len(pts)
    n_segs = n if closed else n - 1
    for i in range(n_segs):
        p0 = pts[(i - 1) % n] if closed else pts[max(0, i - 1)]
        p1 = pts[i % n]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed else pts[min(n - 1, i + 2)]
        for s in range(subdivs):
            t = s / float(subdivs)
            t2 = t * t
            t3 = t2 * t
            pt = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out.append(pt)
    if not closed:
        out.append(pts[-1])
    return out


def add_sweep_tube(bm, points, radius, segs=18, closed=False, cap_ends=True, smooth_curve=True):
    """Sweep a circular cross-section along a smoothly subdivided spline of 3D points."""
    raw_pts = [Vector(p) for p in points]
    if len(raw_pts) < 2:
        return
    if (not smooth_curve) or isinstance(radius, (list, tuple)) or len(raw_pts) > 16:
        pts = raw_pts
    else:
        pts = _catmull_rom_subdivide(raw_pts, subdivs=4, closed=closed)
    rings = []
    prev_n = None
    for idx, p in enumerate(pts):
        if idx == 0:
            t = (pts[1] - pts[0]).normalized()
        elif idx == len(pts) - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[idx + 1] - pts[idx - 1]).normalized()
        if t.length < 1e-6:
            t = Vector((0.0, 0.0, 1.0))
        if prev_n is None:
            ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
            n = t.cross(ref).normalized()
        else:
            n = prev_n - t * prev_n.dot(t)
            if n.length < 1e-6:
                ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                n = t.cross(ref).normalized()
            else:
                n.normalize()
        b = t.cross(n).normalized()
        prev_n = n
        r = radius[idx] if isinstance(radius, (list, tuple)) else radius
        ring = []
        for s in range(segs):
            a = (2.0 * math.pi * s) / segs
            offset = n * (math.cos(a) * r) + b * (math.sin(a) * r)
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    n_steps = len(rings) if closed else len(rings) - 1
    for i in range(n_steps):
        r0 = rings[i]
        r1 = rings[(i + 1) % len(rings)]
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    if not closed and cap_ends:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def add_rounded_cushion(bm, center, size, bevel=0.035, segs=3):
    add_box(bm, center, size, bevel=bevel, bevel_segs=segs)


def add_leaf_blade(bm, base_pos, direction, length, width, arch=0.18, roll=0.0, thickness=0.005):
    """Build a sculpted organic curved leaf blade attached cleanly at base_pos."""
    base = Vector(base_pos)
    fwd = Vector(direction).normalized()
    up_ref = Vector((0.0, 0.0, 1.0)) if abs(fwd.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    side = fwd.cross(up_ref).normalized()
    up = side.cross(fwd).normalized()
    if abs(roll) > 1e-5:
        cr, sr = math.cos(roll), math.sin(roll)
        side, up = side * cr + up * sr, -side * sr + up * cr

    # 6 longitudinal slices x 3 width samples (left, mid-rib, right)
    profile = [(0.0, 0.12), (0.18, 0.72), (0.42, 1.0), (0.68, 0.88), (0.88, 0.45), (1.0, 0.04)]
    top_rows = []
    bot_rows = []
    for t, w_frac in profile:
        z_curve = math.sin(t * math.pi) * arch * length - (t * t) * arch * 0.7 * length
        center_pt = base + fwd * (t * length) + up * z_curve
        hw = 0.5 * width * w_frac
        cup = hw * 0.16
        pts = [
            center_pt - side * hw + up * cup,
            center_pt,
            center_pt + side * hw + up * cup,
        ]
        top_rows.append([bm.verts.new(p + up * (thickness * 0.5)) for p in pts])
        bot_rows.append([bm.verts.new(p - up * (thickness * 0.5)) for p in pts])

    for i in range(len(profile) - 1):
        for j in range(2):
            bm.faces.new((top_rows[i][j], top_rows[i][j + 1], top_rows[i + 1][j + 1], top_rows[i + 1][j]))
            bm.faces.new((bot_rows[i][j + 1], bot_rows[i][j], bot_rows[i + 1][j], bot_rows[i + 1][j + 1]))
        # Stitch outer edges
        bm.faces.new((top_rows[i][0], top_rows[i + 1][0], bot_rows[i + 1][0], bot_rows[i][0]))
        bm.faces.new((top_rows[i + 1][2], top_rows[i][2], bot_rows[i][2], bot_rows[i + 1][2]))
    # Cap base and tip
    for j in range(2):
        bm.faces.new((top_rows[0][j + 1], top_rows[0][j], bot_rows[0][j], bot_rows[0][j + 1]))
        bm.faces.new((top_rows[-1][j], top_rows[-1][j + 1], bot_rows[-1][j + 1], bot_rows[-1][j]))


def ground_scene():
    """Shift all mesh vertex coordinates in Z so combined min_z == 0.0 with identity transforms."""
    bpy.context.view_layer.update()
    min_z = None
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in objs:
        for v in o.data.vertices:
            wz = (o.matrix_world @ v.co).z
            if min_z is None or wz < min_z:
                min_z = wz
    if min_z is not None and abs(min_z) > 1e-7:
        for o in objs:
            for v in o.data.vertices:
                v.co.z -= min_z
            o.data.update()
        bpy.context.view_layer.update()
