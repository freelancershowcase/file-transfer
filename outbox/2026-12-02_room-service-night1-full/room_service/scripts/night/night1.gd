extends "res://scripts/cooking/cooking_slice.gd"
## Night one, "The second plate". Wednesday 23 September 2026, 23:00 to Thursday 06:00.
## Follows 01_night_one (script edition 2) scene by scene. The night teaches the work before it disturbs it:
## listen, cook, send, read what comes back. The first mystery decision is whether to feed a caller whose
## room is not on the guest list. Saves bread_extra, inspected_311 and service309_1.

signal fired(ev: String)
signal line_done(id: int)

const PREP_Y := 0.976               # cutting board top
const WORK_Y := 0.925               # steel worktop beside the range
const PASS := Vector3(2.3, 1.0, 1.5)

var ui: StoryUI
var lift: LiftStation
var pot: PotStation
var dani: Node3D
var kitchen: Node3D
var flags := {"bread_extra": false, "inspected_311": false, "service309_1": false, "asked_204": false}
var line_time := 1.0                # the test sets this near zero
var phase := ""
var happened := {}
var stations := {}
var tickets: Array[Node3D] = []
var sent := {}                      # landing -> plates that went up
var plates_now: Array[PlateStation] = []
var phone_ringing := false
var _ring_t := 0.0
var lamp_mat: StandardMaterial3D
var lamp_blink := false
var _blink_t := 0.0
var locker_door: Node3D
var locker_open := false
var locker_items := {}
var watch_on := false
var jar_seen := false
var washed := 0
var _queue: Array = []
var _speaking := false
var _next_id := 0
var ticket_309: Node3D

func _setup() -> void:
	kitchen = get_parent()
	pantry = Pantry.new()
	pan = PanStation.new(); pan.name = "FryingPan"
	kitchen.add_child(pan); pan.position = Vector3(-2.1, 0.995, 0.41)
	pot = PotStation.new(); pot.name = "Saucepan"
	kitchen.add_child(pot); pot.position = Vector3(-2.62, 0.995, -0.15)
	fridge = FridgeStation.new(); fridge.name = "Fridge"; fridge.pantry = pantry
	kitchen.add_child(fridge); fridge.position = Vector3(2.15, 0.0, 3.12)
	food_root = Node3D.new(); food_root.name = "Ingredients"; kitchen.add_child(food_root)
	ToolItem.spawn(food_root, S + "oil__bottle.glb", "bottle", Vector3(-2.62, WORK_Y, -1.75), 0.0, "oil", "olive oil")
	ToolItem.spawn(food_root, S + "salt__cellar.glb", "cellar", Vector3(-2.45, WORK_Y, -1.78), 0.0, "salt", "salt")
	ToolItem.spawn(food_root, S + "butter__block_open.glb", "block_open", Vector3(-2.28, WORK_Y, -1.76), 0.0, "butter", "butter")
	dani = (load("res://assets/characters/dani_game.glb") as PackedScene).instantiate()
	dani.name = "Dani"
	dani.position = Vector3(1.55, 0.0, -2.45); dani.rotation_degrees.y = -20.0
	kitchen.add_child(dani)
	play_loop(dani, "Dani_idle")
	var cam := kitchen.get_node_or_null("Player/Head/Camera3D") as Camera3D
	if cam:
		hands = Interactor.new(); hands.name = "Hands"
		cam.add_child(hands)
		hands.said.connect(_say)
		hands.fridge_opened.connect(_open_fridge)
		hands.acted.connect(_on_acted)
	var player := kitchen.get_node_or_null("Player") as Node3D
	if player:
		player.position = Vector3(-0.65, 0.05, -3.05); player.rotation_degrees.y = 180.0
	_build_hud()
	hud_ticket.visible = false
	hud_lines.visible = false
	ui = StoryUI.new(); ui.name = "StoryUI"; add_child(ui)
	lift = LiftStation.new(); lift.name = "Lift"; kitchen.add_child(lift)
	lift.setup(kitchen)
	lift.check_fn = _check_send
	lift.sent.connect(_on_lift_sent)
	lift.took_back.connect(_on_took_back)
	lift.refused.connect(func(l: String) -> void: _say(l))
	_build_stations()
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka:
		ka.music("n01_work_loop")
		ka.bed("room", "kitchen_fluorescent_hum")
		ka.bed("fridge", "refrigerator_compressor", fridge.global_position + Vector3(0, 1.2, 0))
	ready_done = true
	run()

# ---------------------------------------------------------------- the night

func run() -> void:
	await s01_locker()
	await s02_before_the_calls()
	await s03_room_204()
	await s04_hake_for_two()
	await s05_room_311()
	await s06_room_118()
	await s07_returns()
	await s08_two_oclock()
	var cook := await s09_extension_309()
	await s10_omelette(cook)
	await s11_voice_note()
	await s12_closing()

func s01_locker() -> void:
	at(0.0)
	sfx("fluorescent_starter_double_click", Vector3(0, 2.8, 0))
	await sec(1.2)
	sfx("ferry_reverse_horn", Vector3(-0.65, 1.7, -4.5))
	ui.set_task("Your locker")
	await wait("locker_closed")
	ui.set_task("Check tonight's guests.")

func s02_before_the_calls() -> void:
	await wait("guests_read")
	ui.set_task("")
	await say("Dani", "Three rooms. We could finish early and pretend the hotel ate them.")
	await say("Hope", "It would ask me to wash up.")
	await say("Dani", "Jefa. Please. My suit is listening.")
	sfx("service_key_off_hook", Vector3(0.9, 1.5, 3.7))
	await say("Dani", "I carry trays until two. After that, they're yours.")
	await say("Hope", "At two you become a married man?")
	await say("Dani", "Saturday. Until then I become a man asleep on a bus.")
	# the lift, shown once with an empty tray
	phase = "demo"
	var tray := _new_plate("tray", Vector3(1.2, 0.927, -3.1))
	ui.set_task("The food lift: raise the shutter, tray in, press a landing, lower the shutter.")
	await wait("demo_sent")
	await sec(2.5)
	lift.arrive([tray])
	await wait("demo_back")
	ui.set_task("")
	phase = ""

