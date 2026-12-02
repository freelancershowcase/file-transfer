class_name FridgeStation
extends Node3D
## The walk-in fridge and dry store. Click it to see what's actually in stock tonight and take one.
## Everything comes out of the Pantry, so a ruined piece is really gone.

signal took(key: String)

var pantry: Pantry
var body: StaticBody3D
# what the slice can take, with the amount one "take" removes and Hope's word for it
const OFFER := [
	["hake_fresh", 1.0, "a hake portion"],
	["chicken", 200.0, "two chicken thighs"],
	["egg", 1.0, "an egg"],
	["bacon", 2.0, "two rashers of bacon"],
	["potato", 1.0, "a potato"],
	["garlic", 1.0, "a bulb of garlic"],
	["bread", 1.0, "a slice of bread"],
]

func _ready() -> void:
	body = StaticBody3D.new(); body.collision_layer = 1 << (Ingredient.LAYER - 1); body.collision_mask = 0
	var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = Vector3(0.95, 1.9, 0.7)
	cs.shape = sh; cs.position = Vector3(0, 0.95, 0); body.add_child(cs); add_child(body)
	body.set_meta("fridge", self)

func left(key: String) -> String:
	var a := pantry.available(key)
	var u := pantry.unit(key)
	if u == "g": return "%d g" % int(a)
	return "%d" % int(a)

func can_take(key: String, amount: float) -> bool:
	return pantry.available(key) >= amount

func take(key: String, amount: float) -> bool:
	if pantry.take(key, amount) == "":
		return false
	took.emit(key)
	return true
