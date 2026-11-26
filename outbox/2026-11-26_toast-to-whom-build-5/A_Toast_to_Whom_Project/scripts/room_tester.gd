extends Node3D
## Rochebrune room tester for The Second Toast.
## It loads the room, wires up the fire, and runs a checklist on screen.
## Press F1 while the game runs to show or hide the key list.

const FlyCam = preload("res://scripts/fly_camera.gd")
const Camille = preload("res://scripts/camille.gd")

const ROOM_PATH := "res://room/Rochebrune_Dining_Room.glb"
const SKY_PATH := "res://sky/rochebrune_blue_hour.hdr"
const FLAME_SHADER := "res://fire/fire.gdshader"
const FLAME_TEX := "res://fire/flame.png"
const NOISE_TEX := "res://fire/flame_noise.png"

# Every node the story needs. If one is missing, the checklist says which.
const STORY_NODES := [
	"Decor_FamilyPhotograph", "Henri_head_chair", "Prop_AppointmentBook", "Prop_ChessSet",
	"Prop_CigaretteCase", "Prop_ClaireSuitcase", "Prop_Correspondence", "Prop_FloodLifeJacket",
	"Prop_MemorialProgram", "Prop_PhotographerCamera", "Prop_PocketWatch", "Prop_PortraitPriceCard",
	"Prop_ReelTin", "Prop_RetakeChair", "Prop_ServiceScreen", "Prop_SurveyorBinoculars",
	"Prop_VoicemailTape", "Mark_BouquetGap",
]
const OTHER_NODES := [
	"Dressing_ConsoleBouquet", "Mark_BouquetMoved", "Walk_Spawn",
	"CAM_Wake_Wide", "CAM_Sideboard_Inspection", "CAM_Birthday_Locked",
	"Fire_Flame_A", "Fire_Flame_B", "Fire_Flame_C",
]
# Glass and liquid materials. Godot doesn't read Blender's "transmission" glass,
# so without this they would look like solid plastic.
const GLASS := [
	"wine_bottles_01_glass_yellow", "wine_bottles_01_wine_clear", "wine_bottles_01_glass_orange",
	"wine_bottles_01_wine_red", "wine_bottles_01_glass_clear", "wine_bottles_01_wine_light_red",
	"wine_bottles_01_glass_green", "Clear crystal", "Vase water tint", "Camera_01_lens",
]
# A node counts as a story object if its Blender custom properties include one of these.
const STORY_KEYS := ["story_id", "clickable", "evidence_group", "story", "scene_id"]

var room: Node3D
var fly: FlyCam
var by_name := {}          # node name -> node, for every node in the room
var story := {}            # node name -> node, only story objects
var lights: Array = []
var base_energy := {}
var light_scale := 1.95       # Yas's pick from the first test
var body: Camille
var env: Environment
var fill_scale := 1.0
var fps_label: Label
var flames: Array = []
var fire_lights: Array = []
var fire_on := true
var cams: Array = []
var cam_index := -1        # -1 means the fly camera
var revealed := {}         # hidden objects the tester has revealed
var bouquet_pending := false
var selection: MeshInstance3D
var checks_label: RichTextLabel
var info_label: RichTextLabel
var help_panel: PanelContainer
var toast_label: Label
var toast_time := 0.0


func _ready() -> void:
	_make_ui()
	var packed = load(ROOM_PATH)
	if packed == null:
		checks_label.text = "[color=#ff6b6b]FAIL[/color]  Could not load %s.\nIs the .glb inside the room folder?" % ROOM_PATH
		return
	room = packed.instantiate()
	add_child(room)
	_make_environment()
	_collect(room)
	_set_up_lights()
	_set_up_glass(room)
	_set_up_fire()
	_hide_start_hidden()
	_make_camera()
	_make_selection_box()
	_run_checks()


# ---------- building the scene ----------

func _make_environment() -> void:
	env = Environment.new()
	var sky_tex = load(SKY_PATH)
	if sky_tex:
		var pano := PanoramaSkyMaterial.new()
		pano.panorama = sky_tex
		var sky := Sky.new()
		sky.sky_material = pano
		env.background_mode = Environment.BG_SKY
		env.sky = sky
	# A dim, cool room fill so the lamps and the fire do the real work (the Knives Out look).
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.30, 0.31, 0.38)
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.6
	env.glow_bloom = 0.05
	_apply_fill()
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)


