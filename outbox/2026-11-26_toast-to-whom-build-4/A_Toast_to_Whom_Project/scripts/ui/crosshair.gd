extends Control
## The dot in the middle of the screen. Over something Camille can use, it turns into an icon
## (look, take or talk) with the thing's name underneath. Flat cream lines, no fills, no glow.

const INK := Color(0.93, 0.89, 0.80, 0.92)
const SHADE := Color(0.0, 0.0, 0.0, 0.35)
var verb := ""
var label: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	label = Label.new()
	label.set_anchors_preset(Control.PRESET_CENTER)
	label.offset_top = 26
	label.offset_bottom = 50
	label.offset_left = -200
	label.offset_right = 200
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", 17)
	label.add_theme_color_override("font_color", INK)
	label.add_theme_color_override("font_shadow_color", SHADE)
	label.add_theme_constant_override("shadow_offset_y", 1)
	add_child(label)


func show_target(name: String, new_verb: String) -> void:
	label.text = name
	if new_verb != verb:
		verb = new_verb
		queue_redraw()


func _draw() -> void:
	var c := size / 2.0
	match verb:
		"":
			draw_circle(c, 2.6, SHADE)
			draw_circle(c, 1.8, INK)
		"look":                      # an eye
			var pts := PackedVector2Array()
			for i in 25:
				var t := PI * i / 24.0
				pts.append(c + Vector2(-11.0 * cos(t), -6.0 * sin(t)))
			for i in 25:
				var t := PI * i / 24.0
				pts.append(c + Vector2(11.0 * cos(t), 6.0 * sin(t)))
			draw_polyline(pts, INK, 1.6, true)
			draw_arc(c, 3.2, 0, TAU, 20, INK, 1.6, true)
		"take":                      # an open hand reaching: four fingers and a thumb
			for i in 4:
				var x := c.x - 6.0 + i * 4.0
				draw_line(Vector2(x, c.y - 9.0 + abs(i - 1.5) * 1.6), Vector2(x, c.y + 1.0), INK, 1.7, true)
			draw_line(c + Vector2(-9.0, -1.0), c + Vector2(-5.5, 4.0), INK, 1.7, true)
			draw_arc(c + Vector2(0, 2.0), 7.0, 0.1, PI - 0.1, 14, INK, 1.7, true)
		"talk":                      # a speech bubble
			draw_arc(c + Vector2(0, -2.0), 10.0, PI * 0.62, PI * 2.38, 28, INK, 1.6, true)
			draw_line(c + Vector2(-6.0, 6.0), c + Vector2(-9.0, 11.0), INK, 1.6, true)
			draw_line(c + Vector2(-9.0, 11.0), c + Vector2(-2.0, 7.6), INK, 1.6, true)
