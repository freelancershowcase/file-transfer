extends Node
## godot --headless --path . res://tools/play_test.tscn
## Plays the opening with real key presses and clicks, the way a player would, and reports anything stuck.
var game

func key(code: int) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = true
	Input.parse_input_event(e)
	await get_tree().process_frame
	e = e.duplicate()
	e.pressed = false
	Input.parse_input_event(e)
	await get_tree().process_frame

func click(pos: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = pos
	e.global_position = pos
	e.pressed = true
	get_viewport().push_input(e)
	await get_tree().process_frame
	e = e.duplicate()
	e.pressed = false
	get_viewport().push_input(e)
	await get_tree().process_frame

func advance_until(cond: Callable, limit := 600) -> int:
	# Press Space (or 1 when choices are up) until cond() is true. Returns presses used, -1 if stuck.
	for i in limit:
		if cond.call():
			return i
		if game.dialogue.choices_box.get_child_count() > 0:
			await key(KEY_1)
		elif game.book.is_open:
			game.book.close()
		else:
			await key(KEY_SPACE)
		await get_tree().create_timer(0.12).timeout
	return -1

func walk_to(x: float, z: float) -> void:
	game.body.global_position = Vector3(x, 0.02, z)
	await get_tree().physics_frame
	for f in 4:
		await get_tree().process_frame

func _ready() -> void:
	game = load("res://game.tscn").instantiate()
	add_child(game)
	game.dialogue.play_clip_skip = true
	var n := await advance_until(func(): return not game.busy())
	print("PLAY opening finished: ", n >= 0, " (", n, " presses)")
	await walk_to(0.75, -1.05)
	print("PLAY chapter ", game.evening.chapter_id(), ", prompt at the table: '", game.dialogue.prompt.text, "'")
	await key(KEY_E)
	n = await advance_until(func(): return game.evening.phase == "INVESTIGATE" and not game.busy())
	print("PLAY grace and projector test finished: ", n >= 0, " chapter=", game.evening.chapter_id(), " flags=", game.evening.flags.keys())
	print("PLAY Colette after grace: ", game.cast.people["colette"]["mark"], "  armchair shown again: ", game.cast.armchair_node.visible)
	# talk to Étienne: aim the crosshair at him and click
	await walk_to(-2.0, 0.85)
	await get_tree().create_timer(1.2).timeout  # let him finish walking to his spot
	var head = game.cast.head_position("Étienne")
	var cam = get_viewport().get_camera_3d()
	var d: Vector3 = head - cam.global_position
	game.fly.yaw = atan2(-d.x, -d.z)
	game.fly.pitch = atan2(d.y - 0.3, Vector2(d.x, d.z).length())
	game.fly.mouse_moved = false
	for f in 5:
		await get_tree().process_frame
	print("PLAY crosshair on: ", game.target.get("name", "nothing"), " verb ", game.target.get("verb", ""), " far ", game.target.get("far", false))
	await click(get_viewport().get_visible_rect().size / 2.0)
	for f in 3:
		await get_tree().process_frame
	print("PLAY clicking Étienne started his scene: ", game.busy(), " first_interview=", game.evening.first_interview)
	n = await advance_until(func(): return not game.busy())
	print("PLAY Étienne scene finished: ", n >= 0, " watch visible=", game.by_name["Prop_PocketWatch"].visible)
	# the notebook opens with Tab and closes with Esc
	await key(KEY_TAB)
	for f in 3:
		await get_tree().process_frame
	var opened: bool = game.book.is_open
	await key(KEY_ESCAPE)
	for f in 3:
		await get_tree().process_frame
	print("PLAY notebook opens: ", opened, " closes with Esc: ", not game.book.is_open, " game still running: ", is_inside_tree())
	# walking: Camille can't walk through Nadia
	var nm = game.cast.data["marks"]["window"]
	game.body.global_position = Vector3(nm["x"] - 1.0, 0.02, nm["z"])
	game.fly.yaw = -PI / 2.0
	for f in 90:
		Input.action_press("ui_right") if false else null
		game.body.velocity = Vector3(1.4, 0, 0)
		game.body.move_and_slide()
		await get_tree().physics_frame
	print("PLAY walked into Nadia, stopped ", snapped(nm["x"] - game.body.global_position.x, 0.01), " m short of her mark")
	print("PLAY DONE")
	get_tree().quit()
