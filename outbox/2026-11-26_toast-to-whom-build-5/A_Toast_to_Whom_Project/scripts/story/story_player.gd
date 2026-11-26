extends Node
## Plays the script. Holds what Camille has chosen, kept and proved, runs scenes line by line,
## answers clicks on objects, opens evidence and checks the notebook at the edit desk.

const Parser = preload("res://scripts/story/script_parser.gd")
const Style = preload("res://scripts/ui/style.gd")
const PROOFS := ["D1", "D2", "D3", "F1", "F2", "F3"]
const CLIP_FILES := {
	"approved_take": ["res://footage/02_Approved_Birthday_Toast.ogv", "res://footage/02_Approved_Birthday_Toast.en.srt"],
	"original_take": ["res://footage/01_Original_Birthday_Toast.ogv", "res://footage/01_Original_Birthday_Toast.en.srt"],
}

var game                         # the room (game.gd)
var ui                           # dialogue_ui.gd
var book                         # notebook_ui.gd
var script_data
var rules: Dictionary = {}
var sources: Dictionary = {}
var bindings := {}               # story_id -> [node names]
var reveals := {}                # story_id -> one-line description from the bindings
var node_to_id := {}             # node name -> story_id
var pin_index := {}              # pin id -> {text, speaker, source}
var item_index := {}             # evidence item id -> {title, lines}

var phase := "ARRIVAL"
var flags := {}
var found := {}
var kept := {}
var played := {}
var first_interview := "none"
var running := false
var current_sub := ""
var audio: AudioStreamPlayer


func setup(game_node, dialogue, notebook) -> void:
	game = game_node
	ui = dialogue
	book = notebook
	audio = AudioStreamPlayer.new()
	add_child(audio)
	rules = JSON.parse_string(FileAccess.get_file_as_string("res://story/route_rules.json"))
	sources = JSON.parse_string(FileAccess.get_file_as_string("res://story/evidence_sources.json"))
	var csv := FileAccess.get_file_as_string("res://story/bindings.csv")
	script_data = Parser.new()
	script_data.load_bindings(csv)
	script_data.load_rules(rules)
	script_data.parse(FileAccess.get_file_as_string("res://story/script.md"))
	_read_bindings(csv)
	for item in rules.get("core_evidence_verbatim", []):
		item_index[item["id"]] = item
		for l in item["lines"]:
			pin_index[l["id"]] = {"id": l["id"], "text": l["text"], "speaker": l.get("speaker", ""), "source": item["title"]}
	var spoken: Dictionary = rules.get("spoken_and_object_pins", {})
	for k in spoken:
		pin_index[k] = {"id": k, "text": spoken[k], "speaker": "", "source": ""}
	book.keep.connect(_on_keep)
	book.play.connect(_on_play)
	book.submitted.connect(_on_submit)


func _read_bindings(csv: String) -> void:
	var lines := csv.split("\n")
	for i in range(1, lines.size()):
		var cols := _csv_row(lines[i])
		if cols.size() < 3 or cols[0] == "":
			continue
		var id: String = cols[0]
		var nodes: Array = []
		for n in cols[2].split(";"):
			if n.strip_edges() != "":
				nodes.append(n.strip_edges())
				node_to_id[n.strip_edges()] = id
		if not bindings.has(id):
			bindings[id] = nodes
			reveals[id] = cols[8] if cols.size() > 8 else ""


func _csv_row(line: String) -> Array:
	var out: Array = []
	var cur := ""
	var quoted := false
	for ch in line:
		if ch == "\"":
			quoted = not quoted
		elif ch == "," and not quoted:
			out.append(cur)
			cur = ""
		else:
			cur += ch
	out.append(cur)
	return out


# ---------- state ----------

func has(name: String) -> bool:
	return flags.has(name) or found.has(name)


func _test(mode: String, arg: String) -> bool:
	return has(arg) if mode != "without" else not has(arg)


func id_for_node(node_name: String) -> String:
	return node_to_id.get(node_name, "")


# ---------- chapters ----------

var chapters: Array = []
var chapter := -1
var chapter_data: Dictionary = {}
var meeting := ""                  # the promise Camille secured: house, steward, buyer, or "" for none
var ending := ""
var _progress_mark := ""
var _idle := 0.0
var _clock_start := 0.0          # the evening's time when this chapter began, in seconds after midnight
var _clock_ticks := 0
var _clock_cap := 0.0