func _make_camera() -> void:
	# A safety floor at floor level, in case a gap in the room's collision lets her fall.
	var floor_body := StaticBody3D.new()
	var floor_shape := CollisionShape3D.new()
	floor_shape.shape = WorldBoundaryShape3D.new()
	floor_body.add_child(floor_shape)
	add_child(floor_body)

	var cam := FlyCam.new()
	fly = cam
	cam.near = 0.05
	cam.far = 60.0
	var wide = by_name.get("CAM_Wake_Wide")
	if wide is Camera3D:
		cam.fov = wide.fov
		cam.base_fov = wide.fov
	body = Camille.new()
	add_child(body)
	body.setup(cam)
	var spawn = by_name.get("Walk_Spawn")
	var start := Vector3(0.75, 0.0, 4.25)
	if spawn is Node3D:
		start = spawn.global_position
	body.global_position = Vector3(start.x, 0.02, start.z)
	cam.yaw = 0.0              # facing the fireplace
	cam.pitch = -0.08          # a slight downward gaze, like looking at the table
	cam.current = true


func _collect(n: Node) -> void:
	by_name[String(n.name)] = n
	if n is Light3D:
		lights.append(n)
		if String(n.name).begins_with("Fire"):
			fire_lights.append(n)
	if n is Camera3D:
		cams.append(n)
		n.near = 0.05
		n.far = 60.0
	if String(n.name).begins_with("Fire_Flame"):
		if n is MeshInstance3D:
			flames.append(n)
		for m in n.find_children("*", "MeshInstance3D", true, false):
			flames.append(m)
	var ex := _extras(n)
	for k in STORY_KEYS:
		if ex.has(k):
			story[String(n.name)] = n
			break
	if String(n.name) == "Mark_BouquetGap":
		story["Mark_BouquetGap"] = n
	for c in n.get_children():
		_collect(c)


func _extras(n: Node) -> Dictionary:
	# Blender custom properties arrive in Godot as metadata called "extras".
	if n.has_meta("extras"):
		var e = n.get_meta("extras")
		if e is Dictionary:
			return e
	return {}


func _set_up_lights() -> void:
	# Blender exports light strength in physical units, which Godot reads as far too bright.
	# Scale them all together so the brightest one has an energy of 2.5; the balance stays the same.
	var brightest := 0.0
	for l in lights:
		brightest = max(brightest, l.light_energy)
	var fit := 1.0
	if brightest > 20.0:
		fit = 2.0 / brightest
	for l in lights:
		base_energy[l] = l.light_energy * fit
		if l is OmniLight3D:
			l.omni_range = 9.0
		var nm := String(l.name)
		# Shadows cost the most frame time, so only the chandelier and the fire cast them.
		l.shadow_enabled = nm.begins_with("Chandelier") or nm == "Fire hearth fill"
	_apply_light_scale()


func _apply_fill() -> void:
	env.ambient_light_energy = 0.10 * fill_scale
	env.background_energy_multiplier = 1.0 * fill_scale


func _apply_light_scale() -> void:
	for l in lights:
		l.light_energy = base_energy[l] * light_scale


func _set_up_glass(n: Node) -> void:
	for m in n.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var mat = m.mesh.surface_get_material(i)
			if mat is BaseMaterial3D and GLASS.has(mat.resource_name):
				mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				var c: Color = mat.albedo_color
				c.a = 0.28
				mat.albedo_color = c
				mat.roughness = 0.05


func _set_up_fire() -> void:
	var shader = load(FLAME_SHADER)
	var seeds := [0.0, 3.1, 7.4]
	var i := 0
	for m in flames:
		var mat := ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("flame_texture", load(FLAME_TEX))
		mat.set_shader_parameter("noise_texture", load(NOISE_TEX))
		mat.set_shader_parameter("seed", seeds[i % 3])
		m.material_override = mat
		i += 1


