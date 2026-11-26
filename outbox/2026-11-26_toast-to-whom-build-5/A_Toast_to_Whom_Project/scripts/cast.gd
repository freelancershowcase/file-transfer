extends Node3D
## The family in the room. Each person is a painted cut-out standing or sitting at their mark.
## Scenes in story/staging.json say who is where; people not listed leave the room.
## Pictures come from the character sheets: characters/<name>/standing|seated|armchair/<face>.png.

const FADE_TIME := 0.45
const FACE_LIGHT := 0.75         # soft film-style key on each face; the speaker gets a little more
const LISTEN_DIM := Color(0.80, 0.80, 0.80, 1.0)

var data: Dictionary = {}
var people := {}                    # key -> {sprite, body, mark, face, pose}
var speaking := ""
var table_top := 0.79           # set by the game from the real table
var armchair_node: Node3D        # the room armchair, hidden while Colette sits in her picture of it
var _tweens := {}


func setup() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string("res://story/staging.json"))
	for key in data["people"]:
		var s := Sprite3D.new()
		s.name = "Person_" + key
		s.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		s.shaded = true
		s.double_sided = true
		s.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		s.visible = false
		s.layers = 2                     # only the face lights touch layer 2, so the room stays moody
		add_child(s)
		var face := OmniLight3D.new()
		face.name = "FaceLight_" + key
		face.light_cull_mask = 2
		face.light_color = Color(1.0, 0.91, 0.80)
		face.light_energy = FACE_LIGHT
		face.omni_range = 1.5
		face.omni_attenuation = 1.4
		face.shadow_enabled = false
		face.visible = false
		add_child(face)
		var body := StaticBody3D.new()      # so Camille walks around people, not through them
		var shape := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.22
		cap.height = 1.6
		shape.shape = cap
		shape.position.y = 0.8
		body.add_child(shape)
		add_child(body)
		people[key] = {"sprite": s, "face_light": face, "body": body, "shape": shape, "mark": "", "face": data["people"][key]["face"], "pose": ""}


func person_key(display_name: String) -> String:
	for key in data.get("people", {}):
		if data["people"][key]["name"] == display_name:
			return key
	return ""


# ---------- scenes ----------

func stage_scene(phase: String, sub_key := "") -> void:
	# A whole phase resets everyone. A moment inside it only moves people if staging.json
	# has an entry for that exact moment, so people moved by a cue stay where they went.
	var scenes: Dictionary = data["scenes"]
	var scene = scenes.get(phase, null) if sub_key == "" else scenes.get("%s/%s" % [phase, sub_key], null)
	if scene == null:
		return
	var cast: Dictionary = scene.get("cast", {})
	if sub_key == "":
		for key in people:               # a new phase starts everyone on their resting face
			people[key]["face"] = data["people"][key]["face"]
	for key in people:
		if cast.has(key):
			place(key, cast[key])
		else:
			leave(key)


func camille_spot(phase: String, sub_key: String) -> Dictionary:
	return data["scenes"].get("%s/%s" % [phase, sub_key], {}).get("camille", {})


func cue(text: String, phase: String, sub_key := "") -> void:
	var scenes: Dictionary = data["scenes"]
	for skey in ["%s/%s" % [phase, sub_key], phase]:
		for c in scenes.get(skey, {}).get("cues", []):
			if text.find(c["when"]) >= 0:
				if c.has("to"):
					place(c["who"], c["to"])
				if c.has("face"):
					set_face(c["who"], c["face"])
				if c.get("leave", false):
					leave(c["who"])


func place(key: String, mark_name: String) -> void:
	if not people.has(key) or not data["marks"].has(mark_name):
		return
	var p: Dictionary = people[key]
	if p["mark"] == mark_name and p["sprite"].visible:
		return
	var was_visible: bool = p["sprite"].visible
	var mark: Dictionary = data["marks"][mark_name]
	p["mark"] = mark_name
	p["pose"] = mark["pose"]
	if was_visible:
		await _fade(key, 0.0)
		if people[key]["mark"] != mark_name:
			return                       # moved again while fading out
	_apply(key)
	p["sprite"].visible = true
	p["face_light"].visible = true
	p["body"].process_mode = Node.PROCESS_MODE_INHERIT
	p["shape"].disabled = p["pose"] != "standing"
	_fade(key, 1.0)


func walk(key: String, mark_name: String) -> void:
	# Glide someone to a new mark at a slow walking pace, with a slight step rhythm.
	if not people.has(key) or not data["marks"].has(mark_name):
		return
	var p: Dictionary = people[key]
	if not p["sprite"].visible or p["mark"] == "":
		await place(key, mark_name)
		return
	var mark: Dictionary = data["marks"][mark_name]
	if p["pose"] != mark["pose"]:
		await place(key, mark_name)        # sitting down or standing up is a cut, not a slide
		return
	var s: Sprite3D = p["sprite"]
	var start := s.position
	var end := Vector3(mark["x"], s.position.y, mark["z"])
	var dist := Vector2(start.x - end.x, start.z - end.z).length()
	var t := 0.0
	var dur: float = max(0.4, dist / 1.0)          # about 1 m/s
	p["mark"] = mark_name
	while t < dur:
		t += get_process_delta_time()
		var k := smoothstep(0.0, 1.0, t / dur)
		var pos := start.lerp(end, k)
		pos.y = start.y + abs(sin(t * 6.0)) * 0.012 * (1.0 - k * k)
		s.position = pos
		await get_tree().process_frame
	_apply(key)


