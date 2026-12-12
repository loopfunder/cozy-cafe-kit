extends Node3D
## Loads all 30 Cozy Cafe Kit props from cafe_layout.json into PropsRoot.
## Supports both pre-imported PackedScenes (res://assets/parts/cXXX/part.glb)
## and runtime GLTFDocument loading from local filesystem folders.

const CafeCutaway = preload("res://scripts/cafe_cutaway.gd")

@export_file("*.json") var layout_path: String = "res://cafe_layout.json"
@export var assets_dir: String = "res://assets/parts"
@export var generate_trimesh_colliders: bool = true

var _scene_cache: Dictionary = {}


func _ready() -> void:
	var root_node := get_node_or_null("PropsRoot")
	if root_node == null:
		root_node = self

	var layout := _read_json(layout_path)
	if layout.is_empty():
		push_error("CozyCafeKit: Could not read layout JSON at %s" % layout_path)
		return

	var entries: Array = []
	entries.append_array(layout.get("placements", []))
	entries.append_array(layout.get("extra_instances", []))

	CafeCutaway.build(self, layout, entries)

	var placed_count := 0
	for entry in entries:
		var prop_id: String = str(entry.get("id", ""))
		if prop_id.is_empty():
			continue
		var instance := _instantiate_prop(prop_id)
		if instance == null:
			continue
		var pos: Array = entry.get("position", [0.0, 0.0, 0.0])
		var rot_deg: float = float(entry.get("rotation_y_deg", 0.0))
		instance.name = "%s_%d" % [prop_id, placed_count]
		instance.position = Vector3(float(pos[0]), float(pos[1]), float(pos[2]))
		instance.rotation_degrees = Vector3(0.0, rot_deg, 0.0)
		root_node.add_child(instance)
		if generate_trimesh_colliders:
			_attach_colliders(instance)
		placed_count += 1

	# The unparented templates are only needed while building this layout.
	# Placed duplicates keep their own references to the shared mesh resources.
	for template in _scene_cache.values():
		template.free()
	_scene_cache.clear()

	print("CozyCafeKit: Assembled %d prop instances across 30 kit pieces." % placed_count)


func _read_json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var text := FileAccess.get_file_as_string(path)
	var parsed = JSON.parse_string(text)
	return parsed if typeof(parsed) == TYPE_DICTIONARY else {}


func _instantiate_prop(prop_id: String) -> Node3D:
	if _scene_cache.has(prop_id):
		return _scene_cache[prop_id].duplicate()

	var candidates := [
		"%s/%s/part.glb" % [assets_dir, prop_id],
		"%s/%s/part.gltf" % [assets_dir, prop_id],
		"res://../../parts/%s/part.glb" % prop_id,
		"res://../../parts/%s/part.gltf" % prop_id,
	]

	for path in candidates:
		if ResourceLoader.exists(path):
			var packed := load(path) as PackedScene
			if packed != null:
				var node := packed.instantiate() as Node3D
				if node != null:
					_scene_cache[prop_id] = node
					return node.duplicate()
		elif FileAccess.file_exists(path):
			var doc := GLTFDocument.new()
			var state := GLTFState.new()
			var err := doc.append_from_file(ProjectSettings.globalize_path(path), state)
			if err == OK:
				var generated := doc.generate_scene(state) as Node3D
				if generated != null:
					_scene_cache[prop_id] = generated
					return generated.duplicate()

	push_warning("CozyCafeKit: Missing asset for %s (copy parts/ into res://assets/parts/)" % prop_id)
	return null


func _attach_colliders(node: Node) -> void:
	if node is MeshInstance3D:
		(node as MeshInstance3D).create_trimesh_collision()
	for child in node.get_children():
		_attach_colliders(child)
