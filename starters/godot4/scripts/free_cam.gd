extends Camera3D
## Simple WASD + Right-Mouse look walkthrough camera for the Cozy Cafe Kit Godot 4 starter.

@export var move_speed: float = 3.2
@export var mouse_sensitivity: float = 0.003

const ROOM_TARGET := Vector3(-0.1, 0.480, -0.1)
const ROOM_OFFSET := Vector3(6.05, 4.12, 8.75)

var _in_overview := true
var _yaw: float = 0.0
var _pitch: float = 0.0
var _looking: bool = false


func _ready() -> void:
	get_viewport().size_changed.connect(_fit_overview)
	_fit_overview()


func _fit_overview() -> void:
	# Keep a hand-steered camera where the visitor put it during a resize.
	if not _in_overview:
		return
	var view_size := get_viewport().get_visible_rect().size
	if view_size.x <= 0.0 or view_size.y <= 0.0:
		return
	global_position = ROOM_TARGET + ROOM_OFFSET * maxf(1.04, 1.18 * view_size.y / view_size.x)
	look_at(ROOM_TARGET, Vector3.UP)
	_yaw = rotation.y
	_pitch = rotation.x


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_HOME:
		_in_overview = true
		_fit_overview()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		_looking = event.pressed
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if _looking else Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseMotion and _looking:
		_in_overview = false
		_yaw -= event.relative.x * mouse_sensitivity
		_pitch = clamp(_pitch - event.relative.y * mouse_sensitivity, -1.35, 1.35)
		rotation = Vector3(_pitch, _yaw, 0.0)


func _process(delta: float) -> void:
	var dir := Vector3.ZERO
	if Input.is_key_pressed(KEY_W): dir -= transform.basis.z
	if Input.is_key_pressed(KEY_S): dir += transform.basis.z
	if Input.is_key_pressed(KEY_A): dir -= transform.basis.x
	if Input.is_key_pressed(KEY_D): dir += transform.basis.x
	if Input.is_key_pressed(KEY_E): dir += Vector3.UP
	if Input.is_key_pressed(KEY_Q): dir -= Vector3.UP
	if dir.length_squared() > 0.0:
		_in_overview = false
		global_position += dir.normalized() * move_speed * delta
