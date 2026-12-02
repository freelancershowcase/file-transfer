class_name Interactor
extends Node3D
## Hope's hands. Lives under the camera and acts on whatever is under the crosshair.
## Mouse first:
##   left click   pick up / put down; with a tool in hand, use it (oil or butter on the pan, salt on food);
##                the bell sends the plate; the fridge opens the stock list
##   right click  turn what's in the pan; pat dry what you're holding; otherwise probe it
##   scroll       heat up or down, looking at the pan
## Keys stay as shortcuts: E use, F turn, T probe, Q/R heat, G send, hold Space to wait.

signal said(line: String)
signal fridge_opened(fridge: FridgeStation)
signal acted(what: String, obj: Object)   # for the night script: "plated", "cut", "sauce", "ladled", ...

var cam: Camera3D
var held: Node3D = null            # Ingredient or ToolItem
var target: Object = null
var target_kind := ""              # "ingredient", "tool", "pan", "plate", "bell", "fridge", "surface", ""
var target_point := Vector3.ZERO
var reach := 2.2
var waiting := false               # Space held: the slice runs time faster until something happens
var enabled := true

func _ready() -> void:
	cam = get_parent() as Camera3D

func sfx(id: String, at: Vector3) -> void:
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.play(id, at)

func _drop_cue(p: PanStation, ing: Ingredient) -> String:
	if p.pan.heat == 0 or p.pan.temp_c < 120.0: return "drop_into_cold_pan"
	match ing.key:
		"hake_fresh", "hake_reserved": return "hake_into_hot_oil" if p.pan.medium != "dry" else "dry_hake_hits_hot_pan"
		"chicken": return "chicken_hits_pan"
		"bacon", "sausage": return "bacon_starts_to_render"
		"egg": return "pour_beaten_egg_into_pan"
	return "vegetables_into_hot_pan"

func _physics_process(_dt: float) -> void:
	_aim()
	if held:
		var f := -cam.global_transform.basis.z
		held.global_position = cam.global_position + f * 0.42 - cam.global_transform.basis.y * (0.24 if held is PlateStation else 0.16)
		if held is PlateStation: held.global_basis = Basis(Vector3.UP, cam.global_rotation.y)

func _held_body() -> StaticBody3D:
	if held is Ingredient: return (held as Ingredient).body
	if held is ToolItem: return (held as ToolItem).body
	if held is PlateStation: return (held as PlateStation).body
	return null

## Hand over whatever is held (to the lift, the sink). Returns it.
func release() -> Node3D:
	var h := held
	held = null
	if h: _put_back_collision(h)
	return h

