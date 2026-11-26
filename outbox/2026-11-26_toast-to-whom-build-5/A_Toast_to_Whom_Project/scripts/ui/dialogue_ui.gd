extends CanvasLayer
## Everything the player reads on screen during a scene: subtitles, staging, choices, the chapter
## reel cards, the title screen, the photograph insert, film clips and the end screen.
## The look comes from scripts/ui/style.gd: Night plates, Linen text, Ash labels, Claret for the open choice.

signal advanced
signal chosen(index: int)

const Style = preload("res://scripts/ui/style.gd")

var auto := false                 # headless tests: lines advance by themselves, first choice is taken
var play_clip_skip := false       # tests: films end at once
var pick_queue: Array = []        # tests: option starts to choose, in order
var picked_log: Array = []
var root: Control
var box: PanelContainer
var who: Label
var body: RichTextLabel
var hint: Label
var choices_box: VBoxContainer
var prompt_plate: PanelContainer
var prompt: Label
var toast_plate: PanelContainer
var toast: Label
var toast_time := 0.0
var cover: ColorRect
var photo: TextureRect
var video: VideoStreamPlayer
var subtitle: Label
var caption: Label
var card_up := false
var title_up := false
var _waiting := false
var _last_day := "Thursday"


func _ready() -> void:
	layer = 10
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = Style.theme()
	add_child(root)

	# Film clips and the photograph play on a full Night cover.
	cover = ColorRect.new()
	cover.color = Style.NIGHT
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	cover.visible = false
	root.add_child(cover)
	photo = TextureRect.new()
	photo.set_anchors_preset(Control.PRESET_FULL_RECT)
	photo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	photo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	photo.offset_top = 48
	photo.offset_bottom = -110
	cover.add_child(photo)
	video = VideoStreamPlayer.new()
	video.set_anchors_preset(Control.PRESET_FULL_RECT)
	video.expand = true
	video.offset_top = 56
	video.offset_bottom = -130
	video.visible = false
	cover.add_child(video)
	subtitle = Style.label("", Style.BODY, Style.LINEN, null, true)
	subtitle.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	subtitle.offset_top = -112
	subtitle.offset_left = Style.MARGIN
	subtitle.offset_right = -Style.MARGIN
	cover.add_child(subtitle)
	caption = Style.caps("")
	caption.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	caption.offset_left = Style.MARGIN
	caption.offset_top = -86
	cover.add_child(caption)

	# Subtitles: a low band at the left margin, out of the way of faces.
	box = PanelContainer.new()
	box.add_theme_stylebox_override("panel", Style.plate(0.88, 24, 30, 14, 16))
	box.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	box.anchor_right = 0.62
	box.offset_left = Style.MARGIN
	box.offset_bottom = -Style.LOW
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	box.visible = false
	root.add_child(box)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	box.add_child(col)
	who = Style.caps("")
	col.add_child(who)
	body = RichTextLabel.new()
	body.bbcode_enabled = true
	body.fit_content = true
	body.scroll_active = false
	body.add_theme_font_override("normal_font", Style.sans())
	body.add_theme_font_override("italics_font", Style.oblique())
	body.add_theme_font_size_override("normal_font_size", Style.BODY)
	body.add_theme_font_size_override("italics_font_size", Style.BODY)
	body.add_theme_color_override("default_color", Style.LINEN)
	col.add_child(body)
	hint = Style.caps("Space")
	col.add_child(hint)

	choices_box = VBoxContainer.new()
	choices_box.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	choices_box.offset_left = Style.MARGIN
	choices_box.offset_bottom = -Style.LOW
	choices_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	choices_box.add_theme_constant_override("separation", 4)
	root.add_child(choices_box)

	# "E   Grace and the projector test": where the subtitles go, when nobody is talking.
	prompt_plate = PanelContainer.new()
	prompt_plate.add_theme_stylebox_override("panel", Style.plate(0.82, 18, 22, 10, 11))
	prompt_plate.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	prompt_plate.offset_left = Style.MARGIN
	prompt_plate.offset_bottom = -Style.LOW
	prompt_plate.grow_vertical = Control.GROW_DIRECTION_BEGIN
	prompt_plate.visible = false
	root.add_child(prompt_plate)
	prompt = Style.caps("", Style.LINEN)
	prompt_plate.add_child(prompt)

	# Short notes from the game sit top left, under the timecode.
	toast_plate = PanelContainer.new()
	toast_plate.add_theme_stylebox_override("panel", Style.plate(0.82, 18, 22, 10, 12))
	toast_plate.position = Vector2(40, 84)
	toast_plate.visible = false
	root.add_child(toast_plate)
	toast = Style.label("", Style.LABEL + 4, Style.LINEN, null, true)
	toast.custom_minimum_size = Vector2(520, 0)
	toast_plate.add_child(toast)


