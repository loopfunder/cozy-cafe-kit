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


def dress_showcase(layout):
    """Build the cutaway room around the authored props, in glTF metres."""
    # glTF alpha blending approximates clear panes in a rasterizer.
    # In Cycles let light transmit through the glazed portion as well.
    for mat in bpy.data.materials:
        if mat.name.split(".")[0] != "clear_cafe_glass" or not mat.node_tree:
            continue
        shader = mat.node_tree.nodes.get("Principled BSDF")
        if shader:
            shader.inputs["Transmission Weight"].default_value = .95
            if "Thin Wall" in shader.inputs:
                shader.inputs["Thin Wall"].default_value = True

    def material(title, color, roughness, metal=0.0):
        mat = bpy.data.materials.new(title)
        if bpy.app.version < (5, 0, 0):
            mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metal
        return mat

    oak = material("Smoked oak case", (.088, .030, .013), .36)
    pine = material("Bottle green", (.016, .092, .072), .55)
    wash = material("Limestone wash", (.62, .48, .331), .72)
    brass = material("Laid brass", (.72, .36, .104), .28, .79)
    slate = material("Studio sweep", (.17, .221, .208), .88)

    def box(name, mat, position, size, radius=.004):
        x, height, z = position
        w, h, d = size
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -z, height))
        item = bpy.context.object
        item.name = name
        item.dimensions = (w, d, h)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        item.data.materials.append(mat)
        if radius:
            edge = item.modifiers.new("Eased edge", "BEVEL")
            edge.width = min(radius, min(size) * .35)
            edge.segments = 3
            edge.harden_normals = True
        return item

    # The module has a 39 mm underfloor. Support it on a stepped walnut
    # presentation base with a continuous brass reveal and a shadow gap.
    box("Studio", slate, (0, -.328, 0), (180, .05, 180), 0)
    box("Recessed foot", oak, (0, -.273, 0), (7.14, .06, 5.34), .016)
    box("Plinth", oak, (0, -.206, 0), (7.51, .074, 5.71), .023)
    box("Brass stringcourse", brass, (0, -.159, 0), (7.457, .020, 5.657))
    box("Lacquered fascia", pine, (0, -.094, 0), (7.45, .110, 5.65), .018)
    for sign in (-1, 1):
        box("Front nosing", oak, (0, -.021, sign * 2.747), (7.388, .036, .094), .009)
        box("Side nosing", oak, (sign * 3.647, -.021, 0), (.094, .036, 5.4), .009)

    # Wall returns stop at both jambs. Daylight passes through the
    # original fanlight and the upper half of the door.
    box("Back wall", pine, (0, 1.425, -2.725), (7.25, 2.85, .110))
    for a, b in ((-2.67, -1.21), (.11, .89), (1.81, 2.70)):
        box("Pier", pine, (-3.565, 1.62, (a + b) / 2), (.108, 3.24, b - a))
        box("Skirting", oak, (-3.503, .073, (a + b) / 2), (.026, .146, b - a))
        box("Panel rail", brass, (-3.498, .99, (a + b) / 2), (.026, .015, b - a))
    box("Door lintel", pine, (-3.565, 2.701, 1.35), (.108, 1.078, .92))
    box("Transom", pine, (-3.565, 2.738, -.55), (.108, 1.004, 1.32))
    # A shallow pair of dressed spandrels follows the arch itself.
    faces, vertices = [], []
    for i in range(49):
        angle = math.pi * i / 48
        y = .55 + .66 * math.cos(angle)
        z = 1.56 + .66 * math.sin(angle)
        vertices.extend([(-3.512, y, z), (-3.512, y, 2.236)])
        if i:
            j = 2 * i
            faces.append((j - 2, j - 1, j + 1, j))
    mesh = bpy.data.meshes.new("Arch reveal")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    reveal = bpy.data.objects.new("Painted spandrels", mesh)
    bpy.context.collection.objects.link(reveal)
    reveal.data.materials.append(pine)
    reveal.modifiers.new("Reveal depth", "SOLIDIFY").thickness = .106

    for x, width in ((-2.83, 1.30), (3.095, .82)):
        for side in (-1, 1):
            box("Panel stile", oak, (x + side * (width / 2 - .022), 1.36, -2.641), (.044, 2.72, .060))
            box("Inlaid stile", brass, (x + side * (width / 2 - .022), 1.36, -2.607), (.008, 2.62, .008))
        for y in (.092, 1.04, 2.671):
            box("Panel rail", oak, (x, y, -2.641), (width, .076, .060))
    for h, d, mat in ((.12, .14, oak), (.019, .15, brass)):
        offset = .5 * h if mat == oak else .12 + .5 * h
        box("Cornice", mat, (0, 2.75 + offset, -2.658), (7.34, h, d + .135), .008)
        box("Storefront cornice", mat, (-3.552, 3.24 + offset, -.025), (d + .075, h, 5.56), .008)
    for z in (-2.64, 2.655):
        box("End post", oak, (-3.53, 1.62, z), (.206, 3.24, .117), .009)
        box("Jamb inlay", brass, (-3.421, 1.62, z), (.012, 3.19, .022))
    for z in (-1.68, -.55, .58):
        box("Awning bracket", oak, (-3.459, 2.748, z), (.114, .938, .081))
    for z in (-2.41, -2.33, -2.25, -2.17, -2.09, -2.01, -1.93, -1.85):
        box("Reeded timber", oak, (-3.487, 1.65, z), (.046, 3.08, .046), .013)

    # A luminous textile outside the opening gives the glass a warm sky to
    # reflect. The sun itself still casts shadows through the original panes.
    shade = wash.node_tree.nodes.get("Principled BSDF")
    shade.inputs["Emission Color"].default_value = (1, .71, .41, 1)
    shade.inputs["Emission Strength"].default_value = 2.3
    for name, z, w, low, high in (("Door light", 1.35, .94, .96, 2.174),
                                  ("Fanlight", -.55, 1.35, .01, 2.247)):
        panel = box(name, wash, (-3.63, (low + high) / 2, z), (.012, high - low, w), .002)
        panel.visible_shadow = False
    for z, width in ((.50, .47), (2.226, .62)):
        for h0, h1 in ((.145, .92), (1.08, 2.19)):
            for sign in (-1, 1):
                box("Inner jamb", oak, (-3.489, (h0 + h1) / 2, z + sign * width / 2), (.043, h1 - h0, .024))
            for h in (h0, h1):
                box("Jamb rail", oak, (-3.489, h, z), (.043, .024, width + .024))
    for z in (.864, 1.836):
        box("Portal", oak, (-3.485, 1.121, z), (.044, 2.242, .095))
        box("Bronze reveal", brass, (-3.46, 1.121, z), (.006, 2.228, .009))
    for h, height, mat in ((2.21, .098, oak), (2.265, .012, brass), (2.30, .05, oak)):
        box("Hood", mat, (-3.410, h, 1.35), (.20, height, 1.16))

    # Show only the three cantilevers that carry ceiling fittings in the cutaway.
    for row in layout["placements"] + layout["extra_instances"]:
        if row["id"] not in {"c010", "c019"}:
            continue
        x, _, z = row["position"]
        length = 2.62 + z + .096
        box("Pendant cantilever", oak, (x, 2.894, -2.62 + length / 2), (.104, .088, length), .011)
        box("End cap", brass, (x, 2.894, z + .099), (.11, .092, .015))