func chapter_id() -> String:
	return chapters[chapter]["id"] if chapter >= 0 else ""


func goal() -> String:
	return chapters[chapter]["goal"] if chapter >= 0 else ""


func begin_chapter(id: String) -> void:
	for i in chapters.size():
		if chapters[i]["id"] == id:
			chapter = i
	var c: Dictionary = chapters[chapter]
	phase = c["phase"]
	_idle = 0.0
	game.cast.stage_scene(phase)
	var was := running
	running = true
	await ui.chapter_card(c["number"], c["time"], c["title"], chapter, 6)
	running = was
	_start_clock()


func _start_clock() -> void:
	# The story clock runs in real time from the chapter's time of evening, and stops a minute
	# before the next chapter's time so it never runs past the next card.
	var t := Style.clock_seconds(String(chapters[chapter]["time"]))
	if t < 0:
		return
	_clock_start = float(t)
	_clock_ticks = Time.get_ticks_msec()
	_clock_cap = _clock_start + 3600.0
	if chapter + 1 < chapters.size():
		var nxt := Style.clock_seconds(String(chapters[chapter + 1]["time"]))
		if nxt > t:
			_clock_cap = float(nxt) - 60.0


func evening_clock() -> float:
	return min(_clock_start + (Time.get_ticks_msec() - _clock_ticks) / 1000.0, _clock_cap)


func start() -> void:
	chapter_data = JSON.parse_string(FileAccess.get_file_as_string("res://story/chapters.json"))
	chapters = chapter_data["chapters"]
	running = true
	await ui.title_screen()
	await begin_chapter("arrival")
	await welcome_walk()
	var opening = script_data.find_section("ARRIVAL")
	running = false
	await play_segment(opening["subs"][0]["segments"][0], opening, opening["subs"][0])
	ui.flash("Join Colette at the table when you're ready. Tab opens your notebook.", 6.0)


# Colette meets Camille at the door and introduces everyone where they stand.
# The lines come from "## ARRIVAL · The welcome walk" in the script when Yas has written it;
# until then each stop shows the beat it has to get across (story/staging.json "welcome").
func welcome_walk() -> void:
	var walk: Array = game.cast.data.get("welcome", [])
	if walk.is_empty():
		return
	running = true
	var written = script_data.find_section("ARRIVAL", "The welcome walk")
	game.place_camille(game.cast.data.get("welcome_camille", {}))
	game.cast.place("colette", "door")
	game.cast.set_face("colette", "hosting")
	await get_tree().create_timer(0.6).timeout
	for stop in walk:
		ui.close()                           # nothing on screen while she walks
		for mk in stop.get("colette_to", []):
			await game.cast.walk("colette", mk)
		var who = stop.get("introduce", "")
		var head = game.cast.head_position(game.cast.data["people"].get(who, {}).get("name", "")) if who != "" else null
		if head == null:
			head = game.cast.head_position("Colette")
		if head != null:
			game.fly.focus(head)
		var lines: Array = _written_stop(written, stop.get("key", ""))
		if lines.is_empty():
			await ui.stage("[%s]" % stop["beat"])
		else:
			await run_blocks(lines)
	await game.cast.walk("colette", "armchair")
	ui.close()
	game.scene_over()


func _written_stop(section, key: String) -> Array:
	if section == null or key == "":
		return []
	for sub in section["subs"]:
		if sub["title"] == key or sub["key"].ends_with(key):
			return sub["segments"][0]["blocks"]
	return []


func places_open() -> Array:
	# Conversations that start when Camille walks to a place: "### At the sideboard · Étienne".
	var out: Array = []
	if chapter_id() in ["screening", "breakfast", "ending"]:
		return out                       # these chapters run as one sequence each
	for s in script_data.sections:
		if s["phase"] != phase:
			continue
		for sub in s["subs"]:
			if not String(sub["loc"]).begins_with("At the"):
				continue
			var main: Dictionary = sub["segments"][0]
			if main["kind"] == "main" and not main["blocks"].is_empty():
				out.append({"sub": sub, "section": s})
	return out


