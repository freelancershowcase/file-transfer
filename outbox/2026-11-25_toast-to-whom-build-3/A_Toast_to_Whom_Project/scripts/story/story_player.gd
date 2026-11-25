extends Node
## Plays the script. Holds what Camille has chosen, kept and proved, runs scenes line by line,
## answers clicks on objects, opens evidence and checks the notebook at the edit desk.

const Parser = preload("res://scripts/story/script_parser.gd")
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


# ---------- the evening ----------

func start() -> void:
	phase = "ARRIVAL"
	game.cast.stage_scene("ARRIVAL")
	var opening = script_data.find_section("ARRIVAL")
	await play_segment(opening["subs"][0]["segments"][0], opening, opening["subs"][0])
	ui.flash("W A S D to walk. Join Colette at the table, or look at the camera on the sideboard.", 7.0)


func places_open() -> Array:
	# Conversations that start when Camille walks to a place: "### At the sideboard · Étienne".
	var out: Array = []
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
	if phase == "INVESTIGATE" and first_interview == "none":
		if sub["title"] == "Étienne":
			first_interview = "etienne"
		elif sub["title"] == "Nadia":
			first_interview = "nadia"
	game.cast.stage_scene(phase, sub["key"])
	game.place_camille(game.cast.camille_spot(phase, sub["key"]))
	if played.has(key):
		await _revisit(sub["segments"][0])        # back again: only the questions not asked yet
	else:
		played[key] = true
		await play_segment(sub["segments"][0], entry["section"], sub)
	if phase == "ARRIVAL" and sub["title"].begins_with("Grace"):
		if not flags.has("photo_taken"):
			await _photo_cue()
		_begin_investigation()


func _begin_investigation() -> void:
	phase = "INVESTIGATE"
	game.cast.stage_scene("INVESTIGATE")
	ui.flash("The room is yours. Click things to inspect them. Tab opens the notebook.", 7.0)


func _photo_cue() -> void:
	flags["photo_taken"] = true
	await ui.show_photo(load("res://stills/01_Wake_Arrival.png"), "The family photograph")


func on_inspect(id: String) -> void:
	if running or id == "":
		return
	running = true
	var ran := false
	for e in script_data.segments_for(phase if phase != "INVESTIGATE" else "INVESTIGATE", "inspect", id):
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
		var i: int = await ui.choose(labels)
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
	await book.open_notebook(questions, pins, game.near_place("At the desk"))
	running = false
	if not _pending_proof.is_empty():
		var q := _pending_proof
		_pending_proof = ""
		await run_proof(q)


var _pending_proof := ""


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
