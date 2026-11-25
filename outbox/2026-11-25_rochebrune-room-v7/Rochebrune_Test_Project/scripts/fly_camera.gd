extends Camera3D
## Camille's view. The cursor is her gaze: move the mouse and her head turns toward it,
## the way it would at the table. Push the cursor to the left or right edge to keep turning.
## H switches head look off (then hold the right mouse button to look instead).
##
## W A S D move, Q goes down, E goes up, hold Shift to go faster. The mouse wheel changes the speed.
## It flies through walls on purpose: this is an inspection camera, not the final player.

const HEAD_MAX_YAW := 0.9       # about 50 degrees left or right
const HEAD_MAX_PITCH := 0.45    # about 25 degrees up or down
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
	var size := vp.get_visible_rect().size
	var m := vp.get_mouse_position()
	var nx: float = clamp(m.x / size.x * 2.0 - 1.0, -1.0, 1.0)
	var ny: float = clamp(m.y / size.y * 2.0 - 1.0, -1.0, 1.0)
	return Vector2(-nx * max_yaw, -ny * max_pitch)


func _unhandled_input(event: InputEvent) -> void:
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
	elif event is InputEventMouseMotion and looking:
		yaw -= event.relative.x * look_sensitivity
		pitch = clamp(pitch - event.relative.y * look_sensitivity, -1.45, 1.45)


func _process(delta: float) -> void:
	if not current:
		return
	var want := Vector2.ZERO
	if head_look and not looking:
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