func s03_room_204() -> void:
	at(10.0)
	await answer_phone()
	await say("Hope", "Kitchen. Hope speaking.")
	await say("204", "Two dinners, please. Whatever you recommend.")
	await say("Hope", "Hake. Potatoes. Parsley sauce.")
	await say("204", "That will do. Warm plates, not hot.")
	await say("Hope", "Two people?")
	await say("204", "Two plates.")
	await say("Hope", "Name on the room?")
	await say("204", "Inés Ferrer.")
	hang_up()
	print_ticket("204", "2  hake, potatoes, parsley\nwarm plates, not hot")
	await say("Dani", "The lady in 204 has a gift wrapped better than my whole wedding.")
	await say("Hope", "Then marry the gift.")
	await say("Dani", "She asked for a room facing the beach. We gave her the car park.")
	var c := await choose(["Ask about the guest", "Return to cooking"])
	if c == 0:
		flags["asked_204"] = true
		await say("Dani", "She's been downstairs twice. Asked where people get married on the beach.")
		await say("Hope", "Perhaps she likes a view of other people's expenses.")

func s04_hake_for_two() -> void:
	phase = "204"
	# Hope takes two plates from the stack; the mise en place comes out of stock
	_new_plate("plate", Vector3(-2.18, WORK_Y, -1.28))
	_new_plate("plate", Vector3(-2.5, WORK_Y, -1.28))
	_from_stock("hake_fresh", 1.0, S + "hake_fresh__raw.glb", "raw", Vector3(0.2, PREP_Y, -1.52), 8.0, "hake", "whole", 180.0)
	_from_stock("hake_fresh", 1.0, S + "hake_fresh__raw.glb", "raw", Vector3(0.46, PREP_Y, -1.5), -6.0, "second hake", "whole", 180.0)
	for i in 2:
		var p := _from_stock("potato", 2.0, S + "potato__boiled_halves.glb", "boiled_halves", Vector3(0.1 + 0.15 * i, PREP_Y, -1.3), 20.0 * i, "boiled potato", "halved", 140.0)
		if p:
			p.food.precooked = true
			p.food.core_c = 18.0
		_from_stock("lemon", 0.25, S + "lemon_cuts__wedge.glb", "wedge", Vector3(0.46 + 0.08 * i, PREP_Y, -1.28), 30.0 * i, "lemon wedge", "whole", 12.0)
	ToolItem.simple(food_root, "bowl_sauce", Vector3(0.82, 0.927, -1.32), 0.0, "sauce", "parsley sauce")
	(stations["warmer"] as Station).set_enabled(true)
	ui.set_ticket("204   2  hake, potatoes, parsley\nwarm plates, not hot", true)
	await wait("sent_2")
	ui.set_ticket("")
	await _dani_carries()

func s05_room_311() -> void:
	await sec(2.0)
	at(55.0)
	await answer_phone()
	await say("311", "Club sandwich, please. Proper one. All the floors.")
	await say("Hope", "Chicken, bacon, egg?")
	await say("311", "Lovely. And whatever the little crisps are called here.")
	await say("Hope", "Crisps.")
	await say("311", "Good. Settling in already.")
	sfx("telephone_old_line_crackle", PASS)   # his laugh runs on a fraction after she stops
	hang_up()
	print_ticket("311", "club sandwich, all the floors\nchicken, bacon, egg  crisps")
	phase = "311"
	var plate := _new_plate("plate", Vector3(-2.3, WORK_Y, -1.28))
	plate.stack = true
	for i in 3:
		_from_stock("bread", 1.0, S + "bread__slice.glb", "slice", Vector3(0.08 + 0.15 * i, PREP_Y, -1.32), 0.0, "bread", "whole", 40.0)
	var ch := _from_stock("chicken", 80.0, S + "chicken__sliced_cooked.glb", "sliced_cooked", Vector3(0.12, PREP_Y, -1.55), 0.0, "cooked chicken", "sliced", 80.0)
	if ch: ch.food.precooked = true
	for i in 2:
		_from_stock("bacon", 1.0, S + "bacon__raw.glb", "raw", Vector3(0.32 + 0.1 * i, PREP_Y, -1.56), 90.0, "bacon", "whole", 30.0)
	var egg := _from_stock("egg", 1.0, S + "egg__whole.glb", "whole", Vector3(0.53, PREP_Y, -1.42), 0.0, "egg", "whole", 55.0)
	if egg: egg.set_meta("pour_as", [S + "egg__raw_open.glb", "raw_open", false])
	_from_stock("lettuce", 0.05, S + "lettuce__leaf.glb", "leaf", Vector3(0.78, 0.927, -1.62), 0.0, "lettuce", "whole", 15.0)
	_from_stock("tomato", 0.5, S + "tomato__slices.glb", "slices", Vector3(0.8, 0.927, -1.42), 0.0, "tomato", "sliced", 50.0)
	ToolItem.simple(food_root, "knife", Vector3(0.78, 0.927, -1.18), 90.0, "knife", "knife")
	ToolItem.simple(food_root, "bowl_crisps", Vector3(-2.0, WORK_Y, -1.7), 0.0, "crisps", "crisps")
	ui.set_ticket("311   club sandwich, all the floors\nchicken, bacon, egg  crisps", true)
	await wait("sent_3")
	ui.set_ticket("")
	await _dani_carries()

