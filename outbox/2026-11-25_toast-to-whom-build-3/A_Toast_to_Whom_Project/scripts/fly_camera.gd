extends Camera3D
## Camille's eyes. The cursor is her gaze: move the mouse and her head turns toward it,
## the way it would at the table. Push the cursor to the left or right edge to keep turning.
## H switches head look off (then hold the right mouse button to look instead).
##
## Walking is done by Camille's body (camille.gd). Press V for free flying, where
## W A S D move, Q goes down, E goes up, Shift is faster and the mouse wheel changes the speed.

const HEAD_MAX_YAW := 0.9       # about 50 degrees left or right
const HEAD_MAX_PITCH := 0.40    # about 23 degrees up or down
const EDGE_ZONE := 0.88         # past this share of the screen, the body keeps turning
const EDGE_TURN_SPEED := 1.1    # radians per second at the very edge
const HEAD_SMOOTHING := 6.0     # higher = the head follows the cursor faster

var speed := 1.5
var look_sensitivity := 0.003
var yaw := 0.0                  # where the body faces
var pitch := 0.0
var head_yaw := 0.0             # where the head turns on top of that
var head_pitch := 0.0
var head_look := true
var looking := false
var noclip := false            # free flying through walls, for inspecting
var focus_on := false           # a scene is pointing Camille's eyes at whoever is talking
var focus_point := Vector3.ZERO
var base_fov := 70.0
const FOCUS_FOV := 52.0         # a gentle push in on the speaker
const FOCUS_SPEED := 3.2
var mouse_moved := false       # head look waits for the first mouse move, so a cursor parked
                               # at the bottom of the screen can't start her looking at the floor


func sync_angles() -> void:
	# Call this after you move or turn the camera from code.
	var e := global_transform.basis.get_euler()
	pitch = e.x
	yaw = e.y
	head_yaw = 0.0
	head_pitch = 0.0


func mouse_offset_target(max_yaw: float, max_pitch: float) -> Vector2:
	# Turns the cursor position into a head turn: centre = straight ahead.
	var vp := get_viewport()
	var screen := vp.get_visible_rect().size
	var m := vp.get_mouse_position()
	var nx: float = clamp(m.x / screen.x * 2.0 - 1.0, -1.0, 1.0)
	var ny: float = clamp(m.y / screen.y * 2.0 - 1.0, -1.0, 1.0)
	return Vector2(-nx * max_yaw, -ny * max_pitch)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and not looking:
		mouse_moved = true
	if not current:
		return
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_RIGHT:
			looking = event.pressed
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if looking else Input.MOUSE_MODE_VISIBLE
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
			speed = min(speed * 1.25, 8.0)
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			speed = max(speed / 1.25, 0.2)
	if event is InputEventMouseMotion and looking:
		yaw -= event.relative.x * look_sensitivity
		pitch = clamp(pitch - event.relative.y * look_sensitivity, -1.45, 1.45)


func _process(delta: float) -> void:
	if not current:
		return
	if focus_on:
		_follow_focus(delta)
		return
	fov = lerp(fov, base_fov, 1.0 - exp(-FOCUS_SPEED * delta))
	var want := Vector2.ZERO
	if head_look and not looking and mouse_moved:
		want = mouse_offset_target(HEAD_MAX_YAW, HEAD_MAX_PITCH)
		# At the screen edge, keep turning the body so Camille can look all the way round.
		var nx: float = -want.x / HEAD_MAX_YAW
		if abs(nx) > EDGE_ZONE:
			var push: float = (abs(nx) - EDGE_ZONE) / (1.0 - EDGE_ZONE)
			yaw -= sign(nx) * push * EDGE_TURN_SPEED * delta
	var k := 1.0 - exp(-HEAD_SMOOTHING * delta)
	head_yaw = lerp(head_yaw, want.x, k)
	head_pitch = lerp(head_pitch, want.y, k)
	global_rotation = Vector3(clamp(pitch + head_pitch, -1.5, 1.5), yaw + head_yaw, 0.0)

	if not noclip:
		return
	var move := Vector3.ZERO
	var b := global_transform.basis
	if Input.is_physical_key_pressed(KEY_W): move -= b.z
	if Input.is_physical_key_pressed(KEY_S): move += b.z
	if Input.is_physical_key_pressed(KEY_A): move -= b.x
	if Input.is_physical_key_pressed(KEY_D): move += b.x
	if Input.is_physical_key_pressed(KEY_E): move += Vector3.UP
	if Input.is_physical_key_pressed(KEY_Q): move -= Vector3.UP
	if move != Vector3.ZERO:
		var boost := 3.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0
		global_position += move.normalized() * speed * boost * delta


func focus(point: Vector3) -> void:
	focus_point = point
	focus_on = true


func release_focus() -> void:
	# Hand the view back to the player, keeping whatever Camille was last looking at.
	if not focus_on:
		return
	focus_on = false
	yaw += head_yaw
	pitch += head_pitch
	head_yaw = 0.0
	head_pitch = 0.0
	mouse_moved = false


func _follow_focus(delta: float) -> void:
	var d := focus_point - global_position
	var want_yaw := atan2(-d.x, -d.z)
	var want_pitch := atan2(d.y, Vector2(d.x, d.z).length())
	var k := 1.0 - exp(-FOCUS_SPEED * delta)
	var current_yaw := yaw + head_yaw
	var current_pitch := pitch + head_pitch
	current_yaw += wrapf(want_yaw - current_yaw, -PI, PI) * k
	current_pitch = lerp(current_pitch, want_pitch, k)
	yaw = current_yaw
	pitch = current_pitch
	head_yaw = 0.0
	head_pitch = 0.0
	global_rotation = Vector3(clamp(pitch, -1.5, 1.5), yaw, 0.0)
	fov = lerp(fov, FOCUS_FOV, k)
