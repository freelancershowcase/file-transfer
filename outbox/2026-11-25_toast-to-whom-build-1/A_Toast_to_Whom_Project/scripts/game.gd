extends "res://scripts/room_tester.gd"
## A Toast to Whom? The game: the room, Camille, and the script playing on top.
## It reuses the room tester for loading, lights, fire and Camille, and hides the test panels.
## F12 brings the test panels and debug keys back.

const StoryPlayer = preload("res://scripts/story/story_player.gd")
const DialogueUI = preload("res://scripts/ui/dialogue_ui.gd")
const NotebookUI = preload("res://scripts/ui/notebook_ui.gd")

# Where each "At the ..." place in the script is in the room. Camille has to be within REACH of it.
const PLACES := {
	"At the table": "Furniture_DiningTable",
	"At the sideboard": "Anchor_Etienne",
	"At the window": "Anchor_Nadia",
	"At the glasses": "Dressing_SideboardGoblets",
	"At the chessboard": "Furniture_WindowConsole",
	"At the window table": "Furniture_WindowConsole",
	"At the projector": "Anchor_Projector",
	"At the desk": "Prop_Binder",
	"At the hearth": "Furniture_Fireplace",
	"At the console": "Furniture_Console_North",
}
const REACH := 1.9          # metres from a place to start its conversation
const ARM := 3.2            # metres from an object to inspect it

var evening: StoryPlayer
var dialogue: DialogueUI
var book: NotebookUI
var debug := false
var place_here = null


func _ready() -> void:
	super()
	_debug_panels(false)
	selection.visible = false
	dialogue = DialogueUI.new()
	add_child(dialogue)
	book = NotebookUI.new()
	add_child(book)
	evening = StoryPlayer.new()
	add_child(evening)
	evening.setup(self, dialogue, book)
	var auto := "--autotest" in OS.get_cmdline_user_args()
	dialogue.auto = auto
	book.auto = auto
	if not evening.script_data.issues.is_empty():
		for i in evening.script_data.issues:
			push_warning("script.md line %d: %s" % [i["line"], i["text"]])
	if auto:
		evening.autotest()
	else:
		evening.start()


func _debug_panels(on: bool) -> void:
	debug = on
	checks_label.get_parent().visible = on
	info_label.get_parent().visible = on
	help_panel.visible = on
	fps_label.visible = on


func busy() -> bool:
	return evening == null or evening.running or dialogue.busy() or book.is_open


func _process(delta: float) -> void:
	super(delta)
	if evening == null:
		return
	if body:
		body.frozen = busy()
	place_here = null
	var text := ""
	if not busy():
		for entry in evening.places_open():
			var loc: String = entry["sub"]["loc"]
			if near_place(loc):
				place_here = entry
				text = "E   %s" % (entry["sub"]["title"] if entry["sub"]["title"] != "" else loc)
				break
	dialogue.show_prompt(text)


func near_place(loc: String) -> bool:
	var node_name: String = PLACES.get(loc, "")
	if node_name == "" or not by_name.has(node_name) or body == null:
		return false
	var target: Vector3 = _world_box(by_name[node_name]).get_center()
	var me := body.global_position
	return Vector2(me.x - target.x, me.z - target.z).length() <= REACH


# Clicking an object (the tester's picker calls this).
func _show_info(n: Node3D) -> void:
	if debug:
		super(n)
	selection.visible = debug
	if busy():
		return
	var id: String = evening.id_for_node(String(n.name))
	if id == "":
		id = str(_extras(n).get("story_id", ""))
	var center := _world_box(n).get_center()
	if fly.global_position.distance_to(center) > ARM and not fly.noclip:
		dialogue.flash("Get closer.", 1.5)
		return
	evening.on_inspect(id)


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key and key.pressed and not key.echo:
		match key.physical_keycode:
			KEY_F12:
				_debug_panels(not debug)
				return
			KEY_E:
				if place_here != null and not busy():
					evening.on_place(place_here)
				return
			KEY_TAB:
				if not busy():
					evening.open_notebook()
				return
	if busy():
		return
	if event is InputEventMouseButton:
		super(event)
	elif debug:
		super(event)
	elif key and key.pressed and key.physical_keycode in [KEY_V, KEY_H, KEY_ESCAPE]:
		super(event)


func _toast(text: String) -> void:
	if debug:
		super(text)


# ---------- commands from the script ----------

func story_show(id: String, nodes: Array) -> void:
	if id == "henri_chess_set":
		_reveal_chess()               # also moves the bouquet once it's off screen
		return
	for nm in nodes:
		if id == "retake_chair" and nm != "Prop_RetakeChair":
			continue                  # Show targets the chair, never the screen
		if by_name.has(nm):
			by_name[nm].visible = true
			revealed[nm] = true


func story_hide(_id: String, nodes: Array) -> void:
	for nm in nodes:
		if by_name.has(nm):
			by_name[nm].visible = false
			revealed.erase(nm)
