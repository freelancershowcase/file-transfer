extends Node
## godot --path . --rendering-method gl_compatibility res://tools/game_shot.tscn -- --shot <name> <out.png>
## Stages one moment of the game and saves a screenshot, so placement can be checked without playing.
const SHOTS := {
	"arrival_wide": {"phase": "ARRIVAL", "at": Vector3(0.6, 0, 4.0), "look": Vector3(-1.0, 1.2, -2.5)},
	"arrival_colette": {"phase": "ARRIVAL", "at": Vector3(-1.0, 0, -0.9), "speaker": "Colette", "line": "Three votes tomorrow. Are you sitting beside me?"},
	"grace": {"phase": "ARRIVAL", "sub": "At the table · Grace and the projector test", "camille": true, "speaker": "Colette", "line": "Three votes tomorrow. Are you sitting beside me?"},
	"etienne": {"phase": "INVESTIGATE", "at": Vector3(-1.0, 0, 0.9), "speaker": "Étienne", "line": "Am I in the first one?"},
	"nadia": {"phase": "INVESTIGATE", "at": Vector3(1.5, 0, 0.9), "speaker": "Nadia", "line": "I used to say she got out early."},
	"investigate_wide": {"phase": "INVESTIGATE", "at": Vector3(0.6, 0, 3.6), "look": Vector3(-0.4, 1.2, -2.5)},
	"vote": {"phase": "VOTE", "at": Vector3(-0.71, 0, 2.9), "look": Vector3(-0.71, 0.95, -1.0)},
	"vote_etienne": {"phase": "VOTE", "at": Vector3(-0.71, 0, 2.9), "speaker": "Étienne", "line": "Did you know which chair I'd be in when you showed it?"},
}
func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args[1] in ["welcome", "crosshair", "corner", "notebook", "ending", "title", "card", "takes", "evidence", "endscreen", "person"]:
		var g = load("res://game.tscn").instantiate()
		add_child(g)
		await get_tree().process_frame
		await _special(g, args[1], args[2])
		return
	var shot: Dictionary
	if args[1] == "view":
		# view <out> x z lx ly lz : an empty room seen from Camille's eyes at (x, z), looking at (lx, ly, lz)
		shot = {"phase": "", "at": Vector3(float(args[3]), 0, float(args[4])), "look": Vector3(float(args[5]), float(args[6]), float(args[7]))}
		args[2] = args[2]
	else:
		shot = SHOTS[args[1]]
	var game = load("res://game.tscn").instantiate()
	add_child(game)
	await get_tree().process_frame
	if shot["phase"] != "":
		game.cast.stage_scene(shot["phase"])
	if shot.has("sub"):
		game.cast.stage_scene(shot["phase"], shot["sub"])
	if shot.get("camille", false):
		game.place_camille(game.cast.camille_spot(shot["phase"], shot["sub"]))
	else:
		game.body.global_position = shot["at"]
	await get_tree().physics_frame
	for i in 30:
		await get_tree().process_frame
	if shot.has("speaker"):
		game.on_line(shot["speaker"], shot["line"], shot["phase"], shot.get("sub", ""))
		game.dialogue.say(shot["speaker"], "", shot["line"])
	else:
		var d: Vector3 = shot["look"] - (shot["at"] + Vector3(0, 1.64, 0))
		game.fly.yaw = atan2(-d.x, -d.z)
		game.fly.pitch = atan2(d.y, Vector2(d.x, d.z).length())
	for i in 40:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(args[2])
	print("SHOT ", args[2])
	get_tree().quit()


func _look(game, at: Vector3, look: Vector3) -> void:
	game.body.global_position = at
	await get_tree().physics_frame
	var d: Vector3 = look - (at + Vector3(0, 1.64, 0))
	game.fly.yaw = atan2(-d.x, -d.z)
	game.fly.pitch = atan2(d.y, Vector2(d.x, d.z).length())
	game.fly.mouse_moved = false