func s06_room_118() -> void:
	await sec(2.0)
	at(95.0)
	await answer_phone()
	await say("118", "Is there anything warm? No pork, please.")
	await say("Hope", "Lentils. No meat at all.")
	await say("118", "That would be very good.")
	await say("Hope", "Bread?")
	await say("118", "If it comes with it.")
	hang_up()
	print_ticket("118", "lentils\nNO PORK")
	phase = "118"
	_new_plate("bowl", Vector3(-2.3, WORK_Y, -1.28))
	_from_stock("onion", 0.5, S + "onion_cuts__diced.glb", "diced", Vector3(0.1, PREP_Y, -1.32), 0.0, "onion", "diced", 70.0)
	_from_stock("carrot", 1.0, S + "carrot__diced.glb", "diced", Vector3(0.25, PREP_Y, -1.32), 0.0, "carrot", "diced", 60.0)
	_from_stock("potato", 1.0, S + "potato__diced.glb", "diced", Vector3(0.4, PREP_Y, -1.32), 0.0, "potato", "diced", 120.0)
	var lent := _from_stock("lentils", 250.0, S + "lentils__cooked_mound.glb", "cooked_mound", Vector3(0.22, PREP_Y, -1.55), 0.0, "lentils", "whole", 250.0)
	if lent:
		lent.food.precooked = true
		lent.food.tender = 1.0
	ToolItem.spawn(food_root, S + "stocks__veg_jug.glb", "veg_jug", Vector3(-2.02, WORK_Y, -1.6), 0.0, "stock", "vegetable stock")
	ToolItem.spawn(food_root, S + "spices__cumin_jar.glb", "cumin_jar", Vector3(0.82, 0.927, -1.62), 0.0, "cumin", "cumin")
	ui.set_ticket("118   lentils\nNO PORK", true)
	await wait("ladled")
	var c := await choose(["Add a second bread slice", "Send the standard serving"])
	flags["bread_extra"] = c == 0
	_bread_on_saucer(2 if c == 0 else 1)
	await say("Hope", "It comes with it.")
	await wait("sent_1")
	ui.set_ticket("")
	await _dani_carries()

func s07_returns() -> void:
	phase = "returns"
	await sec(3.0)
	at(130.0)
	ui.set_task("Clear the returns.")
	var two: Array = sent.get("2", [])
	if two.size() >= 2:
		(two[0] as PlateStation).clear_food()          # scraped clean, lemon squeezed
		(two[0] as PlateStation).set_meta("story", "clean_204")
		(two[1] as PlateStation).set_meta("story", "whole_204")  # the second fish untouched
	await _send_down(two)
	var three: Array = sent.get("3", [])
	for p in three:
		var pl := p as PlateStation
		pl.set_meta("story", "club_311")
		if pl.quarters.size() == 4:
			# three quarters stand untouched; the fourth lies on its side with two bites gone
			var q := pl.quarters[0]
			q.basis = Basis(Vector3.RIGHT, 0.0)
			q.scale = Vector3(0.82, 0.82, 0.82)
			q.position = Vector3(-0.02, 0.024, -0.05)
	await _send_down(three)
	var one: Array = sent.get("1", [])
	for p in one:
		var pl := p as PlateStation
		pl.set_meta("story", "washed_118")
		pl.clear_food()
		_folded_paper(pl)
	await _send_down(one)
	ui.set_task("")

func s08_two_oclock() -> void:
	at(180.0)
	await say("Dani", "If a ghost calls, tell it breakfast stopped on Sunday.")
	await say("Hope", "You tell it. You're reception.")
	await say("Dani", "Not after two.")
	sfx("port_gate_latch", Vector3(-0.65, 1.1, -3.7))
	sfx("port_under_window", Vector3(-0.65, 1.7, -4.2))
	dani.visible = false
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.music("n01_after_hours_loop")
	(stations["glass"] as Station).set_enabled(true)
	(stations["rail"] as Station).set_enabled(true)
	await sec(4.0)
	ui.set_task("")
	# the next event waits until Hope is back at the pass
	while hands.cam and hands.cam.global_position.distance_to(PASS) > 1.6 and not happened.has("at_pass"):
		await get_tree().process_frame
	at(250.0)

func s09_extension_309() -> bool:
	sfx("ticket_printer", PASS + Vector3(0.2, 0, 0.8))
	ticket_309 = print_ticket("309", "03:10\n\n")
	await sec(1.0)
	lamp_blink = true
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.music("n01_after_hours_motif")
	await answer_phone()
	lamp_blink = false
	if ka: ka.bed("line", "telephone_old_line_crackle", PASS, 0.5)
	await say("309", "Menú cuatro. Sin sal.")
	await say("Hope", "We don't use numbers. What would you like?")
	await say("309", "Tortilla francesa.")
	await say("Hope", "One omelette. No salt.")
	if ka: ka.set_level("line", 0.0)
	hang_up()
	_ticket_text(ticket_309, "309", "03:10\n1  omelette\nno salt")
	phase = "309"
	(stations["guests"] as Station).hint = "Click  read the guest list again"
	(stations["plan"] as Station).set_enabled(true)
	(stations["decide"] as Station).set_enabled(true)
	ui.set_task("")
	await wait("decide_309")
	var c := await choose(["Cook for 309, using the east landing", "Leave the order unserved; the wing is closed"])
	return c == 0

func s10_omelette(cook: bool) -> void:
	if cook:
		ui.set_ticket("309   1  omelette, no salt", true)
		_new_plate("plate", Vector3(-2.3, WORK_Y, -1.28))
		var e := _from_stock("egg", 2.0, S + "egg__beaten_bowl.glb", "beaten_bowl", Vector3(-2.05, WORK_Y, -1.6), 0.0, "beaten eggs", "beaten", 110.0)
		if e: e.set_meta("pour_as", [S + "egg__omelette_french.glb", "omelette_french"])
		sfx("crack_two_eggs", Vector3(-2.05, 1.0, -1.6))
		await wait("folded")
		await say("Hope", "Someone still has a telephone.")
		await wait("sent_3E")
		ui.set_ticket("")
		flags["service309_1"] = true
		# twenty story minutes pass through a wash-and-count, not a real twenty-minute wait
		await ui.fade_to(1.0, 0.8)
		sfx("sink_running", Vector3(-2.45, 1.0, 1.3))
		at(kitchen_minutes + 20.0)
		await sec(1.5)
		await ui.fade_to(0.0, 0.8)
		var back: Array = sent.get("3E", [])
		for p in back:
			var pl := p as PlateStation
			pl.clear_food()
			pl.set_meta("story", "empty_309")
			_knife_across(pl)
		lift.arrive(back)
		await wait("taken_309")
	else:
		# the ticket is clipped at the far end of the rail; the lift stays down
		if ticket_309:
			var t := create_tween(); t.tween_property(ticket_309, "position:z", 2.62, 0.4)
		sfx("ticket_on_rail", PASS)
		await say("Hope", "Reception in the morning.")
		await sec(1.0)
		sfx("spoon_taps_china_above_shaft", Vector3(1.15, 2.6, -3.95))
		flags["service309_1"] = false
	(stations["decide"] as Station).set_enabled(false)

