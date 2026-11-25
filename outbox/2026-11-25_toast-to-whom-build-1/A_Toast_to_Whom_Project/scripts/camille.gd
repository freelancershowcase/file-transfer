extends CharacterBody3D
## Camille's body. She walks on the floor, bumps into furniture, and her eyes stay at her own height.
## Hold Ctrl to crouch (to read things on the window sill or the floor). V switches to free flying.

const HEIGHT := 1.76            # from the room file's player settings
const EYE_STAND := 1.64         # eyes sit about 12 cm below the top of the head
const EYE_CROUCH := 1.05
const RADIUS := 0.22            # narrow enough to pass between the chairs and the sideboard
const WALK_SPEED := 1.4         # metres per second, an unhurried walk at a wake
const CROUCH_SPEED := 0.6
const GRAVITY := 9.8

var head: Camera3D
var frozen := false            # true while a scene, the notebook or a film is on screen
var crouching := false
var eye := EYE_STAND
var shape: CapsuleShape3D
var collider: CollisionShape3D


func setup(head_cam: Camera3D) -> void:
	head = head_cam
	shape = CapsuleShape3D.new()
	shape.radius = RADIUS
	shape.height = HEIGHT
	collider = CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = HEIGHT / 2.0
	add_child(collider)
	add_child(head)
	head.position = Vector3(0, EYE_STAND, 0)


func _physics_process(delta: float) -> void:
	if head == null or head.get("noclip"):
		velocity = Vector3.ZERO
		return
	crouching = Input.is_physical_key_pressed(KEY_CTRL)
	var target := EYE_CROUCH if crouching else EYE_STAND
	eye = lerp(eye, target, 1.0 - exp(-10.0 * delta))
	head.position = Vector3(0, eye, 0)
	shape.height = max(eye + 0.12, RADIUS * 2.0 + 0.01)
	collider.position.y = shape.height / 2.0

	# Walk toward where Camille is looking, but stay level.
	var yaw: float = head.get("yaw") + head.get("head_yaw")
	var forward := Vector3(-sin(yaw), 0.0, -cos(yaw))
	var right := Vector3(cos(yaw), 0.0, -sin(yaw))
	var dir := Vector3.ZERO
	if not frozen:
		if Input.is_physical_key_pressed(KEY_W): dir += forward
		if Input.is_physical_key_pressed(KEY_S): dir -= forward
		if Input.is_physical_key_pressed(KEY_D): dir += right
		if Input.is_physical_key_pressed(KEY_A): dir -= right
	var speed := CROUCH_SPEED if crouching else WALK_SPEED
	if Input.is_physical_key_pressed(KEY_SHIFT) and not crouching:
		speed *= 2.0
	dir = dir.normalized() * speed
	velocity.x = dir.x
	velocity.z = dir.z
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y -= GRAVITY * delta
	move_and_slide()
