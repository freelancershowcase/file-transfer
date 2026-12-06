extends Node3D
## The Nights We Tell: one playable night in the storytelling chamber (vertical slice).
## Mechanics: read the king (body language only), dawn light on the floor, Dunyazad's
## questions, point at the page to choose a telling, name her act, props as tale seeds,
## margin read-back, and the king's retelling at the start of the next night.

const A := "res://assets/"
const MaterialLib := preload("res://scripts/materials.gd")

signal picked(index: int)
signal advanced

var data: Dictionary
var props: Dictionary
var info: Dictionary
var room: Node3D
var cams: Dictionary = {}
var sun: DirectionalLight3D
var env: Environment
var lamps: Array[OmniLight3D] = []
var base_player: AnimationPlayer
var players: Dictionary = {}

# hidden listener state: the player only ever sees Shahryar's body
var C := 45.0   # curiosity
var S := 65.0   # suspicion of women (the frame's wound)
var night := 1
var scene_idx := 0
var dawn_t := 0.0
var chosen_edition: Dictionary = {}
var record := {"nights": [], "words": [], "answers": [], "retell": ""}
var told: Array = []
var stop_note := ""

var autoplay := false
var watch := false
var shots_dir := ""
var shot_n := 0

# UI
var ui: CanvasLayer
var sub_panel: PanelContainer
var sub_name: Label
var sub_text: RichTextLabel
var sub_note: Label
var cont_btn: Button
var choice_box: VBoxContainer
var hint: Label
var margin: PanelContainer
var margin_text: RichTextLabel
var debug: Label
var fade: ColorRect
var page_labels: Array[Label3D] = []
var page_areas: Array[Area3D] = []
var prop_areas: Dictionary = {}
var waiting_page := false
var waiting_seed := false
var hover_label: Label


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	autoplay = "--autoplay" in args
	watch = "--watch" in args
	for a in args:
		if a.begins_with("--shots="):
			shots_dir = a.substr(8)
	data = _json(A + "morgiana.json")
	props = _json(A + "props.json")
	info = _json(A + "scene_info.json")
	get_viewport().physics_object_picking = true
	_build_world()
	_build_ui()
	_run()


func _json(p: String) -> Dictionary:
	var f := FileAccess.open(p, FileAccess.READ)
	return JSON.parse_string(f.get_as_text()) if f else {}


# ------------------------------------------------------------------ coordinates
static func b2g(v: Array) -> Vector3:
	return Vector3(v[0], v[2], -v[1])


func cam_from_blender(m: Array, lens: float, sensor: float) -> Camera3D:
	var cam := Camera3D.new()
	var cb := Basis(Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0))
	var rb := Basis(Vector3(m[0][0], m[1][0], m[2][0]), Vector3(m[0][1], m[1][1], m[2][1]), Vector3(m[0][2], m[1][2], m[2][2]))
	cam.transform = Transform3D(cb * rb, cb * Vector3(m[0][3], m[1][3], m[2][3]))
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.fov = rad_to_deg(2.0 * atan(sensor / (2.0 * lens)))
	cam.near = 0.05
	return cam