func on_place(entry: Dictionary) -> void:
	if running:
		return
	var sub: Dictionary = entry["sub"]
	var key := "%s/%s" % [entry["section"]["key"], sub["key"]]
	if phase == "PRIVATE MEETING" and not await _meeting_gate(sub):
		return
	if phase == "INVESTIGATE" and first_interview == "none":
		if sub["title"] == "Étienne":
			first_interview = "etienne"
		elif sub["title"] == "Nadia":
			first_interview = "nadia"
	game.cast.stage_scene(phase, sub["key"])
	game.place_camille(game.cast.camille_spot(phase, sub["key"]))
	if played.has(key) and phase != "PRIVATE MEETING":
		await _revisit(sub["segments"][0])        # back again: only the questions not asked yet
	else:
		played[key] = true
		await play_segment(sub["segments"][0], entry["section"], sub)
	if phase == "ARRIVAL" and sub["title"].begins_with("Grace"):
		if not flags.has("photo_taken"):
			await _photo_cue()
		await begin_chapter("toast")
		ui.flash("The room is yours. Look at things, talk to people. Tab opens the notebook.", 7.0)
	elif phase == "PRIVATE MEETING":
		await _after_meeting_scene()


func on_person(who: String) -> bool:
	# Talking to someone with no scene at their spot. Colette moves the evening on.
	if who != "Colette" or running:
		return false
	match chapter_id():
		"toast":
			if not await _play_named("Colette · Too early"):
				_say_soon("Colette", "[Colette, too early: she sends Camille back to the binder before the toast is proved.]")
			return true
		"family":
			_ready_for_screening()
			return true
		"promise":
			_go_without_deal()
			return true
	return false


func _say_soon(who: String, line: String) -> void:
	running = true
	game.on_line(who, line, phase, "")
	await ui.say(who, "", line)
	ui.close()
	game.scene_over()
	running = false


func _play_named(key: String) -> bool:
	# Plays "### Colette · Too early" (or any sub with this key) from any INVESTIGATE section.
	for sec in script_data.sections:
		if sec["phase"] != "INVESTIGATE":
			continue
		for sub in sec["subs"]:
			if sub["key"] == key:
				await play_segment(sub["segments"][0], sec, sub)
				return true
	return false


func _ready_for_screening() -> void:
	running = true
	await _play_named("Colette · Ready")
	running = true
	var i: int = await ui.choose(["Get ready for the screening.", "Not yet."])
	ui.close()
	running = false
	if i == 0:
		save_checkpoint("meeting")
		await begin_chapter("promise")
		var pm = script_data.find_section("PRIVATE MEETING")
		await play_segment(pm["subs"][0]["segments"][0], pm, pm["subs"][0])


# ---------- IV · One promise ----------

const MEETING_OF := {"At the glasses": "house", "At the chessboard": "steward", "At the window": "buyer"}


func _meeting_gate(sub: Dictionary) -> bool:
	var which: String = MEETING_OF.get(sub["loc"], "")
	if which == "":
		return true
	if meeting != "":
		await _say_soon_wait("Camille", "I've already asked for one promise tonight.")
		return false
	var need: Array = rules.get("private_meeting", {}).get(which, [])
	var missing: Array = []
	for d in need:
		if not found.has(d):
			missing.append(d)
	if missing.is_empty():
		return true
	var names: Array = []
	for d in missing:
		names.append(script_data.titles.get(d, d))
	await _say_soon_wait("Camille", "I can't ask them for that yet. I'd need to prove: %s." % "; ".join(names))
	return false


func _say_soon_wait(who: String, line: String) -> void:
	running = true
	await ui.say(who, "", line)
	ui.close()
	running = false


func _after_meeting_scene() -> void:
	for f in rules.get("meeting_flags", {}):
		if flags.has(rules["meeting_flags"][f]):
			meeting = f
	if meeting != "":
		await screening()


func _go_without_deal() -> void:
	var pm = script_data.find_section("PRIVATE MEETING")
	for sub in pm["subs"]:
		if String(sub["key"]).begins_with("Skip"):
			await play_segment(sub["segments"][0], pm, sub)
	await screening()


# ---------- V · The screening ----------

