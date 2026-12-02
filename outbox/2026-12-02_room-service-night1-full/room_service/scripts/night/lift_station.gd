class_name LiftStation
extends Node3D
## The food lift behind the rise-and-fall shutter. Too small for a person. Open the shutter, put the trays
## in, press a landing, close the shutter and the car goes. Trays come back down the same way.

signal sent(landing: String, plates: Array)
signal took_back(plate: PlateStation)
signal refused(line: String)

const LANDINGS := ["1", "2", "3", "3E"]
const CAR := Vector3(1.15, 1.145, -3.95)

var shutter: Node3D
var shutter_y0 := 0.0
var is_open := false
var away := false
var landing := ""
var plates: Array[PlateStation] = []
var car: Node3D
var hatch: Station
var buttons: Array[Station] = []
var lamps: Array[StandardMaterial3D] = []
var check_fn: Callable              # func(landing, plates) -> String; "" means it may go

func setup(kitchen: Node) -> void:
	shutter = kitchen.find_child("Lift rise and fall shutter", true, false) as Node3D
	if shutter: shutter_y0 = shutter.position.y
	car = Node3D.new(); car.name = "LiftCar"; add_child(car); car.global_position = CAR
	hatch = Station.make(self, "lift_hatch", Vector3(1.15, 1.5, -3.6), Vector3(1.1, 0.78, 0.1))
	hatch.prompt_fn = _hatch_prompt
	hatch.act_fn = _hatch_act
	_make_panel()

func _make_panel() -> void:
	# brass plate with four landing buttons, left of the shutter
	var brass := StandardMaterial3D.new(); brass.albedo_color = Color(0.62, 0.48, 0.26); brass.metallic = 0.85; brass.roughness = 0.35
	var plate := MeshInstance3D.new(); var pb := BoxMesh.new(); pb.size = Vector3(0.09, 0.32, 0.008)
	plate.mesh = pb; plate.material_override = brass; add_child(plate); plate.global_position = Vector3(0.45, 1.5, -3.596)
	var font := load("res://assets/fonts/BricolageGrotesque-Bold.ttf") as Font
	for i in LANDINGS.size():
		var y := 1.6 - i * 0.065
		var lamp := StandardMaterial3D.new(); lamp.albedo_color = Color(0.85, 0.82, 0.76); lamp.roughness = 0.4
		lamp.emission = Color(0.886, 0.455, 0.165); lamp.emission_enabled = true; lamp.emission_energy_multiplier = 0.0
		var b := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.013; c.bottom_radius = 0.014; c.height = 0.01
		b.mesh = c; b.material_override = lamp; add_child(b)
		b.global_position = Vector3(0.435, y, -3.588); b.rotation_degrees.x = 90.0
		lamps.append(lamp)
		var lbl := Label3D.new(); lbl.text = str(LANDINGS[i]); lbl.font = font; lbl.font_size = 40; lbl.pixel_size = 0.0006
		lbl.modulate = Color(0.12, 0.1, 0.09); lbl.outline_size = 0
		add_child(lbl); lbl.global_position = Vector3(0.47, y, -3.591)
		var s := Station.make(self, "lift_button_" + str(LANDINGS[i]), Vector3(0.45, y, -3.59), Vector3(0.08, 0.05, 0.03))
		s.prompt_fn = func(_h: Node) -> String: return "" if away else "Click  landing %s" % LANDINGS[i]
		s.act_fn = func(_h: Node) -> void: select(str(LANDINGS[i]))
		buttons.append(s)

func select(l: String) -> void:
	if away: return
	landing = l
	for i in LANDINGS.size():
		lamps[i].emission_energy_multiplier = 1.6 if LANDINGS[i] == l else 0.0
	_sfx("lift_call_button")

func _hatch_prompt(hands: Node) -> String:
	if away: return ""
	var held: Node3D = hands.get("held")
	if not is_open: return "Click  raise the shutter"
	if held is PlateStation: return "Click  put the %s in the lift" % ("bowl" if (held as PlateStation).kind == "bowl" else "plate")
	if held != null: return ""
	var back := _returned()
	if back: return "Click  take the tray out"
	if plates.size() > 0:
		if landing == "": return "Press a landing first"
		return "Click  lower the shutter and send to %s" % landing
	return "Click  lower the shutter"

func _hatch_act(hands: Node) -> void:
	if away: return
	var held: Node3D = hands.get("held")
	if not is_open:
		open_shutter()
		return
	if held is PlateStation:
		load_plate(hands.call("release") as PlateStation)
		return
	if held != null: return
	var back := _returned()
	if back:
		take_out(back, hands)
		return
	if plates.size() > 0:
		if landing == "": return
		var why := send()
		if why != "": refused.emit(why)
		return
	close_shutter()

func _returned() -> PlateStation:
	for p in plates:
		if p.returned: return p
	return null

func open_shutter() -> void:
	is_open = true
	_sfx("lift_hatch_open")
	if shutter:
		var t := create_tween(); t.tween_property(shutter, "position:y", shutter_y0 + 0.72, 0.5)

func close_shutter() -> void:
	is_open = false
	_sfx("lift_hatch_close")
	if shutter:
		var t := create_tween(); t.tween_property(shutter, "position:y", shutter_y0, 0.45)

func load_plate(p: PlateStation) -> void:
	p.reparent(car, false)
	plates.append(p)
	_lay_out()
	_sfx("set_serving_tray")

func _lay_out() -> void:
	for i in plates.size():
		plates[i].transform = Transform3D(Basis(), Vector3(-0.3 + 0.3 * i, 0.0, 0.0))

## Shutter down, car up. Returns the line Hope says if it can't go.
func send() -> String:
	if check_fn.is_valid():
		var why := str(check_fn.call(landing, plates))
		if why != "":
			return why
	var going := plates.duplicate()
	for p in going:
		(p as PlateStation).room = landing
	plates.clear()
	close_shutter()
	away = true
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.play_after("lift_hatch_close", "lift_motor_up", 0.5, global_position)
	car.visible = false
	for p in going:
		(p as PlateStation).visible = false
	var l := landing
	select("")
	landing = ""
	sent.emit(l, going)
	return ""

## The car comes back down, with whatever is on it.
func arrive(back: Array) -> void:
	car.visible = true
	for p in back:
		var pl := p as PlateStation
		if pl.get_parent() != car:
			pl.reparent(car, false)
		pl.visible = true
		pl.returned = true
		plates.append(pl)
	_lay_out()
	away = false
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.play_after("lift_motor_down", "lift_arrival_bell", 2.2, global_position)

func take_out(p: PlateStation, hands: Node) -> void:
	plates.erase(p)
	p.reparent(get_tree().current_scene if get_tree().current_scene else get_tree().root, true)
	hands.set("held", p)
	p.body.collision_layer = 0
	took_back.emit(p)

func _sfx(id: String) -> void:
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.play(id, Vector3(1.15, 1.5, -3.6))