func _special(game, which: String, out: String) -> void:
	var ev = game.evening
	ev.chapter_data = JSON.parse_string(FileAccess.get_file_as_string("res://story/chapters.json"))
	ev.chapters = ev.chapter_data["chapters"]
	match which:
		"welcome":
			ev.chapter = 0
			ev._start_clock()
			game.cast.stage_scene("ARRIVAL")
			game.cast.place("colette", "near_elise")
			await _look(game, Vector3(0.55, 0, 4.05), Vector3(-2.0, 1.4, 2.0))
			await get_tree().create_timer(0.8).timeout
			game.fly.focus(game.cast.head_position("Elise"))
			game.dialogue.say("Colette", "", "Elise has the projector. She filmed your grandfather’s birthday, and she knows where every cable goes.")
		"crosshair":
			ev.chapter = 1
			ev._start_clock()
			ev.phase = "INVESTIGATE"
			game.cast.stage_scene("INVESTIGATE")
			await _look(game, Vector3(-1.35, 0, 0.55), Vector3(-2.95, 0.95, 1.05))
		"corner":
			ev.chapter = 1
			ev.phase = "INVESTIGATE"
			game.cast.stage_scene("INVESTIGATE")
			await _look(game, Vector3(1.6, 0, 3.2), Vector3(3.0, 0.5, 4.75))
		"person":
			ev.chapter = 1
			ev._start_clock()
			ev.phase = "INVESTIGATE"
			game.cast.stage_scene("INVESTIGATE")
			await _look(game, Vector3(-1.2, 0, 0.9), Vector3(-2.18, 1.45, -0.40))
			await get_tree().create_timer(0.6).timeout
			game.dialogue.flash("The room is yours. Look at things, talk to people. Tab opens the notebook.", 30.0)
		"notebook":
			ev.chapter = 1
			ev.phase = "INVESTIGATE"
			game.cast.stage_scene("INVESTIGATE")
			for pin in ["first_recipient", "register_nadia", "gap_request"]:
				ev.kept[pin] = true
			ev.found["D1"] = true
			await _look(game, Vector3(-2.0, 0, 0.95), Vector3(-2.9, 1.0, 0.95))
			await get_tree().create_timer(0.6).timeout
			ev.open_notebook()
		"evidence":
			ev.chapter = 1
			ev.phase = "INVESTIGATE"
			game.cast.stage_scene("INVESTIGATE")
			await _look(game, Vector3(-2.0, 0, 0.95), Vector3(-2.9, 1.0, 0.95))
			await get_tree().create_timer(0.6).timeout
			ev.open_evidence("binder")
		"title":
			game.cast.stage_scene("ARRIVAL")
			game.place_camille(game.cast.data.get("welcome_camille", {}))
			await get_tree().create_timer(0.6).timeout
			game.dialogue.title_screen()
		"card":
			game.cast.stage_scene("INVESTIGATE")
			await _look(game, Vector3(0.6, 0, 3.6), Vector3(-0.4, 1.2, -2.5))
			game.dialogue.chapter_card("II", "7:45 pm", "The toast", 1, 6, 60.0)
		"takes":
			ev.chapter = 4
			ev.phase = "SCREENING"
			game.cast.stage_scene("SCREENING")
			game.place_camille(game.cast.camille_spot("SCREENING", ""))
			await get_tree().create_timer(0.6).timeout
			game.dialogue.choose(["Play the approved tribute.", "Play the shorter tribute.", "Review the public cut with Elise."], true)
		"ending":
			game.cast.stage_scene("VOTE")
			await get_tree().create_timer(0.6).timeout
			game.cast.place("etienne", "head")
			await _look(game, Vector3(-0.71, 0, 2.95), Vector3(-0.71, 1.0, -2.0))
			await get_tree().create_timer(0.8).timeout
			game.fly.focus(game.cast.head_position("Colette"))
			game.cast.set_speaker("Colette")
			game.dialogue.say("Colette", "", "To Henri. Who would have hated every minute of this and stayed for all of it.")
		"endscreen":
			game.cast.stage_scene("VOTE")
			await get_tree().create_timer(0.6).timeout
			game.cast.place("etienne", "head")
			await _look(game, Vector3(-0.71, 0, 2.95), Vector3(-0.71, 1.0, -2.0))
			game.ending_reached("E1")
	await get_tree().create_timer(1.6).timeout
	for i in 20:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out)
	print("SHOT ", out)
	get_tree().quit()
