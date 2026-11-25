extends Node
## Used with: godot --path . --rendering-driver opengl3 res://tools/shot.tscn -- out.png [frames]
func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "/tmp/shot.png"
	var frames := int(args[1]) if args.size() > 1 else 90
	var scene = load("res://main.tscn").instantiate()
	add_child(scene)
	for i in frames:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out)
	print("SHOT ", out)
	get_tree().quit()