func s11_voice_note() -> void:
	at(300.0)
	await sec(1.0)
	hands.enabled = false
	ui.set_task("Mercy")
	await say("Hope to Mercy", "They are closing on Wednesday. I keep telling you as if you might change your booking.")
	var c := await choose(["Remember the food", "Describe the kitchen", "Finish the note"])
	hands.enabled = false
	if c == 0:
		await say("Hope to Mercy", "You blew on pepper soup as if it had insulted you.")
	elif c == 1:
		await say("Hope to Mercy", "The lift is louder without anyone talking over it.")
	await say("Hope to Mercy", "I bought the pepper soup spice. It is still in my locker. Still shut.")
	sfx("message_sent_one_tick", null)
	ui.set_task("Sent. One grey tick.")
	await sec(2.5)
	ui.set_task("")
	hands.enabled = true

func s12_closing() -> void:
	(stations["spoon"] as Station).set_enabled(true)
	(stations["wipe"] as Station).set_enabled(true)
	await wait("spooned")
	await wait("wiped")
	at(415.0)
	sfx("port_first_light", Vector3(-0.65, 1.7, -4.2))
	(stations["bin"] as Station).set_enabled(true)
	await wait("bin_emptied")
	at(420.0)
	sfx("ferry_reverse_horn", Vector3(-0.65, 1.7, -4.5))
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.music("n01_served_ending" if flags["service309_1"] else "n01_unserved_ending")
	(stations["door"] as Station).set_enabled(true)
	await wait("left")
	_save()
	await ui.fade_to(1.0, 2.0)
	ui.show_card("Night one")
	fire("night_end")

# ---------------------------------------------------------------- stations

func _build_stations() -> void:
	# locker by the port door
	locker_door = kitchen.find_child("Locker full door", true, false) as Node3D
	var locker := Station.make(kitchen, "locker", Vector3(-1.85, 1.1, -2.98), Vector3(0.7, 1.6, 0.08))
	locker.prompt_fn = func(_h: Node) -> String:
		if not locker_open: return "Click  open your locker"
		return "Click  close the locker" if watch_on else ""
	locker.act_fn = _locker_act
	stations["locker"] = locker
	_locker_contents()
	# guest list on the pass
	var guests := Station.make(kitchen, "guests", Vector3(2.39, 0.98, 0.47), Vector3(0.22, 0.06, 0.3), "Click  check tonight's guests")
	guests.act_fn = func(_h: Node) -> void:
		if phase == "309" or happened.has("checked_309"):
			happened["checked_309"] = true
			_say("118, 204, 311. No 309.")
		else:
			_say("118, 204, 311. The lines below are empty.")
			fire("guests_read")
	stations["guests"] = guests
	# telephone on the pass and the old switchboard lamp
	var phone := Station.make(kitchen, "phone", Vector3(2.5, 1.0, 1.85), Vector3(0.34, 0.22, 0.4))
	phone.prompt_fn = func(_h: Node) -> String:
		if phone_ringing: return "Click  answer"
		if phase == "309" and not happened.has("called_309"): return "Click  call 309 back"
		return ""
	phone.act_fn = func(_h: Node) -> void:
		if phone_ringing:
			phone_ringing = false
			sfx("telephone_pickup", PASS)
			fire("phone_answered")
		elif phase == "309" and not happened.has("called_309"):
			happened["called_309"] = true
			_call_back_309()
	stations["phone"] = phone
	lamp_mat = StandardMaterial3D.new(); lamp_mat.albedo_color = Color(0.3, 0.05, 0.03)
	lamp_mat.emission_enabled = true; lamp_mat.emission = Color(0.9, 0.12, 0.06); lamp_mat.emission_energy_multiplier = 0.0
	var lamp := MeshInstance3D.new(); var ls := SphereMesh.new(); ls.radius = 0.012; ls.height = 0.024
	lamp.mesh = ls; lamp.material_override = lamp_mat; kitchen.add_child(lamp); lamp.global_position = Vector3(2.66, 1.06, 1.62)
	# plate warmer switch on the wall above the range worktop
	var warmer := Station.make(kitchen, "warmer", Vector3(-2.8, 1.2, -1.45), Vector3(0.06, 0.14, 0.12))
	warmer.prompt_fn = func(_h: Node) -> String: return "Click  switch on the plate warmer"
	warmer.act_fn = func(_h: Node) -> void:
		var n := 0
		for p in plates_now:
			if p.kind == "plate" and not p.warm and p.global_position.distance_to(Vector3(-2.35, WORK_Y, -1.4)) < 0.7:
				p.warm = true; n += 1
		sfx("kettle_click_off", Vector3(-2.8, 1.2, -1.45))
		if n >= 2 and phase == "204": _say("Two plates. Warm.")
		elif n > 0: _say("Warm plates.")
		fire("warmed")
	_switch_box(Vector3(-2.82, 1.2, -1.45))
	warmer.set_enabled(false)
	stations["warmer"] = warmer
	# the kitchen's own sink, between the two tap levers on the left wall
	var sink := Station.make(kitchen, "sink", Vector3(-2.45, 0.93, 1.3), Vector3(0.55, 0.16, 0.6))
	sink.prompt_fn = func(h: Node) -> String:
		var held: Node3D = h.get("held")
		if held is PlateStation and (held as PlateStation).returned: return "Click  scrape and wash"
		return ""
	sink.act_fn = _wash
	stations["sink"] = sink
	# the third-floor plan and Dani's suit by the hotel door
	_plan_board(Vector3(1.2, 1.45, 3.6))
	var plan := Station.make(kitchen, "plan", Vector3(1.2, 1.45, 3.58), Vector3(0.42, 0.32, 0.05), "Click  look at the third-floor plan")
	plan.act_fn = func(_h: Node) -> void:
		_say("East wing, behind a fire door off 311's corridor. A red line, 1994.")
		happened["plan_seen"] = true
	plan.set_enabled(false)
	stations["plan"] = plan
	_suit_bag(Vector3(0.52, 1.32, 3.58))
	# 309's ticket decides 309
	var decide := Station.make(kitchen, "decide", Vector3(2.13, 1.3, 0.3), Vector3(0.05, 0.16, 0.12), "Click  decide about 309")
	decide.act_fn = func(_h: Node) -> void: fire("decide_309")
	decide.set_enabled(false)
	stations["decide"] = decide
	# small jobs after two
	var glass := Station.make(kitchen, "glass", Vector3(-0.65, 1.67, -3.64), Vector3(0.9, 1.0, 0.06), "Click  look out at the port")
	glass.act_fn = func(_h: Node) -> void:
		sfx("port_under_window", Vector3(-0.65, 1.7, -4.2))
		_say("Ferry lights on the black water. Nobody on the quay.")
	glass.set_enabled(false)
	stations["glass"] = glass
	var rail := Station.make(kitchen, "rail", Vector3(2.15, 1.32, 1.38), Vector3(0.06, 0.2, 2.6), "Click  tidy the rail")
	rail.act_fn = func(_h: Node) -> void:
		sfx("ticket_on_rail", PASS)
		_tidy_rail()
	rail.set_enabled(false)
	stations["rail"] = rail
	# closing
	var spoon := Station.make(kitchen, "spoon", pot.global_position + Vector3(0, 0.1, 0), Vector3(0.24, 0.16, 0.24), "Click  a spoonful of lentils")
	spoon.act_fn = func(_h: Node) -> void:
		sfx("taste_with_spoon", pot.global_position); sfx("pot_lid_seat", pot.global_position)
		spoon.set_enabled(false); fire("spooned")
	spoon.set_enabled(false)
	stations["spoon"] = spoon
	var wipe := Station.make(kitchen, "wipe", Vector3(0.25, 0.95, -1.45), Vector3(1.4, 0.06, 0.8), "Click  wipe the counter")
	wipe.act_fn = func(_h: Node) -> void:
		sfx("wipe_worktop", Vector3(0.25, 0.95, -1.45)); wipe.set_enabled(false); fire("wiped")
	wipe.set_enabled(false)
	stations["wipe"] = wipe
	var bin := Station.make(kitchen, "bin", Vector3(2.5, 1.0, 2.3), Vector3(0.3, 0.2, 0.3), "Click  empty the ticket printer bin")
	bin.act_fn = func(_h: Node) -> void:
		sfx("ticket_printer_bin_empty", Vector3(2.5, 1.0, 2.3)); bin.set_enabled(false); fire("bin_emptied")
	bin.set_enabled(false)
	stations["bin"] = bin
	var door := Station.make(kitchen, "door", Vector3(-0.65, 1.1, -3.62), Vector3(1.0, 2.0, 0.08), "Click  go home")
	door.act_fn = func(_h: Node) -> void:
		sfx("port_gate_latch", Vector3(-0.65, 1.1, -3.7)); door.set_enabled(false); fire("left")
	door.set_enabled(false)
	stations["door"] = door

