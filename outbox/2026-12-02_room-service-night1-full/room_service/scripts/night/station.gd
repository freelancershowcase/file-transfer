class_name Station
extends Node3D
## Something in the kitchen Hope can use that isn't food: the locker, the phone, the lift, the warmer.
## It is an invisible box laid over the real object in the kitchen model. What the crosshair says and what
## a click does come from two callables, so the night script decides both.

var id := ""
var hint := ""                      # crosshair text when nothing else decides it
var active := true
var body: StaticBody3D
var prompt_fn: Callable             # func(hands) -> String
var act_fn: Callable                # func(hands) -> void

static func make(parent: Node, sid: String, pos: Vector3, size: Vector3, text := "", yaw := 0.0) -> Station:
	var s := Station.new()
	s.name = sid.capitalize().replace(" ", "")
	s.id = sid
	s.hint = text
	parent.add_child(s)
	s.global_position = pos
	s.rotation_degrees.y = yaw
	s.body = StaticBody3D.new()
	s.body.collision_layer = 1 << (Ingredient.LAYER - 1)
	s.body.collision_mask = 0
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new(); sh.size = size
	cs.shape = sh
	s.body.add_child(cs)
	s.add_child(s.body)
	s.body.set_meta("station", s)
	return s

func prompt(hands: Node) -> String:
	if not active: return ""
	if prompt_fn.is_valid(): return str(prompt_fn.call(hands))
	return hint

func interact(hands: Node) -> void:
	if not active: return
	if act_fn.is_valid(): act_fn.call(hands)

func set_enabled(on: bool) -> void:
	active = on
	if body: body.collision_layer = (1 << (Ingredient.LAYER - 1)) if on else 0
