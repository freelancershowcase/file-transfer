extends SceneTree
func _initialize() -> void:
	var p = load("res://scripts/story/script_parser.gd").new()
	p.parse(FileAccess.get_file_as_string("res://story/script.md"))
	for key in ["At the table · Grace and the projector test", "At the sideboard · Étienne"]:
		for s in p.sections:
			for sub in s["subs"]:
				if sub["key"] == key:
					for seg in sub["segments"]:
						for b in seg["blocks"]:
							_show(b, "")
	quit()
func _show(b, ind):
	match b["t"]:
		"line": print(ind, "LINE [", b["speaker"], "|", b["dir"], "] ", b["text"].substr(0, 70))
		"stage": print(ind, "STAGE ", b["text"].substr(0, 70))
		"cmd": print(ind, "CMD ", b["cmd"], " ", b["arg"])
		"cond": print(ind, "IF ", b["mode"], " ", b["arg"]); for x in b["blocks"]: _show(x, ind + "   ")
		"choices":
			print(ind, "CHOICES exclusive=", b.get("exclusive", false))
			for o in b["options"]:
				print(ind, " > ", o["label"], " ", o["mode"], " ", o["arg"])
				for x in o["blocks"]: _show(x, ind + "     ")