func _locker_act(_h: Node) -> void:
	if not locker_open:
		locker_open = true
		sfx("locker_latch_open", Vector3(-1.85, 1.0, -3.0))
		_swing_locker(-100.0)
		for k in locker_items: (locker_items[k] as Station).set_enabled(true)
	elif watch_on:
		locker_open = false
		sfx("locker_latch_close", Vector3(-1.85, 1.0, -3.0))
		_swing_locker(0.0)
		for k in locker_items: (locker_items[k] as Station).set_enabled(false)
		(stations["locker"] as Station).set_enabled(false)
		fire("locker_closed")

func _swing_locker(deg: float) -> void:
	if locker_door == null: return
	if not locker_door.has_meta("pivot"):
		# hinge on the left edge, away from the latch
		var pivot := Node3D.new(); pivot.name = "LockerHinge"
		kitchen.add_child(pivot)
		var aabb := (locker_door as MeshInstance3D).get_aabb() if locker_door is MeshInstance3D else AABB()
		var w := locker_door.global_transform * aabb
		pivot.global_position = Vector3(w.position.x, w.get_center().y, w.get_center().z)
		locker_door.reparent(pivot, true)
		locker_door.set_meta("pivot", pivot)
	var pv := locker_door.get_meta("pivot") as Node3D
	var t := create_tween(); t.tween_property(pv, "rotation_degrees:y", deg, 0.5)

