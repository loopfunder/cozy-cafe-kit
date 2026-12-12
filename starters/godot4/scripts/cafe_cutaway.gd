extends RefCounted
## Visual architecture for the Cozy Cafe starter. Apache-2.0.
## Geometry is in the layout's right-handed, Y-up metre coordinates.
## Keep these draws outside PropsRoot so scenery never creates prop colliders.

const ARC_STEPS := 24
const INNER_X := -3.511
const WALL_DEPTH := 0.108


static func build(host: Node3D, layout: Dictionary, entries: Array) -> void:
	var openings := {}
	for row in layout.get("placements", []):
		if row.id == "c021" or row.id == "c022":
			openings[row.id] = float(row.position[2])
	# A reduced layout can still use its other props without the room shell.
	if not openings.has("c021") or not openings.has("c022"):
		return
	var arch: float = openings["c021"]
	var door: float = openings["c022"]
	var scenery := Node3D.new()
	scenery.name = "CafeCutaway"
	host.add_child(scenery)

	var pine := _finish("Pine", Color("23554b"), 0.66)
	var oak := _finish("Oak", Color("623421"), 0.47)
	var brass := _finish("Brass", Color("d4994c"), 0.33, 0.8)
	var sky := _finish("Window light", Color("ffdfa6"), 1.0)
	sky.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var apron := PlaneMesh.new()
	apron.size = Vector2(230, 230)
	_batch(scenery, "Apron", apron, _apron_material(),
			[Transform3D(Basis.IDENTITY, Vector3(0, -0.303, 0))], false)
	_batch(scenery, "ArchedWall", _side_wall(arch, door), pine, [Transform3D.IDENTITY])

	# One instanced draw per finish, even for repeated cornices and lamp arms.
	var panes: Array[Transform3D] = []
	var walls: Array[Transform3D] = []
	var timber: Array[Transform3D] = []
	var metal: Array[Transform3D] = []
	panes.append(_box(-3.63, 1.13, arch, 0.012, 2.26, 1.35))
	panes.append(_box(-3.63, 1.56, door, 0.012, 1.22, 0.94))
	timber.append(_box(0, -0.236, 0, 7.51, 0.134, 5.71))
	metal.append(_box(0, -0.159, 0, 7.457, 0.020, 5.657))
	walls.append(_box(0, -0.094, 0, 7.45, 0.110, 5.65))
	walls.append(_box(0, 1.425, -2.725, 7.25, 2.85, 0.110))
	timber.append(_box(0, 2.81, -2.658, 7.34, 0.12, 0.275))
	timber.append(_box(-3.552, 3.30, -0.025, 0.215, 0.12, 5.56))
	timber.append(_box(-3.410, 2.214, door, 0.20, 0.09, 1.16))

	for panel in [Vector2(-2.83, 1.30), Vector2(3.095, 0.82)]:
		for y in [0.092, 1.04, 2.671]:
			timber.append(_box(panel.x, y, -2.641, panel.y, 0.076, 0.060))
		for direction in [-1, 1]:
			var x: float = panel.x + direction * (panel.y * 0.5 - 0.022)
			timber.append(_box(x, 1.36, -2.641, 0.044, 2.72, 0.060))
			metal.append(_box(x, 1.36, -2.607, 0.008, 2.62, 0.008))

	for panel in [Vector2(door - 0.85, 0.47), Vector2(door + 0.876, 0.62)]:
		for y in [0.145, 0.92, 1.08, 2.19]:
			timber.append(_box(-3.489, y, panel.x, 0.043, 0.024, panel.y + 0.024))
		for direction in [-1, 1]:
			var z: float = panel.x + direction * panel.y * 0.5
			timber.append(_box(-3.489, 1.17, z, 0.043, 2.05, 0.024))
	for z in [-2.64, 2.655]:
		timber.append(_box(-3.53, 1.62, z, 0.206, 3.24, 0.117))
	for z in [arch - 1.13, arch, arch + 1.13]:
		timber.append(_box(-3.459, 2.748, z, 0.114, 0.938, 0.081))

	# The lower faces of these arms meet the two pendants and the planter at 2.85 m.
	for row in entries:
		if row.id != "c010" and row.id != "c019":
			continue
		var x := float(row.position[0])
		var z := float(row.position[2])
		var span := 2.62 + z + 0.096
		timber.append(_box(x, 2.894, -2.62 + span * 0.5, 0.104, 0.088, span))
		metal.append(_box(x, 2.894, z + 0.099, 0.11, 0.092, 0.015))

	var cube := BoxMesh.new()
	cube.size = Vector3.ONE
	_batch(scenery, "WindowLight", cube, sky, panes, false)
	_batch(scenery, "WallAndPlinth", cube, pine, walls)
	_batch(scenery, "OakTrim", cube, oak, timber)
	_batch(scenery, "BrassInlay", cube, brass, metal)