func screening() -> void:
	await begin_chapter("screening")
	game.place_camille(game.cast.camille_spot("SCREENING", ""))
	var sc = script_data.find_section("SCREENING")
	var main: Dictionary = sc["subs"][0]["segments"][0]
	running = true
	while true:
		var choice_block: Dictionary = {}
		for b in main["blocks"]:
			if b["t"] == "choices":
				choice_block = b
			elif choice_block.is_empty():
				await run_blocks([b])
		var open: Array = []
		for o in choice_block.get("options", []):
			if o["mode"] != "" and not _test(o["mode"], o["arg"]):
				continue
			if o["label"].begins_with("Review") and not (found.has("D1") and found.has("D2") and found.has("D3")):
				continue
			open.append(o)
		var labels: Array = open.map(func(o): return o["label"])
		var i: int = await ui.choose(labels, true)
		await run_blocks(open[i]["blocks"])
		var label: String = open[i]["label"]
		if label.begins_with("Review"):
			if meeting != "":
				await ui.stage("If you commit to the public cut, the promise you secured comes off tomorrow's ballot.")
			await _play_sub(sc, "At the desk · Private review of the public cut")
			if not flags.has("public_cut"):
				continue                  # "Keep this at the desk": back to the screening choices
			await _play_sub(sc, "At the projector · Public screening")
		elif flags.has("approved_tribute"):
			await _play_sub(sc, "At the projector · Approved tribute")
		elif flags.has("short_tribute"):
			await _play_sub(sc, "At the projector · Short tribute")
		break
	ui.close()
	game.scene_over()
	running = false
	await breakfast()


func _play_sub(section: Dictionary, key: String) -> void:
	for sub in section["subs"]:
		if sub["key"] == key:
			game.cast.stage_scene(section["phase"], key)
			await _run_segment(sub["segments"][0], section, sub)


# ---------- VI · Breakfast, the vote and the ending ----------

const BALLOT := [
	["Keep the house", "E1", "current"], ["List the house", "E2", "house"],
	["Use our money now", "E3", "steward"], ["Sell on the terms", "E4", "buyer"],
	["Put my hand up", "E5", "public"], ["I won", "E6", "abstain"],
]


func breakfast() -> void:
	await begin_chapter("breakfast")
	game.place_camille(game.cast.camille_spot("VOTE", ""))
	var v = script_data.find_section("VOTE")
	var main: Dictionary = v["subs"][0]["segments"][0]
	running = true
	var choice_block: Dictionary = {}
	for b in main["blocks"]:
		if b["t"] == "choices":
			choice_block = b
		elif choice_block.is_empty():
			await run_blocks([b])
	var open: Array = []
	var public: bool = flags.has("public_cut")
	for o in choice_block.get("options", []):
		var row: Array = _ballot_row(o["label"])
		var kind: String = row[2] if not row.is_empty() else ""
		if public and kind != "public":
			continue                       # the public cut ballot holds only the review motion
		if not public and kind == "public":
			continue
		if kind in ["house", "steward", "buyer"] and kind != meeting:
			continue                       # only the plan Camille secured reaches the ballot
		if o["mode"] != "" and not _test(o["mode"], o["arg"]):
			continue
		open.append(o)
	var i: int = await ui.choose(open.map(func(o): return o["label"]))
	await run_blocks(open[i]["blocks"])
	ending = _ballot_row(open[i]["label"])[1]
	ui.close()
	running = false
	await play_ending(ending)


func _ballot_row(label: String) -> Array:
	for row in BALLOT:
		if label.begins_with(row[0]):
			return row
	return []


func play_ending(id: String) -> void:
	chapter_data["chapters"].append({"id": "ending", "number": "", "time": "", "title": "", "phase": id, "goal": ""})
	chapters = chapter_data["chapters"]
	chapter = chapters.size() - 1
	phase = id
	var e = script_data.find_section(id)
	game.cast.stage_scene(id if game.cast.data["scenes"].has(id) else "VOTE")
	var cfg: Dictionary = game.cast.data.get("endings", {}).get(id, {})
	if cfg.get("henri_chair", "") != "":
		game.cast.place(cfg["henri_chair"], "head")
	running = true
	await ui.chapter_card("", "", e["title"] if e else id)
	if e:
		await _run_segment(e["subs"][0]["segments"][0], e, e["subs"][0])
	await second_toast(id, e, cfg)
	if id == "E6":
		await ui.show_photo(load("res://stills/02_Wake_The_Empty_Chair.png"), "The morning photograph")
	ui.close()
	game.scene_over()
	running = false
	game.ending_reached(id)