func _hide_start_hidden() -> void:
	for nm in story:
		if _extras(story[nm]).get("start_hidden", false):
			story[nm].visible = false


func _make_selection_box() -> void:
	selection = MeshInstance3D.new()
	selection.mesh = BoxMesh.new()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(1.0, 0.78, 0.25, 0.22)
	mat.no_depth_test = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	selection.material_override = mat
	selection.visible = false
	add_child(selection)


# ---------- the checklist ----------

func _run_checks() -> void:
	var lines: Array[String] = ["[b]Room checklist[/b]  (press T to run it again)"]
	lines.append(_line(room != null, "Room file loads"))

	var missing: Array[String] = []
	for nm in STORY_NODES + OTHER_NODES:
		if not by_name.has(nm):
			missing.append(nm)
	var found := STORY_NODES.size() + OTHER_NODES.size() - missing.size()
	var detail := "" if missing.is_empty() else "  missing: " + ", ".join(missing)
	lines.append(_line(missing.is_empty(), "Story nodes found: %d of %d%s" % [found, STORY_NODES.size() + OTHER_NODES.size(), detail]))

	var with_data := 0
	for nm in STORY_NODES:
		if by_name.has(nm) and not _extras(by_name[nm]).is_empty():
			with_data += 1
	lines.append(_line(with_data == STORY_NODES.size(), "Story info (Blender custom properties) arrived: %d of %d" % [with_data, STORY_NODES.size()]))

	var watch_hidden: bool = by_name.has("Prop_PocketWatch") and not by_name["Prop_PocketWatch"].visible
	var chess_hidden: bool = by_name.has("Prop_ChessSet") and not by_name["Prop_ChessSet"].visible
	lines.append(_line(watch_hidden and chess_hidden, "Pocket watch and chess set start hidden"))

	lines.append(_line(flames.size() == 3, "Fire: %d of 3 flame planes animated" % flames.size()))
	lines.append(_line(lights.size() == 13, "Lights: %d of 13" % lights.size()))
	lines.append(_line(cams.size() >= 3, "Story cameras: %d of 3" % cams.size()))

	var bodies := room.find_children("*", "StaticBody3D", true, false).size() if room else 0
	lines.append(_line(bodies >= 33, "Collision shapes: %d of 33" % bodies))

	var photo_ok := false
	if by_name.has("Decor_FamilyPhotograph"):
		for m in by_name["Decor_FamilyPhotograph"].find_children("*", "MeshInstance3D", true, false):
			if m.mesh == null:
				continue
			for i in m.mesh.get_surface_count():
				var mat = m.mesh.surface_get_material(i)
				if mat is BaseMaterial3D and mat.albedo_texture != null:
					photo_ok = true
	lines.append(_line(photo_ok, "Family photograph has its picture"))

	checks_label.text = "\n".join(lines)
	print("\n".join(lines).replace("[color=#7cd67c]", "").replace("[color=#ff6b6b]", "").replace("[/color]", "").replace("[b]", "").replace("[/b]", ""))


func _line(ok: bool, text: String) -> String:
	return ("[color=#7cd67c]PASS[/color]  " if ok else "[color=#ff6b6b]FAIL[/color]  ") + text


# ---------- clicking on things ----------

func _pick(mouse: Vector2) -> void:
	var cam := get_viewport().get_camera_3d()
	var from := cam.project_ray_origin(mouse)
	var dir := cam.project_ray_normal(mouse)
	# The nearest wall or furniture collision, so we don't pick things behind walls.
	var query := PhysicsRayQueryParameters3D.create(from, from + dir * 60.0)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	var wall := 1e9
	if not hit.is_empty():
		wall = from.distance_to(hit["position"])

	var best = null
	var best_d := 1e9
	for nm in story:
		var n: Node3D = story[nm]
		if not _is_present(n):
			continue
		var box := _world_box(n)
		var p = box.intersects_ray(from, dir)
		if p == null:
			continue
		var d := from.distance_to(p)
		if d < best_d and d <= wall + 0.35:
			best_d = d
			best = n
	if best == null:
		selection.visible = false
		info_label.text = "Nothing with a story here. Click right on an object."
		return
	var b := _world_box(best)
	selection.global_position = b.get_center()
	selection.scale = b.size + Vector3(0.02, 0.02, 0.02)
	selection.visible = true
	_show_info(best)


