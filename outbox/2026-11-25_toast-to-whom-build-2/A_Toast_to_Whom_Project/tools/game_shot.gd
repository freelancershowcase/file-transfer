extends Node
## godot --path . --rendering-method gl_compatibility res://tools/game_shot.tscn -- --shot <name> <out.png>
## Stages one moment of the game and saves a screenshot, so placement can be checked without playing.
const SHOTS := {
	"arrival_wide": {"phase": "ARRIVAL", "at": Vector3(0.6, 0, 4.0), "look": Vector3(-0.6, 1.2, -2.5)},
	"grace": {"phase": "ARRIVAL", "sub": "At the table · Grace and the projector test", "at": Vector3(-0.2, 0, 2.3), "speaker": "Colette", "line": "Three votes tomorrow. Are you sitting beside me?"},
	"etienne": {"phase": "INVESTIGATE", "at": Vector3(-1.2, 0, 1.0), "speaker": "Étienne", "line": "Am I in the first one?"},
	"nadia": {"phase": "INVESTIGATE", "at": Vector3(1.6, 0, 1.2), "speaker": "Nadia", "line": "I used to say she got out early."},
}
func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var shot: Dictionary = SHOTS[args[1]]
	var game = load("res://game.tscn").instantiate()
	add_child(game)
	await get_tree().process_frame
	game.cast.stage_scene(shot["phase"])
	if shot.has("sub"):
		game.cast.stage_scene(shot["phase"], shot["sub"])
	game.body.global_position = shot["at"]
	await get_tree().physics_frame
	for i in 3:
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
