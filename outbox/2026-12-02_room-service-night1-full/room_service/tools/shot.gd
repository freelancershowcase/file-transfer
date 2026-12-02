extends SceneTree
## Usage: godot --path . --script res://tools/shot.gd -- <out.png> [yaw_degrees] [x y z]
var frames := 0
var out := "/tmp/shot.png"
var kitchen: Node

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0: out = args[0]
	kitchen = load("res://scenes/kitchen.tscn").instantiate()
	root.add_child(kitchen)
	var player := kitchen.get_node("Player") as Node3D
	if args.size() > 1: player.rotation.y = deg_to_rad(float(args[1]))
	if args.size() > 4: player.position = Vector3(float(args[2]), float(args[3]), float(args[4]))
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _process(_delta: float) -> bool:
	frames += 1
	if frames == 90:
		var img := root.get_viewport().get_texture().get_image()
		img.save_png(out)
		var r := RenderingServer
		print("SHOT ", out, " draw_calls=", r.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
			" objects=", r.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
			" primitives=", r.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		var tri := 0
		for n in kitchen.find_children("*", "MeshInstance3D", true, false):
			for i in n.mesh.get_surface_count():
				var o: Material = n.get_surface_override_material(i)
				if o is StandardMaterial3D and o.uv1_triplanar: tri += 1
		print("TRIPLANAR_SURFACES ", tri)
		return true
	return false