func second_toast(id: String, e, cfg: Dictionary) -> void:
	# Who raises the glass, and to whom, depends on the ending. Yas writes it as
	# "### Second toast" under each ending; until then the beat shows in brackets.
	if e:
		for sub in e["subs"]:
			if sub["title"] == "Second toast" or sub["loc"] == "Second toast":
				await _run_segment(sub["segments"][0], e, sub)
				return
	var by: String = cfg.get("toast_by", "")
	if by != "":
		var head = game.cast.head_position(game.cast.data["people"][by]["name"])
		if head != null:
			game.fly.focus(head)
	await ui.stage("[Second toast: %s]" % cfg.get("beat", "to be written"))


# ---------- the story clock and checkpoints ----------

var _checkpoint := {}


func save_checkpoint(name: String) -> void:
	_checkpoint[name] = {"flags": flags.duplicate(), "found": found.duplicate(), "kept": kept.duplicate(),
		"played": played.duplicate(), "first": first_interview, "revealed": game.revealed.duplicate()}


func _process(delta: float) -> void:
	if chapter < 0 or running or game.busy() or ui.auto:
		return
	var mark := "%d|%d|%d|%d|%d" % [chapter, flags.size(), found.size(), kept.size(), played.size()]
	if mark != _progress_mark:
		_progress_mark = mark
		_idle = 0.0
		return
	_idle += delta
	if _idle >= float(chapter_data.get("stuck_seconds", 180)):
		_idle = 0.0
		_clock_runs_on()


func _clock_runs_on() -> void:
	# Three minutes without progress: the evening moves on by itself.
	match chapter_id():
		"arrival":
			for entry in places_open():
				if entry["sub"]["title"].begins_with("Grace"):
					ui.flash("Colette taps her glass. Everyone is sitting down.", 4.0)
					on_place(entry)
					return
		"toast":
			for entry in places_open():
				var k := "%s/%s" % [entry["section"]["key"], entry["sub"]["key"]]
				if not played.has(k):
					ui.flash("%s comes over to you." % entry["sub"]["title"], 4.0)
					on_place(entry)
					return
			ui.flash("Guests are arriving for the film. The evening won't wait for the binder.", 5.0)
			await begin_chapter("family")
		"family":
			ui.flash("Colette is gathering everyone.", 4.0)
			save_checkpoint("meeting")
			await begin_chapter("promise")
		"promise":
			ui.flash("People are finding their seats.", 4.0)
			await _go_without_deal()


func _photo_cue() -> void:
	flags["photo_taken"] = true
	await ui.show_photo(load("res://stills/01_Wake_Arrival.png"), "The family photograph")


func on_inspect(id: String) -> void:
	if running or id == "":
		return
	running = true
	var ran := false
	var where: Array = ["INVESTIGATE", "PRIVATE MEETING"] if phase in ["INVESTIGATE", "PRIVATE MEETING"] else [phase]
	var hits: Array = []
	for ph in where:
		hits.append_array(script_data.segments_for(ph, "inspect", id))
	for e in hits:
		await _run_segment(e["seg"], e["section"], e["sub"])
		ran = true
	if phase == "ARRIVAL" and id == "photographer_camera" and not flags.has("photo_taken"):
		await _photo_cue()
	if sources.has(id) and phase != "ARRIVAL":
		await open_evidence(id)
		ran = true
	if not ran:
		var r: String = reveals.get(id, "")
		ui.flash(r if r != "" else "Nothing about it changes tonight.")
	ui.close()
	game.scene_over()
	running = false


func play_segment(seg: Dictionary, section: Dictionary, sub: Dictionary) -> void:
	running = true
	await _run_segment(seg, section, sub)
	ui.close()
	game.scene_over()
	running = false


func _run_segment(seg: Dictionary, section: Dictionary, sub: Dictionary) -> void:
	var key := "%s/%s/%s:%s" % [section["key"], sub["key"], seg["kind"], seg["id"]]
	if seg["once"] and played.has(key):
		for b in seg["blocks"]:                 # a revisit gives the short text
			if b["t"] == "stage":
				await ui.stage(b["text"])
				break
		return
	played[key] = true
	current_sub = sub["key"]
	await run_blocks(seg["blocks"])


func _revisit(seg: Dictionary) -> void:
	running = true
	for b in seg["blocks"]:
		if b["t"] == "choices" and not b.get("exclusive", false):
			await _choices(b)
	ui.close()
	game.scene_over()
	running = false


