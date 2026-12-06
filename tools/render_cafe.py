#!/usr/bin/env python3
"""
Cycles Metal AgX Studio Thumbnail & Assembled Hero Scene Renderer for cozy-cafe-kit.
Renders:
  1. Per-prop crisp warm studio JPEG thumbnails (thumbs/c001.jpg .. thumbs/c030.jpg)
  2. Assembled 30-prop cozy corner cafe hero render (shots/world.jpg 1600x1000 & shots/world-mobile.jpg 960x600)

Usage:
  blender --background --factory-startup --python-exit-code 1 --python tools/render_cafe.py -- --mode thumbs --start 1 --end 30
  blender --background --factory-startup --python-exit-code 1 --python tools/render_cafe.py -- --mode hero
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent


def configure_cycles(scene, width: int, height: int, samples: int, exposure: float = 0.0):
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 88

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6

    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        if any(d.type == "METAL" for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == "METAL"
            scene.cycles.device = "GPU"
        else:
            scene.cycles.device = "CPU"
    except Exception:
        scene.cycles.device = "CPU"

    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Punchy", "AgX - Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = exposure


def setup_warm_studio_world(scene, bg_rgb=(0.14, 0.11, 0.09), strength=0.65):
    world = bpy.data.worlds.new("CafeWarmWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*bg_rgb, 1.0)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_area_light(name, location, target, energy, size, color=(1.0, 0.94, 0.85)):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.size = size
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = Vector(location)
    direction = Vector(target) - Vector(location)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj


def add_studio_backdrop(radius: float):
    # Subtle matte warm cafe stone studio plinth disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=0.04, location=(0.0, 0.0, -0.02))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    mat = bpy.data.materials.new("StudioFloorMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.20, 0.16, 0.13, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.72
    floor.data.materials.append(mat)
    return floor


def scene_mesh_bounds(objs):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x)
            mins.y = min(mins.y, w.y)
            mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x)
            maxs.y = max(maxs.y, w.y)
            maxs.z = max(maxs.z, w.z)
    return mins, maxs


def render_thumb(slot_id: str, samples: int = 36):
    gltf_path = ROOT / "parts" / slot_id / "part.gltf"
    out_path = ROOT / "thumbs" / f"{slot_id}.jpg"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_cycles(scene, 768, 576, samples=samples, exposure=0.15)
    setup_warm_studio_world(scene, bg_rgb=(0.15, 0.115, 0.095), strength=0.70)

    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    bpy.context.view_layer.update()
    imported = [o for o in scene.objects if o.type == "MESH"]
    mins, maxs = scene_mesh_bounds(imported)
    center = (mins + maxs) * 0.5
    size = maxs - mins
    diag = max(size.length, 0.12)
    radius = max(size.x, size.y, size.z) * 0.55

    add_studio_backdrop(max(radius * 5.0, 0.6))

    # Balanced 3-point warm cafe lighting scaled to object radius so nothing blows out or dims
    d = max(diag * 1.45, 0.35)
    scale_e = (d / 1.5) ** 2
    add_area_light("KeyLight", (center.x + d * 1.1, center.y - d * 1.2, center.z + d * 1.05), center, 95.0 * scale_e, d * 0.85, (1.0, 0.91, 0.78))
    add_area_light("FillLight", (center.x - d * 1.25, center.y - d * 0.75, center.z + d * 0.60), center, 32.0 * scale_e, d * 1.1, (0.82, 0.89, 1.0))
    add_area_light("RimLight", (center.x - d * 0.45, center.y + d * 1.35, center.z + d * 0.95), center, 52.0 * scale_e, d * 0.75, (1.0, 0.86, 0.66))

    # Crisp 3/4 hero camera framing
    cam_data = bpy.data.cameras.new("ThumbCam")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("ThumbCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    az = math.radians(32.0)
    el = math.radians(22.0)
    cam_dist = max(diag * 1.58, 0.28)
    cam_pos = Vector((
        center.x + cam_dist * math.cos(el) * math.sin(az),
        center.y - cam_dist * math.cos(el) * math.cos(az),
        center.z + cam_dist * math.sin(el),
    ))
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (center - cam_pos).to_track_quat("-Z", "Y").to_euler()

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED_THUMB {slot_id} -> {out_path} ({out_path.stat().st_size // 1024} KiB)")


def import_placed(slot_id: str, pos_gltf, rot_y_deg: float, suffix: str = ""):
    gltf_path = ROOT / "parts" / slot_id / "part.gltf"
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    added = [o for o in bpy.context.scene.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    # glTF (x, y, z) -> Blender (x, -z, y); yaw around +Y in glTF = yaw around +Z in Blender
    bx, by, bz = float(pos_gltf[0]), -float(pos_gltf[2]), float(pos_gltf[1])
    yaw = math.radians(float(rot_y_deg))
    pivot = bpy.data.objects.new(f"placed_{slot_id}{suffix}", None)
    bpy.context.collection.objects.link(pivot)
    pivot.location = Vector((bx, by, bz))
    pivot.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
    for r in roots:
        r.parent = pivot


def render_hero(samples: int = 72):
    layout = json.loads((ROOT / "cafe-layout.json").read_text(encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_cycles(scene, 1600, 1000, samples=samples, exposure=0.05)
    setup_warm_studio_world(scene, bg_rgb=(0.13, 0.10, 0.085), strength=0.45)

    for item in layout["placements"]:
        import_placed(item["id"], item["position"], item["rotation_y_deg"])
    for idx, item in enumerate(layout.get("extra_instances", [])):
        import_placed(item["id"], item["position"], item["rotation_y_deg"], suffix=f"_x{idx}")

    # Subtle exterior warm wood deck apron around storefront so there is zero void
    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0.0, 0.0, -0.004))
    ground = bpy.context.active_object
    mat = bpy.data.materials.new("ExteriorFloorMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.14, 0.11, 0.09, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.82
    ground.data.materials.append(mat)

    # Golden afternoon sunlight streaming through the left arched storefront window + cozy warm interior cafe lights
    add_area_light("SunWindowKey", (-5.2, 0.4, 3.6), (0.2, 0.4, 0.6), 980.0, 2.4, (1.0, 0.88, 0.70))
    add_area_light("CounterWarmFill", (0.8, 0.5, 2.75), (0.6, 0.5, 0.8), 185.0, 1.4, (1.0, 0.84, 0.60))
    add_area_light("FrontSoftFill", (3.8, -4.4, 3.2), (-0.4, 0.4, 0.9), 260.0, 3.2, (0.94, 0.92, 0.96))
    add_area_light("BistroBoothGlow", (-1.5, 0.6, 2.35), (-1.5, 0.4, 0.6), 115.0, 0.9, (1.0, 0.82, 0.55))

    cam_cfg = layout["camera"]
    cam_data = bpy.data.cameras.new("HeroCam")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("HeroCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cp = cam_cfg["position"]
    ct = cam_cfg["target"]
    cam_pos = Vector((cp[0], -cp[2], cp[1]))
    cam_tgt = Vector((ct[0], -ct[2], ct[1]))
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (cam_tgt - cam_pos).to_track_quat("-Z", "Y").to_euler()

    shots_dir = ROOT / "shots"
    shots_dir.mkdir(parents=True, exist_ok=True)
    world_jpg = shots_dir / "world.jpg"
    scene.render.filepath = str(world_jpg)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED_HERO -> {world_jpg} ({world_jpg.stat().st_size // 1024} KiB)")

    # Mobile crop/version 960x600
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.cycles.samples = max(48, samples // 2)
    mobile_jpg = shots_dir / "world-mobile.jpg"
    scene.render.filepath = str(mobile_jpg)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED_MOBILE -> {mobile_jpg} ({mobile_jpg.stat().st_size // 1024} KiB)")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["thumbs", "hero"], required=True)
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=30)
    ap.add_argument("--samples", type=int, default=36)
    ns = ap.parse_args(argv)
    if ns.mode == "thumbs":
        for i in range(ns.start, ns.end + 1):
            render_thumb(f"c{i:03d}", samples=ns.samples)
    else:
        render_hero(samples=ns.samples)


if __name__ == "__main__":
    main()
