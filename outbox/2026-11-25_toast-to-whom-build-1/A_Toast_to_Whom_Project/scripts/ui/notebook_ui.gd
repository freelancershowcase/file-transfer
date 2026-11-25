extends CanvasLayer
## Two screens: reading a piece of evidence (with "Keep this detail" on each line),
## and the notebook at the edit desk, where kept details are put together to answer a question.

signal closed
signal keep(pin_id: String)
signal play(clip: String)
signal submitted(question: String, pins: Array)

const INK := Color(0.92, 0.89, 0.82)
const QUIET := Color(0.70, 0.67, 0.60)
const ACCENT := Color(0.80, 0.33, 0.30)
const PANEL := Color(0.055, 0.068, 0.058, 0.97)

var panel: PanelContainer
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
	style.bg_color = PANEL
	style.content_margin_left = 56
	style.content_margin_right = 56
	style.content_margin_top = 40
	style.content_margin_bottom = 36
	panel.add_theme_stylebox_override("panel", style)
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.offset_left = 80
	panel.offset_right = -80
	panel.offset_top = 50
	panel.offset_bottom = -50
	panel.visible = false
	add_child(panel)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 18)
	panel.add_child(col)
	title_label = _label("", 26, INK)
	col.add_child(title_label)
	var row := HBoxContainer.new()
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	row.add_theme_constant_override("separation", 48)
	col.add_child(row)
	left = VBoxContainer.new()
	left.custom_minimum_size = Vector2(380, 0)
	left.add_theme_constant_override("separation", 6)
	row.add_child(left)
	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	row.add_child(scroll)
	right = VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 14)
	scroll.add_child(right)
	message = _label("", 19, ACCENT)
	col.add_child(message)
	footer = HBoxContainer.new()
	footer.add_theme_constant_override("separation", 16)
	col.add_child(footer)


# ---------- reading evidence ----------

func open_source(heading: String, entries: Array, kept: Dictionary) -> void:
	_reset(heading)
	left.visible = false
	for e in entries:
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 20)
		var txt := _label(_entry_text(e), 20, INK if e.get("pin", false) else QUIET)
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
	footer.add_child(_button("Look again later", close))
	_show()
	if auto:
		await get_tree().process_frame
		close()
		return
	await closed


# ---------- the notebook ----------

func open_notebook(questions: Array, pins: Array, at_desk: bool) -> void:
	_reset("Notebook")
	left.visible = true
	left.add_child(_label("What changed between the two toasts?", 16, QUIET))
	for q in questions:
		var b := _button("%s   %s%s" % [q["id"], q["title"], "   proved" if q["solved"] else ""], null)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.disabled = q["solved"]
		b.pressed.connect(func():
			question = q["id"]
			for c in left.get_children():
				if c is Button:
					c.add_theme_color_override("font_color", INK)
			b.add_theme_color_override("font_color", ACCENT)
			message.text = "")
		left.add_child(b)
	if pins.is_empty():
		right.add_child(_label("Nothing kept yet. Open the tape, the binder or anything in the room, and keep the lines that matter.", 20, QUIET))
	for p in pins:
		var cb := CheckBox.new()
		cb.text = _entry_text(p)
		cb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cb.custom_minimum_size = Vector2(560, 0)
		cb.add_theme_font_size_override("font_size", 19)
		cb.add_theme_color_override("font_color", INK)
		cb.toggled.connect(func(on):
			if on: selected[p["id"]] = true
			else: selected.erase(p["id"]))
		right.add_child(cb)
	var put := _button("Put these together", func():
		if question == "":
			message.text = "Pick the question first."
		elif selected.is_empty():
			message.text = "Tick the details that answer it."
		else:
			submitted.emit(question, selected.keys()))
	put.disabled = not at_desk
	footer.add_child(put)
	if not at_desk:
		footer.add_child(_label("Go to the edit desk by the binder to put details together.", 17, QUIET))
	footer.add_child(_button("Look again", close))
	_show()
	if auto:
		await get_tree().process_frame
		close()
		return
	await closed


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

func _reset(heading: String) -> void:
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


func _label(t: String, font: int, color: Color) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", font)
	l.add_theme_color_override("font_color", color)
	return l


func _button(t: String, action) -> Button:
	var b := Button.new()
	b.text = t
	b.add_theme_font_size_override("font_size", 19)
	b.add_theme_color_override("font_color", INK)
	b.add_theme_color_override("font_hover_color", ACCENT)
	for st in ["normal", "hover", "pressed", "focus", "disabled"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.09, 0.11, 0.095, 1.0) if st == "hover" else Color(0.07, 0.085, 0.072, 1.0)
		sb.content_margin_left = 16
		sb.content_margin_right = 16
		sb.content_margin_top = 8
		sb.content_margin_bottom = 8
		b.add_theme_stylebox_override(st, sb)
	if action != null:
		b.pressed.connect(action)
	return b
