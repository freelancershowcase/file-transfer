extends CanvasLayer
## Two screens on paper: reading a piece of evidence (with "Keep this detail" on each line),
## and Camille's notebook, where kept details are put together at the edit desk to answer a question.
## The one paper surface in the game: Ink on Paper, deep claret for the question being worked on.

signal closed
signal keep(pin_id: String)
signal play(clip: String)
signal submitted(question: String, pins: Array)

const Style = preload("res://scripts/ui/style.gd")

var panel: PanelContainer
var kicker: Label
var title_label: Label
var left: VBoxContainer
var right: VBoxContainer
var footer: HBoxContainer
var message: Label
var question := ""
var selected := {}
var is_open := false
var auto := false            # headless test mode: screens close by themselves


func _ready() -> void:
	layer = 20
	panel = PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Style.PAPER
	style.content_margin_left = 64
	style.content_margin_right = 64
	style.content_margin_top = 44
	style.content_margin_bottom = 40
	panel.add_theme_stylebox_override("panel", style)
	panel.theme = Style.paper_theme()
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.offset_left = 80
	panel.offset_right = -80
	panel.offset_top = 48
	panel.offset_bottom = -48
	panel.visible = false
	add_child(panel)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 16)
	panel.add_child(col)
	kicker = Style.caps("", Style.INK_QUIET)
	col.add_child(kicker)
	title_label = Style.label("", Style.NAME, Style.INK, Style.display())
	col.add_child(title_label)
	var rule := ColorRect.new()
	rule.color = Style.INK
	rule.custom_minimum_size = Vector2(0, 1)
	col.add_child(rule)
	var row := HBoxContainer.new()
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	row.add_theme_constant_override("separation", 56)
	col.add_child(row)
	var left_scroll := ScrollContainer.new()
	left_scroll.custom_minimum_size = Vector2(500, 0)
	left_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	row.add_child(left_scroll)
	left = VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 8)
	left_scroll.add_child(left)
	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	row.add_child(scroll)
	right = VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 14)
	scroll.add_child(right)
	message = Style.label("", Style.LABEL + 4, Style.CLARET_DEEP, null, true)
	col.add_child(message)
	footer = HBoxContainer.new()
	footer.add_theme_constant_override("separation", 16)
	col.add_child(footer)


# ---------- reading evidence ----------

func open_source(heading: String, entries: Array, kept: Dictionary) -> void:
	_reset("Evidence", heading)
	left.get_parent().visible = false
	for e in entries:
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 20)
		var txt := Style.label(_entry_text(e), Style.BODY if e.get("pin", false) else Style.LABEL + 4,
			Style.INK if e.get("pin", false) else Style.INK_QUIET, null, true)
		txt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(txt)
		if e.has("clip"):
			line.add_child(_button("Play", func(): play.emit(e["clip"])))
		if e.get("pin", false):
			var b := _button("Kept" if kept.has(e["id"]) else "Keep this detail", null)
			b.disabled = kept.has(e["id"])
			b.pressed.connect(func():
				keep.emit(e["id"])
				b.text = "Kept"
				b.disabled = true)
			line.add_child(b)
		right.add_child(line)
		right.add_child(_hairline())
	footer.add_child(_button("Look again later", close))
	_show()
	if auto:
		await get_tree().process_frame
		close()
		return
	await closed


# ---------- the notebook ----------