func run_blocks(blocks: Array) -> void:
	for b in blocks:
		match b["t"]:
			"line":
				game.on_line(b["speaker"], b["text"], phase, current_sub)
				await ui.say(b["speaker"], b["dir"], b["text"])
			"stage":
				game.on_stage(b["text"], phase, current_sub)
				await ui.stage(b["text"])
			"cmd":
				await _command(b["cmd"], b["arg"])
			"cond":
				if _test(b["mode"], b["arg"]):
					await run_blocks(b["blocks"])
			"choices":
				await _choices(b)


func _choices(b: Dictionary) -> void:
	var asked := {}
	while true:
		var open: Array = []
		for o in b["options"]:
			if (o["mode"] == "" or _test(o["mode"], o["arg"])) and not asked.has(o["label"]):
				open.append(o)
		if open.is_empty():
			return
		var labels: Array = []
		for o in open:
			labels.append(o["label"])
		var exclusive: bool = b.get("exclusive", false)
		if not exclusive:
			labels.append("Leave it there.")
		var i: int = await ui.choose(labels, phase == "SCREENING")      # film decisions read as takes
		if i >= open.size():
			return
		asked[open[i]["label"]] = true
		await run_blocks(open[i]["blocks"])
		if exclusive or ui.auto:
			return


func _command(cmd: String, arg: String) -> void:
	match cmd:
		"Save":
			flags[arg] = true
		"Found":
			found[arg] = true
		"Show":
			game.story_show(arg, bindings.get(arg, []))
		"Hide":
			game.story_hide(arg, bindings.get(arg, []))
		"Play":
			await play_clip(arg)


func play_clip(clip: String) -> void:
	if CLIP_FILES.has(clip):
		await ui.play_clip(CLIP_FILES[clip][0], CLIP_FILES[clip][1])


# ---------- evidence ----------

func open_evidence(id: String) -> void:
	var src: Dictionary = sources[id]
	if src.has("requires") and not has(src["requires"]):
		await ui.stage(src.get("locked", "Not yet."))
		return
	if src.has("gives"):
		if not flags.has(src["gives"]):
			flags[src["gives"]] = true
			await ui.stage(src.get("gives_text", ""))
		return
	if src.has("show"):
		game.story_show(src["show"], bindings.get(src["show"], []))
	ui.close()
	var entries: Array = []
	if src.has("audio"):
		entries.append({"text": "Play the recording", "clip": "audio:" + src["audio"]})
	var items: Array = src.get("items", [])
	if src.get("documents", false):
		for it in items:
			entries.append({"text": item_index[it]["title"], "clip": "doc:" + it})
	else:
		for it in items:
			if not item_index.has(it):
				continue
			if src.get("clips", {}).has(it):
				entries.append({"text": item_index[it]["title"], "clip": src["clips"][it]})
			for l in item_index[it]["lines"]:
				entries.append(_pin_entry(l["id"]))
	for t in src.get("texts", []):
		entries.append({"text": rules.get("new_inspection_copy", {}).get(t, t)})
	for p in src.get("pins", []):
		entries.append(_pin_entry(p))
	if src.has("extra") and has(src["extra"]["requires"]):
		for t in src["extra"].get("texts", []):
			entries.append({"text": rules.get("new_inspection_copy", {}).get(t, t)})
	if src.has("sets"):
		flags[src["sets"]] = true
	await book.open_source(src.get("title", id), entries, kept)


func _pin_entry(pin_id: String) -> Dictionary:
	var e: Dictionary = pin_index.get(pin_id, {"id": pin_id, "text": pin_id}).duplicate()
	e["pin"] = true
	e["source"] = ""
	return e


func _on_keep(pin_id: String) -> void:
	kept[pin_id] = true
	ui.flash("Kept. Tab opens the notebook.", 2.5)


func _on_play(clip: String) -> void:
	if clip.begins_with("audio:"):
		audio.stream = load(clip.substr(6))
		audio.play()
		flags["heard_E"] = true
	elif clip.begins_with("doc:"):
		var it: String = clip.substr(4)
		var item: Dictionary = item_index[it]
		var entries: Array = []
		for l in item["lines"]:
			entries.append(_pin_entry(l["id"]))
		var set_flag: String = sources["binder"].get("item_sets", {}).get(it, "")
		if set_flag != "":
			flags[set_flag] = true
		book.close()
		await get_tree().process_frame
		await book.open_source(item["title"], entries, kept)
	else:
		book.panel.visible = false
		await play_clip(clip)
		book.panel.visible = book.is_open


