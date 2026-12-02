extends CharacterBody3D
## Walk-around camera for checking the kitchen. Hope's real controller comes later.

@export var speed := 1.6          # an unhurried walk, metres per second
@export var mouse_sensitivity := 0.0025
@onready var head: Node3D = $Head

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * mouse_sensitivity)
		head.rotate_x(-event.relative.y * mouse_sensitivity)
		head.rotation.x = clamp(head.rotation.x, deg_to_rad(-80), deg_to_rad(80))
	elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED

var _step_t := 0.0

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= 9.8 * delta
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var dir := (transform.basis * Vector3(input.x, 0, input.y)).normalized()
	velocity.x = dir.x * speed
	velocity.z = dir.z * speed
	move_and_slide()
	# footsteps on the tiles, about one every half second at walking pace
	var moving := Vector2(velocity.x, velocity.z).length() > 0.4 and is_on_floor()
	_step_t = _step_t + delta if moving else 0.4
	if moving and _step_t >= 0.52:
		_step_t = 0.0
		var ka := get_node_or_null("/root/KitchenAudio")
		if ka: ka.play("step_kitchen_tile", global_position)
