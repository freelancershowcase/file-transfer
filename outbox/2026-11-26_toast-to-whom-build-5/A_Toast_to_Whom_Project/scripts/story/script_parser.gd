extends RefCounted
## Reads story/script.md (the Google Doc downloaded as Markdown) into scenes the game can play.
##
## What it understands, in Yas's own conventions:
##   ## PHASE · Title            a scene            ### Place · Title    a moment in it
##   **Name** line              a spoken line      **Name**, to X line  with a direction
##   *whole paragraph*          staging            - **Label.** ...     a choice
##   Save / Found / Show / Hide / Play *name*.     commands
##   With / Without / If *name*, ...               only when a flag or proof is (or isn't) set
##   When Camille inspects *object*[, once].       starts what happens when that object is clicked
## Anything else is a note for the writer. The game skips notes and counts them.

const SPEAKERS := ["Camille", "Colette", "Elise", "Étienne", "Nadia", "Owen", "Henri", "Photographer", "Priest", "Louise", "Buyer"]
const EVIDENCE := ["D1", "D2", "D3", "F1", "F2", "F3"]
const CLIPS := ["approved_take", "original_take"]

var sections: Array = []        # [{phase, title, key, subs: [{loc, title, key, segments: [...]}]}]
var issues: Array = []          # [{line, text}]
var notes := 0
var saved := {}                 # flag -> first line it is saved on
var uses: Array = []            # [{kind, name, line}] checked once the whole script is read
var titles := {}                # "D1" -> "Who was the first toast for?"
var known_objects := {}         # story_id -> true, from the bindings file
var known_flags := {}           # flags the route rules set, plus the ones the script saves

var _re := {}
var _section = null
var _sub = null
var _seg = null
var _last_bullet := false


func _init() -> void:
	var pats := {
		"h1": "^#\\s+(.+)$",
		"h2": "^##\\s+(.+)$",
		"h3": "^###\\s+(.+)$",
		"inspect": "^When Camille inspects \\*([A-Za-z0-9_]+)\\*(,\\s*once)?\\.?\\s*$",
		"cmd": "^(Save|Found|Show|Hide|Play) \\*([A-Za-z0-9_ ]+)\\*\\.?\\s*$",
		"cond": "^(With|Without|If) \\*([A-Za-z0-9_ ]+)\\*[,:]?\\s*(.*)$",
		"bullet": "^[-*]\\s+(.*)$",
		"label": "^\\*\\*(.+?)\\*\\*\\s*(.*)$",
		"line": "^\\*\\*([^*]+?)\\*\\*(.*)$",
		"stage": "^\\*(?!\\*)(.+?)(?<!\\*)\\*$",
		"inline": "(?<cmd>(?:Save|Found|Show|Hide|Play) \\*(?<cmdarg>[A-Za-z0-9_ ]+)\\*\\.?)|(?<spk>\\*\\*(?<name>[^*]+?)\\*\\*(?:,\\s*(?<dir>[^“\"*]*?))?\\s*[“\"](?<said>[^”\"]*)[”\"])|(?<ital>(?<!\\*)\\*(?<itext>[^*]+)\\*(?!\\*))",
		"escape": "\\\\([\\\\*_#\\-\\.\\[\\]()!>+])",
	}
	for k in pats:
		var r := RegEx.new()
		r.compile(pats[k])
		_re[k] = r


func load_bindings(csv_text: String) -> void:
	var first := true
	for row in csv_text.split("\n"):
		if first:
			first = false
			continue
		var id := row.split(",")[0].strip_edges()
		if id != "":
			known_objects[id] = true


func load_rules(rules: Dictionary) -> void:
	for group in rules.get("arrival", {}).values():
		for f in group:
			known_flags[f] = true
	for k in ["meeting_flags", "screening_flags"]:
		for f in rules.get(k, {}).values():
			known_flags[f] = true
	for f in rules.get("investigation", {}).get("other_actions", {}).values():
		known_flags[String(f).split(" ")[0]] = true
	for f in ["grace", "elise_edit", "heard_E", "open_correspondence", "heard_voicemail", "owen_sale_terms"]:
		known_flags[f] = true


func parse(text: String) -> void:
	var n := 0
	for raw in text.split("\n"):
		n += 1
		var line: String = _re["escape"].sub(raw, "$1", true).strip_edges()
		if line == "":
			continue
		_parse_line(line, n)
	_check()


