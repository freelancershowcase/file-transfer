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
