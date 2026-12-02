class_name Ingredient
extends Node3D
## One real ingredient the player can pick up, cut state fixed. CookSim does the physics, the shader shows it.

const SHADER_PLAIN := preload("res://shaders/cooking_food.gdshader")
const SHADER_SSS := preload("res://shaders/cooking_food_sss.gdshader")   # raw flesh lets light in; needs a real GPU
const SHADER_CLEAR := preload("res://shaders/cooking_food_clear.gdshader")
const LAYER := 2                     # physics layer the interaction ray looks at

static var _shader: Shader = null
static func food_shader() -> Shader:
	## Subsurface scattering on real GPUs; software renderers (llvmpipe, used for testing) hang on it.
	if _shader == null:
		var adapter := RenderingServer.get_video_adapter_name().to_lower()
		_shader = SHADER_PLAIN if (adapter.contains("llvmpipe") or adapter.contains("software") or OS.get_environment("RS_NO_SSS") != "") else SHADER_SSS
	return _shader

var key := ""                        # CookSim kind
var label := ""                      # what Hope calls it
var food: CookSim.FoodItem
var mats: Array[ShaderMaterial] = []
var down := 0                        # face on the metal: 0 = the model's underside, 1 = its top
var side_brown := [0.0, 0.0]
var side_burnt := [0.0, 0.0]
var in_pan: Node = null              # PanStation
var on_plate: Node = null            # PlateStation
var body: StaticBody3D
var half_height := 0.02
var box := AABB()                    # the visible pieces, in this node's space

static func spawn(parent: Node3D, path: String, state: String, pos: Vector3, yaw: float, k: String, lbl: String, cut := "whole", grams := 100.0) -> Ingredient:
	var ing := Ingredient.new()
	ing.name = lbl.capitalize().replace(" ", "")
	parent.add_child(ing)
	var holder := FoodDisplay.place(ing, path, state, Vector3.ZERO, yaw)
	if holder == null:
		ing.queue_free()
		return null
	ing.position = pos
	ing.setup(k, lbl, cut, grams)
	return ing

func setup(k: String, lbl: String, cut: String, grams: float) -> void:
	key = k
	label = lbl
	food = CookSim.FoodItem.new(k, cut, grams)
	var box := AABB()
	var first := true
	for n in find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if not mi.is_visible_in_tree():
			continue
		var xf := _local_xf(mi)
		var b := xf * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
		for i in mi.mesh.get_surface_count():
			var src := mi.get_active_material(i)
			var sm := ShaderMaterial.new()
			var clear := false
			if src is BaseMaterial3D:
				var bm := src as BaseMaterial3D
				clear = bm.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
				sm.shader = SHADER_CLEAR if clear else food_shader()
				sm.set_shader_parameter("raw_albedo", bm.albedo_texture)
				sm.set_shader_parameter("raw_tint", Color(bm.albedo_color.r, bm.albedo_color.g, bm.albedo_color.b))
				sm.set_shader_parameter("base_roughness", bm.roughness)
			else:
				sm.shader = food_shader()
			sm.set_shader_parameter("use_sides", true)
			sm.set_shader_parameter("moisture", food.moisture * 0.6)
			mi.set_surface_override_material(i, sm)
			mats.append(sm)
	self.box = box
	half_height = maxf(box.size.y * 0.5, 0.008)
	body = StaticBody3D.new()
	body.collision_layer = 1 << (LAYER - 1)
	body.collision_mask = 0
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(maxf(box.size.x, 0.04), maxf(box.size.y, 0.03), maxf(box.size.z, 0.04))
	cs.shape = shape
	cs.position = box.get_center()
	body.add_child(cs)
	add_child(body)
	body.set_meta("ingredient", self)
	refresh()

func _local_xf(n: Node) -> Transform3D:
	var xf := Transform3D()
	var c: Node = n
	while c != self and c != null:
		if c is Node3D:
			xf = (c as Node3D).transform * xf
		c = c.get_parent()
	return xf

## Called after CookSim has stepped the pan this piece is in.
func after_step() -> void:
	side_brown[down] = food.brown
	side_burnt[down] = food.burnt
	if down == 1: food.stuck = false   # only the skin side bonds to the metal
	refresh()

