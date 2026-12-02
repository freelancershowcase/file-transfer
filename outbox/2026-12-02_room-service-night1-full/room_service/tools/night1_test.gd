extends SceneTree
## Plays all of night one through the same calls the mouse makes, with screenshots.
## BRANCH=cook|leave chooses 309. godot --path . --script res://tools/night1_test.gd -- <out_dir>
var out := "/tmp/n1"
var k: Node3D
var n: Node
var hands: Interactor
var cam: Camera3D
var player: Node3D
var checks := []
var evs: Array[String] = []
var branch := "cook"

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 0: out = a[0]
	if OS.get_environment("BRANCH") != "": branch = OS.get_environment("BRANCH")
	DirAccess.make_dir_recursive_absolute(out)
	k = (load("res://scenes/night1.tscn") as PackedScene).instantiate()
	root.add_child(k)
	play()

func check(name: String, ok: bool, info := "") -> void:
	checks.append(ok)
	print(("PASS  " if ok else "FAIL  ") + name + ("  " + info if info != "" else ""))

func shot(nm: String) -> void:
	if OS.get_environment("NO_SHOTS") != "": return
	if OS.get_environment("HIDEP") != "":
		for ps in root.find_children("*", "CPUParticles3D", true, false): (ps as Node3D).visible = false
	for i in 6:
		await process_frame
	root.get_viewport().get_texture().get_image().save_png(out + "/" + nm + ".png")
	print("SHOT ", nm)
	if OS.get_environment("STOP") == nm: quit(0)

func look(from: Vector3, at: Vector3) -> void:
	cam.global_transform = Transform3D(Basis(), from).looking_at(at, Vector3.UP)

func aim(obj: Object, kind: String, point := Vector3.ZERO) -> void:
	hands.target = obj; hands.target_kind = kind; hands.target_point = point

func st(id: String) -> Station:
	return n.stations[id] as Station

func use_station(s: Station) -> void:
	aim(s, "station"); hands.use()

func until(cond: Callable, what: String, frames := 3000) -> bool:
	var limit := Time.get_ticks_msec() + frames * 10
	while Time.get_ticks_msec() < limit:
		if cond.call(): return true
		await process_frame
	check("reached: " + what, false)
	print("NIGHT1_TEST stopped at: ", what)
	quit(1)
	await create_timer(100.0).timeout
	return false

func cook_until(cond: Callable, what: String, limit := 900.0) -> bool:
	var t := 0.0
	while t < limit:
		if cond.call(): return true
		n.advance(2.0); t += 2.0
	check("cooked: " + what, false, "after %ds" % int(t))
	return false

func answer() -> void:
	await until(func() -> bool: return n.phone_ringing, "phone rings")
	use_station(st("phone"))

func pick_choice(i: int) -> void:
	await until(func() -> bool: return n.ui.choosing, "a choice")
	n.ui.pick(i)

func _all() -> Array:
	return root.find_children("*", "Node3D", true, false)

func ing(label: String) -> Ingredient:
	for c in _all():
		if c is Ingredient and (c as Ingredient).label == label and (c as Ingredient).on_plate == null and (c as Ingredient).in_pan == null:
			return c as Ingredient
	return null

func ings(label: String) -> Array:
	var r := []
	for c in _all():
		if c is Ingredient and (c as Ingredient).label == label and (c as Ingredient).on_plate == null and (c as Ingredient).in_pan == null:
			r.append(c)
	return r

func tool(kind: String) -> ToolItem:
	for c in _all():
		if c is ToolItem and (c as ToolItem).kind == kind: return c as ToolItem
	return null

func into(i: Ingredient, where: Object, kind: String) -> void:
	aim(i, "ingredient"); hands.use()
	aim(where, kind); hands.use()

func with_tool(kind: String, where: Object, wkind: String) -> void:
	var t := tool(kind)
	aim(t, "tool"); hands.use()
	aim(where, wkind); hands.use()
	aim(null, "surface", t.global_position if t.get_parent() != null else Vector3(-2.3, 0.925, -1.7)); hands.use()
	if hands.held == t:
		aim(null, "surface", Vector3(-2.0, 0.925, -1.75)); hands.use()