# ------------------------------------------------------------------ world
func _build_world() -> void:
	room = (load(A + "chamber_cast.glb") as PackedScene).instantiate()
	add_child(room)
	var ml := MaterialLib.new()
	ml.load_lib(A + "materials.json")
	print("materials rebuilt: ", ml.apply(room))
	for n in room.find_children("*", "Node3D", true, false):
		var nm := String(n.name)
		if nm.begins_with("Closed-door") or nm.begins_with("Lunette above door") or nm.ends_with("hinge pivot"):
			n.visible = false
		if n is GeometryInstance3D and (nm.begins_with("Cyclorama") or nm.begins_with("Cypress")):
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# cameras from the Blender shots
	for k in info.get("cameras", {}):
		var c: Dictionary = info["cameras"][k]
		var cam := cam_from_blender(c["matrix"], c["lens"], c["sensor"])
		cam.name = k
		add_child(cam)
		cams[k.substr(0, 2)] = cam
	cams["02"].make_current()
	# light: a low warm room, lamps, and the moon or dawn through the lattice
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.05, 0.04, 0.05)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.42, 0.33, 0.28)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.1
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	for k in info.get("lights", {}):
		var l: Dictionary = info["lights"][k]
		if l["type"] == "SUN":
			continue
		var m: Array = l["matrix"]
		var o := OmniLight3D.new()
		o.position = Vector3(m[0][3], m[2][3], -m[1][3])
		var col: Array = l["color"]
		o.light_color = Color(col[0], col[1], col[2])
		var area: bool = l["type"] == "AREA"
		o.light_energy = clampf(float(l["energy"]) / (180.0 if area else 45.0), 0.05, 2.5)
		o.omni_range = 4.5 if area else 3.5
		o.omni_attenuation = 1.4
		add_child(o)
		if not area:
			lamps.append(o)
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 14.0
	sun.shadow_bias = 0.03
	add_child(sun)
	_set_dawn(0.0)
	# animation players: one per character and one for the page, sharing the imported clips
	var aps := room.find_children("*", "AnimationPlayer", true, false)
	if aps.size() > 0:
		base_player = aps[0]
		var prefix := {"Shahrazad": "Shahrazad · placement", "Dunyazad": "Dunyazad · placement", "Shahryar": "Shahryar · placement", "Page": "Page turn rig"}
		for who in prefix:
			var p := AnimationPlayer.new()
			p.name = who + "Player"
			base_player.get_parent().add_child(p)
			p.root_node = p.get_path_to(base_player.get_node(base_player.root_node))
			# the exporter fills every clip with rest-pose tracks for the other rigs: keep only this rig's tracks
			var lib := AnimationLibrary.new()
			for an in base_player.get_animation_list():
				var src: Animation = base_player.get_animation(an)
				var a: Animation = src.duplicate(true)
				for t in range(a.get_track_count() - 1, -1, -1):
					if not str(a.track_get_path(t)).begins_with(prefix[who]):
						a.remove_track(t)
				if a.get_track_count() > 0:
					lib.add_animation(an, a)
			p.add_animation_library("", lib)
			players[who] = p
		base_player.stop()
		_pose("Shahrazad", "Shahrazad_Kneel", 0.0)
		_pose("Dunyazad", "Dunyazad_Kneel", 0.0)
		_pose("Shahryar", "Shahryar_Listen", 0.0)
	_build_page()
	_build_props()


func _pose(who: String, anim: String, blend := 0.7) -> void:
	var p: AnimationPlayer = players.get(who)
	if p and p.has_animation(anim):
		p.play(anim, blend)


func _set_dawn(t: float) -> void:
	dawn_t = clampf(t, 0.0, 1.0)
	var wp: Vector3 = b2g_center("window")
	var start := Vector3(-0.3, 0.0, -0.4)
	var bed: Vector3 = b2g_center("daybed")
	var end := Vector3(bed.x - 0.55, 0.45, bed.z + 0.45)
	var target := start.lerp(end, dawn_t)
	sun.look_at_from_position(wp + (wp - target).normalized() * 6.0, target, Vector3.UP)
	sun.light_color = Color(0.55, 0.63, 0.95).lerp(Color(1.0, 0.72, 0.46), dawn_t)
	sun.light_energy = lerpf(0.9, 2.6, dawn_t)
	env.ambient_light_color = Color(0.36, 0.33, 0.38).lerp(Color(0.5, 0.38, 0.3), dawn_t)
	for l in lamps:
		l.light_energy = lerpf(1.6, 0.9, dawn_t)


func b2g_center(k: String) -> Vector3:
	var c: Array = props["props"][k]["center"]
	return Vector3(c[0], c[1], c[2])