func _locker_contents() -> void:
	var shelf_z := -3.2
	var jar := FoodDisplay.place(kitchen, S + "spices__cumin_jar.glb", "cumin_jar", Vector3(-1.98, 1.42, shelf_z))
	if jar:
		var lbl := Label3D.new(); lbl.text = "MAMA BOLA\npepper soup"; lbl.font_size = 28; lbl.pixel_size = 0.0005
		lbl.modulate = Color(0.12, 0.1, 0.09); lbl.outline_size = 0; lbl.position = Vector3(0, 0.035, 0.032)
		jar.add_child(lbl)
	var watch := Node3D.new(); kitchen.add_child(watch); watch.global_position = Vector3(-1.72, 1.42, shelf_z)
	var strap := MeshInstance3D.new(); var tor := TorusMesh.new(); tor.inner_radius = 0.026; tor.outer_radius = 0.032
	var black := StandardMaterial3D.new(); black.albedo_color = Color(0.06, 0.06, 0.06); black.roughness = 0.6
	strap.mesh = tor; strap.material_override = black; strap.rotation_degrees.x = 90.0; strap.position.y = 0.03; watch.add_child(strap)
	var face := Label3D.new(); face.text = "22:00"; face.font = ui.ticket_font if ui else null; face.font_size = 40; face.pixel_size = 0.0004
	face.modulate = Color(0.55, 0.75, 0.6); face.outline_size = 0; face.position = Vector3(0, 0.03, 0.034); watch.add_child(face)
	var paper := StandardMaterial3D.new(); paper.albedo_color = Color(0.9, 0.88, 0.8); paper.roughness = 0.9
	var receipt := MeshInstance3D.new(); var rb := BoxMesh.new(); rb.size = Vector3(0.06, 0.002, 0.11)
	receipt.mesh = rb; receipt.material_override = paper; kitchen.add_child(receipt); receipt.global_position = Vector3(-1.85, 1.405, shelf_z + 0.04)
	var photo := MeshInstance3D.new(); var pb := BoxMesh.new(); pb.size = Vector3(0.1, 0.002, 0.07)
	var back := StandardMaterial3D.new(); back.albedo_color = Color(0.8, 0.78, 0.72); back.roughness = 0.8
	photo.mesh = pb; photo.material_override = back; kitchen.add_child(photo); photo.global_position = Vector3(-1.62, 1.405, shelf_z + 0.05)
	var sj := Station.make(kitchen, "jar", Vector3(-1.98, 1.46, shelf_z), Vector3(0.1, 0.12, 0.1), "Click  look at the jar")
	sj.act_fn = func(_h: Node) -> void:
		if jar:
			var t := create_tween()
			t.tween_property(jar, "rotation_degrees:y", 30.0, 0.4)
			t.tween_property(jar, "rotation_degrees:y", 0.0, 0.4).set_delay(1.6)
		sfx("spice_jar_set_down_sealed", Vector3(-1.98, 1.45, shelf_z))
		if not jar_seen:
			jar_seen = true
			say("Hope", "You survived the bus ride. That is something.")
	var sw := Station.make(kitchen, "watch", Vector3(-1.72, 1.45, shelf_z), Vector3(0.09, 0.08, 0.09), "Click  put on your watch")
	sw.act_fn = func(_h: Node) -> void:
		watch_on = true; watch.visible = false; sw.set_enabled(false)
		sfx("fasten_digital_watch", Vector3(-1.72, 1.45, shelf_z))
		ui.set_task("Kitchen clock 23:00. Watch 22:00.")
	var sp := Station.make(kitchen, "photo", Vector3(-1.62, 1.42, shelf_z + 0.05), Vector3(0.11, 0.03, 0.08), "Click  touch the edge of the photograph")
	sp.act_fn = func(_h: Node) -> void:
		sfx("touch_face_down_photo", Vector3(-1.62, 1.42, shelf_z)); sp.set_enabled(false)
	locker_items = {"jar": sj, "watch": sw, "photo": sp}
	for k in locker_items: (locker_items[k] as Station).set_enabled(false)

func _call_back_309() -> void:
	sfx("telephone_ringback_309", PASS)
	await sec(0.8)
	_say("It rings somewhere above the shaft. Nobody picks up.")

# ---------------------------------------------------------------- lift and returns

func _check_send(landing: String, ps: Array) -> String:
	if ps.is_empty(): return "Nothing in the lift."
	match phase:
		"demo":
			return ""
		"204":
			if landing != "2": return "204 is on the second floor."
			if ps.size() < 2: return "Two plates for 204."
			for p in ps:
				var pl := p as PlateStation
				if pl.has("hake_fresh") == 0: return "Both plates need their fish."
				for ing in pl.items:
					if ing.key == "hake_fresh" and ing.food.core_c < 50.0: return "That fish is still glassy in the middle."
			return ""
		"311":
			if landing != "3": return "311 is on the third floor, west side."
			var pl := ps[0] as PlateStation
			if pl.has("bread") < 2: return "All the floors. That needs more bread."
			if not pl.cut: return "Cut it first. Quarters, picks in."
			return ""
		"118":
			if landing != "1": return "118 is on the first floor."
			var pl := ps[0] as PlateStation
			if pl.kind != "bowl" or pl.has("lentils") == 0: return "The lentils go in the bowl."
			return ""
		"309":
			if landing != "3E": return "The east landing. 3E."
			var pl := ps[0] as PlateStation
			var ok := false
			for ing in pl.items:
				if ing.has_meta("folded"): ok = true
			if not ok: return "Fold it first."
			return ""
	return "Nothing's waiting to go up."

func _on_lift_sent(landing: String, ps: Array) -> void:
	sent[landing] = ps
	for p in ps:
		plates_now.erase(p)
		if phase != "demo":
			var r := (p as PlateStation).judge(3.0)
			(p as PlateStation).set_meta("judge", r)
			print("JUDGE ", landing, " ", r.get("tray"), " ", r.get("reasons"))
	fire("demo_sent" if phase == "demo" else "sent_" + landing)

func _dani_carries() -> void:
	dani.visible = false
	await sec(4.0)
	lift.arrive([])          # the car comes back empty before another order can be loaded
	await sec(2.0)
	dani.visible = true

func _send_down(ps: Array) -> void:
	if ps.is_empty(): return
	washed = 0
	lift.arrive(ps)
	while washed < ps.size():
		await wait("washed")

func _on_took_back(p: PlateStation) -> void:
	if phase == "demo":
		p.returned = false
		fire("demo_back")
		return
	match str(p.get_meta("story", "")):
		"whole_204":
			say("Hope", "Two plates.")
		"club_311":
			flags["inspected_311"] = true
			await say("Dani", "He said it was lovely.")
			await say("Hope", "I heard him.")
		"washed_118":
			await say("Dani", "That's a first.")
			await say("Hope", "She's trying not to owe us washing up.")
			await say("Dani", "She doesn't.")
			await say("Hope", "I know.")
		"empty_309":
			fire("taken_309")

func _wash(h: Node) -> void:
	var held: Node3D = h.get("held")
	if not (held is PlateStation and (held as PlateStation).returned): return
	var p := h.call("release") as PlateStation
	sfx("scrape_returned_plate", Vector3(-2.45, 1.0, 1.3))
	sfx("sink_running", Vector3(-2.45, 1.0, 1.3))
	p.clear_food()
	p.queue_free()
	washed += 1
	fire("washed")

# ---------------------------------------------------------------- the phone and tickets

func answer_phone() -> void:
	phone_ringing = true
	_ring_t = 0.0
	ui.set_task("")
	await wait("phone_answered")
	hands.enabled = false

func hang_up() -> void:
	sfx("telephone_hangup", PASS)
	hands.enabled = true

