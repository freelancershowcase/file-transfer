extends SceneTree
## Plays night 1's hake through the real interaction code (the same calls the mouse makes),
## fast-forwarding kitchen time, with screenshots and pass/fail checks.
## godot --path . --rendering-driver vulkan --script res://tools/cook_play_test.gd -- <out_dir>
var out := "/tmp"
var f := 0
var k: Node3D
var slice: Node
var hands: Interactor
var hake: Ingredient
var garlic: Ingredient
var oil: ToolItem
var checks := []
var cam: Camera3D

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 0: out = a[0]
	k = (load("res://scenes/night1_cook.tscn") as PackedScene).instantiate()
	root.add_child(k)

func check(name: String, ok: bool, info := "") -> void:
	checks.append([name, ok])
	print(("PASS  " if ok else "FAIL  ") + name + ("  " + info if info != "" else ""))

func shot(n: String) -> void:
	if OS.get_environment("NO_SHOTS") != "": print("SHOT skipped ", n); return
	root.get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png")
	print("SHOT ", n)

func look(from: Vector3, at: Vector3) -> void:
	cam.global_transform = Transform3D(Basis(), from).looking_at(at, Vector3.UP)

func aim(obj: Object, kind: String, point := Vector3.ZERO) -> void:
	hands.target = obj; hands.target_kind = kind; hands.target_point = point

func last_line() -> String:
	return str(slice.lines[-1]) if slice.lines.size() > 0 else ""

func any_line(word: String) -> bool:
	for l in slice.lines:
		if str(l).contains(word): return true
	return false

func _process(_d: float) -> bool:
	f += 1
	if f % 10 == 0: print("FRAME ", f)
	if f == 8:
		slice = k.get_node("CookingSlice")
		hands = slice.hands
		(k.get_node("Player") as CharacterBody3D).set_physics_process(false)
		hands.set_physics_process(false)     # the test aims by hand
		cam = k.get_node("Player/Head/Camera3D") as Camera3D
		hake = k.get_node("Ingredients/Hake") as Ingredient
		garlic = k.get_node("Ingredients/Garlic") as Ingredient
		oil = k.get_node("Ingredients/OliveOil") as ToolItem
		check("scene built", hake != null and garlic != null and oil != null and slice.pan != null)
		check("hake came out of stock", is_equal_approx(float(slice.pantry.stock["hake_fresh"]), 1.0), "left %s" % slice.pantry.stock["hake_fresh"])
		look(Vector3(0.36, 1.45, -0.85), Vector3(0.3, 0.97, -1.45))
	if f == 40:
		shot("c01_board_raw")
		aim(oil, "tool"); hands.use()
		check("holding the oil", hands.held == oil)
		aim(slice.pan, "pan"); hands.use()
		check("oil poured", slice.pan.pan.medium == "oil" and hands.held == oil)
		aim(null, "surface", Vector3(-2.55, 0.925, -1.35)); hands.use()
		check("oil put down", hands.held == null)
		aim(slice.pan, "pan")
		for i in 4: hands.heat(1)
		check("medium-high by scrolling", slice.pan.pan.heat == 4)
		slice.advance(70.0)
		check("Hope notices the oil shimmer", any_line("shimmer"))
		aim(hake, "ingredient"); hands.use()
		check("picked up the hake", hands.held == hake)
		aim(null, ""); hands.alt()
		check("patted dry by right-click", hake.food.moisture < 0.8, "moisture %.2f" % hake.food.moisture)
		aim(slice.pan, "pan"); hands.use()
		check("hake in the pan", hake.in_pan == slice.pan)
		slice.advance(20.0)
		check("skin still stuck early", hake.food.stuck)
		look(Vector3(-1.75, 1.42, 0.62), Vector3(-2.1, 1.0, 0.41))
	if f == 75:
		shot("c02_pan_early")
		var t0: float = slice.kitchen_minutes
		var guard := 0
		slice.wait_blocked = false
		while not slice.wait_blocked and guard < 400:
			slice.advance(0.25 * slice.WAIT_SPEED, true)
			guard += 1
		check("waiting stops at the next event", slice.wait_blocked, "after %.1f kitchen min: %s" % [slice.kitchen_minutes - t0, last_line()])
		var stop_minutes: float = slice.kitchen_minutes
		while hake.food.stuck and slice.kitchen_minutes - stop_minutes < 5.0:
			slice.advance(1.0)
		check("skin released once crisp", not hake.food.stuck, "brown %.2f" % hake.food.brown)
		aim(hake, "ingredient"); hands.alt()
		check("turned by right-click without tearing", not hake.food.torn and hake.down == 1)
	if f == 105:
		shot("c03_pan_turned_crisp_skin_up")
		slice.advance(50.0)
		aim(hake, "ingredient"); hands.probe()
		check("probe gives a number", last_line().contains("°C"), last_line())
		aim(garlic, "ingredient"); hands.use(); aim(slice.pan, "pan"); hands.use()
		aim(slice.pan, "pan"); hands.heat(1)
		slice.advance(25.0)
		check("garlic browns or burns fast on high", garlic.food.brown > 0.3 or garlic.food.burnt > 0.05, "brown %.2f burnt %.2f" % [garlic.food.brown, garlic.food.burnt])
	if f == 135:
		shot("c04_garlic_in")
		aim(hake, "ingredient"); hands.use()
		aim(slice.plate, "plate"); hands.use()
		check("hake plated", hake.on_plate == slice.plate)
		aim(slice.plate, "bell"); hands.use()
		check("bell sent the plate", slice.plate.sent, last_line())
		look(Vector3(-1.75, 1.35, -0.55), Vector3(-2.3, 0.93, -1.0))
	if f == 165:
		shot("c05_plate_and_bell")
		slice._take_from_fridge("hake_fresh", 1.0, "hake portion")
		check("took the last hake", is_equal_approx(float(slice.pantry.stock["hake_fresh"]), 0.0))
		check("fridge says none left", not slice.fridge.can_take("hake_fresh", 1.0))
		var before: int = slice.food_root.get_child_count()
		slice._take_from_fridge("hake_fresh", 1.0, "hake portion")
		check("no hake appears from nowhere", slice.food_root.get_child_count() == before)
		var p2 := PlateStation.new(); k.add_child(p2); p2.position = Vector3(0, 0.927, -1.2)
		slice._take_from_fridge("chicken", 200.0, "chicken thighs")
		var ch: Ingredient = null
		for c in slice.food_root.get_children():
			if c is Ingredient and (c as Ingredient).key == "chicken": ch = c
		if ch: p2.add(ch)
		var r := p2.send()
		check("raw chicken refused", str(r.get("line", "")).contains("seventy-four"), str(r.get("line", "")))
		var bad := 0
		for c2 in checks:
			if not c2[1]: bad += 1
		print("COOK_TEST %d/%d passed" % [checks.size() - bad, checks.size()])
		return true
	return false