# ------------------------------------------------------------------ book pages you can point at
func _build_page() -> void:
	for k in ["Left_Rect", "Right_Rect"]:
		var r: Dictionary = props[k]
		var o := Vector3(r["origin"][0], r["origin"][1], r["origin"][2])
		var z := Vector3(r["z"][0], r["z"][1], r["z"][2]).normalized()
		var x := Vector3(1, 0, 0)
		var y := z.cross(x).normalized()
		x = y.cross(z).normalized()
		var b := Basis(x, y, z)
		var area := Area3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.38, 0.44, 0.03)
		cs.shape = box
		area.add_child(cs)
		area.transform = Transform3D(b, o)
		area.input_ray_pickable = true
		add_child(area)
		var idx := page_areas.size()
		area.input_event.connect(func(_c, ev, _p, _n, _s): _page_clicked(ev, idx))
		page_areas.append(area)
		var lab := Label3D.new()
		lab.transform = Transform3D(b, o + z * 0.006)
		lab.pixel_size = 0.0011
		lab.font_size = 34
		lab.outline_size = 0
		lab.modulate = Color(0.24, 0.12, 0.08)
		lab.width = 300.0
		lab.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lab.double_sided = false
		lab.visible = false
		add_child(lab)
		page_labels.append(lab)


func _page_clicked(ev: InputEvent, idx: int) -> void:
	if waiting_page and ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		picked.emit(idx)


func _build_props() -> void:
	for k in data["seeds"]:
		if not props["props"].has(k):
			continue
		var p: Dictionary = props["props"][k]
		var area := Area3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		var s: Array = p["size"]
		box.size = Vector3(max(s[0], 0.25), max(s[1], 0.25), max(s[2], 0.25)) * 1.1
		cs.shape = box
		area.add_child(cs)
		area.position = Vector3(p["center"][0], p["center"][1], p["center"][2])
		area.input_ray_pickable = false
		add_child(area)
		area.input_event.connect(func(_c, ev, _p, _n, _s): _prop_clicked(ev, k))
		area.mouse_entered.connect(func(): _prop_hover(k, true))
		area.mouse_exited.connect(func(): _prop_hover(k, false))
		prop_areas[k] = area


func _prop_hover(k: String, on: bool) -> void:
	if waiting_seed:
		hover_label.text = data["seeds"][k]["title"] if on else ""


func _prop_clicked(ev: InputEvent, k: String) -> void:
	if waiting_seed and ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		picked.emit(data["seeds"].keys().find(k))


