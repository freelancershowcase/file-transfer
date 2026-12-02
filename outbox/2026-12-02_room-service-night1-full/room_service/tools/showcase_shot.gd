extends SceneTree
## Room Service showcase: kitchen + Hope + Dani + the food library staged on real surfaces, several camera shots.
## godot --path . --rendering-driver vulkan --script res://tools/showcase_shot.gd -- <out_dir>
const C := "res://assets/food/states/"
const P := "res://assets/food/polyhaven/"
var frames := 0
var shot := 0
var cam: Camera3D
var out_dir := "/tmp"

# [file, state, position, yaw]. Surfaces: prep table 0.925, cutting board 0.975, pass 0.925, range worktop 0.925,
# pantry shelves 1.275 / 1.635, spice shelf ~1.765, dessert table 0.925.
var layout := [
	# cutting board (top 0.976, X -0.11..0.61, Z -1.69..-1.21): night 1, hake with lemon, garlic, parsley
	[C + "hake_fresh.glb", "raw", Vector3(0.36, 0.976, -1.47), 8.0],
	[C + "lemon_cuts.glb", "wedge", Vector3(0.52, 0.976, -1.30), 40.0],
	[C + "garlic.glb", "cloves_peeled", Vector3(0.53, 0.976, -1.42), 0.0],
	[C + "parsley.glb", "bunch", Vector3(0.45, 0.976, -1.63), 95.0],
	# prep table (top 0.927, X -0.46..0.96, Z -1.86..-1.04)
	[P + "lemon/lemon_2k.gltf", "", Vector3(0.74, 0.927, -1.62), 0.0],
	[C + "garlic.glb", "bulb", Vector3(0.70, 0.927, -1.80), 0.0],
	[C + "potato.glb", "whole", Vector3(-0.30, 0.927, -1.30), 20.0],
	[C + "potato.glb", "peeled", Vector3(-0.22, 0.927, -1.14), -30.0],
	[C + "egg.glb", "whole", Vector3(-0.38, 0.927, -1.62), 0.0],
	[C + "egg.glb", "whole", Vector3(-0.32, 0.927, -1.68), 50.0],
	[C + "egg.glb", "shell_pair", Vector3(-0.24, 0.927, -1.52), 0.0],
	[C + "butter.glb", "block_open", Vector3(-0.30, 0.927, -1.80), 10.0],
	[P + "yellow_onion/yellow_onion_2k.gltf", "", Vector3(0.76, 0.927, -1.14), 0.0],
	[C + "onion_cuts.glb", "half", Vector3(0.88, 0.927, -1.26), 0.0],
	[C + "tomato.glb", "whole", Vector3(0.70, 0.927, -1.36), 0.0],
	[C + "green_pepper.glb", "whole", Vector3(0.86, 0.927, -1.48), 80.0],
	[C + "oil.glb", "bottle", Vector3(0.90, 0.927, -1.78), 0.0],
	[C + "salt.glb", "cellar", Vector3(0.80, 0.927, -1.70), 0.0],
	[C + "bread.glb", "loaf_sliced", Vector3(-0.05, 0.927, -1.80), 90.0],
	# range-side worktop (top 0.925, X -2.72..-1.96, Z -1.85..-1.04)
	[C + "chicken.glb", "raw", Vector3(-2.25, 0.925, -1.20), 90.0],
	[C + "goat.glb", "tub_large", Vector3(-2.45, 0.925, -1.50), 0.0],
	[C + "stocks.glb", "veg_jug", Vector3(-2.55, 0.925, -1.75), 0.0],
	[C + "mint.glb", "bunch", Vector3(-2.15, 0.925, -1.60), 30.0],
	# main pass (top 0.927, X 2.10..2.83, Z -0.48..3.02)
	[C + "flan.glb", "turned_out", Vector3(2.40, 0.927, 0.60), 0.0],
	[C + "manchego.glb", "wedge", Vector3(2.45, 0.927, 0.95), 200.0],
	[C + "olives.glb", "bowl", Vector3(2.40, 0.927, 1.25), 0.0],
	[C + "bread.glb", "toasted", Vector3(2.48, 0.927, 1.55), 0.0],
	# right wall shelf (top 1.538, X 2.52..2.88, Z -2.64..-0.56): jars
	[C + "honey.glb", "jar_closed", Vector3(2.72, 1.538, -0.80), -90.0],
	[C + "jam.glb", "jar_closed", Vector3(2.72, 1.538, -0.95), -90.0],
	[C + "peanut_butter.glb", "jar_closed", Vector3(2.72, 1.538, -1.10), -90.0],
	[C + "olives.glb", "jar", Vector3(2.72, 1.538, -1.26), -90.0],
	[C + "piquillo.glb", "jar", Vector3(2.72, 1.538, -1.40), -90.0],
	[C + "pepper_blend.glb", "jar_sealed", Vector3(2.72, 1.538, -2.45), -90.0],
	# beech spice shelf under the 1987 menu (top ~1.765, Z around -1.58)
	[C + "spices.glb", "paprika_tin", Vector3(2.78, 1.765, -1.88), -90.0],
	[C + "spices.glb", "cumin_jar", Vector3(2.78, 1.765, -1.76), -90.0],
	[C + "spices.glb", "pepper_jar", Vector3(2.78, 1.765, -1.66), -90.0],
	[C + "saffron.glb", "tin", Vector3(2.78, 1.765, -1.56), -90.0],
	[C + "green_tea.glb", "box", Vector3(2.78, 1.765, -1.42), -90.0],
	# utility cabinet top by the entrance (top 0.905, X -2.86..-2.09, Z 2.06..3.44): dry goods
	[C + "rice.glb", "bag", Vector3(-2.62, 0.905, 2.25), 90.0],
	[C + "lentils.glb", "bag", Vector3(-2.62, 0.905, 2.55), 90.0],
	[C + "chickpeas.glb", "bag_dried", Vector3(-2.62, 0.905, 2.85), 90.0],
	[C + "fideos.glb", "packet", Vector3(-2.62, 0.905, 3.15), 90.0],
	[C + "tuna_tin.glb", "closed", Vector3(-2.28, 0.905, 2.25), 90.0],
	[P + "long_life_food/long_life_food_2k.gltf", "", Vector3(-2.30, 0.905, 2.70), 90.0],
	[C + "sugar.glb", "bag", Vector3(-2.30, 0.905, 3.20), 90.0],
	# dessert table (top 0.927, X -1.96..-0.74, Z 2.78..3.46; the water bath sits in the middle)
	[C + "flan.glb", "ramekin_custard", Vector3(-1.85, 0.927, 2.92), 0.0],
	[C + "flan.glb", "ramekin_custard", Vector3(-1.85, 0.927, 3.06), 0.0],
	[C + "egg.glb", "beaten_bowl", Vector3(-0.90, 0.927, 2.95), 0.0],
	[C + "milk.glb", "carton_open", Vector3(-0.86, 0.927, 3.25), 30.0],
	[C + "orange.glb", "whole", Vector3(-1.85, 0.927, 3.32), 0.0],
]
# camera: [name, position, look_at, fov]
var shots := [
	["01_wide", Vector3(0.6, 1.62, 2.4), Vector3(-0.2, 1.1, -1.6), 55.0],
	["02_prep_table", Vector3(0.25, 1.55, -0.45), Vector3(0.25, 0.92, -1.48), 50.0],
	["03_board_close", Vector3(0.32, 1.22, -0.98), Vector3(0.2, 0.97, -1.48), 40.0],
	["04_stove_hope", Vector3(-0.35, 1.62, 1.2), Vector3(-2.1, 1.0, -0.6), 55.0],
	["05_pass_shelves", Vector3(0.9, 1.6, 1.6), Vector3(2.6, 1.35, -0.4), 55.0],
	["06_dry_goods", Vector3(-1.4, 1.45, 1.9), Vector3(-2.5, 0.95, 2.75), 50.0],
	["07_dessert", Vector3(-1.35, 1.5, 2.0), Vector3(-1.35, 0.95, 3.1), 50.0],
	["09_range_worktop", Vector3(-1.05, 1.6, -2.35), Vector3(-2.35, 0.95, -1.35), 50.0],
	["10_hope_face", Vector3(-1.72, 1.6, 0.22), Vector3(-1.28, 1.56, -0.1), 38.0],
	["11_dani_face", Vector3(0.5, 1.62, -1.55), Vector3(0.3, 1.58, -2.3), 38.0],
	["08_dani_door", Vector3(1.2, 1.62, 0.6), Vector3(0.3, 1.4, -2.3), 55.0],
]

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 0: out_dir = a[0]
	var k: Node3D = load("res://scenes/kitchen.tscn").instantiate()
	root.add_child(k)
	(k.get_node("Player") as Node3D).process_mode = Node.PROCESS_MODE_DISABLED
	var hope: Node3D = (load("res://assets/characters/hope_game.glb") as PackedScene).instantiate()
	hope.position = Vector3(-1.28, 0.0, -0.1); hope.rotation_degrees.y = -90.0
	k.add_child(hope)
	var dani: Node3D = (load("res://assets/characters/dani_game.glb") as PackedScene).instantiate()
	dani.position = Vector3(0.3, 0.0, -2.3); dani.rotation_degrees.y = 15.0
	k.add_child(dani)
	var food := Node3D.new(); food.name = "Food"; k.add_child(food)
	var placed := 0
	var lim := int(OS.get_environment("RS_LIMIT")) if OS.get_environment("RS_LIMIT") != "" else layout.size()
	for row in layout.slice(0, lim):
		var path: String = row[0]
		if path.begins_with(C): path = path.get_basename() + "__" + str(row[1]) + ".glb"
		if FoodDisplay.place(food, path, row[1], row[2], row[3]) != null: placed += 1
	print("PLACED ", placed, "/", layout.size())
	var only := OS.get_environment("RS_SHOTS")
	if only != "":
		var keep := []
		for sh in shots:
			if only.contains(str(sh[0]).substr(0, 2)): keep.append(sh)
		shots = keep
	cam = Camera3D.new(); k.add_child(cam); cam.current = true
	_set_shot(0)

func _set_shot(i: int) -> void:
	var s: Array = shots[i]
	cam.transform = Transform3D(Basis(), s[1]).looking_at(s[2], Vector3.UP); cam.fov = s[3]

func _hide_board_props() -> void:
	var model := root.get_node_or_null("Kitchen/Model")
	if model == null: return
	for n in model.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var c := mi.global_transform * mi.get_aabb().get_center()
		var nm := str(mi.name).to_lower()
		if c.x > -0.15 and c.x < 0.65 and c.z > -1.72 and c.z < -1.18 and c.y > 0.98 and c.y < 1.3 and not nm.contains("knife") and not nm.contains("board"):
			mi.visible = false

func _process(_d: float) -> bool:
	frames += 1
	if frames == 2: _hide_board_props()
	if frames % 45 == 0:
		var s: Array = shots[shot]
		root.get_viewport().get_texture().get_image().save_png(out_dir + "/" + str(s[0]) + ".png")
		print("SHOT ", s[0])
		shot += 1
		if shot >= shots.size() or OS.get_environment("RS_ONE") != "": return true
		_set_shot(shot)
	return false