func open_notebook(questions: Array, pins: Array, at_desk: bool, heading := "Notebook", goal := "", people: Array = []) -> void:
	_reset("Camille’s notebook", heading)
	left.get_parent().visible = true
	if goal != "":
		left.add_child(Style.caps("Now", Style.INK_QUIET))
		left.add_child(Style.label(goal, Style.LABEL + 4, Style.INK, null, true))
		left.add_child(_spacer(16))
	left.add_child(Style.caps("Questions", Style.INK_QUIET))
	for q in questions:
		var b := _button("%s   %s%s" % [q["id"], q["title"], "   ·   proved" if q["solved"] else ""], null)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.disabled = q["solved"]
		b.pressed.connect(func():
			question = q["id"]
			for c in left.get_children():
				if c is Button:
					c.remove_theme_color_override("font_color")
			b.add_theme_color_override("font_color", Style.CLARET_DEEP)
			message.text = "")
		left.add_child(b)
	# right side: two pages, clues and who's who
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 10)
	right.add_child(tabs)
	var clues_box := VBoxContainer.new()
	clues_box.add_theme_constant_override("separation", 6)
	var people_box := VBoxContainer.new()
	people_box.add_theme_constant_override("separation", 6)
	people_box.visible = false
	right.add_child(clues_box)
	right.add_child(people_box)
	var t1 := _button("Clues (%d)" % pins.size(), func():
		clues_box.visible = true
		people_box.visible = false)
	var t2 := _button("Who’s who", func():
		clues_box.visible = false
		people_box.visible = true)
	tabs.add_child(t1)
	tabs.add_child(t2)
	if pins.is_empty():
		clues_box.add_child(Style.label("Nothing kept yet. Look at the camcorder, the recorder, the binder or anything in the room, and keep the lines that matter.", Style.LABEL + 4, Style.INK_QUIET, null, true))
	for p in pins:
		var cb := CheckBox.new()
		cb.text = _entry_text(p)
		cb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cb.custom_minimum_size = Vector2(560, 0)
		cb.add_theme_font_size_override("font_size", Style.LABEL + 4)
		cb.toggled.connect(func(on):
			if on: selected[p["id"]] = true
			else: selected.erase(p["id"]))
		clues_box.add_child(cb)
		clues_box.add_child(_hairline())
	for person in people:
		people_box.add_child(Style.label(person[0], Style.BODY, Style.INK, Style.display()))
		people_box.add_child(Style.label(person[1], Style.LABEL + 4, Style.INK_QUIET, null, true))
		people_box.add_child(_spacer(8))
	var put := _button("Put these together", func():
		if question == "":
			message.text = "Pick the question first."
		elif selected.is_empty():
			message.text = "Tick the clues that answer it."
		else:
			submitted.emit(question, selected.keys()))
	put.disabled = not at_desk
	footer.add_child(put)
	if not at_desk:
		footer.add_child(Style.label("Go to the edit desk by the binder to put clues together.", Style.LABEL + 4, Style.INK_QUIET))
	footer.add_child(_button("Back to the room", close))
	_show()
	if auto:
		await get_tree().process_frame
		close()
		return
	await closed


func _spacer(h: int) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, h)
	return c


func _hairline() -> ColorRect:
	var r := ColorRect.new()
	r.color = Color(Style.INK, 0.18)
	r.custom_minimum_size = Vector2(0, 1)
	return r


func say(text: String) -> void:
	message.text = text


func close() -> void:
	if not is_open:
		return
	is_open = false
	panel.visible = false
	closed.emit()


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if is_open and key and key.pressed and key.physical_keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		close()


# ---------- helpers ----------

func _reset(kick: String, heading: String) -> void:
	kicker.text = kick.to_upper()
	title_label.text = heading
	question = ""
	selected.clear()
	message.text = ""
	for box in [left, right, footer]:
		for c in box.get_children():
			c.queue_free()


func _show() -> void:
	is_open = true
	panel.visible = true


func _entry_text(e: Dictionary) -> String:
	var s: String = e.get("text", "")
	if e.get("speaker", "") != "":
		s = "%s: %s" % [String(e["speaker"]).capitalize(), s]
	if e.get("source", "") != "":
		s = "%s\n%s" % [s, e["source"]]
	return s


func _button(t: String, action) -> Button:
	var b := Button.new()
	b.text = t
	if action != null:
		b.pressed.connect(action)
	return b