# ------------------------------------------------------------------ UI
func _build_ui() -> void:
	ui = CanvasLayer.new()
	add_child(ui)
	var theme := Theme.new()
	theme.default_font_size = 19
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = theme
	ui.add_child(root)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.09, 0.06, 0.05, 0.86)
	sb.set_content_margin_all(18)
	sub_panel = PanelContainer.new()
	sub_panel.add_theme_stylebox_override("panel", sb)
	sub_panel.anchor_left = 0.02; sub_panel.anchor_right = 0.45
	sub_panel.anchor_top = 0.55; sub_panel.anchor_bottom = 0.97
	root.add_child(sub_panel)
	var v := VBoxContainer.new()
	sub_panel.add_child(v)
	sub_name = Label.new()
	sub_name.add_theme_color_override("font_color", Color(0.93, 0.74, 0.45))
	v.add_child(sub_name)
	sub_text = RichTextLabel.new()
	sub_text.bbcode_enabled = true
	sub_text.fit_content = false
	sub_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sub_text.add_theme_color_override("default_color", Color(0.95, 0.91, 0.84))
	v.add_child(sub_text)
	var row := HBoxContainer.new()
	v.add_child(row)
	sub_note = Label.new()
	sub_note.add_theme_font_size_override("font_size", 14)
	sub_note.add_theme_color_override("font_color", Color(0.7, 0.62, 0.55))
	sub_note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sub_note.clip_text = true
	sub_note.custom_minimum_size = Vector2(10, 0)
	row.add_child(sub_note)
	cont_btn = Button.new()
	cont_btn.text = "Continue"
	cont_btn.pressed.connect(func(): advanced.emit())
	row.add_child(cont_btn)
	choice_box = VBoxContainer.new()
	choice_box.anchor_left = 0.68; choice_box.anchor_right = 0.98
	choice_box.anchor_top = 0.40; choice_box.anchor_bottom = 0.97
	choice_box.alignment = BoxContainer.ALIGNMENT_END
	choice_box.add_theme_constant_override("separation", 8)
	root.add_child(choice_box)
	hint = Label.new()
	hint.position = Vector2(24, 18)
	hint.add_theme_color_override("font_color", Color(0.98, 0.9, 0.75))
	hint.add_theme_constant_override("outline_size", 6)
	hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	root.add_child(hint)
	hover_label = Label.new()
	hover_label.position = Vector2(24, 52)
	hover_label.add_theme_color_override("font_color", Color(1, 0.85, 0.55))
	hover_label.add_theme_constant_override("outline_size", 6)
	hover_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	root.add_child(hover_label)
	var ms := sb.duplicate()
	ms.bg_color = Color(0.93, 0.88, 0.78, 0.97)
	margin = PanelContainer.new()
	margin.add_theme_stylebox_override("panel", ms)
	margin.anchor_left = 0.56; margin.anchor_right = 0.98
	margin.anchor_top = 0.04; margin.anchor_bottom = 0.66
	margin.visible = false
	root.add_child(margin)
	margin_text = RichTextLabel.new()
	margin_text.bbcode_enabled = true
	margin_text.add_theme_color_override("default_color", Color(0.22, 0.13, 0.09))
	margin_text.add_theme_font_size_override("normal_font_size", 16)
	margin.add_child(margin_text)
	debug = Label.new()
	debug.position = Vector2(24, 690)
	debug.add_theme_font_size_override("font_size", 13)
	debug.visible = false
	root.add_child(debug)
	fade = ColorRect.new()
	fade.color = Color(0, 0, 0, 1)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(fade)
	sub_panel.visible = false


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed:
		match ev.keycode:
			KEY_1: cams["01"].make_current()
			KEY_2: cams["02"].make_current()
			KEY_3: cams["03"].make_current()
			KEY_M: margin.visible = not margin.visible; _fill_margin()
			KEY_F3: debug.visible = not debug.visible
			KEY_SPACE, KEY_ENTER:
				if cont_btn.visible and sub_panel.visible:
					advanced.emit()


func _process(_d: float) -> void:
	if debug.visible:
		debug.text = "curiosity %d  suspicion %d  dawn %.2f  night %d  scene %d" % [C, S, dawn_t, night, scene_idx]


# ------------------------------------------------------------------ small UI helpers
func say(speaker: String, text: String, note := "", wait := true) -> void:
	sub_panel.visible = true
	sub_name.text = speaker
	sub_text.text = text
	sub_note.text = note
	sub_text.visible_ratio = 0.0
	var tw := create_tween()
	tw.tween_property(sub_text, "visible_ratio", 1.0, clampf(text.length() / 260.0, 0.4, 2.6))
	cont_btn.visible = wait
	if wait:
		if autoplay:
			await get_tree().create_timer(clampf(text.length() / 30.0, 2.5, 9.0) if watch else 0.15).timeout
		else:
			await advanced
		tw.kill()


func choose(options: Array, prompt := "") -> int:
	for c in choice_box.get_children():
		c.queue_free()
	if prompt != "":
		var l := Label.new()
		l.text = prompt
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_constant_override("outline_size", 6)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
		choice_box.add_child(l)
	for i in options.size():
		var b := Button.new()
		b.text = options[i]
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		var idx := i
		b.pressed.connect(func(): picked.emit(idx))
		choice_box.add_child(b)
	cont_btn.visible = false
	var r: int
	if autoplay:
		await get_tree().create_timer(2.0 if watch else 0.2).timeout
		r = _auto_pick(options.size())
	else:
		r = await picked
	for c in choice_box.get_children():
		c.queue_free()
	return r