static func _apron_material() -> ShaderMaterial:
	# Fade the display surface into the environment, with a soft contact
	# shadow tied to the footprint of the bottom oak course.
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded;
uniform vec3 floor_tint : source_color = vec3(0.306, 0.400, 0.353);
uniform vec2 plinth_half_size = vec2(3.755, 2.855);
varying vec2 ground;
void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}
void fragment() {
	float radius = length(ground);
	float gap = length(max(abs(ground) - plinth_half_size, vec2(0.0)));
	float contact = 0.50 * exp(-10.0 * gap) + 0.21 * exp(-2.0 * gap);
	ALBEDO = floor_tint * (1.0 - contact);
	ALPHA = 1.0 - smoothstep(2.0, 12.0, radius);
}
"""
	var material := ShaderMaterial.new()
	material.resource_name = "Apron"
	material.shader = shader
	# Draw the background before translucent glass in the props.
	material.render_priority = -100
	return material


static func _finish(label: String, color: Color, roughness: float, metal: float = 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.resource_name = label
	material.albedo_color = color
	material.roughness = roughness
	material.metallic = metal
	return material


static func _box(x: float, y: float, z: float, w: float, h: float, d: float) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3(w, h, d)), Vector3(x, y, z))


static func _batch(host: Node3D, label: String, shape: Mesh, finish: Material, poses: Array, shadows: bool = true) -> void:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = shape
	batch.instance_count = poses.size()
	for i in poses.size():
		batch.set_instance_transform(i, poses[i])
	var draw := MultiMeshInstance3D.new()
	draw.name = label
	draw.multimesh = batch
	draw.material_override = finish
	if not shadows:
		draw.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	host.add_child(draw)


static func _side_wall(arch: float, door: float) -> ArrayMesh:
	# The outline runs clockwise in (z, y). Both openings are real cutouts.
	var outline := PackedVector2Array([
		Vector2(-2.67, 0), Vector2(-2.67, 3.24),
		Vector2(2.7, 3.24), Vector2(2.7, 0),
		Vector2(door + 0.46, 0), Vector2(door + 0.46, 2.162),
		Vector2(door - 0.46, 2.162), Vector2(door - 0.46, 0),
		Vector2(arch + 0.66, 0), Vector2(arch + 0.66, 1.56)
	])
	for i in range(1, ARC_STEPS + 1):
		var angle := PI * i / ARC_STEPS
		outline.append(Vector2(arch + 0.66 * cos(angle), 1.56 + 0.66 * sin(angle)))
	outline.append(Vector2(arch - 0.66, 0))

	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var indices := Geometry2D.triangulate_polygon(outline)
	var face := PackedVector3Array()
	for p in outline:
		face.append(Vector3(INNER_X, p.y, p.x))
	var depth := Vector3.LEFT * WALL_DEPTH
	for i in range(0, indices.size(), 3):
		var a := face[indices[i]]
		var b := face[indices[i + 1]]
		var c := face[indices[i + 2]]
		_triangle(tool, a, b, c, Vector3.RIGHT)
		_triangle(tool, a + depth, b + depth, c + depth, Vector3.LEFT)
	for i in face.size():
		var a := face[i]
		var b := face[(i + 1) % face.size()]
		var normal := depth.cross(b - a).normalized()
		_triangle(tool, a, b, b + depth, normal)
		_triangle(tool, b + depth, a + depth, a, normal)
	return tool.commit()


static func _triangle(tool: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, normal: Vector3) -> void:
	# Godot treats the clockwise side as the front face.
	var flip := (b - a).cross(c - a).dot(normal) > 0.0
	tool.set_normal(normal)
	tool.add_vertex(a)
	tool.add_vertex(c if flip else b)
	tool.add_vertex(b if flip else c)