func to_lift(plates: Array, landing: String) -> void:
	var lift: LiftStation = n.lift
	if not lift.is_open: use_station(lift.hatch)
	for p in plates:
		aim(p, "plate"); hands.use()
		use_station(lift.hatch)
	for b in lift.buttons:
		if b.id == "lift_button_" + landing: use_station(b)
	use_station(lift.hatch)

func wash_returns(count: int) -> void:
	var lift: LiftStation = n.lift
	for i in count:
		await until(func() -> bool: return lift._returned() != null and not lift.away, "a return in the lift")
		if not lift.is_open: use_station(lift.hatch)
		use_station(lift.hatch)
		check("took a return out", hands.held is PlateStation)
		for f in 4:
			await process_frame
		use_station(st("sink"))
		for f in 3:
			await process_frame

func play() -> void:
	await until(func() -> bool: return k.get_node_or_null("Night1") != null and k.get_node("Night1").ready_done, "night built")
	n = k.get_node("Night1")
	n.fired.connect(func(e: String) -> void: evs.append(e))
	n.line_time = 0.02
	hands = n.hands
	cam = k.get_node("Player/Head/Camera3D") as Camera3D
	player = k.get_node("Player") as Node3D
	(player as CharacterBody3D).set_physics_process(false)
	hands.set_physics_process(false)
	check("stock: two hake portions", is_equal_approx(float(n.pantry.stock["hake_fresh"]), 2.0))
	# S01 locker
	look(Vector3(-1.5, 1.6, -2.2), Vector3(-1.85, 1.3, -3.1))
	use_station(st("locker"))
	await shot("n01_locker_open")
	use_station(n.locker_items["jar"])
	use_station(n.locker_items["watch"])
	check("watch on", n.watch_on)
	use_station(st("locker"))
	await until(func() -> bool: return "locker_closed" in evs, "locker closed")
	# S02 guests, Dani, the lift demo
	use_station(st("guests"))
	await until(func() -> bool: return n.phase == "demo", "lift demo")
	look(Vector3(1.0, 1.55, -2.2), Vector3(1.2, 1.2, -3.6))
	var tray: PlateStation = n.plates_now[0]
	to_lift([tray], "2")
	check("demo tray went up", "demo_sent" in evs)
	await until(func() -> bool: return n.lift._returned() != null and not n.lift.away, "demo tray back")
	use_station(n.lift.hatch); use_station(n.lift.hatch)
	aim(null, "surface", Vector3(1.6, 0.927, -3.1)); hands.use()
	await until(func() -> bool: return "demo_back" in evs, "demo done")
	# S03 Room 204
	await answer()
	await pick_choice(0)
	check("asked about 204", n.flags["asked_204"])
	await until(func() -> bool: return n.phase == "204", "204 cooking")
	check("hake taken from stock", is_equal_approx(float(n.pantry.stock["hake_fresh"]), 0.0))
	look(Vector3(-2.05, 1.5, 1.1), Vector3(-2.1, 0.99, 0.41))
	await shot("n02_rail_and_mise")
	# S04 hake for two
	with_tool("oil", n.pan, "pan")
	aim(n.pan, "pan")
	for i in 4: hands.heat(1)
	n.advance(70.0)
	var h1 := ing("hake"); var h2 := ing("second hake")
	for h in [h1, h2]:
		aim(h, "ingredient"); hands.use(); aim(null, ""); hands.alt(); aim(n.pan, "pan"); hands.use()
	check("both hake in the pan", h1.in_pan == n.pan and h2.in_pan == n.pan)
	await cook_until(func() -> bool: return not h1.food.stuck and not h2.food.stuck, "skins release")
	for h in [h1, h2]:
		aim(h, "ingredient"); hands.flip()
	check("turned without tearing", not h1.food.torn and not h2.food.torn)
	for p in ings("boiled potato"):
		into(p, n.pan, "pan")
	await cook_until(func() -> bool: return h1.food.core_c >= 55.0 and h2.food.core_c >= 55.0, "fish just set")
	await shot("n03_two_hake")
	var plates: Array = n.plates_now.duplicate()
	use_station(st("warmer"))
	check("plates warm", (plates[0] as PlateStation).warm and (plates[1] as PlateStation).warm)
	var pots: Array = []
	for c in n.pan.contents:
		if c.key == "potato": pots.append(c)
	for i in 2:
		into(h1 if i == 0 else h2, plates[i], "plate")
		into(pots[i], plates[i], "plate")
		into(ing("lemon wedge"), plates[i], "plate")
		with_tool("sauce", plates[i], "plate")
	check("two plates dressed", (plates[0] as PlateStation).sauce and (plates[1] as PlateStation).items.size() == 3)
	look(Vector3(-2.0, 1.45, -0.75), Vector3(-2.35, 0.93, -1.3))
	await shot("n04_plates_204")
	to_lift(plates, "3")
	check("wrong landing refused", not ("sent_2" in evs))
	use_station(n.lift.buttons[1]); use_station(n.lift.hatch)
	await until(func() -> bool: return "sent_2" in evs, "204 sent")
	# S05 Room 311
	await answer()
	await until(func() -> bool: return n.phase == "311", "311 cooking")
	var club: PlateStation = n.plates_now[n.plates_now.size() - 1]
	var breads: Array = []
	breads = ings("bread")
	for b in breads:
		into(b, n.pan, "pan")
	await cook_until(func() -> bool: return breads[0].food.brown > 0.45, "toast")
	for b in breads:
		aim(b, "ingredient"); hands.use()
		aim(null, "surface", Vector3(-2.05, 0.925, -1.45)); hands.use()
	var bacon := ings("bacon")
	var egg := ing("egg")
	for b in bacon:
		into(b, n.pan, "pan")
	into(egg, n.pan, "pan")
	await cook_until(func() -> bool: return bacon[0].food.brown > 0.5 and egg.set_amount() > 0.9, "bacon and egg")
	var order := [breads[0], ing("cooked chicken"), ing("lettuce"), breads[1], bacon[0], bacon[1], egg, ing("tomato"), breads[2]]
	for o in order:
		into(o, club, "plate")
	check("club stacked", club.items.size() == 9)
	with_tool("knife", club, "plate")
	check("cut in quarters", club.cut and club.quarters.size() == 4)
	with_tool("crisps", club, "plate")
	look(Vector3(-1.95, 1.3, -0.95), Vector3(-2.3, 0.97, -1.28))
	await shot("n05_club_quarters")
	to_lift([club], "3")
	await until(func() -> bool: return "sent_3" in evs, "311 sent")
	# S06 Room 118
	await answer()
	await until(func() -> bool: return n.phase == "118", "118 cooking")
	var bowl: PlateStation = n.plates_now[n.plates_now.size() - 1]
	with_tool("oil", n.pot, "pan")
	aim(n.pot, "pan")
	for i in 3: hands.heat(1)
	n.advance(60.0)
	into(ing("onion"), n.pot, "pan")
	await cook_until(func() -> bool: return n.pot.contents[0].food.core_c > 80.0, "onion soft")
	for nm in ["carrot", "potato", "lentils"]:
		into(ing(nm), n.pot, "pan")
	with_tool("stock", n.pot, "pan")
	check("stock in the pot", n.pot.pan.liquid())
	var potato: Ingredient = null
	for c in n.pot.contents:
		if c.key == "potato": potato = c
	await cook_until(func() -> bool: return potato.food.core_c >= 88.0, "potato yields", 2400.0)
	look(Vector3(-2.2, 1.45, 0.25), Vector3(-2.62, 1.05, -0.15))
	await shot("n06_lentil_pot")
	aim(bowl, "plate"); hands.use()
	aim(n.pot, "pan"); hands.use()
	check("ladled into the bowl", bowl.items.size() == 4)
	await pick_choice(0)
	check("second bread slice", n.flags["bread_extra"])
	aim(null, "surface", Vector3(-2.3, 0.925, -1.28)); hands.use()
	with_tool("cumin", bowl, "plate")
	with_tool("oil", bowl, "plate")
	look(Vector3(-2.0, 1.3, -0.95), Vector3(-2.3, 0.95, -1.28))
	await shot("n07_lentil_bowl")
	to_lift([bowl], "1")
	await until(func() -> bool: return "sent_1" in evs, "118 sent")
	# S07 returns
	look(Vector3(1.15, 1.55, -2.6), Vector3(1.15, 1.2, -3.9))
	await until(func() -> bool: return n.phase == "returns", "returns")
	await until(func() -> bool: return n.lift._returned() != null and not n.lift.away, "204 returns")
	use_station(n.lift.hatch)
	await shot("n08_returns_204")
	await wash_returns(2)
	await until(func() -> bool: return n.lift._returned() != null and not n.lift.away, "311 return")
	await shot("n09_return_311")
	await wash_returns(1)
	check("looked at 311's quarter", n.flags["inspected_311"])
	await wash_returns(1)
	# S08 two o'clock
	await until(func() -> bool: return not n.dani.visible and n.kitchen_minutes >= 180.0, "Dani gone")
	player.global_position = Vector3(1.6, 0.05, 1.5)
	look(Vector3(1.6, 1.6, 1.5), Vector3(2.2, 1.2, 1.0))
	# S09 extension 309
	await answer()
	await until(func() -> bool: return n.phase == "309" and st("decide").active, "309 ticket")
	use_station(st("guests"))
	use_station(st("plan"))
	look(Vector3(1.2, 1.5, 2.95), Vector3(1.2, 1.45, 3.6))
	await shot("n10_third_floor_plan")
	use_station(st("decide"))
	await pick_choice(0 if branch == "cook" else 1)
	if branch == "cook":
		var beaten := ing("beaten eggs")
		for c in n.pan.contents.duplicate():
			n.pan.remove(c)
		aim(n.pan, "pan"); hands.heat(-1)
		into(beaten, n.pan, "pan")
		check("poured flat", beaten.has_meta("omelette"))
		await cook_until(func() -> bool: return beaten.set_amount() > 0.6, "omelette sets")
		aim(beaten, "ingredient"); hands.flip()
		check("folded", beaten.has_meta("folded"))
		look(Vector3(-2.05, 1.4, 0.95), Vector3(-2.1, 0.99, 0.41))
		await shot("n11_omelette")
		var op: PlateStation = n.plates_now[n.plates_now.size() - 1]
		into(beaten, op, "plate")
		to_lift([op], "3E")
		await until(func() -> bool: return "sent_3E" in evs, "309 sent")
		look(Vector3(1.15, 1.55, -2.6), Vector3(1.15, 1.2, -3.9))
		await until(func() -> bool: return n.lift._returned() != null and not n.lift.away, "309 plate back", 6000)
		use_station(n.lift.hatch)
		await shot("n12_empty_plate_309")
		use_station(n.lift.hatch)
		use_station(st("sink"))
	# S11, S12
	await pick_choice(0)
	await until(func() -> bool: return st("spoon").active, "closing")
	use_station(st("spoon")); use_station(st("wipe"))
	await until(func() -> bool: return st("bin").active, "05:55")
	use_station(st("bin"))
	await until(func() -> bool: return st("door").active, "06:00")
	use_station(st("door"))
	await until(func() -> bool: return "night_end" in evs, "night ends", 6000)
	await shot("n13_end")
	check("service309_1 matches the choice", n.flags["service309_1"] == (branch == "cook"))
	check("saved", FileAccess.file_exists("user://night1.json"))
	var passed := checks.count(true)
	print("NIGHT1_TEST %d/%d passed (%s)" % [passed, checks.size(), branch])
	quit(0 if passed == checks.size() else 1)