func _auto_pick(n: int) -> int:
	return (scene_idx + night) % n


func shot(tag: String) -> void:
	if shots_dir == "":
		return
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	shot_n += 1
	img.save_png("%s/%02d_%s.png" % [shots_dir, shot_n, tag])


func fade_to(a: float, t := 0.8) -> void:
	var tw := create_tween()
	tw.tween_property(fade, "color:a", a, t)
	await tw.finished


func react(dc: float, ds: float, sit_up := false) -> void:
	C = clampf(C + dc, 0, 100)
	S = clampf(S + ds, 0, 100)
	var pose := "Shahryar_Listen"
	if S > 72:
		pose = "Shahryar_TurnAway"
	elif C > 68:
		pose = "Shahryar_LeanIn"
	elif C < 30:
		pose = "Shahryar_LeanBack"
	if sit_up:
		_pose("Shahryar", "Shahryar_SitUp", 0.35)
		get_tree().create_timer(0.1 if autoplay else 1.2).timeout.connect(func(): _pose("Shahryar", pose, 0.9))
	else:
		_pose("Shahryar", pose, 0.9)


func describe_king() -> String:
	var a := "He listens closely" if C > 65 else ("He is listening" if C > 35 else "He is restless")
	var b := ", and Morgiana is a person to him now, not a warning about women." if S < 40 else (", though he still waits for the woman in the tale to betray someone." if S < 70 else ", and every woman in the tale still looks to him like his first wife.")
	return a + b


func ed_short(code: String) -> String:
	return "Housman" if code == "hs" else ("Wiggin & Smith" if code == "wg" else code)


# ------------------------------------------------------------------ the night
func _run() -> void:
	await get_tree().process_frame
	cams["01"].make_current()
	await fade_to(0.0, 1.2)
	await shot("doorway")
	await get_tree().create_timer(0.2 if (autoplay and not watch) else 2.5).timeout
	await fade_to(1.0, 0.5)
	cams["02"].make_current()
	await fade_to(0.0, 0.6)
	_pose("Dunyazad", "Dunyazad_Ask")
	await say("Dunyazad", data["frame_open"], "Room line, adaptation")
	_pose("Dunyazad", "Dunyazad_Kneel")
	await _choose_seed()
	await _tell(1)
	await _read_back()
	night = 2
	await fade_to(1.0, 1.0)
	_set_dawn(0.0)
	await fade_to(0.0, 1.0)
	await _retell()
	await _tell(2)
	await _binding()


func _choose_seed() -> void:
	hint.text = "Choose what tonight's tale grows from: point at something in the room."
	cams["01"].make_current()
	for k in prop_areas:
		prop_areas[k].input_ray_pickable = true
	waiting_seed = true
	await shot("seed")
	var keys: Array = data["seeds"].keys()
	var tries := 0
	while true:
		var i: int
		tries += 1
		if autoplay:
			await get_tree().create_timer(0.2).timeout
			i = keys.find("lamp") if tries == 1 else keys.find("ewer")
		else:
			i = await picked
		var seed: Dictionary = data["seeds"][keys[i]]
		if seed.get("locked", false):
			margin.visible = true
			margin_text.text = "[b]%s[/b]\n\n%s" % [seed["title"], seed["margin"]]
			hover_label.text = "Not tonight. Choose again."
			await shot("locked_seed")
			continue
		margin.visible = false
		hover_label.text = ""
		break
	waiting_seed = false
	for k in prop_areas:
		prop_areas[k].input_ray_pickable = false
	hint.text = ""
	cams["02"].make_current()
	await say("Shahrazad", data["seeds"]["ewer"]["line"] + " Listen, then, to the tale of Ali Baba, and of Morgiana, who saw what the men missed.", "Room line, adaptation")
	react(data["pick_reactions"]["C"], data["pick_reactions"]["S"])


func _option_ok(o: Dictionary) -> bool:
	for k in o["requires"]:
		if chosen_edition.get(k, "") != o["requires"][k]:
			return false
	return true