func _parse_line(line: String, n: int) -> void:
	var m: RegExMatch
	m = _re["h3"].search(line)
	if m:
		_last_bullet = false
		if _section == null:
			return
		var parts := m.get_string(1).split(" · ", false, 1)
		_sub = {"loc": parts[0].strip_edges(), "title": parts[1].strip_edges() if parts.size() > 1 else "",
				"key": m.get_string(1).strip_edges(), "segments": [], "line": n}
		if parts[0] in EVIDENCE and parts.size() > 1:
			titles[parts[0]] = parts[1]
		_section["subs"].append(_sub)
		_new_segment("main", "", false, n)
		return
	m = _re["h2"].search(line)
	if m:
		_last_bullet = false
		var parts := m.get_string(1).split(" · ", false, 1)
		_section = {"phase": parts[0].strip_edges(), "title": parts[1].strip_edges() if parts.size() > 1 else "",
					"key": m.get_string(1).strip_edges(), "subs": [], "line": n}
		sections.append(_section)
		_sub = {"loc": "", "title": "", "key": "", "segments": [], "line": n}
		_section["subs"].append(_sub)
		_new_segment("main", "", false, n)
		return
	m = _re["h1"].search(line)
	if m:
		_section = null        # reference chapters (cast, staging, handoff) aren't played
		_sub = null
		_seg = null
		return
	if _seg == null:
		return
	if line.begins_with("|"):
		return
	m = _re["inspect"].search(line)
	if m:
		_use("object", m.get_string(1), n)
		_new_segment("inspect", m.get_string(1), m.get_string(2) != "", n)
		return
	m = _re["cmd"].search(line)
	if m:
		var cmd := m.get_string(1)
		var arg := m.get_string(2).strip_edges()
		if cmd == "Found":
			_new_segment("proof", arg, true, n)
		_add(_command(cmd, arg, n))
		return
	m = _re["bullet"].search(line)
	if m:
		_parse_bullet(m.get_string(1), n)
		return
	_last_bullet = false
	m = _re["cond"].search(line)
	if m:
		var body := _inline(m.get_string(3), n)
		_use("flag", m.get_string(2).strip_edges(), n)
		if body.is_empty():
			notes += 1
			return
		_add({"t": "cond", "mode": "without" if m.get_string(1) == "Without" else "with",
			  "arg": m.get_string(2).strip_edges(), "blocks": body, "line": n})
		return
	m = _re["line"].search(line)
	if m:
		var name := m.get_string(1).strip_edges()
		var rest := m.get_string(2)
		if rest.find("**") >= 0 or rest.count("“") > 1:
			for b in _inline(line, n):
				_add(b)
			return
		_add(_spoken(name, rest, n))
		return
	m = _re["stage"].search(line)
	if m:
		_add({"t": "stage", "text": m.get_string(1).strip_edges(), "line": n})
		return
	notes += 1


func _parse_bullet(body: String, n: int) -> void:
	var cond_mode := ""
	var cond_arg := ""
	var c: RegExMatch = _re["cond"].search(body)
	if c:
		cond_mode = "without" if c.get_string(1) == "Without" else "with"
		cond_arg = c.get_string(2).strip_edges()
		_use("flag", cond_arg, n)
		body = c.get_string(3)
	var m: RegExMatch = _re["label"].search(body)
	if m == null:
		notes += 1
		_last_bullet = false
		return
	var option := {"label": m.get_string(1).strip_edges(), "mode": cond_mode, "arg": cond_arg,
				   "blocks": _inline(m.get_string(2), n), "line": n}
	var blocks: Array = _seg["blocks"]
	if _last_bullet and not blocks.is_empty() and blocks.back()["t"] == "choices":
		blocks.back()["options"].append(option)
	else:
		_add({"t": "choices", "options": [option], "line": n})
	# Two or more options that save a flag make a decision (pick one). Otherwise it's a
	# conversation: Camille can ask each question in turn, then leave.
	var saving := 0
	for o in blocks.back()["options"]:
		for x in o["blocks"]:
			if x["t"] == "cmd" and x["cmd"] == "Save":
				saving += 1
				break
	var count: int = blocks.back()["options"].size()
	blocks.back()["exclusive"] = saving >= 2 or (saving == 1 and count == 2)
	_last_bullet = true


func _inline(text: String, n: int) -> Array:
	# Splits a run of mixed text: bold names with quoted lines, italics, commands and narration.
	var out: Array = []
	var pos := 0
	for m in _re["inline"].search_all(text):
		_narration(text.substr(pos, m.get_start() - pos), out, n)
		if m.get_string("cmd") != "":
			var cmd: String = m.get_string("cmd").split(" ")[0]
			out.append(_command(cmd, m.get_string("cmdarg").strip_edges(), n))
		elif m.get_string("spk") != "":
			out.append({"t": "line", "speaker": m.get_string("name").strip_edges(),
						"dir": m.get_string("dir").strip_edges(), "text": m.get_string("said").strip_edges(), "line": n})
			_use("speaker", m.get_string("name").strip_edges(), n)
		else:
			out.append({"t": "stage", "text": m.get_string("itext").strip_edges(), "line": n})
		pos = m.get_end()
	_narration(text.substr(pos), out, n)
	# "From the sideboard, **Nadia** “...”": a fragment ending in a comma is the next line's direction.
	var merged: Array = []
	for i in out.size():
		var b: Dictionary = out[i]
		if b["t"] == "stage" and b["text"].ends_with(",") and i + 1 < out.size() and out[i + 1]["t"] == "line" and out[i + 1]["dir"] == "":
			out[i + 1]["dir"] = b["text"].trim_suffix(",").to_lower()
			continue
		merged.append(b)
	return merged