func print_ticket(room: String, text: String) -> Node3D:
	sfx("ticket_printer", PASS + Vector3(0.2, 0, 0.8))
	var t := Node3D.new(); t.name = "Ticket" + room
	kitchen.add_child(t)
	t.global_position = Vector3(2.13, 1.27, 0.3 + 0.13 * tickets.size())
	t.rotation_degrees.y = -90.0
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.075, 0.13)
	var paper := StandardMaterial3D.new(); paper.albedo_color = Color(0.93, 0.91, 0.85); paper.roughness = 0.9
	paper.cull_mode = BaseMaterial3D.CULL_DISABLED
	q.mesh = qm; q.material_override = paper; t.add_child(q)
	var l := Label3D.new(); l.name = "Text"; l.font = ui.ticket_font; l.font_size = 36; l.pixel_size = 0.00045
	l.modulate = Color(0.12, 0.1, 0.09); l.outline_size = 0; l.position = Vector3(0, 0.0, 0.001)
	l.width = 140.0; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	l.position.y = 0.055
	t.add_child(l)
	_ticket_text(t, room, text)
	tickets.append(t)
	sfx("ticket_on_rail", t.global_position)
	return t

func _ticket_text(t: Node3D, room: String, text: String) -> void:
	(t.get_node("Text") as Label3D).text = room + "\n" + text

func _tidy_rail() -> void:
	for i in tickets.size():
		var t := create_tween(); t.tween_property(tickets[i], "global_position:z", 0.3 + 0.13 * i, 0.3)

# ---------------------------------------------------------------- helpers

func _new_plate(k: String, pos: Vector3) -> PlateStation:
	var p := PlateStation.new()
	p.with_bell = false
	p.kind = k
	p.name = k.capitalize() + str(plates_now.size())
	kitchen.add_child(p)
	p.global_position = pos
	if phase == "204": p.order = {"room": "204", "dish": "hake, potatoes, parsley", "rules": ["warm"]}
	elif phase == "311": p.order = {"room": "311", "dish": "club sandwich", "rules": []}
	elif phase == "118": p.order = {"room": "118", "dish": "lentils", "rules": ["no_pork", "warm"]}
	elif phase == "309": p.order = {"room": "309", "dish": "omelette", "rules": ["no_salt"]}
	plates_now.append(p)
	return p

func _bread_on_saucer(n: int) -> void:
	var bowl: PlateStation = null
	for p in plates_now:
		if p.kind == "bowl": bowl = p
	if bowl == null: return
	for i in n:
		if pantry.take("bread", 1.0) == "": break
		var b := FoodDisplay.place(bowl, S + "bread__slice.glb", "slice", Vector3(0.0, 0.012 + 0.012 * i, 0.088), 90.0)
		if b:
			b.scale = Vector3.ONE * 0.62
			bowl.extras.append(b)
	sfx("slice_crusty_bread", bowl.global_position)

func _folded_paper(p: PlateStation) -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.035, 0.003, 0.035)
	var paper := StandardMaterial3D.new(); paper.albedo_color = Color(0.92, 0.9, 0.84); paper.roughness = 0.9
	m.mesh = b; m.material_override = paper; m.position = Vector3(0.0, 0.014, 0.085)
	p.add_child(m); p.extras.append(m)

func _knife_across(p: PlateStation) -> void:
	var steel := StandardMaterial3D.new(); steel.albedo_color = Color(0.72, 0.72, 0.74); steel.metallic = 0.9; steel.roughness = 0.25
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.21, 0.004, 0.018)
	m.mesh = b; m.material_override = steel; m.position = Vector3(0, 0.022, 0); m.rotation_degrees.y = 25.0
	p.add_child(m); p.extras.append(m)
	var wet := MeshInstance3D.new(); var d := CylinderMesh.new(); d.top_radius = 0.02; d.bottom_radius = 0.02; d.height = 0.0006
	var wm := StandardMaterial3D.new(); wm.albedo_color = Color(0.85, 0.85, 0.83, 0.35); wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; wm.roughness = 0.02
	wet.mesh = d; wet.material_override = wm; wet.position = Vector3(0.1, 0.019, 0.05); wet.scale = Vector3(1.0, 1.0, 0.35)
	p.add_child(wet); p.extras.append(wet)

func _switch_box(at_pos: Vector3) -> void:
	var cream := StandardMaterial3D.new(); cream.albedo_color = Color(0.84, 0.81, 0.72); cream.roughness = 0.6
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.03, 0.12, 0.08)
	m.mesh = b; m.material_override = cream; kitchen.add_child(m); m.global_position = at_pos

func _plan_board(at_pos: Vector3) -> void:
	var board := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.44, 0.32, 0.01)
	var paper := StandardMaterial3D.new(); paper.albedo_color = Color(0.88, 0.85, 0.76); paper.roughness = 0.9
	board.mesh = b; board.material_override = paper; kitchen.add_child(board); board.global_position = at_pos
	var l := Label3D.new(); l.font = ui.ticket_font; l.font_size = 40; l.pixel_size = 0.0005; l.outline_size = 0
	l.modulate = Color(0.15, 0.13, 0.12)
	l.text = "HOTEL LEVANTE  TERCERA PLANTA\n\n301  303  305  307  309  |  311  313  315\n        ala este         |  ala oeste\n\n          cerrado 1994"
	kitchen.add_child(l); l.global_position = at_pos + Vector3(0, 0, -0.007); l.rotation_degrees.y = 180.0
	var red := StandardMaterial3D.new(); red.albedo_color = Color(0.6, 0.08, 0.06); red.roughness = 0.8
	var line := MeshInstance3D.new(); var lb := BoxMesh.new(); lb.size = Vector3(0.004, 0.14, 0.002)
	line.mesh = lb; line.material_override = red; kitchen.add_child(line); line.global_position = at_pos + Vector3(-0.03, -0.01, -0.007)