func _tell(n: int) -> void:
	var scenes: Array = data["scenes"]
	var steps := 0
	var dawn_total: int = data["dawn_scenes"] if n == 1 else scenes.size() - scene_idx
	while scene_idx < scenes.size():
		var sc: Dictionary = scenes[scene_idx]
		var sid: String = sc["id"]
		if data["dunyazad"].has(sid):
			await _dunyazad(sid)
		var opts: Array = sc["options"].filter(func(o): return _option_ok(o))
		var opt: Dictionary = opts[0]
		if sc["keep"] and opts.size() > 1:
			var pi: int = await _page_choice(sc, opts)
			opt = opts[pi]
		chosen_edition[sid] = opt["edition"]
		told.append({"night": n, "id": sid, "heading": sc["heading"], "edition": opt["edition"], "chosen": sc["keep"] and opts.size() > 1, "label": opt["label"]})
		await _narrate(sc, opt)
		if data["acts"].has(sid):
			await _name_act(sid)
		_turn_page()
		scene_idx += 1
		steps += 1
		_set_dawn(float(steps) / float(dawn_total))
		await shot("scene_%s" % sid)
		if n == 1:
			if dawn_t >= 1.0:
				stop_note = "Dawn reached the king's daybed after \"%s\"." % sc["heading"]
				await say("", "The first light touches the king's daybed. Shahrazad stops.", "")
				break
			if dawn_t >= 0.6 and (sc["keep"] or data["acts"].has(sid)):
				hint.text = "The light from the window is close to the king."
				var c: int = await choose(["Stop here, on this moment", "Tell one more scene"], "Dawn is coming. Where does Shahrazad stop?")
				hint.text = ""
				if c == 0:
					stop_note = "Shahrazad chose to stop after \"%s\"." % sc["heading"]
					react(12, -2, true)
					break
	if n == 2 and scene_idx >= scenes.size():
		stop_note = "The tale is finished."


func _page_choice(sc: Dictionary, opts: Array) -> int:
	hint.text = "Point at a page: how does Shahrazad tell this?"
	for i in 2:
		page_labels[i].text = "%s\n\n(%s)" % [opts[i]["label"], ed_short(opts[i]["edition"])]
		page_labels[i].visible = true
	_pose("Shahrazad", "Shahrazad_Point", 0.5)
	waiting_page = true
	get_tree().create_timer(0.05).timeout.connect(func(): shot("page_%s" % sc["id"]))
	var r: int = await choose(["Left page: " + opts[0]["label"], "Right page: " + opts[1]["label"]], sc["heading"])
	waiting_page = false
	for l in page_labels:
		l.visible = false
	hint.text = ""
	_pose("Shahrazad", "Shahrazad_Kneel", 0.6)
	react(4, 0, true)
	return r


func _narrate(sc: Dictionary, opt: Dictionary) -> void:
	var pages: Array = opt["pages"]
	var note := "%s  |  %s  |  %s" % [sc["heading"], ed_short(opt["edition"]), data["editions"][opt["edition"]]]
	var show_pages := pages if sc["keep"] else pages.slice(0, 1)
	for i in show_pages.size():
		var t: String = show_pages[i]
		if not sc["keep"] and pages.size() > 1:
			t += " [color=#b9a58c][i](The rest of this scene is in the book.)[/i][/color]"
		await say("Shahrazad", t, note)


func _turn_page() -> void:
	var p: AnimationPlayer = players.get("Page")
	if p and p.has_animation("PageTurn_LeftToRight"):
		p.play("PageTurn_LeftToRight", 0.0)
		p.seek(0.0, true)
		p.animation_finished.connect(func(_n): p.seek(0.0, true); p.pause(), CONNECT_ONE_SHOT)


