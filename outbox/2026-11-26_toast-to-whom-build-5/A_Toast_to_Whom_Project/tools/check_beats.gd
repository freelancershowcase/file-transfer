extends SceneTree
## Run: godot --headless --path . --script res://tools/check_beats.gd
## Confirms every beat the game looks up by name is written in story/script.md, so no [bracket] placeholder shows.
func _initialize() -> void:
	var p = load("res://scripts/story/script_parser.gd").new()
	p.load_bindings(FileAccess.get_file_as_string("res://story/bindings.csv"))
	p.load_rules(JSON.parse_string(FileAccess.get_file_as_string("res://story/route_rules.json")))
	p.parse(FileAccess.get_file_as_string("res://story/script.md"))
	var staging: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://story/staging.json"))
	var ok := true
	var opening = p.find_section("ARRIVAL")
	print("BEATS game opens with: ", opening["key"])
	ok = ok and opening["title"] == "The family rate"
	var walk = p.find_section("ARRIVAL", "The welcome walk")
	for stop in staging["welcome"]:
		var hit := false
		for sub in walk["subs"]:
			if sub["title"] == stop["key"] or String(sub["key"]).ends_with(stop["key"]):
				hit = not sub["segments"][0]["blocks"].is_empty()
		print("BEATS welcome stop ", stop["key"], ": ", hit)
		ok = ok and hit
	for k in ["Colette · Too early", "Colette · Ready"]:
		var hit = p.find_sub("INVESTIGATE", k) != null
		print("BEATS ", k, ": ", hit)
		ok = ok and hit
	var skip := false
	for sub in p.find_section("PRIVATE MEETING")["subs"]:
		if String(sub["key"]).begins_with("Skip"):
			skip = true
		if String(sub["loc"]) in ["At the glasses", "At the chessboard", "At the window"] and String(sub["key"]).find("Colette") >= 0:
			print("BEATS meeting heading contains Colette (blocks the skip): ", sub["key"]); ok = false
	print("BEATS skip scene: ", skip)
	ok = ok and skip
	var pm_open = not p.find_section("PRIVATE MEETING")["subs"][0]["segments"][0]["blocks"].is_empty()
	print("BEATS chapter IV opening has lines: ", pm_open)
	ok = ok and pm_open
	for e in ["E1", "E2", "E3", "E4", "E5", "E6"]:
		var hit := false
		for sub in p.find_section(e)["subs"]:
			if sub["loc"] == "Second toast" and not sub["segments"][0]["blocks"].is_empty():
				hit = true
		print("BEATS second toast ", e, ": ", hit)
		ok = ok and hit
	for e in ["E1", "E2", "E3", "E4", "E5", "E6"]:
		for seg in p.find_section(e)["subs"][0]["segments"]:
			if seg["kind"] == "inspect":
				print("BEATS ", e, " has a click reaction the player can't reach during an ending: ", seg["id"]); ok = false
	print("BEATS issues: ", p.issues.size())
	print("BEATS ALL OK" if ok and p.issues.is_empty() else "BEATS FAILED")
	quit()