func _is_present(n: Node3D) -> bool:
	var nm := String(n.name)
	if nm == "Mark_BouquetGap":
		return revealed.has(nm)
	return n.is_visible_in_tree()


func _world_box(n: Node3D) -> AABB:
	var have := false
	var box := AABB()
	var meshes: Array = n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D:
		meshes.append(n)
	for m in meshes:
		var b: AABB = m.global_transform * m.get_aabb()
		box = b if not have else box.merge(b)
		have = true
	if not have:
		box = AABB(n.global_position - Vector3(0.2, 0.0, 0.2), Vector3(0.4, 0.45, 0.4))
	# Small things (the pocket watch, the price card) get a slightly bigger click target.
	var grow := (Vector3(0.08, 0.08, 0.08) - box.size).max(Vector3.ZERO)
	return box.grow(0.0) if grow == Vector3.ZERO else AABB(box.position - grow / 2.0, box.size + grow)


func _show_info(n: Node3D) -> void:
	var ex := _extras(n)
	var out: Array[String] = ["[b]%s[/b]" % n.name]
	for k in ex:
		if "." in String(k) or k == "replaceable" or k == "pivot":
			continue
		out.append("[color=#c8b07a]%s:[/color] %s" % [k, str(ex[k])])
	var unlock := str(ex.get("unlock", ""))
	if unlock != "":
		out.append("[i]In the game this stays locked until: %s[/i]" % unlock)
	info_label.text = "\n".join(out)
	print("\n".join(out).replace("[b]", "").replace("[/b]", "").replace("[i]", "").replace("[/i]", "").replace("[color=#c8b07a]", "").replace("[/color]", ""))


# ---------- reveals ----------

func _reveal(nm: String) -> void:
	if not by_name.has(nm):
		_toast("%s isn't in the room file." % nm)
		return
	by_name[nm].visible = true
	revealed[nm] = true
	_toast("%s revealed." % nm)


func _reveal_chess() -> void:
	_reveal("Prop_ChessSet")
	bouquet_pending = true
	_toast("Chess set is out. The bouquet moves the moment it's off screen. Look away, then look back.")


func _process(delta: float) -> void:
	if fps_label:
		fps_label.text = "%d FPS" % Engine.get_frames_per_second()
	_story_camera_head_look(delta)
	if toast_time > 0.0:
		toast_time -= delta
		if toast_time <= 0.0:
			toast_label.text = ""
	if bouquet_pending and by_name.has("Dressing_ConsoleBouquet") and by_name.has("Mark_BouquetMoved"):
		var bq: Node3D = by_name["Dressing_ConsoleBouquet"]
		var cam := get_viewport().get_camera_3d()
		var box := _world_box(bq)
		if not cam.is_position_in_frustum(box.get_center()):
			var base := Vector3(box.get_center().x, box.position.y, box.get_center().z)
			var offset := bq.global_position - base
			bq.global_position = by_name["Mark_BouquetMoved"].global_position + offset
			bouquet_pending = false
			revealed["Mark_BouquetGap"] = true
			print("Bouquet moved to the window sill while the camera looked away.")


