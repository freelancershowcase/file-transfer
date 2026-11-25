extends CanvasLayer
## Everything the player reads on screen during a scene: spoken lines with portraits, staging,
## choices, the photograph insert and film clips. Flat, square, cream on dark green, one crimson accent.

signal advanced
signal chosen(index: int)

const INK := Color(0.92, 0.89, 0.82)
const QUIET := Color(0.74, 0.71, 0.64)
const ACCENT := Color(0.80, 0.33, 0.30)
const PANEL := Color(0.055, 0.068, 0.058, 0.93)
const SPEAKER_FILES := {"Camille": "camille", "Colette": "colette", "Elise": "elise", "Étienne": "etienne",
	"Henri": "henri", "Nadia": "nadia", "Owen": "owen"}

var auto := false               # headless test mode: lines advance by themselves, first choice is taken
var box: PanelContainer
var portrait: TextureRect
var who: Label
var body: RichTextLabel
var hint: Label
var choices_box: VBoxContainer
var prompt: Label
var toast: Label
var toast_time := 0.0
var cover: ColorRect
var photo: TextureRect
var video: VideoStreamPlayer
var subtitle: Label
var _waiting := false
var _portraits := {}


func _ready() -> void:
	layer = 10
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	cover = ColorRect.new()
	cover.color = Color(0.03, 0.035, 0.03, 0.96)
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	cover.visible = false
	root.add_child(cover)
	photo = TextureRect.new()
	photo.set_anchors_preset(Control.PRESET_FULL_RECT)
	photo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	photo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	photo.offset_top = 40
	photo.offset_bottom = -90
	cover.add_child(photo)
	video = VideoStreamPlayer.new()
	video.set_anchors_preset(Control.PRESET_FULL_RECT)
	video.expand = true
	video.offset_top = 60
	video.offset_bottom = -110
	video.visible = false
	cover.add_child(video)
	subtitle = Label.new()
	subtitle.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	subtitle.offset_top = -96
	subtitle.offset_left = 120
	subtitle.offset_right = -120
	subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	subtitle.add_theme_font_size_override("font_size", 22)
	subtitle.add_theme_color_override("font_color", INK)
	cover.add_child(subtitle)

	box = PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = PANEL
	style.content_margin_left = 32
	style.content_margin_right = 32
	style.content_margin_top = 22
	style.content_margin_bottom = 22
	box.add_theme_stylebox_override("panel", style)
	box.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	box.offset_top = -210
	box.visible = false
	root.add_child(box)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 28)
	box.add_child(row)
	portrait = TextureRect.new()
	portrait.custom_minimum_size = Vector2(166, 166)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	row.add_child(portrait)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 8)
	row.add_child(col)
	who = Label.new()
	who.add_theme_font_size_override("font_size", 17)
	who.add_theme_color_override("font_color", ACCENT)
	col.add_child(who)
	body = RichTextLabel.new()
	body.bbcode_enabled = true
	body.fit_content = true
	body.scroll_active = false
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_font_size_override("normal_font_size", 23)
	body.add_theme_font_size_override("italics_font_size", 23)
	body.add_theme_color_override("default_color", INK)
	col.add_child(body)
	hint = Label.new()
	hint.text = "Click or press Space"
	hint.add_theme_font_size_override("font_size", 14)
	hint.add_theme_color_override("font_color", QUIET)
	col.add_child(hint)

	choices_box = VBoxContainer.new()
	choices_box.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	choices_box.offset_left = 226
	choices_box.offset_bottom = -226
	choices_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	choices_box.add_theme_constant_override("separation", 4)
	root.add_child(choices_box)

	prompt = Label.new()
	prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	prompt.offset_top = -64
	prompt.offset_left = -300
	prompt.offset_right = 300
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt.add_theme_font_size_override("font_size", 19)
	prompt.add_theme_color_override("font_color", INK)
	root.add_child(prompt)
	toast = Label.new()
	toast.set_anchors_preset(Control.PRESET_CENTER_TOP)
	toast.offset_top = 64
	toast.offset_left = -360
	toast.offset_right = 360
	toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	toast.add_theme_font_size_override("font_size", 19)
	toast.add_theme_color_override("font_color", INK)
	root.add_child(toast)


func _process(delta: float) -> void:
	if toast_time > 0.0:
		toast_time -= delta
		if toast_time <= 0.0:
			toast.text = ""


func busy() -> bool:
	return box.visible or cover.visible or choices_box.get_child_count() > 0


func say(speaker: String, direction: String, text: String) -> void:
	who.text = speaker if direction == "" else "%s, %s" % [speaker, direction]
	body.text = text
	portrait.texture = _portrait(speaker)
	portrait.visible = portrait.texture != null
	box.visible = true
	await _wait()


func stage(text: String) -> void:
	who.text = ""
	body.text = "[i]%s[/i]" % text
	portrait.visible = false
	box.visible = true
	await _wait()


func choose(labels: Array) -> int:
	box.visible = labels.size() > 0 and box.visible
	for c in choices_box.get_children():
		c.queue_free()
	if auto:
		await get_tree().process_frame
		return 0
	for i in labels.size():
		var b := Button.new()
		b.text = "%d.  %s" % [i + 1, labels[i]]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_font_size_override("font_size", 20)
		b.add_theme_color_override("font_color", INK)
		b.add_theme_color_override("font_hover_color", ACCENT)
		b.add_theme_color_override("font_focus_color", ACCENT)
		for st in ["normal", "hover", "pressed", "focus"]:
			var sb := StyleBoxFlat.new()
			sb.bg_color = PANEL if st != "hover" else Color(0.09, 0.11, 0.095, 0.95)
			sb.content_margin_left = 18
			sb.content_margin_right = 24
			sb.content_margin_top = 9
			sb.content_margin_bottom = 9
			b.add_theme_stylebox_override(st, sb)
		b.pressed.connect(func(): chosen.emit(i))
		choices_box.add_child(b)
	box.visible = false
	var picked: int = await chosen
	for c in choices_box.get_children():
		c.queue_free()
	await get_tree().process_frame
	return picked


func show_photo(tex: Texture2D, caption: String) -> void:
	cover.visible = true
	video.visible = false
	photo.visible = true
	photo.texture = tex
	subtitle.text = caption
	await _wait()
	cover.visible = false


func play_clip(path: String, srt_path: String) -> void:
	var stream = load(path)
	if stream == null or auto:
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


func show_prompt(text: String) -> void:
	prompt.text = text


func flash(text: String, seconds := 4.0) -> void:
	toast.text = text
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


func _portrait(speaker: String) -> Texture2D:
	if not SPEAKER_FILES.has(speaker):
		return null
	if not _portraits.has(speaker):
		_portraits[speaker] = load("res://portraits/%s.png" % SPEAKER_FILES[speaker])
	return _portraits[speaker]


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