## Turn it over. A fillet whose skin hasn't released tears.
func flip() -> String:
	if has_meta("omelette") and not has_meta("folded"):
		return fold()
	CookSim.move(food)
	down = 1 - down
	food.brown = side_brown[down]
	food.burnt = side_burnt[down]
	food.surface_c = lerp(food.core_c, food.surface_c, 0.3)   # the new face starts cooler
	rotate_object_local(Vector3.RIGHT, PI)
	position.y += 0.0
	refresh()
	if food.torn:
		return "It tore. The skin wasn't ready to let go."
	return ""

## Beaten egg poured into the pan lies flat until it sets, then folds into a French omelette.
func pour_flat(path: String, state: String) -> void:
	swap_model(path, state)
	set_meta("omelette", true)
	for c in get_children():
		if c != body and c is Node3D: (c as Node3D).scale = Vector3(1.45, 0.32, 1.25)

func fold() -> String:
	if set_amount() < 0.5:
		return "Still liquid on top. Not yet."
	set_meta("folded", true)
	for c in get_children():
		if c != body and c is Node3D:
			var t := create_tween()
			t.tween_property(c, "scale", Vector3.ONE, 0.35)
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka: ka.play("fold_omelette", global_position)
	return "Folded. Soft, pale gold." if food.brown < 0.08 else "Folded. It's taken colour underneath."

## Same food, new look (a bowl of beaten egg poured out, say). Cooking state stays.
func swap_model(path: String, state: String) -> void:
	for c in get_children():
		if c != body:
			remove_child(c)
			c.queue_free()
	mats.clear()
	FoodDisplay.place(self, path, state, Vector3.ZERO, 0.0)
	_make_mats()
	refresh()

func _make_mats() -> AABB:
	var box := AABB()
	var first := true
	for n in find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if not mi.is_visible_in_tree():
			continue
		var xf := _local_xf(mi)
		var b := xf * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
		for i in mi.mesh.get_surface_count():
			var src := mi.get_active_material(i)
			var sm := ShaderMaterial.new()
			if src is BaseMaterial3D:
				var bm := src as BaseMaterial3D
				var clear := bm.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
				sm.shader = SHADER_CLEAR if clear else food_shader()
				sm.set_shader_parameter("raw_albedo", bm.albedo_texture)
				sm.set_shader_parameter("raw_tint", Color(bm.albedo_color.r, bm.albedo_color.g, bm.albedo_color.b))
				sm.set_shader_parameter("base_roughness", bm.roughness)
			else:
				sm.shader = food_shader()
			sm.set_shader_parameter("use_sides", true)
			sm.set_shader_parameter("moisture", food.moisture * 0.6)
			mi.set_surface_override_material(i, sm)
			mats.append(sm)
	return box

func set_amount() -> float:
	match key:
		"hake_fresh", "hake_reserved":
			return clamp((food.core_c - 40.0) / 22.0, 0.0, 1.0)
		"chicken":
			return clamp((food.core_c - 45.0) / 30.0, 0.0, 1.0)
		"egg":
			return clamp((food.core_c - 58.0) / 14.0, 0.0, 1.0)
		"bacon", "sausage":
			return clamp((food.core_c - 50.0) / 25.0, 0.0, 0.7)
	return 0.0

func refresh() -> void:
	# The underside's colour is the model's -Y face; when flipped, the stored faces swap with it.
	var bottom := 0 if down == 0 else 1
	var top := 1 - bottom
	for m in mats:
		m.set_shader_parameter("brown", side_brown[0])
		m.set_shader_parameter("brown_top", side_brown[1])
		m.set_shader_parameter("burnt", side_burnt[0])
		m.set_shader_parameter("burnt_top", side_burnt[1])
		m.set_shader_parameter("moisture", clamp(food.moisture * 0.7, 0.0, 1.0))
		m.set_shader_parameter("set_amount", set_amount())
	if bottom == top:
		pass

func describe() -> String:
	return label

## Plain words for the probe, the way Hope would say them.
func probe_line() -> String:
	var c := CookSim.probe_c(food)
	var s := "%s: %d°C in the middle." % [label.capitalize(), c]
	match key:
		"hake_fresh", "hake_reserved":
			if c < 50: s += " Still glassy."
			elif c <= 63: s += " Just set. Take it off soon."
			else: s += " Going dry."
		"chicken":
			if c < 74: s += " Not safe yet."
			elif c <= 82: s += " Safe, still juicy."
			else: s += " Drying out."
		"egg":
			if c < 62: s += " Runny."
			elif c < 72: s += " Soft."
			else: s += " Firm."
	return s