func _suit_bag(at_pos: Vector3) -> void:
	var bag := StandardMaterial3D.new(); bag.albedo_color = Color(0.16, 0.16, 0.17, 0.9); bag.roughness = 0.35
	bag.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.5, 1.0, 0.07)
	m.mesh = b; m.material_override = bag; kitchen.add_child(m); m.global_position = at_pos
	var hook := MeshInstance3D.new(); var t := TorusMesh.new(); t.inner_radius = 0.02; t.outer_radius = 0.026
	var steel := StandardMaterial3D.new(); steel.albedo_color = Color(0.5, 0.5, 0.5); steel.metallic = 0.9
	hook.mesh = t; hook.material_override = steel; kitchen.add_child(hook); hook.global_position = at_pos + Vector3(0, 0.52, 0)
	hook.rotation_degrees.x = 90.0

func _save() -> void:
	var f := FileAccess.open("user://night1.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"night": 1, "flags": flags}))
	print("SAVED ", flags)

func _on_acted(what: String, obj: Object) -> void:
	match what:
		"folded":
			fire("folded")
		"ladled":
			fire("ladled")
		"cut":
			fire("cut")

func at(minutes: float) -> void:
	kitchen_minutes = maxf(kitchen_minutes, minutes)
	if ui: ui.set_clock(kitchen_minutes)

func sec(s: float) -> void:
	await get_tree().create_timer(maxf(s * line_time, 0.01)).timeout

func sfx(id: String, at_pos: Variant) -> void:
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.play(id, at_pos)

func fire(ev: String) -> void:
	print("EV ", ev)
	happened[ev] = true
	fired.emit(ev)

func wait(ev: String) -> void:
	if happened.has(ev):
		happened.erase(ev)
		return
	while true:
		var e: String = await fired
		if e == ev:
			happened.erase(ev)
			return

func choose(opts: Array) -> int:
	while _speaking:
		await get_tree().process_frame
	hands.enabled = false
	ui.choose(opts)
	print("CHOOSE ", opts)
	var i: int = await ui.chosen
	hands.enabled = true
	print("CHOSE ", opts[i])
	return i

## Spoken lines queue up so a cooking notice never talks over a guest.
func say(who: String, text: String) -> void:
	var id := _enqueue(who, text)
	while true:
		var d: int = await line_done
		if d == id: return

func _say(line: String) -> void:
	_enqueue("Hope", line)

func _enqueue(who: String, text: String) -> int:
	_next_id += 1
	_queue.append([_next_id, who, text])
	if not _speaking:
		_pump()
	return _next_id

func _pump() -> void:
	_speaking = true
	while _queue.size() > 0:
		var e: Array = _queue.pop_front()
		var text := str(e[2])
		lines.append(text)
		if lines.size() > 12: lines.pop_front()
		print(str(e[1]).to_upper(), ": ", text)
		ui.show_line(str(e[1]), text)
		await get_tree().create_timer(maxf(clampf(1.4 + text.length() * 0.055, 2.0, 7.0) * line_time, 0.02)).timeout
		line_done.emit(int(e[0]))
	ui.clear_line()
	_speaking = false

# ---------------------------------------------------------------- per frame

func _physics_process(dt: float) -> void:
	if not ready_done: return
	var waiting := hands != null and hands.waiting and not wait_blocked
	if hands and not hands.waiting: wait_blocked = false
	advance(dt * (WAIT_SPEED if waiting else 1.0), waiting)
	if hud_prompt and hands: hud_prompt.text = hands.prompt()
	if hud_wait: hud_wait.visible = waiting
	ui.set_clock(kitchen_minutes)
	if phone_ringing:
		_ring_t -= dt
		if _ring_t <= 0.0:
			_ring_t = 3.0
			sfx("telephone_ring_desk", PASS)
	_blink_t += dt
	if lamp_mat: lamp_mat.emission_energy_multiplier = (2.5 if fmod(_blink_t, 0.8) < 0.4 else 0.0) if lamp_blink else 0.0

func advance(cdt: float, stop_on_event := false) -> void:
	kitchen_minutes += cdt / 60.0
	var left := cdt
	while left > 0.0:
		var d := minf(left, 0.25)
		pan.tick(d)
		pot.tick(d)
		left -= d
		if _notice() and stop_on_event:
			wait_blocked = true
			break

func _notice() -> bool:
	var hit := false
	for st in [pan, pot]:
		var ps := st as PanStation
		var p := ps.pan
		if not p.liquid() and p.medium != "dry" and p.temp_c > 165.0 and _once(ps, "shimmer"):
			_say("The oil's shimmering." if p.medium == "oil" else "The butter's stopped foaming. Hot now."); hit = true
		if not p.liquid() and p.temp_c > 235.0 and _once(ps, "smoke"):
			_say("The pan's smoking. Too hot."); hit = true
		if p.liquid() and p.temp_c > 93.0 and _once(ps, "simmer" + str(ps.contents.size())):
			_say("It's simmering."); hit = true
		for ing in ps.contents:
			var f := ing.food
			if CookSim.KINDS.get(ing.key, {}).get("skin", false) and ing.down == 0 and not f.stuck and f.brown > 0.6 and _once(ing, "release"):
				_say("The skin's let go. It's crisp."); hit = true
			if ing.key == "garlic" and f.brown > 0.35 and f.burnt < 0.2 and _once(ing, "golden"):
				_say("The garlic's golden. Smells sweet."); hit = true
			if ing.key == "onion" and not p.liquid() and f.core_c > 80.0 and f.burnt < 0.1 and _once(ing, "soft"):
				_say("The onion's gone soft and clear."); hit = true
			if ing.key == "bread" and f.brown > 0.45 and _once(ing, "toast"):
				_say("The toast is golden."); hit = true
			if ing.key == "bacon" and f.brown > 0.5 and _once(ing, "bacon"):
				_say("The bacon's crisp at the edges."); hit = true
			if ing.key == "potato" and p.liquid() and f.core_c >= 88.0 and _once(ing, "yields"):
				_say("The potato gives to the knife."); hit = true
			if f.burnt > 0.08 and _once(ing, "catch"):
				_say("Something's catching. Smells bitter."); hit = true
			if f.burnt > 0.4 and _once(ing, "burnt"):
				_say("The %s is burnt." % ing.label); hit = true
			if ing.set_amount() > 0.55 and _once(ing, "setting"):
				_say("The %s is turning opaque at the edges." % ing.label if ing.key != "egg" else "The egg's set underneath."); hit = true
	return hit
