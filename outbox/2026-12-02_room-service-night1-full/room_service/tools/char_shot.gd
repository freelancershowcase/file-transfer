extends SceneTree
## Kitchen with Hope at the stove and Dani by the door. Usage: godot --path . --script res://tools/char_shot.gd -- <out.png> <cam x y z> <yaw>
var frames := 0
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var k: Node3D = load("res://scenes/kitchen.tscn").instantiate()
	root.add_child(k)
	var hope: Node3D = (load("res://assets/characters/hope_game.glb") as PackedScene).instantiate()
	hope.position = Vector3(-1.55, 0.0, -0.15); hope.rotation_degrees.y = -90.0
	k.add_child(hope)
	var dani: Node3D = (load("res://assets/characters/dani_game.glb") as PackedScene).instantiate()
	dani.position = Vector3(0.35, 0.0, -2.2); dani.rotation_degrees.y = 15.0
	k.add_child(dani)
	var p := k.get_node("Player") as Node3D
	p.position = Vector3(float(a[1]), float(a[2]), float(a[3])); p.rotation_degrees.y = float(a[4])
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func _process(_d: float) -> bool:
	frames += 1
	if frames == 90:
		root.get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
		print("SHOT ok prims=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		return true
	return false