func _narration(t: String, out: Array, n: int) -> void:
	t = t.strip_edges().trim_prefix(",").strip_edges()
	if t.length() > 2:
		out.append({"t": "stage", "text": t, "line": n})


func _spoken(name: String, rest: String, n: int) -> Dictionary:
	var dir := ""
	var text := rest.strip_edges()
	if text.begins_with(","):
		text = text.substr(1).strip_edges()
		var q := text.find("“")
		if q >= 0:
			dir = text.substr(0, q).strip_edges()
			text = text.substr(q).strip_edges()
		else:
			# The direction runs until the first capitalised word that isn't a person's name.
			var words := text.split(" ")
			var i := 0
			while i < words.size():
				var w: String = words[i]
				if i > 0 and w != "" and w[0] == w[0].to_upper() and w[0] != w[0].to_lower() and not (w.trim_suffix(",") in SPEAKERS):
					break
				i += 1
			dir = " ".join(words.slice(0, i))
			text = " ".join(words.slice(i))
	text = text.trim_prefix("“").trim_suffix("”")
	_use("speaker", name, n)
	return {"t": "line", "speaker": name, "dir": dir, "text": text, "line": n}


func _command(cmd: String, arg: String, n: int) -> Dictionary:
	match cmd:
		"Save":
			if " " in arg:
				issues.append({"line": n, "text": "Flag \"%s\" has a space. Join it with underscores." % arg})
			if not saved.has(arg):
				saved[arg] = n
		"Found":
			_use("evidence", arg, n)
		"Show", "Hide":
			_use("object", arg, n)
		"Play":
			_use("clip", arg, n)
	return {"t": "cmd", "cmd": cmd, "arg": arg, "line": n}


func _new_segment(kind: String, id: String, once: bool, n: int) -> void:
	_seg = {"kind": kind, "id": id, "once": once, "blocks": [], "line": n}
	_sub["segments"].append(_seg)
	_last_bullet = false


func _add(block: Dictionary) -> void:
	_seg["blocks"].append(block)


func _use(kind: String, name: String, n: int) -> void:
	uses.append({"kind": kind, "name": name, "line": n})


func _check() -> void:
	for f in saved:
		known_flags[f] = true
	for u in uses:
		var name: String = u["name"]
		var ok := true
		var what := ""
		match u["kind"]:
			"object":
				ok = known_objects.is_empty() or known_objects.has(name)
				what = "object"
			"evidence":
				ok = name in EVIDENCE
				what = "proof"
			"clip":
				ok = name in CLIPS
				what = "clip"
			"speaker":
				ok = name in SPEAKERS
				what = "speaker"
			"flag":
				ok = name in EVIDENCE or known_flags.has(name) or known_objects.has(name)
				what = "flag or proof"
		if not ok:
			issues.append({"line": u["line"], "text": "Unknown %s \"%s\"" % [what, name]})


# ---------- lookups for the game ----------

func find_section(phase: String, title := "") -> Variant:
	for s in sections:
		if s["phase"] == phase and (title == "" or s["title"] == title):
			return s
	return null


func find_sub(phase: String, sub_key: String) -> Variant:
	for s in sections:
		if s["phase"] == phase:
			for sub in s["subs"]:
				if sub["key"] == sub_key:
					return sub
	return null


func segments_for(phase: String, kind: String, id: String) -> Array:
	var out: Array = []
	for s in sections:
		if phase == "" or s["phase"] == phase:
			for sub in s["subs"]:
				for seg in sub["segments"]:
					if seg["kind"] == kind and seg["id"] == id:
						out.append({"seg": seg, "sub": sub, "section": s})
	return out


func summary() -> String:
	var spoken := 0
	var stage := 0
	var choices := 0
	var inspects := 0
	for s in sections:
		for sub in s["subs"]:
			for seg in sub["segments"]:
				if seg["kind"] == "inspect":
					inspects += 1
				for b in _flatten(seg["blocks"]):
					match b["t"]:
						"line": spoken += 1
						"stage": stage += 1
						"choices": choices += b["options"].size()
	return "%d scenes, %d spoken lines, %d staging lines, %d choices, %d inspections, %d notes skipped" % [
		sections.size(), spoken, stage, choices, inspects, notes]


func _flatten(blocks: Array) -> Array:
	var out: Array = []
	for b in blocks:
		out.append(b)
		if b["t"] == "cond":
			out.append_array(_flatten(b["blocks"]))
		elif b["t"] == "choices":
			for o in b["options"]:
				out.append_array(_flatten(o["blocks"]))
	return out
