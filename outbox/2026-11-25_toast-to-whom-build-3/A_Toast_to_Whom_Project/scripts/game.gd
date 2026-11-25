extends "res://scripts/room_tester.gd"
## A Toast to Whom? The game: the room, Camille, and the script playing on top.
## It reuses the room tester for loading, lights, fire and Camille, and hides the test panels.
## F12 brings the test panels and debug keys back.

const StoryPlayer = preload("res://scripts/story/story_player.gd")
const DialogueUI = preload("res://scripts/ui/dialogue_ui.gd")
const NotebookUI = preload("res://scripts/ui/notebook_ui.gd")
const Cast = preload("res://scripts/cast.gd")

# Where each "At the ..." place in the script is in the room. Camille has to be within REACH of it.
const PLACES := {
	"At the table": "Furniture_DiningTable",
	"At the sideboard": "mark:sideboard_north",
	"At the window": "mark:window",
	"At the glasses": "mark:glasses",
	"At the chessboard": "mark:window_table",
	"At the window table": "mark:window_table",
	"At the projector": "mark:projector",
	"At the desk": "mark:desk",
	"At the hearth": "Furniture_Fireplace",
	"At the console": "mark:console",
}
const REACH := 1.9          # metres from a place to start its conversation
const ARM := 3.2            # metres from an object to inspect it

var evening: StoryPlayer
var cast: Cast
var dialogue: DialogueUI
var book: NotebookUI
var debug := false
var place_here = null


func _ready() -> void:
	super()
	_debug_panels(false)
	selection.visible = false
	cast = Cast.new()
	add_child(cast)
	cast.setup()
	if by_name.has("Furniture_DiningTable"):
		cast.table_top = _table_top()
	cast.armchair_node = by_name.get("Furniture_ArmChair_Green")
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
	if "--shot" in OS.get_cmdline_user_args() or get_parent().name == "LayoutCheck":
		return                       # tools/game_shot.gd sets the scene up itself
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
	# A place is either a mark from staging.json ("mark:window") or a piece of furniture.
	var where: String = PLACES.get(loc, "")
	if where == "" or body == null:
		return false
	var me := Vector2(body.global_position.x, body.global_position.z)
	if where.begins_with("mark:"):
		var m: Dictionary = cast.data["marks"].get(where.substr(5), {})
		return not m.is_empty() and me.distance_to(Vector2(m["x"], m["z"])) <= REACH
	if not by_name.has(where):
		return false
	var box := _world_box(by_name[where])
	var nearest := Vector2(clamp(me.x, box.position.x, box.end.x), clamp(me.y, box.position.z, box.end.z))
	return me.distance_to(nearest) <= REACH - 0.6


func _table_top() -> float:
	# The highest surface of the table itself (not the runner, plates or glasses on it).
	var t: Node3D = by_name["Furniture_DiningTable"]
	var best := 0.0
	var meshes: Array = t.find_children("*", "MeshInstance3D", true, false)
	if t is MeshInstance3D:
		meshes.append(t)
	for m in meshes:
		best = max(best, (m.global_transform * m.get_aabb()).end.y)
	return best if best > 0.6 and best < 0.95 else 0.79


func place_camille(spot: Dictionary) -> void:
	# Some scenes put Camille somewhere specific, e.g. across the table from the people seated at it.
	if spot.is_empty() or body == null:
		return
	body.global_position = Vector3(float(spot["x"]), 0.02, float(spot["z"]))
	var who = cast.head_position(cast.data["people"].get(spot.get("look", ""), {}).get("name", ""))
	if who != null:
		var d: Vector3 = who - fly.global_position
		fly.yaw = atan2(-d.x, -d.z)
		fly.pitch = atan2(d.y, Vector2(d.x, d.z).length())
		fly.head_yaw = 0.0
		fly.head_pitch = 0.0


# ---------- people talking ----------

func on_line(speaker: String, text: String, phase: String, sub_key: String) -> void:
	cast.cue(text, phase, sub_key)
	var head = cast.head_position(speaker)
	if head != null and cam_index < 0:
		fly.focus(head)
	if head != null or speaker != "Camille":
		cast.set_speaker(speaker if head != null else "")


func on_stage(text: String, phase: String, sub_key: String) -> void:
	cast.cue(text, phase, sub_key)


func scene_over() -> void:
	fly.release_focus()
	cast.set_speaker("")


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
	var click := event as InputEventMouseButton
	if click and click.pressed and click.button_index == MOUSE_BUTTON_LEFT and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		if _click_person(click.position):
			return
	if event is InputEventMouseButton:
		super(event)
	elif debug:
		super(event)
	elif key and key.pressed and key.physical_keycode == KEY_H:
		super(event)
	elif key and key.pressed and key.physical_keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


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


func _click_person(mouse: Vector2) -> bool:
	var cam := get_viewport().get_camera_3d()
	var who := cast.pick(cam.project_ray_origin(mouse), cam.project_ray_normal(mouse))
	if who == "":
		return false
	var key := cast.person_key(who)
	var mark: Dictionary = cast.data["marks"].get(cast.people[key]["mark"], {})
	if mark.is_empty():
		return false
	if Vector2(body.global_position.x - mark["x"], body.global_position.z - mark["z"]).length() > REACH + 0.6:
		dialogue.flash("Walk over to %s." % who, 2.0)
		return true
	for entry in evening.places_open():
		if String(entry["sub"]["title"]).begins_with(who) or String(entry["sub"]["key"]).find(who) >= 0:
			evening.on_place(entry)
			return true
	dialogue.flash("%s has nothing to add right now." % who, 2.0)
	return true