func _process(delta: float) -> void:
	if toast_time > 0.0:
		toast_time -= delta
		if toast_time <= 0.0:
			toast.text = ""
			toast_plate.visible = false


func busy() -> bool:
	return box.visible or cover.visible or card_up or title_up or choices_box.get_child_count() > 0


func say(speaker: String, direction: String, text: String) -> void:
	who.text = (speaker if direction == "" else "%s, %s" % [speaker, direction]).to_upper()
	body.text = text
	who.visible = true
	box.visible = true
	prompt_plate.visible = false
	await _wait()


func stage(text: String) -> void:
	who.text = ""
	who.visible = false
	body.text = "[i][color=#%s]%s[/color][/i]" % [Color(Style.LINEN, 0.86).to_html(true), text]
	box.visible = true
	prompt_plate.visible = false
	await _wait()


func choose(labels: Array, takes := false) -> int:
	# takes: film decisions show "Take 1, Take 2..." the way Elise asks which take.
	box.visible = labels.size() > 0 and box.visible
	for c in choices_box.get_children():
		c.queue_free()
	if auto:
		await get_tree().process_frame
		# Tests can queue the start of the option to pick; otherwise the first option is taken.
		if not pick_queue.is_empty():
			var want: String = pick_queue.front()
			for i in labels.size():
				if String(labels[i]).begins_with(want):
					pick_queue.pop_front()
					picked_log.append(labels[i])
					return i
		picked_log.append(labels[0] if labels.size() > 0 else "")
		return 0
	prompt_plate.visible = false
	for i in labels.size():
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", Style.plate(0.9, 18, 24, 0, 0))
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		row.add_child(h)
		var tag := Style.caps(("Take %d" % (i + 1)) if takes and labels[i] != "Leave it there." else str(i + 1))
		tag.custom_minimum_size = Vector2(76 if takes else 22, 0)
		tag.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		h.add_child(tag)
		var b := Button.new()
		b.text = labels[i]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_font_override("font", Style.sans())
		b.add_theme_font_size_override("font_size", Style.BODY)
		b.add_theme_color_override("font_color", Style.LINEN)
		b.add_theme_color_override("font_hover_color", Style.CLARET)
		b.add_theme_color_override("font_focus_color", Style.CLARET)
		b.add_theme_color_override("font_pressed_color", Style.CLARET)
		for st in ["normal", "hover", "pressed", "focus"]:
			var sb := StyleBoxFlat.new()
			sb.bg_color = Color(0, 0, 0, 0)
			sb.content_margin_top = 10
			sb.content_margin_bottom = 10
			sb.content_margin_right = 6
			if st in ["hover", "focus"]:
				sb.border_color = Style.CLARET          # the range mark under the choice still open
				sb.border_width_bottom = 3
			b.add_theme_stylebox_override(st, sb)
		b.pressed.connect(func(): chosen.emit(i))
		h.add_child(b)
		choices_box.add_child(row)
	box.visible = false
	var picked: int = await chosen
	for c in choices_box.get_children():
		c.queue_free()
	await get_tree().process_frame
	return picked


# ---------- the chapter card: a reel of Camille's edit ----------

