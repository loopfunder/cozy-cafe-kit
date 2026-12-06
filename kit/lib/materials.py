"""
Trusted 1K PBR Material Library loader for cozy-cafe-kit.
Every prop build.py loads materials strictly from kit/materials/manifest.json.
"""

import json
import math
from pathlib import Path
import bpy
import bmesh

_MAT_DIR = Path(__file__).resolve().parent.parent / "materials"
_MANIFEST_PATH = _MAT_DIR / "manifest.json"
MANIFEST_PATH = _MANIFEST_PATH


def load_manifest() -> dict:
    if not _MANIFEST_PATH.is_file():
        return {"version": 1, "materials": {}, "allowed_sha256": {}}
    return json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))


_MANIFEST = load_manifest()
VALID_MATERIALS = tuple(_MANIFEST.get("materials", {}).keys())
_CREATED_MATERIALS = {}


def _load_image_once(filename: str, colorspace: str) -> bpy.types.Image:
    full_path = (_MAT_DIR / filename).resolve()
    if full_path.parent != _MAT_DIR.resolve():
        raise ValueError(f"Illegal texture path outside kit/materials: {filename}")
    existing = bpy.data.images.get(filename)
    if existing is not None:
        return existing
    img = bpy.data.images.load(str(full_path), check_existing=True)
    img.name = filename
    img.colorspace_settings.name = colorspace
    return img


def load_material(name: str) -> bpy.types.Material:
    """Return a Blender 1K PBR Material backed by kit/materials/<name>_*.jpg."""
    manifest = load_manifest()
    mats = manifest.get("materials", {})
    if name not in mats:
        raise ValueError(f"Unknown cozy-cafe-kit material '{name}'. Allowed: {', '.join(mats.keys())}")

    existing = bpy.data.materials.get(name)
    if existing is not None:
        tracked = _CREATED_MATERIALS.get(name)
        is_ours = False
        if tracked is not None:
            try:
                is_ours = (tracked == existing)
            except ReferenceError:
                is_ours = False
        if is_ours:
            return existing

    spec = mats[name]
    tex = spec["textures"]
    props = spec.get("properties", {})

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 1. Albedo (sRGB)
    t_alb = nt.nodes.new("ShaderNodeTexImage")
    t_alb.location = (-360, 260)
    t_alb.image = _load_image_once(tex["albedo"]["file"], "sRGB")
    nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])

    # 2. Packed Metallic-Roughness (Non-Color: G=Roughness, B=Metallic)
    t_mr = nt.nodes.new("ShaderNodeTexImage")
    t_mr.location = (-360, -20)
    t_mr.image = _load_image_once(tex["metallic_roughness"]["file"], "Non-Color")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    sep.location = (-40, -20)
    nt.links.new(t_mr.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    # 3. Tangent-Space Normal Map (Non-Color)
    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.location = (-360, -300)
    t_nrm.image = _load_image_once(tex["normal"]["file"], "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.location = (-40, -300)
    nmap.inputs["Strength"].default_value = 0.85
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    if "clearcoat" in props and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = float(props["clearcoat"])
        bsdf.inputs["Coat Roughness"].default_value = float(props.get("clearcoat_roughness", 0.1))

    if "alpha" in props and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = float(props["alpha"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    if "emissive_color" in props and "Emission Color" in bsdf.inputs:
        col = props["emissive_color"]
        bsdf.inputs["Emission Color"].default_value = (col[0], col[1], col[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = float(props.get("emissive_strength", 2.5))

    _CREATED_MATERIALS[name] = mat
    return mat


def make_pbr_material(name: str, *, base_color=(0.65, 0.65, 0.68, 1.0), metallic: float = 0.0, roughness: float = 0.45):
    if name in load_manifest().get("materials", {}):
        return load_material(name)
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        rgba = tuple(base_color) if len(base_color) == 4 else (*base_color, 1.0)
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = float(metallic)
        bsdf.inputs["Roughness"].default_value = float(roughness)
    return mat


BOX_UV_EPS = 1e-4


def box_uv_axis(nx: float, ny: float, nz: float) -> str:
    ax, ay, az = abs(nx), abs(ny), abs(nz)
    if az + BOX_UV_EPS >= ax and az + BOX_UV_EPS >= ay:
        return "z"
    if ax + BOX_UV_EPS >= ay and ax + BOX_UV_EPS >= az:
        return "x"
    return "y"


def apply_box_uv(mesh: bpy.types.Mesh, scale: float = 1.0):
    """Apply clean deterministic world-unit triplanar box UV projection."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        axis = box_uv_axis(n.x, n.y, n.z)
        for loop in face.loops:
            co = loop.vert.co
            if axis == "z":
                u, v = co.x * scale, co.y * scale
            elif axis == "x":
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(mesh)
    bm.free()


def apply_cyl_uv(mesh: bpy.types.Mesh, scale: float = 1.0, center=(0.0, 0.0)):
    """Apply seamless cylindrical UV projection for vessels, cups, columns, and globes."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    cx, cy = center
    for face in bm.faces:
        if abs(face.normal.z) > 0.72:
            for loop in face.loops:
                co = loop.vert.co
                loop[uv_layer].uv = ((co.x - cx) * scale, (co.y - cy) * scale)
        else:
            angs = [math.atan2(loop.vert.co.y - cy, loop.vert.co.x - cx) for loop in face.loops]
            # Unwrap seam across -pi/+pi cleanly per face
            if max(angs) - min(angs) > math.pi:
                angs = [a + 2.0 * math.pi if a < 0.0 else a for a in angs]
            for loop, ang in zip(face.loops, angs):
                co = loop.vert.co
                u = (ang / (2.0 * math.pi)) * scale
                v = co.z * scale
                loop[uv_layer].uv = (u, v)
    bm.to_mesh(mesh)
    bm.free()
