extends "res://scripts/room_tester.gd"
## A Toast to Whom? The game: the room, Camille, and the script playing on top.
## It reuses the room tester for loading, lights, fire and Camille, and hides the test panels.
## F12 brings the test panels and debug keys back.

const StoryPlayer = preload("res://scripts/story/story_player.gd")
const DialogueUI = preload("res://scripts/ui/dialogue_ui.gd")
const NotebookUI = preload("res://scripts/ui/notebook_ui.gd")
const Cast = preload("res://scripts/cast.gd")
const Crosshair = preload("res://scripts/ui/crosshair.gd")
const Style = preload("res://scripts/ui/style.gd")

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
var target := {}
var finished := false
var crosshair
var outline_mat: ShaderMaterial
var object_names := {}
var clock_plate: PanelContainer
var clock_reel: Label
var clock_time: Label
var headless := DisplayServer.get_name() == "headless"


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
	var hud := CanvasLayer.new()
	hud.layer = 5
	add_child(hud)
	crosshair = Crosshair.new()
	hud.add_child(crosshair)
	# The story clock, top left, counted like an edit timeline: hours, minutes, seconds, frames.
	clock_plate = PanelContainer.new()
	clock_plate.add_theme_stylebox_override("panel", Style.plate(0.82, 14, 16, 7, 8))
	clock_plate.position = Vector2(40, 32)
	clock_plate.visible = false
	hud.add_child(clock_plate)
	var clock_row := HBoxContainer.new()
	clock_row.add_theme_constant_override("separation", 14)
	clock_plate.add_child(clock_row)
	clock_reel = Style.caps("")
	clock_row.add_child(clock_reel)
	clock_time = Style.caps("", Style.LINEN)
	clock_row.add_child(clock_time)
	outline_mat = ShaderMaterial.new()
	outline_mat.shader = load("res://shaders/outline.gdshader")
	object_names = JSON.parse_string(FileAccess.get_file_as_string("res://story/object_names.json"))
	book = NotebookUI.new()
	add_child(book)
	evening = StoryPlayer.new()
	add_child(evening)
	evening.setup(self, dialogue, book)
	var auto := "--autotest" in OS.get_cmdline_user_args() or get_parent().name == "RouteTest"
	dialogue.auto = auto
	book.auto = auto
	if not evening.script_data.issues.is_empty():
		for i in evening.script_data.issues:
			push_warning("script.md line %d: %s" % [i["line"], i["text"]])
	if "--shot" in OS.get_cmdline_user_args() or get_parent().name in ["LayoutCheck", "RouteTest"]:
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
	# The cursor only shows when there is something to click: choices or the notebook.
	var want_cursor := book.is_open or dialogue.choices_box.get_child_count() > 0 or dialogue.title_up or debug
	var mode := Input.MOUSE_MODE_VISIBLE if want_cursor else Input.MOUSE_MODE_CONFINED_HIDDEN
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and Input.mouse_mode != mode and not headless:
		Input.mouse_mode = mode
	_update_clock()
	place_here = null
	var text := ""
	if busy() or finished:
		_set_target({})
		crosshair.visible = false
	else:
		crosshair.visible = true
		_set_target(find_target())
		for entry in evening.places_open():
			var loc: String = entry["sub"]["loc"]
			if near_place(loc):
				place_here = entry
				text = "E   %s" % (entry["sub"]["title"] if entry["sub"]["title"] != "" else loc)
				break
	dialogue.show_prompt(text)


func _update_clock() -> void:
	var ch: int = evening.chapter
	var on_screen: bool = ch >= 0 and evening.chapter_id() != "ending" and not finished and not dialogue.title_up \
		and not dialogue.card_up and not book.is_open and not dialogue.cover.visible
	clock_plate.visible = on_screen
	if on_screen:
		clock_reel.text = ("Reel " + String(evening.chapters[ch]["number"])).to_upper()
		clock_time.text = Style.timecode(evening.evening_clock())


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


# ---------- the crosshair: what Camille is looking at ----------

func find_target() -> Dictionary:
	# The person or story object under the crosshair, within reach. {} when there is nothing.
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return {}
	var c := get_viewport().get_visible_rect().size / 2.0
	var from := cam.project_ray_origin(c)
	var dir := cam.project_ray_normal(c)
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * 30.0)
	q.exclude = [body.get_rid()]
	for k in cast.people:
		q.exclude.append(cast.people[k]["body"].get_rid())
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	var wall: float = from.distance_to(hit["position"]) if not hit.is_empty() else 1e9
	var best := {}
	var best_d := 1e9
	var who: Dictionary = cast.pick(from, dir)
	if not who.is_empty() and who["dist"] <= wall + 0.3:
		best = {"kind": "person", "id": cast.person_key(who["name"]), "name": who["name"], "verb": "talk", "node": null}
		best_d = who["dist"]
	for id in evening.bindings:
		if id == "bouquet_mark" or (id == "bouquet_gap" and not revealed.has("Mark_BouquetGap")):
			continue
		for nm in evening.bindings[id]:
			if not by_name.has(nm):
				continue
			var n: Node3D = by_name[nm]
			if not n.is_visible_in_tree() and nm != "Mark_BouquetGap":
				continue
			if id == "retake_chair" and nm == "Prop_RetakeChair" and not revealed.has(nm):
				continue
			var p = _world_box(n).intersects_ray(from, dir)
			if p == null:
				continue
			var d := from.distance_to(p)
			if d < best_d and d <= wall + 0.35:
				var nm_verb: Array = object_names.get(id, [id.capitalize(), "look"])
				best = {"kind": "object", "id": id, "name": nm_verb[0], "verb": nm_verb[1], "node": n}
				best_d = d
	if best.is_empty():
		return {}
	var reach := REACH + 0.6 if best["kind"] == "person" else ARM
	if best_d > reach and not fly.noclip:
		best["far"] = true
	return best


