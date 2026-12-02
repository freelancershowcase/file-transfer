class_name StoryUI
extends CanvasLayer
## Subtitles one spoken line at a time, choices, the kitchen clock and the ticket. Flat and square:
## ivory on cast iron, Bricolage for speech, Handjet for tickets, sodium only when an order is waiting.

signal chosen(index: int)

const IRON := Color("1e1b19")
const IVORY := Color("ece5d5")
const TILE := Color("a9bbae")
const STEEL := Color("5f5b56")
const SODIUM := Color("e2742a")

var speech_font: FontFile
var speech_bold: FontFile
var ticket_font: FontFile
var who_label: Label
var line_label: Label
var clock_label: Label
var ticket_label: Label
var task_label: Label
var choice_box: VBoxContainer
var fade: ColorRect
var card: Label
var choosing := false

func _ready() -> void:
	layer = 5
	speech_font = load("res://assets/fonts/BricolageGrotesque-Regular.ttf") as FontFile
	speech_bold = load("res://assets/fonts/BricolageGrotesque-Bold.ttf") as FontFile
	ticket_font = load("res://assets/fonts/Handjet-wght.woff2") as FontFile
	# speaker and line sit on a band across the lower third
	who_label = _label(speech_bold, 15, TILE)
	who_label.anchor_left = 0.2; who_label.anchor_right = 0.8; who_label.anchor_top = 0.79; who_label.anchor_bottom = 0.79
	who_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	line_label = _label(speech_font, 24, IVORY)
	line_label.anchor_left = 0.15; line_label.anchor_right = 0.85; line_label.anchor_top = 0.82; line_label.anchor_bottom = 0.82
	line_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	line_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	clock_label = _label(ticket_font, 32, IVORY)
	clock_label.anchor_left = 0.025; clock_label.anchor_top = 0.03
	ticket_label = _label(ticket_font, 24, IVORY)
	ticket_label.anchor_left = 0.025; ticket_label.anchor_top = 0.085
	task_label = _label(speech_font, 15, TILE)
	task_label.anchor_left = 0.025; task_label.anchor_top = 0.2
	choice_box = VBoxContainer.new()
	choice_box.anchor_left = 0.35; choice_box.anchor_right = 0.65; choice_box.anchor_top = 0.42; choice_box.anchor_bottom = 0.42
	choice_box.add_theme_constant_override("separation", 8)
	add_child(choice_box)
	fade = ColorRect.new(); fade.color = Color(IRON, 0.0); fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fade)
	card = _label(speech_bold, 40, IVORY)
	card.anchor_left = 0.1; card.anchor_right = 0.9; card.anchor_top = 0.45; card.anchor_bottom = 0.45
	card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.visible = false
	move_child(card, get_child_count() - 1)

func _label(f: Font, size: int, c: Color) -> Label:
	var l := Label.new()
	if f: l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", IRON)
	l.add_theme_constant_override("outline_size", 5)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l

func show_line(who: String, text: String) -> void:
	who_label.text = who.to_upper()
	line_label.text = text

func clear_line() -> void:
	who_label.text = ""
	line_label.text = ""

func set_clock(minutes_after_2300: float) -> void:
	var m := int(minutes_after_2300)
	clock_label.text = "%02d:%02d" % [(23 + m / 60) % 24, m % 60]

func set_ticket(text: String, waiting := false) -> void:
	ticket_label.text = text
	ticket_label.add_theme_color_override("font_color", SODIUM if waiting else IVORY)

func set_task(text: String) -> void:
	task_label.text = text

## Flat square buttons; the first label says where food will go, never how brave it is.
func choose(options: Array) -> void:
	for c in choice_box.get_children():
		c.queue_free()
	choosing = true
	for i in options.size():
		var b := Button.new()
		b.text = str(options[i])
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if speech_font: b.add_theme_font_override("font", speech_font)
		b.add_theme_font_size_override("font_size", 24)
		for st in ["normal", "hover", "pressed", "focus"]:
			var sb := StyleBoxFlat.new()
			sb.bg_color = IRON if st != "hover" else Color("2c2826")
			sb.border_color = IVORY if st == "hover" else STEEL
			sb.set_border_width_all(1)
			sb.content_margin_left = 16; sb.content_margin_right = 16; sb.content_margin_top = 10; sb.content_margin_bottom = 10
			b.add_theme_stylebox_override(st, sb)
		b.add_theme_color_override("font_color", IVORY)
		b.add_theme_color_override("font_hover_color", IVORY)
		b.pressed.connect(pick.bind(i))
		choice_box.add_child(b)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func pick(i: int) -> void:
	if not choosing: return
	choosing = false
	for c in choice_box.get_children():
		c.queue_free()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	chosen.emit(i)

func fade_to(alpha: float, seconds: float) -> void:
	var t := create_tween()
	t.tween_property(fade, "color:a", alpha, seconds)
	await t.finished

func show_card(text: String) -> void:
	card.text = text
	card.visible = text != ""