func chapter_card(number: String, time: String, title: String, index := -1, total := 6, hold := 3.0) -> void:
	# A hard cut to a film-reel card, three seconds, and a hard cut back. Editors cut; they don't fade.
	if auto:
		await get_tree().process_frame
		return
	card_up = true
	var card := ColorRect.new()
	card.color = Style.NIGHT
	card.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.theme = Style.theme()
	add_child(card)
	var gate := Panel.new()                     # the rounded Super 8 gate
	gate.add_theme_stylebox_override("panel", Style.line_box(Color(Style.LINEN, 0.32), 2, 18))
	gate.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	gate.offset_left = 64
	gate.offset_right = -48
	gate.offset_top = 48
	gate.offset_bottom = -48
	card.add_child(gate)
	for i in 6:                                 # sprocket holes down the left edge
		var hole := Panel.new()
		hole.add_theme_stylebox_override("panel", Style.line_box(Style.ASH, 1))
		hole.position = Vector2(26, 120 + i * 120)
		hole.size = Vector2(14, 10)
		card.add_child(hole)
	var col := VBoxContainer.new()
	col.position = Vector2(140, 150)
	col.add_theme_constant_override("separation", 10)
	card.add_child(col)
	col.add_child(Style.caps(("Reel " + number) if number != "" else "Ending"))
	var spacer := Control.new()
	spacer.custom_minimum_size = Vector2(0, 150)
	col.add_child(spacer)
	col.add_child(Style.label(title, Style.TITLE, Style.LINEN, Style.display()))
	var secs := Style.clock_seconds(time)
	if secs >= 0:
		var day := Style.day_of(time)
		if day != "":
			_last_day = day
		col.add_child(Style.label("%s  ·  %s" % [Style.timecode(secs), _last_day], Style.BODY, Style.ASH))
	if index >= 0 and number != "":
		# Where this reel sits in the evening.
		var ruler := Control.new()
		ruler.position = Vector2(140, 900 - 150)
		ruler.size = Vector2(540, 20)
		card.add_child(ruler)
		var rule := ColorRect.new()
		rule.color = Style.ASH
		rule.position = Vector2(0, 9)
		rule.size = Vector2(540, 1)
		ruler.add_child(rule)
		var mark := Panel.new()
		mark.add_theme_stylebox_override("panel", Style.line_box(Style.LINEN, 1))
		mark.position = Vector2(540.0 * index / total, 3)
		mark.size = Vector2(540.0 / total, 13)
		ruler.add_child(mark)
	await get_tree().create_timer(hold).timeout
	card.queue_free()
	card_up = false


# ---------- the title screen ----------

func title_screen() -> void:
	# Over the room at a quarter of its light. Space, Enter or a click begins.
	if auto:
		return
	title_up = true
	var layer_root := ColorRect.new()
	layer_root.color = Color(Style.NIGHT, 0.76)
	layer_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer_root.theme = Style.theme()
	root.add_child(layer_root)
	var top := Style.caps("Domaine de Rochebrune  ·  the clock stopped at 6:40")
	top.position = Vector2(Style.MARGIN, 64)
	layer_root.add_child(top)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	col.offset_left = Style.MARGIN
	col.offset_bottom = -72
	col.grow_vertical = Control.GROW_DIRECTION_BEGIN
	col.add_theme_constant_override("separation", 14)
	layer_root.add_child(col)
	var lockup := TextureRect.new()
	lockup.texture = load("res://ui/lockup_stacked_claret.png")
	lockup.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	lockup.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	lockup.custom_minimum_size = Vector2(560, 220)
	lockup.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	col.add_child(lockup)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 18)
	col.add_child(gap)
	var begin := LinkButton.new()
	begin.text = "Begin the evening"
	begin.underline = LinkButton.UNDERLINE_MODE_ALWAYS
	begin.add_theme_font_override("font", Style.sans())
	begin.add_theme_font_size_override("font_size", Style.BODY)
	begin.add_theme_color_override("font_color", Style.LINEN)
	begin.add_theme_color_override("font_hover_color", Style.LINEN)
	begin.pressed.connect(func():
		_waiting = false
		advanced.emit())
	col.add_child(begin)
	var quit := LinkButton.new()
	quit.text = "Quit"
	quit.underline = LinkButton.UNDERLINE_MODE_ON_HOVER
	quit.add_theme_font_override("font", Style.sans())
	quit.add_theme_font_size_override("font_size", Style.BODY)
	quit.add_theme_color_override("font_color", Style.ASH)
	quit.add_theme_color_override("font_hover_color", Style.LINEN)
	quit.pressed.connect(func(): get_tree().quit())
	col.add_child(quit)
	var gap2 := Control.new()
	gap2.custom_minimum_size = Vector2(0, 12)
	col.add_child(gap2)
	col.add_child(Style.caps("Mouse  look      W A S D  walk      Ctrl  crouch      E or click  talk, look, take      Tab  notebook      Space  continue"))
	await _wait()
	layer_root.queue_free()
	title_up = false


# ---------- the photograph, film clips and the end ----------

