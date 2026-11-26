extends Control
## The crosshair. A small dot in the middle of the screen. Over something Camille can use, four corner
## marks frame it the way an editor marks a clip, the verb icon sits in the centre, and a label
## underneath reads verb first: "Look · The bouquet". Linen lines, no fills, no glow.

const Style = preload("res://scripts/ui/style.gd")
const ARM := 14.0
var verb := ""
var frame := Rect2()
var far := false
var plate: PanelContainer
var label: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate = PanelContainer.new()
	plate.add_theme_stylebox_override("panel", Style.plate(0.82, 12, 14, 6, 7))
	plate.visible = false
	add_child(plate)
	label = Style.caps("", Style.LINEN)
	plate.add_child(label)


func show_target(thing: String, new_verb: String, rect := Rect2(), is_far := false) -> void:
	var words := thing if new_verb == "" else "%s  ·  %s" % [new_verb.capitalize(), thing]
	if is_far and thing != "":
		words = "%s  ·  get closer" % thing
	label.text = words.to_upper()
	plate.visible = thing != ""
	verb = new_verb
	far = is_far
	frame = rect
	queue_redraw()


func _process(_delta: float) -> void:
	if plate.visible:
		var c := size / 2.0
		var below: float = max(frame.end.y, c.y + 22.0) if frame.has_area() else c.y + 22.0
		plate.position = Vector2(c.x - plate.size.x / 2.0, min(below + 10.0, size.y - 140.0))


func _draw() -> void:
	var c := size / 2.0
	var ink := Style.ASH if far else Style.LINEN
	if frame.has_area():
		_corners(frame, ink)
	match verb:
		"":
			draw_circle(c, 2.6, Color(Style.NIGHT, 0.5))
			draw_circle(c, 1.8, ink)
		"look":                      # an eye
			var pts := PackedVector2Array()
			for i in 25:
				var t := PI * i / 24.0
				pts.append(c + Vector2(-10.0 * cos(t), -5.5 * sin(t)))
			for i in 25:
				var t := PI * i / 24.0
				pts.append(c + Vector2(10.0 * cos(t), 5.5 * sin(t)))
			draw_polyline(pts, ink, 1.5, true)
			draw_arc(c, 2.8, 0, TAU, 20, ink, 1.5, true)
		"take":                      # an open hand: four fingers and a thumb
			for i in 4:
				var x := c.x - 6.0 + i * 4.0
				draw_line(Vector2(x, c.y - 9.0 + abs(i - 1.5) * 1.6), Vector2(x, c.y + 1.0), ink, 1.5, true)
			draw_line(c + Vector2(-9.0, -1.0), c + Vector2(-5.5, 4.0), ink, 1.5, true)
			draw_arc(c + Vector2(0, 2.0), 7.0, 0.1, PI - 0.1, 14, ink, 1.5, true)
		"talk":                      # a square speech bubble
			var r := Rect2(c + Vector2(-10, -9), Vector2(20, 13))
			draw_rect(r, ink, false, 1.5)
			draw_line(r.position + Vector2(4, 13), r.position + Vector2(1, 18), ink, 1.5, true)
			draw_line(r.position + Vector2(1, 18), r.position + Vector2(9, 13), ink, 1.5, true)


func _corners(r: Rect2, ink: Color) -> void:
	var w := 2.0
	var a: float = min(ARM, r.size.x / 3.0, r.size.y / 3.0)
	var tl := r.position
	var tr := Vector2(r.end.x, r.position.y)
	var bl := Vector2(r.position.x, r.end.y)
	var br := r.end
	for p in [[tl, Vector2(1, 0), Vector2(0, 1)], [tr, Vector2(-1, 0), Vector2(0, 1)],
			[bl, Vector2(1, 0), Vector2(0, -1)], [br, Vector2(-1, 0), Vector2(0, -1)]]:
		draw_line(p[0], p[0] + p[1] * a, ink, w)
		draw_line(p[0], p[0] + p[2] * a, ink, w)