func _aim() -> void:
	target = null
	target_kind = ""
	if cam == null: return
	var space := get_world_3d().direct_space_state
	var from := cam.global_position
	var q := PhysicsRayQueryParameters3D.create(from, from - cam.global_transform.basis.z * reach)
	var hb := _held_body()
	if hb: q.exclude = [hb.get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty(): return
	target_point = hit["position"]
	var c: Object = hit["collider"]
	for k in ["station", "ingredient", "tool", "pan", "plate", "bell", "fridge"]:
		if c.has_meta(k):
			target = c.get_meta(k)
			target_kind = k
			return
	target = c
	target_kind = "surface"

## What the crosshair hint says: actions only, no numbers.
func prompt() -> String:
	if not enabled: return ""
	var hold_name := ""
	if held is Ingredient: hold_name = (held as Ingredient).label
	elif held is ToolItem: hold_name = (held as ToolItem).label
	elif held is PlateStation: hold_name = "bowl" if (held as PlateStation).kind == "bowl" else "plate"
	if target_kind == "station":
		return (target as Station).prompt(self)
	if held is ToolItem and target_kind == "plate":
		var tk := (held as ToolItem).kind
		var pl := target as PlateStation
		if tk == "knife" and pl.stack and not pl.cut: return "Click  cut into quarters"
		if tk == "sauce" and pl.kind == "plate": return "Click  spoon the sauce beside it"
		if tk == "crisps": return "Click  crisps alongside"
		if tk == "cumin": return "Click  a little cumin"
		if tk == "oil" and pl.kind == "bowl": return "Click  a thread of olive oil"
	if held is ToolItem and (held as ToolItem).kind == "stock" and target_kind == "pan": return "Click  pour in the stock"
	if held is PlateStation and target_kind == "pan" and (held as PlateStation).kind == "bowl": return "Click  ladle it into the bowl"
	match target_kind:
		"pan":
			if held is ToolItem and (held as ToolItem).kind in ["oil", "butter"]: return "Click  pour the %s     Scroll  heat" % hold_name
			if held is Ingredient: return "Click  into the pan     Scroll  heat"
			return "Scroll  heat"
		"ingredient":
			var ing := target as Ingredient
			if held is ToolItem and (held as ToolItem).kind == "salt": return "Click  salt the %s" % ing.label
			if held: return ""
			if ing.in_pan: return "Click  take out     Right-click  turn it"
			return "Click  pick up the %s     Right-click  probe" % ing.label
		"tool":
			if held: return ""
			return "Click  pick up the %s" % (target as ToolItem).label
		"plate":
			if held is Ingredient: return "Click  %s the %s" % ["into the bowl:" if (target as PlateStation).kind == "bowl" else "plate", hold_name]
			if held == null and not (target as PlateStation).with_bell: return "Click  pick up the %s" % ("bowl" if (target as PlateStation).kind == "bowl" else "plate")
			return "Plate for %s" % (target as PlateStation).order["room"]
		"bell":
			return "Click  ring for the lift"
		"fridge":
			return "Click  open the fridge"
		"surface":
			if held: return "Click  put the %s down%s" % [hold_name, "     Right-click  pat dry" if held is Ingredient else ""]
	if held is Ingredient: return "Right-click  pat dry"
	return ""

func _unhandled_input(event: InputEvent) -> void:
	if not enabled: return
	if event is InputEventMouseButton and event.pressed:
		match (event as InputEventMouseButton).button_index:
			MOUSE_BUTTON_LEFT: use()
			MOUSE_BUTTON_RIGHT: alt()
			MOUSE_BUTTON_WHEEL_UP: heat(1)
			MOUSE_BUTTON_WHEEL_DOWN: heat(-1)
	elif event is InputEventKey:
		var ke := event as InputEventKey
		if ke.keycode == KEY_SPACE:
			waiting = ke.pressed
			return
		if not ke.pressed or ke.echo: return
		match ke.keycode:
			KEY_E: use()
			KEY_F: flip()
			KEY_Q: heat(-1)
			KEY_R: heat(1)
			KEY_T: probe()
			KEY_G: ring()

func _put_back_collision(n: Node3D) -> void:
	var b: StaticBody3D = null
	if n is Ingredient: b = (n as Ingredient).body
	elif n is ToolItem: b = (n as ToolItem).body
	elif n is PlateStation: b = (n as PlateStation).body
	if b: b.collision_layer = 1 << (Ingredient.LAYER - 1)

func use() -> void:
	var t := target
	if target_kind == "station":
		(t as Station).interact(self)
		return
	if held is ToolItem and target_kind == "plate":
		var pl := t as PlateStation
		match (held as ToolItem).kind:
			"knife":
				if pl.cut_quarters():
					sfx("quarter_club", pl.global_position)
					said.emit("Four quarters. Picks in.")
					acted.emit("cut", pl)
				return
			"sauce":
				if pl.kind == "plate":
					pl.add_sauce()
					sfx("spoon_parsley_sauce", pl.global_position)
					acted.emit("sauce", pl)
				return
			"crisps":
				pl.add_crisps()
				sfx("crisps_into_serving_dish", pl.global_position)
				acted.emit("crisps", pl)
				return
			"cumin":
				for ing in pl.items: CookSim.season(ing.food, 0.0)
				pl.set_meta("cumin", true)
				sfx("pinch_cumin", pl.global_position)
				said.emit("A little cumin.")
				acted.emit("cumin", pl)
				return
			"oil":
				if pl.kind == "bowl":
					pl.set_meta("oil", true)
					sfx("film_pan_with_oil", pl.global_position)
					said.emit("A thread of olive oil.")
					acted.emit("oil", pl)
					return
	if held is ToolItem and (held as ToolItem).kind == "stock" and target_kind == "pan":
		var ps := t as PanStation
		if ps.has_method("add_stock"):
			ps.call("add_stock")
			sfx("pour_vegetable_stock", ps.global_position)
			said.emit("Vegetable stock in.")
			acted.emit("stock", ps)
		return
	if held is PlateStation and target_kind == "pan" and (held as PlateStation).kind == "bowl":
		var ps2 := t as PanStation
		if ps2.has_method("ladle_into"):
			if ps2.call("ladle_into", held):
				sfx("ladle_thick_stew", ps2.global_position)
				acted.emit("ladled", held)
		return
	if held is ToolItem:
		var tool := held as ToolItem
		if target_kind == "pan" and tool.kind in ["oil", "butter"]:
			(t as PanStation).add_oil(tool.kind)
			sfx("film_pan_with_oil" if tool.kind == "oil" else "butter_foams", (t as PanStation).global_position)
			said.emit("A splash of olive oil." if tool.kind == "oil" else "A knob of butter. It foams.")
			return
		if target_kind == "ingredient" and tool.kind == "salt":
			CookSim.season((t as Ingredient).food, 0.6)
			sfx("pinch_salt", target_point)
			said.emit("A pinch of salt.")
			return
	if target_kind == "bell":
		ring()
		return
	if target_kind == "fridge" and held == null:
		sfx("fridge_door_open", target_point)
		fridge_opened.emit(t as FridgeStation)
		return
	if held == null and target_kind == "plate" and not (t as PlateStation).with_bell:
		var pl2 := t as PlateStation
		pl2.reparent(get_tree().current_scene if get_tree().current_scene else get_tree().root, true)
		held = pl2
		pl2.body.collision_layer = 0
		acted.emit("picked_plate", pl2)
		return
	if held == null:
		if target_kind == "ingredient" and (t as Ingredient).on_plate and ((t as Ingredient).on_plate as PlateStation).cut:
			return
		if target_kind == "ingredient" or target_kind == "tool":
			var n := t as Node3D
			if n is Ingredient:
				var ing := n as Ingredient
				if ing.in_pan:
					var was_stuck := ing.food.stuck
					var pan_at := (ing.in_pan as PanStation).global_position
					(ing.in_pan as PanStation).remove(ing)
					sfx("skin_catches_and_tears" if was_stuck else "lift_food_from_pan", pan_at)
					if was_stuck: said.emit("It tore coming off. The skin was still stuck.")
				if ing.on_plate: (ing.on_plate as PlateStation).remove(ing)
			n.reparent(get_tree().current_scene if get_tree().current_scene else get_tree().root, true)
			held = n
			var b := _held_body()
			if b: b.collision_layer = 0
		return
	var h := held
	if target_kind == "pan" and h is Ingredient:
		var p := t as PanStation
		held = null
		_put_back_collision(h)
		sfx(_drop_cue(p, h as Ingredient), p.global_position)
		if h.has_meta("pour_as"):
			var pa: Array = h.get_meta("pour_as")
			h.remove_meta("pour_as")
			if pa.size() > 2 and not bool(pa[2]): (h as Ingredient).swap_model(str(pa[0]), str(pa[1]))
			else: (h as Ingredient).pour_flat(str(pa[0]), str(pa[1]))
		p.add(h as Ingredient)
		if p.pan.heat == 0: said.emit("The burner's off.")
		elif p.pan.temp_c < 120.0: said.emit("No sizzle. The pan isn't hot yet.")
		elif p.pan.medium == "dry" and (h as Ingredient).key in ["hake_fresh", "hake_reserved", "egg", "chicken"]: said.emit("No fat in the pan. It'll stick.")
		return
	if target_kind == "plate" and h is Ingredient:
		held = null
		_put_back_collision(h)
		(t as PlateStation).add(h as Ingredient)
		sfx("plate_food_soft", (t as PlateStation).global_position)
		acted.emit("plated", t)
		return
	if target_kind == "surface":
		held = null
		_put_back_collision(h)
		h.global_transform = Transform3D(Basis(Vector3.UP, h.global_rotation.y) if h is PlateStation else Basis(), target_point + Vector3(0, 0.002, 0))
		if h is PlateStation:
			sfx("warm_plate_place" if (h as PlateStation).warm else "board_set_down", target_point)
			acted.emit("set_plate", h)
			return
		sfx("raw_fish_set_on_board" if (h is Ingredient and (h as Ingredient).key.begins_with("hake")) else "board_set_down", target_point)

## Right click.
func alt() -> void:
	if target_kind == "ingredient" and (target as Ingredient).in_pan and held == null:
		flip()
	elif held is Ingredient:
		pat_dry()
	elif target_kind == "ingredient":
		probe()

func flip() -> void:
	if target_kind == "ingredient" and (target as Ingredient).in_pan:
		var ing := target as Ingredient
		var was_omelette := ing.has_meta("omelette") and not ing.has_meta("folded")
		var line := ing.flip()
		(ing.in_pan as PanStation)._arrange()
		if was_omelette:
			said.emit(line)
			acted.emit("folded" if ing.has_meta("folded") else "fold_early", ing)
			return
		sfx("skin_catches_and_tears" if ing.food.torn else ("turn_chicken_with_tongs" if ing.key == "chicken" else "turn_released_fillet"), ing.global_position)
		said.emit(line if line != "" else "Turned.")

func heat(d: int) -> void:
	if target_kind == "pan":
		var p := target as PanStation
		p.set_heat(p.pan.heat + d)

func probe() -> void:
	if target_kind == "ingredient":
		var ka := get_node_or_null("/root/KitchenAudio")
		if ka: ka.play_after("probe_insert", "probe_readout", 0.7, target_point)
		said.emit((target as Ingredient).probe_line())

func pat_dry() -> void:
	if held is Ingredient:
		var ing := held as Ingredient
		ing.food.pat_dry()
		ing.refresh()
		sfx("pat_potato_dry" if ing.key == "potato" else "pat_fish_dry", ing.global_position)
		said.emit("Patted dry with a towel.")

func ring() -> void:
	var plate: PlateStation = null
	if target_kind in ["bell", "plate"]: plate = target as PlateStation
	if plate == null: return
	var r := plate.send()
	if plate.sent:
		var ka := get_node_or_null("/root/KitchenAudio")
		if ka: ka.play_after("lift_call_button", "lift_motor_up", 0.6, plate.global_position)
	said.emit(str(r.get("line", "")))