func show_photo(tex: Texture2D, caption_text: String) -> void:
	cover.visible = true
	video.visible = false
	photo.visible = true
	photo.texture = tex
	subtitle.text = ""
	caption.text = caption_text.to_upper()
	await _wait()
	caption.text = ""
	cover.visible = false


func play_clip(path: String, srt_path: String) -> void:
	var stream = load(path)
	if stream == null or auto or play_clip_skip:
		await get_tree().process_frame
		return
	var cues := _read_srt(srt_path)
	cover.visible = true
	photo.visible = false
	video.visible = true
	video.stream = stream
	video.play()
	var t := 0.0
	_waiting = true
	while video.is_playing() and _waiting:
		t += get_process_delta_time()
		subtitle.text = ""
		for c in cues:
			if t >= c[0] and t <= c[1]:
				subtitle.text = c[2]
		await get_tree().process_frame
	_waiting = false
	video.stop()
	cover.visible = false
	subtitle.text = ""


func end_screen(ending_label: String, toast_line: String, chair_line: String, seat_taken: bool) -> void:
	# The second toast, who sits in Henri's chair, and the wordmark. The chair in the mark
	# turns Linen when someone has taken the seat and stays Claret when it is still empty.
	var layer_root := ColorRect.new()
	layer_root.color = Color(Style.NIGHT, 0.9)
	layer_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer_root.theme = Style.theme()
	root.add_child(layer_root)
	var top := Style.caps("The second toast")
	top.position = Vector2(Style.MARGIN, 64)
	layer_root.add_child(top)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	col.offset_left = Style.MARGIN
	col.offset_bottom = -72
	col.grow_vertical = Control.GROW_DIRECTION_BEGIN
	col.add_theme_constant_override("separation", 12)
	layer_root.add_child(col)
	col.add_child(Style.label(toast_line, Style.NAME, Style.LINEN, Style.display()))
	col.add_child(Style.label(chair_line, Style.BODY, Style.LINEN))
	col.add_child(Style.caps(ending_label))
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 40)
	col.add_child(gap)
	var mark := TextureRect.new()
	mark.texture = load("res://ui/wordmark_linen.png" if seat_taken else "res://ui/wordmark_claret.png")
	mark.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mark.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	mark.custom_minimum_size = Vector2(460, 50)
	mark.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	col.add_child(mark)
	var gap2 := Control.new()
	gap2.custom_minimum_size = Vector2(0, 18)
	col.add_child(gap2)
	col.add_child(Style.caps("R  play the evening again"))


func show_prompt(text: String) -> void:
	prompt.text = text.to_upper()
	prompt_plate.visible = text != "" and not box.visible and choices_box.get_child_count() == 0


func flash(text: String, seconds := 4.0) -> void:
	toast.text = text
	toast_plate.visible = text != ""
	toast_time = seconds


func close() -> void:
	box.visible = false


func _wait() -> void:
	if auto:
		await get_tree().process_frame
		return
	_waiting = true
	await advanced
	_waiting = false


func _unhandled_input(event: InputEvent) -> void:
	if not _waiting:
		return
	var go := false
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		go = true
	var key := event as InputEventKey
	if key and key.pressed and not key.echo and key.physical_keycode in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER]:
		go = true
	if go:
		get_viewport().set_input_as_handled()
		_waiting = false
		advanced.emit()


func _input(event: InputEvent) -> void:
	# Number keys pick a choice.
	var key := event as InputEventKey
	if key and key.pressed and not key.echo and choices_box.get_child_count() > 0:
		var idx := key.physical_keycode - KEY_1
		if idx >= 0 and idx < choices_box.get_child_count():
			get_viewport().set_input_as_handled()
			chosen.emit(idx)


func _read_srt(path: String) -> Array:
	var out: Array = []
	if not FileAccess.file_exists(path):
		return out
	var blocks := FileAccess.get_file_as_string(path).replace("\r", "").split("\n\n", false)
	for b in blocks:
		var lines := b.split("\n", false)
		if lines.size() < 3:
			continue
		var times := lines[1].split(" --> ")
		if times.size() < 2:
			continue
		out.append([_srt_time(times[0]), _srt_time(times[1]), "\n".join(lines.slice(2))])
	return out


func _srt_time(s: String) -> float:
	var p := s.strip_edges().replace(",", ".").split(":")
	if p.size() < 3:
		return 0.0
	return float(p[0]) * 3600.0 + float(p[1]) * 60.0 + float(p[2])