func _set_target(t: Dictionary) -> void:
	# Corner marks frame the target on screen (they replaced the 3D outline).
	target = t
	if t.is_empty():
		crosshair.show_target("", "")
	elif t.get("far", false):
		crosshair.show_target(t["name"], "", _target_rect(t), true)
	else:
		crosshair.show_target(t["name"], t["verb"], _target_rect(t))
	cast.set_hover(t["id"] if not t.is_empty() and t["kind"] == "person" else "")


func _target_rect(t: Dictionary) -> Rect2:
	# The target's box on screen. People are framed head and shoulders, like a shot.
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return Rect2()
	var pts: Array = []
	if t["kind"] == "person":
		var head = cast.head_position(t["name"])
		if head == null:
			return Rect2()
		var right: Vector3 = cam.global_transform.basis.x * 0.24
		for p in [head - right + Vector3.UP * 0.2, head + right + Vector3.UP * 0.2, head - right - Vector3.UP * 0.34, head + right - Vector3.UP * 0.34]:
			pts.append(p)
	elif t.get("node", null) != null and is_instance_valid(t["node"]):
		var b: AABB = _world_box(t["node"])
		for i in 8:
			pts.append(b.get_endpoint(i))
	var rect := Rect2()
	var first := true
	for p in pts:
		if cam.is_position_behind(p):
			continue
		var s := cam.unproject_position(p)
		if first:
			rect = Rect2(s, Vector2.ZERO)
			first = false
		else:
			rect = rect.expand(s)
	if first:
		return Rect2()
	var view := get_viewport().get_visible_rect()
	rect = rect.intersection(view.grow(-24))
	var c := rect.get_center()
	var sz := Vector2(clamp(rect.size.x, 56.0, view.size.x * 0.5), clamp(rect.size.y, 44.0, view.size.y * 0.55))
	return Rect2(c - sz / 2.0, sz)


func _outline(n: Node3D, on: bool) -> void:
	var meshes: Array = n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D:
		meshes.append(n)
	for m in meshes:
		m.material_overlay = outline_mat if on else null


func interact(by_key := false) -> void:
	# E starts the scene for the place Camille is standing at (the prompt names it).
	# A click, or E with no place here, uses whatever is under the crosshair.
	if busy():
		return
	if by_key and place_here != null:
		evening.on_place(place_here)
		return
	if target.is_empty():
		return
	if target.get("far", false):
		dialogue.flash("Get closer.", 1.5)
		return
	if target["kind"] == "person":
		_talk_to(target["name"])
	else:
		evening.on_inspect(target["id"])


func _talk_to(who: String) -> void:
	for entry in evening.places_open():
		if String(entry["sub"]["title"]).begins_with(who) or String(entry["sub"]["key"]).find(who) >= 0:
			evening.on_place(entry)
			return
	if await evening.on_person(who):
		return
	dialogue.flash("%s has nothing to add right now." % who, 2.0)


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key and key.pressed and not key.echo:
		match key.physical_keycode:
			KEY_F12:
				_debug_panels(not debug)
				return
			KEY_E:
				interact(true)
				return
			KEY_TAB:
				if not busy():
					evening.open_notebook()
				return
			KEY_R:
				if finished:
					get_tree().reload_current_scene()
				return
	if busy() or finished:
		return
	var click := event as InputEventMouseButton
	if click and click.pressed and click.button_index == MOUSE_BUTTON_LEFT and not debug:
		interact()
		return
	if debug:
		super(event)
	elif key and key.pressed and key.physical_keycode == KEY_H:
		super(event)
	elif key and key.pressed and key.physical_keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _toast(text: String) -> void:
	if debug:
		super(text)


func ending_reached(id: String) -> void:
	# The end screen: the second toast, who sits in Henri's chair, the ending's name, and play again.
	var lines: Dictionary = evening.chapter_data.get("endings", {}).get(id, {})
	var seat_taken: bool = String(cast.data.get("endings", {}).get(id, {}).get("henri_chair", "")) != ""
	dialogue.end_screen(lines.get("label", id), lines.get("toast", ""), lines.get("chair", ""), seat_taken)
	finished = true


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
