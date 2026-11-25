extends SceneTree
## Run: godot --headless --path . --script res://tools/check_script.gd
## Reads story/script.md the same way the game does and prints what it found and any problems.
func _initialize() -> void:
	var Parser = load("res://scripts/story/script_parser.gd")
	print("START")
	if Parser == null or not Parser.can_instantiate():
		print("PARSER FAILED TO LOAD"); quit(1); return
	var p = Parser.new()
	p.load_bindings(FileAccess.get_file_as_string("res://story/bindings.csv"))
	p.load_rules(JSON.parse_string(FileAccess.get_file_as_string("res://story/route_rules.json")))
	p.parse(FileAccess.get_file_as_string("res://story/script.md"))
	print("SUMMARY ", p.summary())
	for i in p.issues:
		print("ISSUE line ", i["line"], ": ", i["text"])
	for s in p.sections:
		var subs := []
		for sub in s["subs"]:
			var kinds := []
			for seg in sub["segments"]:
				kinds.append("%s%s(%d)" % [seg["kind"], ":" + seg["id"] if seg["id"] != "" else "", seg["blocks"].size()])
			subs.append("[%s] %s" % [sub["key"], " ".join(kinds)])
		print("SECTION ", s["key"], " :: ", " | ".join(subs))
	print("TITLES ", p.titles)
	quit()