def light_showcase(layout):
    rows = layout["placements"] + layout["extra_instances"]
    add_area_light("Late sun", (-5.0, 1.25, 3.1), (0.1, -.80, .10), 970, 1.35, (1, .77, .49))
    # Low raking light enters the upper panes and falls across the bar.
    rays = add_area_light("Window spill", (-4.55, .52, 2.08), (.52, .85, .78),
                          440, .485, (1, .74, .40))
    rays.data.spread = math.radians(56)
    rays.visible_glossy = False
    door = add_area_light("Door spill", (-3.86, -1.18, 1.68), (-1.83, -.80, .13),
                          63, .28, (1, .75, .5))
    door.data.spread = math.radians(65)
    door.visible_glossy = False
    key = add_area_light("Bar key", (.72, -1.48, 2.45), (.91, .4, 1.02),
                         102, 1.72, (1, .86, .74))
    key.data.spread = math.radians(73)
    key.visible_glossy = False
    sky = add_area_light("Skylight", (1.5, .8, 7.4), (.2, .2, 0), 405, 5.6, (.79, .90, 1))
    sky.visible_glossy = False
    add_area_light("Front bounce", (4.4, -5.4, 3.8), (0, 0, 1.15), 255, 4.2, (1, .86, .70))
    add_area_light("Terrazzo bounce", (-1.1, -5.3, 2.4), (-2.8, 1.3, .84), 122, 2.55, (1, .95, .91))
    add_area_light("Bistro", (-1.48, .24, 2.04), (-1.55, .43, .80), 52, .66, (1, .63, .32))
    for row in rows:
        x, height, z = row["position"]
        if row["id"] == "c010":
            # Start just below the visible globe. A broad cone lets
            # the light from both pendants meet halfway down the counter.
            cone = add_area_light("Pendant", (x, -z, height - .01), (x, -z, .96),
                                  49, .32, (1, .67, .35))
            cone.data.spread = math.radians(97)
            cone.visible_glossy = False
        elif row["id"] == "c011":
            add_area_light("Sconce", (x, -z - .17, height + .11), (x, -z + .1, height - .07),
                           7.8, .24, (1, .55, .24))
        elif row["id"] == "c003":
            # A linear luminaire tucked inside each tier preserves the
            # silhouettes of the pastries behind the clear-coated glazing.
            for h, dy in ((.226, -.08), (.395, -.045), (.542, .01)):
                strip = add_area_light("Bakery strip", (x, -z + dy, height + h),
                                       (x, -z + dy + .06, height + h - .1),
                                       2.4, .72, (1, .72, .48))
                strip.data.shape = "RECTANGLE"
                strip.data.size_y = .028


def render_hero(samples: int = 72):
    layout = json.loads((ROOT / "cafe-layout.json").read_text(encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_cycles(scene, 1600, 1000, samples=samples, exposure=0.05)
    setup_warm_studio_world(scene, bg_rgb=(.18, .22, .26), strength=.55)

    for item in layout["placements"]:
        import_placed(item["id"], item["position"], item["rotation_y_deg"])
    for idx, item in enumerate(layout.get("extra_instances", [])):
        import_placed(item["id"], item["position"], item["rotation_y_deg"], suffix=f"_x{idx}")

    dress_showcase(layout)
    light_showcase(layout)

    cam_cfg = layout["camera"]
    cam_data = bpy.data.cameras.new("HeroCam")
    cam_data.lens = 36 / (2 * math.tan(math.radians(cam_cfg["fov"]) / 2))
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
