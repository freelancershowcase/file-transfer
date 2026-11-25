extends Camera3D
## A free camera for looking around the room. It flies through walls on purpose:
## this is an inspection camera, not the player.
##
## Hold the RIGHT mouse button and move the mouse to look around.
## W A S D move, Q goes down, E goes up, hold Shift to go faster.
## The mouse wheel changes the speed.

var speed := 1.5
var look_sensitivity := 0.003
var yaw := 0.0
var pitch := 0.0
var looking := false


func sync_angles() -> void:
	# Call this after you move or turn the camera from code.
	var e := global_transform.basis.get_euler()
	pitch = e.x
	yaw = e.y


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
		global_rotation = Vector3(pitch, yaw, 0.0)


func _process(delta: float) -> void:
	if not current:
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
