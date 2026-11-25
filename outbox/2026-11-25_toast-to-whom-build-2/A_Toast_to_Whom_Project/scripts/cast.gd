extends Node3D
## The family in the room. Each person is a painted cut-out standing or sitting at their mark.
## Scenes in story/staging.json say who is where; people not listed leave the room.
## Seated people use their portrait bust (the table hides where it ends). Standing people use
## characters/<name>/<name>_standing.png when it exists, and the bust at head height until then.

const BUST_M_PER_PX := 0.00095      # a portrait's painted part (about 610 px) is about 0.58 m, crown to chest
const FADE_TIME := 0.45
const SEATED_HEAD := 0.86           # crown height above the seat for a seated adult
const LISTEN_DIM := Color(0.80, 0.80, 0.80, 1.0)

var data: Dictionary = {}
var people := {}                    # key -> {sprite, body, mark, face, pose}
var speaking := ""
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
		add_child(s)
		var body := StaticBody3D.new()      # so Camille walks around people, not through them
		var shape := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.22
		cap.height = 1.6
		shape.shape = cap
		shape.position.y = 0.8
		body.add_child(shape)
		add_child(body)
		people[key] = {"sprite": s, "body": body, "shape": shape, "mark": "", "face": data["people"][key]["face"], "pose": ""}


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
	for key in people:
		if cast.has(key):
			place(key, cast[key])
		else:
			leave(key)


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
	_apply(key)
	p["sprite"].visible = true
	p["body"].process_mode = Node.PROCESS_MODE_INHERIT
	p["shape"].disabled = p["pose"] != "standing"
	_fade(key, 1.0)


func leave(key: String) -> void:
	if not people.has(key) or not people[key]["sprite"].visible:
		return
	people[key]["mark"] = ""
	people[key]["shape"].disabled = true
	await _fade(key, 0.0)
	people[key]["sprite"].visible = false


func set_face(key: String, face: String) -> void:
	if not people.has(key):
		return
	people[key]["face"] = face
	if people[key]["mark"] != "":
		_apply(key)


func _apply(key: String) -> void:
	var p: Dictionary = people[key]
	var info: Dictionary = data["people"][key]
	var mark: Dictionary = data["marks"][p["mark"]]
	var s: Sprite3D = p["sprite"]
	var standing_tex := "res://characters/%s/%s_standing.png" % [key, key]
	var tex: Texture2D
	var full_body := false
	if p["pose"] == "standing" and ResourceLoader.exists(standing_tex):
		tex = load(standing_tex)
		full_body = true
	elif p["pose"] == "standing":
		# No full-length picture yet: the bust at head height, fading out at the chest.
		tex = load("res://characters/%s/fade/%s_%s.png" % [key, key, p["face"]])
	else:
		tex = load("res://characters/%s/%s_%s.png" % [key, key, p["face"]])
	s.texture = tex
	# Use only the painted part of the picture, so empty margins never change anyone's height.
	var used := tex.get_image().get_used_rect()
	s.region_enabled = true
	s.region_rect = Rect2(used)
	var h_px := float(used.size.y)
	var crown: float
	if full_body:
		s.pixel_size = float(info["height"]) / h_px          # head to toe fills the picture
		crown = float(info["height"])
	else:
		s.pixel_size = BUST_M_PER_PX
		crown = float(mark.get("seat_h", 0.47)) + SEATED_HEAD if p["pose"] == "seated" else float(info["height"])
	var picture_h := h_px * s.pixel_size
	s.position = Vector3(mark["x"], crown - picture_h / 2.0, mark["z"])
	p["body"].position = Vector3(mark["x"], 0, mark["z"])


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
	var top := s.position.y + s.region_rect.size.y * s.pixel_size / 2.0
	return Vector3(s.position.x, top - 0.14, s.position.z)     # eye line, a little below the crown


func set_speaker(display_name: String) -> void:
	speaking = person_key(display_name)
	for key in people:
		var s: Sprite3D = people[key]["sprite"]
		var a := s.modulate.a
		var c := Color.WHITE if (speaking == "" or key == speaking) else LISTEN_DIM
		c.a = a
		s.modulate = c


func pick(from: Vector3, dir: Vector3) -> String:
	# Which person is under the mouse, for clicking someone to talk to them.
	var best := ""
	var best_d := 1e9
	for key in people:
		var s: Sprite3D = people[key]["sprite"]
		if not s.visible:
			continue
		var h := s.region_rect.size.y * s.pixel_size
		var w := s.region_rect.size.x * s.pixel_size * 0.6
		var box := AABB(s.position - Vector3(w / 2.0, h / 2.0, w / 2.0), Vector3(w, h, w))
		var hit = box.intersects_ray(from, dir)
		if hit != null and from.distance_to(hit) < best_d:
			best_d = from.distance_to(hit)
			best = data["people"][key]["name"]
	return best