func _dunyazad(sid: String) -> void:
	var q: Dictionary = data["dunyazad"][sid]
	_pose("Dunyazad", "Dunyazad_Ask", 0.5)
	await say("Dunyazad", q["q"], "Room line, adaptation", false)
	var opts: Array = []
	for a in q["answers"]:
		opts.append(a["a"])
	opts.append("Later. Listen first.")
	var c: int = await choose(opts, "")
	if c < q["answers"].size():
		var a: Dictionary = q["answers"][c]
		record["answers"].append({"q": q["q"], "a": a["a"]})
		react(a["C"], a["S"])
	else:
		record["answers"].append({"q": q["q"], "a": "(she asked her to wait)"})
		react(-2, 0)
	_pose("Dunyazad", "Dunyazad_Kneel", 0.6)


func _name_act(sid: String) -> void:
	var act: Dictionary = data["acts"][sid]
	var opts: Array = []
	for w in act["words"]:
		opts.append(w["w"].substr(0, 1).to_upper() + w["w"].substr(1))
	await shot("name_%s" % sid)
	var c: int = await choose(opts, act["prompt"])
	var w: Dictionary = act["words"][c]
	record["words"].append({"scene": sid, "word": w["w"]})
	await say("Shahrazad", "And that, my lord, was %s." % w["w"], "Her word for Morgiana's act")
	react(w["C"], w["S"], true)


func _fill_margin() -> void:
	var t := "[b]The margin[/b]\n"
	for n in [1, 2]:
		var rows := told.filter(func(r): return r["night"] == n)
		if rows.is_empty():
			continue
		t += "\n[b]Night %d[/b]\n" % n
		for r in rows:
			t += ("• %s  [i]%s[/i]%s\n" % [r["heading"], ed_short(r["edition"]), ("  (your choice: %s)" % r["label"]) if r["chosen"] else ""])
	if not record["words"].is_empty():
		t += "\n[b]Her words[/b]\n"
		for w in record["words"]:
			t += "• %s: %s\n" % [w["scene"], w["word"]]
	if not record["answers"].is_empty():
		t += "\n[b]Dunyazad asked[/b]\n"
		for a in record["answers"]:
			t += "• %s\n   %s\n" % [a["q"], a["a"]]
	if stop_note != "":
		t += "\n[b]Dawn[/b]\n%s\n" % stop_note
	if record["retell"] != "":
		t += "\n[b]The king's retelling[/b]\n%s\n" % record["retell"]
	t += "\n[b]The king[/b]\n%s\n" % describe_king()
	t += "\n[b]Where this tale comes from[/b]\n%s\n\n[color=#7a6450]%s[/color]" % [data["provenance"], data["note"]]
	margin_text.text = t


func _read_back() -> void:
	sub_panel.visible = false
	margin.visible = true
	_fill_margin()
	hint.text = "Read back: the margin keeps what you told tonight. Press M to open it again later."
	await shot("read_back")
	await choose(["Next night"], "")
	margin.visible = false
	hint.text = ""


func _retell() -> void:
	var words: Array = record["words"].map(func(w): return w["word"])
	var rule: Dictionary = data["retell"][1]
	for r in data["retell"]:
		for w in r["if_words"]:
			if w in words:
				rule = r
				break
		if rule == r:
			break
	_pose("Shahryar", "Shahryar_SitUp", 0.5)
	await say("Shahryar", rule["line"], "The king retells last night's tale", false)
	await shot("retell")
	var opts: Array = rule["options"].map(func(o): return o["a"])
	var c: int = await choose(opts, "How does Shahrazad answer?")
	var o: Dictionary = rule["options"][c]
	record["retell"] = "He said: \"%s\" She answered: %s" % [rule["line"], o["a"]]
	react(o["C"], o["S"])


func _binding() -> void:
	sub_panel.visible = false
	_fill_margin()
	margin.visible = true
	margin_text.text += "\n\n[b]The chapter is bound.[/b] Replay to tell it differently; the margin keeps every telling."
	hint.text = "End of the slice."
	var f := FileAccess.open("user://telling.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"told": told, "record": record, "curiosity": C, "suspicion": S}, "  "))
	await shot("binding")
	if autoplay:
		get_tree().quit()