# ---------- keys ----------

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			_pick(event.position)
		return
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return
	match key.physical_keycode:
		KEY_F1:
			help_panel.visible = not help_panel.visible
		KEY_1:
			_reveal("Prop_PocketWatch")
		KEY_2:
			_reveal_chess()
		KEY_F:
			fire_on = not fire_on
			for m in flames:
				m.visible = fire_on
			for l in fire_lights:
				l.visible = fire_on
			_toast("Fire " + ("on" if fire_on else "off"))
		KEY_MINUS:
			light_scale /= 1.25
			_apply_light_scale()
			_toast("Lamps x%.2f" % light_scale)
		KEY_EQUAL:
			light_scale *= 1.25
			_apply_light_scale()
			_toast("Lamps x%.2f" % light_scale)
		KEY_BRACKETLEFT:
			fill_scale /= 1.25
			_apply_fill()
			_toast("Room fill and sky x%.2f" % fill_scale)
		KEY_BRACKETRIGHT:
			fill_scale *= 1.25
			_apply_fill()
			_toast("Room fill and sky x%.2f" % fill_scale)
		KEY_H:
			fly.head_look = not fly.head_look
			_toast("Head look " + ("on: the cursor is Camille's gaze" if fly.head_look else "off: hold the right mouse button to look"))
		KEY_V:
			fly.noclip = not fly.noclip
			if not fly.noclip:
				var p := fly.global_position
				body.global_position = Vector3(p.x, 0.02, p.z)
			_toast("Free flying: Q / E go down and up" if fly.noclip else "Walking as Camille")
		KEY_C:
			_next_camera()
		KEY_T:
			_run_checks()
		KEY_P:
			_print_report()
		KEY_R:
			get_tree().reload_current_scene()
		KEY_ESCAPE:
			get_tree().quit()


var story_base := {}      # story camera -> its framing from Blender
var story_head := Vector2.ZERO


func _story_camera_head_look(delta: float) -> void:
	# On a story camera, Camille can glance around a little without losing the framing.
	if cam_index < 0 or fly == null:
		return
	var c: Camera3D = cams[cam_index]
	if not story_base.has(c):
		story_base[c] = c.global_transform
	var want: Vector2 = fly.mouse_offset_target(0.35, 0.18) if fly.head_look and fly.mouse_moved else Vector2.ZERO
	story_head = story_head.lerp(want, 1.0 - exp(-5.0 * delta))
	var base: Transform3D = story_base[c]
	var b := Basis(Vector3.UP, story_head.x) * base.basis * Basis(Vector3.RIGHT, story_head.y)
	c.global_transform = Transform3D(b, base.origin)


func _next_camera() -> void:
	cam_index += 1
	if cam_index >= cams.size():
		cam_index = -1
	if cam_index == -1:
		fly.current = true
		_toast("Fly camera")
	else:
		cams[cam_index].current = true
		_toast("Story camera: %s" % cams[cam_index].name)


func _print_report() -> void:
	print("\n--- Story objects in the room ---")
	for nm in story:
		print(nm, "  ", _extras(story[nm]))
	_toast("Report printed to the Output panel in the editor.")


# ---------- on-screen text ----------

func _make_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	checks_label = _panel(layer, Vector2(16, 16), 620)
	info_label = _panel(layer, Vector2(16, 640), 620)
	info_label.text = "Left-click an object to read its story info."
	var help := _panel(layer, Vector2(1240, 16), 340)
	help.text = "[b]Keys[/b]  (F1 hides this)\nMove the mouse: Camille looks\nCursor at the edge: keep turning\nH: head look on or off\nW A S D: walk    Shift: walk faster\nHold Ctrl: crouch\nV: free flying (Q / E: down / up)\nLeft click: inspect an object\n1: reveal the pocket watch\n2: reveal the chess set\nF: fire on or off\n- / =: lamps darker or brighter\n[ / ]: room fill and sky\nC: switch camera\nT: run the checklist again\nP: print every story object\nR: restart    Esc: quit"
	help_panel = help.get_parent() as PanelContainer
	fps_label = Label.new()
	fps_label.position = Vector2(760, 16)
	fps_label.add_theme_font_size_override("font_size", 18)
	layer.add_child(fps_label)
	toast_label = Label.new()
	toast_label.position = Vector2(660, 840)
	toast_label.add_theme_font_size_override("font_size", 18)
	layer.add_child(toast_label)


func _panel(layer: CanvasLayer, pos: Vector2, width: float) -> RichTextLabel:
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.05, 0.06, 0.05, 0.78)
	style.set_content_margin_all(12)
	style.set_corner_radius_all(8)
	panel.add_theme_stylebox_override("panel", style)
	panel.position = pos
	var label := RichTextLabel.new()
	label.bbcode_enabled = true
	label.fit_content = true
	label.custom_minimum_size = Vector2(width, 0)
	panel.add_child(label)
	layer.add_child(panel)
	return label


func _toast(text: String) -> void:
	toast_label.text = text
	toast_time = 4.0
