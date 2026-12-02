class_name ToolItem
extends Node3D
## Something Hope uses rather than cooks: the oil bottle, the salt cellar, the butter.
## Pick it up with a click, then click the pan (oil, butter) or a piece of food (salt).

var kind := ""           # "oil", "butter", "salt"
var label := ""
var body: StaticBody3D

static func spawn(parent: Node3D, path: String, state: String, pos: Vector3, yaw: float, k: String, lbl: String) -> ToolItem:
	var t := ToolItem.new()
	t.name = lbl.capitalize().replace(" ", "")
	parent.add_child(t)
	if FoodDisplay.place(t, path, state, Vector3.ZERO, yaw) == null:
		t.queue_free()
		return null
	t.position = pos
	t.kind = k
	t.label = lbl
	t._make_body()
	return t

## A tool built from simple shapes: the knife, a small bowl of sauce, a bowl of crisps.
static func simple(parent: Node3D, shape: String, pos: Vector3, yaw: float, k: String, lbl: String) -> ToolItem:
	var t := ToolItem.new()
	t.name = lbl.capitalize().replace(" ", "")
	parent.add_child(t)
	var ceramic := StandardMaterial3D.new(); ceramic.albedo_color = Color(0.93, 0.91, 0.86); ceramic.roughness = 0.25
	match shape:
		"knife":
			var steel := StandardMaterial3D.new(); steel.albedo_color = Color(0.7, 0.7, 0.72); steel.metallic = 0.9; steel.roughness = 0.25
			var black := StandardMaterial3D.new(); black.albedo_color = Color(0.06, 0.055, 0.05); black.roughness = 0.5
			t._box(Vector3(0.2, 0.002, 0.035), Vector3(0.0, 0.009, 0.0), steel)
			t._box(Vector3(0.12, 0.016, 0.022), Vector3(0.16, 0.009, 0.0), black)
		"bowl_sauce", "bowl_crisps":
			var c := CylinderMesh.new(); c.top_radius = 0.055; c.bottom_radius = 0.035; c.height = 0.04; c.radial_segments = 32
			var m := MeshInstance3D.new(); m.mesh = c; m.material_override = ceramic; m.position.y = 0.02; t.add_child(m)
			var top := StandardMaterial3D.new(); top.roughness = 0.3
			top.albedo_color = Color(0.34, 0.44, 0.15) if shape == "bowl_sauce" else Color(0.86, 0.68, 0.32)
			var d := CylinderMesh.new(); d.top_radius = 0.05; d.bottom_radius = 0.05; d.height = 0.004
			var dm := MeshInstance3D.new(); dm.mesh = d; dm.material_override = top; dm.position.y = 0.041; t.add_child(dm)
	t.position = pos
	t.rotation_degrees.y = yaw
	t.kind = k
	t.label = lbl
	t._make_body()
	return t

func _box(size: Vector3, at: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = size
	m.mesh = b; m.material_override = mat; m.position = at; add_child(m)

func _make_body() -> void:
	var box := AABB()
	var first := true
	for n in find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if not mi.is_visible_in_tree(): continue
		var xf := Transform3D()
		var c: Node = mi
		while c != self and c != null:
			if c is Node3D: xf = (c as Node3D).transform * xf
			c = c.get_parent()
		var b := xf * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	body = StaticBody3D.new()
	body.collision_layer = 1 << (Ingredient.LAYER - 1)
	body.collision_mask = 0
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(maxf(box.size.x, 0.05), maxf(box.size.y, 0.05), maxf(box.size.z, 0.05))
	cs.shape = sh
	cs.position = box.get_center()
	body.add_child(cs)
	add_child(body)
	body.set_meta("tool", self)