func leave(key: String) -> void:
	if not people.has(key) or not people[key]["sprite"].visible:
		return
	people[key]["mark"] = ""
	people[key]["pose"] = ""
	people[key]["shape"].disabled = true
	if armchair_node:
		armchair_node.visible = true
	await _fade(key, 0.0)
	if people[key]["mark"] == "":
		people[key]["sprite"].visible = false
		people[key]["face_light"].visible = false


func set_face(key: String, face: String) -> void:
	if not people.has(key):
		return
	people[key]["face"] = face
	if people[key]["mark"] != "":
		_apply(key)


func _apply(key: String) -> void:
	# Pictures live in characters/<name>/<pose>/<face>.png, trimmed to the figure.
	#   standing: feet on the floor, head to toe scaled to the person's height.
	#   seated:   the bottom edge is their forearms, resting on the real tabletop.
	#   armchair: Colette and the armchair together, on the floor; the room's own armchair hides.
	var p: Dictionary = people[key]
	var info: Dictionary = data["people"][key]
	var mark: Dictionary = data["marks"][p["mark"]]
	var s: Sprite3D = p["sprite"]
	var pose: String = p["pose"]
	var path := "res://characters/%s/%s/%s.png" % [key, pose, p["face"]]
	if not ResourceLoader.exists(path):
		path = "res://characters/%s/%s/%s.png" % [key, pose, info["face"]]
	if not ResourceLoader.exists(path) and pose == "armchair":
		path = "res://characters/%s/armchair/hosting.png" % key
	var tex: Texture2D = load(path)
	s.texture = tex
	s.region_enabled = false
	var h_px := float(tex.get_height())
	var height := float(info["height"])
	var bottom := 0.0
	var top := height
	match pose:
		"seated":
			bottom = table_top + 0.004
			top = float(mark.get("seat_h", 0.47)) + 0.52 * height     # sitting height is about 52% of standing
		"armchair":
			top = float(mark.get("seat_h", 0.44)) + 0.48 * height     # sunk back into the cushion
	s.pixel_size = (top - bottom) / h_px
	s.position = Vector3(mark["x"], (top + bottom) / 2.0, mark["z"])
	p["body"].position = Vector3(mark["x"], 0, mark["z"])
	if armchair_node:
		var anyone_in_it := false
		for k in people:
			if people[k]["pose"] == "armchair" and people[k]["mark"] != "":
				anyone_in_it = true
		armchair_node.visible = not anyone_in_it


func _fade(key: String, to: float) -> void:
	var s: Sprite3D = people[key]["sprite"]
	if _tweens.has(key) and _tweens[key].is_valid():
		_tweens[key].kill()
	var c := s.modulate
	if to > 0.0 and not s.visible:
		c.a = 0.0
		s.modulate = c
	var target := c
	target.a = to
	var tw := create_tween()
	_tweens[key] = tw
	tw.tween_property(s, "modulate", target, FADE_TIME)
	await tw.finished


# ---------- who is talking ----------

func head_position(display_name: String) -> Variant:
	var key := person_key(display_name)
	if key == "" or people[key]["mark"] == "" or not people[key]["sprite"].visible:
		return null
	var s: Sprite3D = people[key]["sprite"]
	var top := s.position.y + s.texture.get_height() * s.pixel_size / 2.0
	return Vector3(s.position.x, top - 0.12, s.position.z)     # eye line, a little below the crown


func set_speaker(display_name: String) -> void:
	speaking = person_key(display_name)
	for key in people:
		var s: Sprite3D = people[key]["sprite"]
		var a := s.modulate.a
		var c := Color.WHITE if (speaking == "" or key == speaking) else LISTEN_DIM
		c.a = a
		s.modulate = c


func set_hover(key: String) -> void:
	# The person under the crosshair brightens a touch, the way an outline marks an object.
	for k in people:
		var s: Sprite3D = people[k]["sprite"]
		var a := s.modulate.a
		var base := Color.WHITE if (speaking == "" or k == speaking) else LISTEN_DIM
		var c := base.lightened(0.12) if k == key else base
		c.a = a
		s.modulate = c


func pick(from: Vector3, dir: Vector3) -> Dictionary:
	# Which person is on this ray, and how far: {"name": ..., "dist": ...}, or {} for nobody.
	var best := {}
	var best_d := 1e9
	for key in people:
		var s: Sprite3D = people[key]["sprite"]
		if not s.visible or people[key]["mark"] == "":
			continue
		var h := s.texture.get_height() * s.pixel_size
		var w := s.texture.get_width() * s.pixel_size * 0.8
		var box := AABB(s.position - Vector3(w / 2.0, h / 2.0, w / 2.0), Vector3(w, h, w))
		var hit = box.intersects_ray(from, dir)
		if hit != null and from.distance_to(hit) < best_d:
			best_d = from.distance_to(hit)
			best = {"name": data["people"][key]["name"], "dist": best_d}
	return best