# ---------- the notebook ----------

func open_notebook() -> void:
	if running:
		return
	running = true
	var questions: Array = []
	for q in PROOFS:
		questions.append({"id": q, "title": script_data.titles.get(q, ""), "solved": found.has(q)})
	var pins: Array = []
	for p in kept:
		pins.append(pin_index.get(p, {"id": p, "text": p}))
	var heading := "Notebook"
	if chapter >= 0 and chapters[chapter]["number"] != "":
		heading = "Reel %s  ·  %s" % [chapters[chapter]["number"], chapters[chapter]["title"]]
	var people: Array = []
	for row in chapter_data.get("people", []):
		var where := _where_is(row[0])
		people.append([row[0], row[1] + ("" if where == "" else "  Now: %s." % where)])
	await book.open_notebook(questions, pins, game.near_place("At the desk"), heading, goal(), people)
	running = false
	if not _pending_proof.is_empty():
		var q := _pending_proof
		_pending_proof = ""
		await run_proof(q)


var _pending_proof := ""

const MARK_WORDS := {"armchair": "in the armchair", "console": "by the console", "sideboard_north": "at the sideboard",
	"window": "at the window", "window_table": "by the window table", "projector": "at the projector",
	"desk": "at the edit desk", "glasses": "by the glasses", "hearth_e": "by the hearth", "hearth_w": "by the hearth",
	"hearth_far_e": "by the hearth", "hearth_far_w": "by the hearth", "door": "at the door", "head": "in Henri's chair"}


func _where_is(display_name: String) -> String:
	var key: String = game.cast.person_key(display_name)
	if key == "":
		return ""
	var mark: String = game.cast.people[key]["mark"]
	if mark == "":
		return "not in the room"
	if mark.begins_with("beside_head") or mark.begins_with("east_") or mark.begins_with("west_"):
		return "at the table"
	return MARK_WORDS.get(mark, "")


func _on_submit(question: String, pins: Array) -> void:
	if try_deduction(question, pins):
		_pending_proof = question
		book.close()
	else:
		book.say("These don't answer it yet. Your details stay on the page.")


func try_deduction(question: String, pins: Array) -> bool:
	var want: Array = rules.get("investigation", {}).get("deductions", {}).get(question, [])
	if want.is_empty() or pins.size() != want.size():
		return false
	for p in want:
		if not p in pins:
			return false
	return true


func run_proof(question: String) -> void:
	running = true
	for e in script_data.segments_for("INVESTIGATE", "proof", question):
		await _run_segment(e["seg"], e["section"], e["sub"])
	found[question] = true
	ui.close()
	game.scene_over()
	running = false
	if chapter_id() == "toast" and found.has("D1") and found.has("D2") and found.has("D3"):
		await begin_chapter("family")


# ---------- headless test: plays the evening's start without a person at the keyboard ----------

func autotest() -> void:
	print("AUTOTEST script: ", script_data.summary(), " | issues: ", script_data.issues.size())
	await start()
	for entry in places_open():
		if entry["sub"]["title"].begins_with("Grace"):
			await on_place(entry)
	print("AUTOTEST after arrival: phase=", phase, " flags=", flags.keys())
	for id in ["camcorder", "table_recorder", "binder", "correspondence", "family_voicemail", "photographer_camera", "henri_chair"]:
		await on_inspect(id)
	print("AUTOTEST after inspections: flags=", flags.keys())
	for entry in places_open():
		await on_place(entry)
	print("AUTOTEST first interview=", first_interview, " pocket watch visible=", game.by_name["Prop_PocketWatch"].visible)
	kept["first_recipient"] = true
	kept["register_nadia"] = true
	var ok_wrong := try_deduction("D1", ["first_recipient"])
	var ok_right := try_deduction("D1", ["register_nadia", "first_recipient"])
	if ok_right:
		await run_proof("D1")
	print("AUTOTEST D1 wrong=", ok_wrong, " right=", ok_right, " found=", found.keys())
	var missing := []
	for d in rules["investigation"]["deductions"]:
		for p in rules["investigation"]["deductions"][d]:
			if not pin_index.has(p):
				missing.append(p)
	print("AUTOTEST pins missing from evidence: ", missing)
	print("AUTOTEST DONE")
	get_tree().quit()
