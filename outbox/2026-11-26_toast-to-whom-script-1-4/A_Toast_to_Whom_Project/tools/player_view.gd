extends SceneTree
## Run: godot --headless --path . --script res://tools/player_view.gd -- [script path]
## Prints the script the way the player meets it: who speaks, what appears as narration, which choices show.
## Notes for the writer are skipped by the game, so they are left out here too.
var out := []
func _initialize() -> void:
	var Parser = load("res://scripts/story/script_parser.gd")
	var p = Parser.new()
	p.load_bindings(FileAccess.get_file_as_string("res://story/bindings.csv"))
	p.load_rules(JSON.parse_string(FileAccess.get_file_as_string("res://story/route_rules.json")))
	var args := OS.get_cmdline_user_args()
	var path: String = args[0] if args.size() > 0 else "res://story/script.md"
	p.parse(FileAccess.get_file_as_string(path))
	out.append("SUMMARY " + p.summary())
	for i in p.issues:
		out.append("ISSUE line %d: %s" % [i["line"], i["text"]])
	for s in p.sections:
		out.append("\n== %s" % s["key"])
		for sub in s["subs"]:
			if sub["key"] != "":
				out.append("-- %s" % sub["key"])
			for seg in sub["segments"]:
				if seg["kind"] != "main":
					out.append("   <%s %s%s>" % [seg["kind"], seg["id"], " once" if seg["once"] else ""])
				_blocks(seg["blocks"], "   ")
	var f := FileAccess.open("user://player_view.txt", FileAccess.WRITE)
	f.store_string("\n".join(out))
	print("WROTE ", ProjectSettings.globalize_path("user://player_view.txt"))
	quit()
func _blocks(blocks: Array, ind: String) -> void:
	for b in blocks:
		match b["t"]:
			"line": out.append("%s%s%s: %s   (L%d)" % [ind, b["speaker"], (" (" + b["dir"] + ")") if b["dir"] != "" else "", b["text"], b["line"]])
			"stage": out.append("%s[%s]   (L%d)" % [ind, b["text"], b["line"]])
			"cmd": out.append("%s{%s %s}" % [ind, b["cmd"], b["arg"]])
			"cond":
				out.append("%sif %s %s:" % [ind, b["mode"], b["arg"]])
				_blocks(b["blocks"], ind + "    ")
			"choices":
				out.append("%sCHOICE%s" % [ind, " (pick one)" if b.get("exclusive", false) else " (ask any)"])
				for o in b["options"]:
					out.append("%s  > %s%s" % [ind, ("[" + o["mode"] + " " + o["arg"] + "] ") if o["mode"] != "" else "", o["label"]])
					_blocks(o["blocks"], ind + "      ")
