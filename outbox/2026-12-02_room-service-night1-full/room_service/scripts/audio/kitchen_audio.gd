extends Node
## KitchenAudio (autoload). Plays Yas's audio pack by cue id from assets/audio/Audio_Asset_Index.json.
## - play(id, at): one-shot. A Vector3 makes it positional (mono foley); null plays it flat. Ids with takes
##   (_01, _02, _03) pick a random take when called without the number.
## - bed(slot, id, at, level): a sustained loop in a named slot (fry, gas, room, fridge). Changing the id
##   crossfades; level 0..1 rides the volume without restarting.
## - music(id): crossfades the score (2.5 s). Buses: Music, Ambience, Kitchen.

const ROOT := "res://assets/audio/"
const FADE := 2.5
var cues := {}            # id -> index entry
var takes := {}           # base id -> [ids]
var beds := {}            # slot -> {"player": Node, "id": String, "gain": float}
var music_player: AudioStreamPlayer
var music_id := ""
var muted := false        # tests set this to skip all audio work

func _ready() -> void:
	for b in ["Music", "Ambience", "Kitchen"]:
		if AudioServer.get_bus_index(b) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	var txt := FileAccess.get_file_as_string(ROOT + "Audio_Asset_Index.json")
	var data: Variant = JSON.parse_string(txt)
	if data is Array:
		for e in data:
			var d: Dictionary = e
			cues[d["id"]] = d
			var base := str(d["id"])
			if base.length() > 3 and base[-3] == "_" and base.substr(base.length() - 2).is_valid_int():
				base = base.substr(0, base.length() - 3)
				if not takes.has(base): takes[base] = []
				takes[base].append(d["id"])
	muted = OS.get_environment("RS_NO_AUDIO") != ""

func has_cue(id: String) -> bool:
	return cues.has(id) or takes.has(id)

func _resolve(id: String) -> Dictionary:
	if cues.has(id): return cues[id]
	if takes.has(id):
		var list: Array = takes[id]
		return cues[list[randi() % list.size()]]
	return {}

func _bus_for(e: Dictionary) -> String:
	var k := str(e.get("kind", ""))
	if k == "Music": return "Music"
	if str(e.get("path", "")).contains("Ambience"): return "Ambience"
	return "Kitchen"

func _stream(e: Dictionary) -> AudioStream:
	var s := load(ROOT + str(e["path"])) as AudioStream
	if s == null: return null
	if bool(e.get("loop", false)):
		if s is AudioStreamOggVorbis: (s as AudioStreamOggVorbis).loop = true
		elif s is AudioStreamWAV:
			var w := s as AudioStreamWAV
			w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate)
	return s

func _make_player(e: Dictionary, at: Variant) -> Node:
	var scene := get_tree().current_scene if get_tree().current_scene else get_tree().root
	var gain := float(e.get("suggested_player_gain_db", -12))
	if at is Vector3:
		var p := AudioStreamPlayer3D.new()
		p.stream = _stream(e); p.volume_db = gain + 6.0; p.unit_size = 2.5; p.bus = _bus_for(e)
		scene.add_child(p); p.global_position = at
		return p
	var q := AudioStreamPlayer.new()
	q.stream = _stream(e); q.volume_db = gain; q.bus = _bus_for(e)
	scene.add_child(q)
	return q

func play(id: String, at: Variant = null) -> void:
	if muted: return
	var e := _resolve(id)
	if e.is_empty():
		push_warning("KitchenAudio: no cue " + id)
		return
	var p := _make_player(e, at)
	p.finished.connect(p.queue_free)
	p.play()

## Play b a moment after a (hand move, then contact).
func play_after(a: String, b: String, delay: float, at: Variant = null) -> void:
	play(a, at)
	get_tree().create_timer(delay).timeout.connect(play.bind(b, at))

func bed(slot: String, id: String, at: Variant = null, level := 1.0) -> void:
	if muted: return
	var cur: Dictionary = beds.get(slot, {})
	if not cur.is_empty() and cur["id"] == id:
		set_level(slot, level)
		return
	if not cur.is_empty():
		_fade_out(cur["player"])
	if id == "":
		beds.erase(slot)
		return
	var e := _resolve(id)
	if e.is_empty(): return
	var p := _make_player(e, at)
	var gain := float(p.get("volume_db"))
	p.set("volume_db", -60.0)
	p.call("play")
	beds[slot] = {"player": p, "id": id, "gain": gain}
	set_level(slot, level, 1.0)

func set_level(slot: String, level: float, fade := 0.25) -> void:
	if not beds.has(slot): return
	var b: Dictionary = beds[slot]
	var target := -60.0 if level <= 0.001 else float(b["gain"]) + linear_to_db(clampf(level, 0.0, 1.0))
	var tw := create_tween()
	tw.tween_property(b["player"], "volume_db", target, fade)

func _fade_out(p: Node) -> void:
	var tw := create_tween()
	tw.tween_property(p, "volume_db", -60.0, FADE)
	tw.tween_callback(p.queue_free)

func music(id: String) -> void:
	if muted or id == music_id: return
	var e := _resolve(id)
	if e.is_empty(): return
	if music_player: _fade_out(music_player)
	music_player = AudioStreamPlayer.new()
	music_player.stream = _stream(e); music_player.bus = "Music"; music_player.volume_db = -60.0
	add_child(music_player)
	music_player.play()
	var tw := create_tween()
	tw.tween_property(music_player, "volume_db", float(e.get("suggested_player_gain_db", -15)), FADE)
	music_id = id
