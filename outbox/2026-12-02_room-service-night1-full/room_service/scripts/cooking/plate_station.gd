class_name PlateStation
extends Node3D
## A plate or bowl for one order. Food goes on, the plate goes up in the lift, cools on the way, and the
## tray that comes back says what the guest did. Hope can carry it, warm it, stack a sandwich on it and cut
## the sandwich into standing quarters. The old single-plate slice still uses the brass bell.

var items: Array[Ingredient] = []
var body: StaticBody3D
var bell_body: StaticBody3D
var order := {"room": "304", "dish": "hake, potatoes, parsley", "rules": ["warm"]}
var sent := false
var with_bell := true
var kind := "plate"                 # plate, bowl
var room := ""                      # written on the tray when it goes up
var warm := false                   # been in the plate warmer
var stack := false                  # build a sandwich instead of laying things side by side
var cut := false
var sauce := false
var crisps := false
var extras: Array[Node3D] = []      # sauce, crisps, picks, bread on a saucer
var quarters: Array[Node3D] = []
var soup: MeshInstance3D
var soup_mat: StandardMaterial3D
var returned := false               # came back down; inspect, then clear

const CERAMIC := Color(0.93, 0.91, 0.86)
const STACK_MM := {"bread": 12.0, "chicken": 9.0, "lettuce": 3.0, "bacon": 4.0, "egg": 7.0, "tomato": 6.0}

func _ready() -> void:
	if kind == "bowl":
		_make_bowl()
	elif kind == "tray":
		var steel := StandardMaterial3D.new(); steel.albedo_color = Color(0.62, 0.62, 0.6); steel.metallic = 0.85; steel.roughness = 0.35
		var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.42, 0.012, 0.3)
		m.mesh = b; m.material_override = steel; m.position.y = 0.006; add_child(m)
	else:
		var scene := load("res://assets/props/plate.glb") as PackedScene
		if scene:
			add_child(scene.instantiate())
		else:
			var m := MeshInstance3D.new()
			var c := CylinderMesh.new(); c.top_radius = 0.13; c.bottom_radius = 0.1; c.height = 0.018
			m.mesh = c; m.position.y = 0.009; add_child(m)
	body = StaticBody3D.new(); body.collision_layer = 1 << (Ingredient.LAYER - 1); body.collision_mask = 0
	var cs := CollisionShape3D.new(); var sh := CylinderShape3D.new()
	sh.radius = 0.085 if kind == "bowl" else (0.2 if kind == "tray" else 0.13); sh.height = 0.07 if kind == "bowl" else 0.03
	cs.shape = sh; cs.position.y = sh.height * 0.5; body.add_child(cs); add_child(body)
	body.set_meta("plate", self)
	if with_bell:
		_make_bell()

func _make_bowl() -> void:
	# a plain white soup bowl, 16 cm, on its saucer
	var mat := StandardMaterial3D.new(); mat.albedo_color = CERAMIC; mat.roughness = 0.25
	var saucer := MeshInstance3D.new()
	var sc := CylinderMesh.new(); sc.top_radius = 0.105; sc.bottom_radius = 0.075; sc.height = 0.012; sc.radial_segments = 48
	saucer.mesh = sc; saucer.material_override = mat; saucer.position.y = 0.006; add_child(saucer)
	var bowl := MeshInstance3D.new()
	var bc := CylinderMesh.new(); bc.top_radius = 0.08; bc.bottom_radius = 0.042; bc.height = 0.058; bc.radial_segments = 48
	bowl.mesh = bc; bowl.material_override = mat; bowl.position.y = 0.012 + 0.029; add_child(bowl)
	soup = MeshInstance3D.new()
	var sd := CylinderMesh.new(); sd.top_radius = 0.074; sd.bottom_radius = 0.074; sd.height = 0.003; sd.radial_segments = 48
	soup_mat = StandardMaterial3D.new(); soup_mat.albedo_color = Color(0.36, 0.25, 0.14); soup_mat.roughness = 0.3
	soup.mesh = sd; soup.material_override = soup_mat; soup.position.y = 0.0705; soup.visible = false
	add_child(soup)

func _make_bell() -> void:
	# a small brass counter bell, 8 cm across
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color(0.72, 0.55, 0.28); brass.metallic = 0.9; brass.roughness = 0.3
	var base := MeshInstance3D.new()
	var bc := CylinderMesh.new(); bc.top_radius = 0.042; bc.bottom_radius = 0.045; bc.height = 0.012
	var dark := StandardMaterial3D.new(); dark.albedo_color = Color(0.08, 0.07, 0.07); dark.roughness = 0.5
	base.mesh = bc; base.material_override = dark; base.position = Vector3(0.24, 0.006, 0.0)
	add_child(base)
	var dome := MeshInstance3D.new()
	var sp := SphereMesh.new(); sp.radius = 0.038; sp.height = 0.038; sp.is_hemisphere = true
	dome.mesh = sp; dome.material_override = brass; dome.position = Vector3(0.24, 0.012, 0.0)
	add_child(dome)
	var knob := MeshInstance3D.new()
	var kc := CylinderMesh.new(); kc.top_radius = 0.006; kc.bottom_radius = 0.004; kc.height = 0.012
	knob.mesh = kc; knob.material_override = brass; knob.position = Vector3(0.24, 0.056, 0.0)
	add_child(knob)
	bell_body = StaticBody3D.new(); bell_body.collision_layer = 1 << (Ingredient.LAYER - 1); bell_body.collision_mask = 0
	var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = Vector3(0.1, 0.07, 0.1)
	cs.shape = sh; cs.position = Vector3(0.24, 0.035, 0.0); bell_body.add_child(cs); add_child(bell_body)
	bell_body.set_meta("bell", self)

func add(ing: Ingredient) -> void:
	items.append(ing)
	ing.on_plate = self
	ing.reparent(self, false)
	_arrange()

func remove(ing: Ingredient) -> void:
	items.erase(ing)
	ing.on_plate = null
	_arrange()

func has(key: String) -> int:
	var n := 0
	for i in items:
		if i.key == key: n += 1
	return n

func _arrange() -> void:
	if kind == "bowl":
		# chunks sit just under the surface of the broth
		for i in items.size():
			var a := TAU * float(i) / float(maxi(items.size(), 1))
			items[i].transform = Transform3D(Basis().scaled(Vector3.ONE * 0.55), Vector3(cos(a) * 0.03, 0.05, sin(a) * 0.03))
		soup.visible = items.size() > 0
		return
	if stack:
		# each layer pressed to its real thickness and trimmed to the bread's 10.5 cm square
		var y := 0.018
		for ing in items:
			var b := ing.box
			var t: float = STACK_MM.get(ing.key, 8.0) / 1000.0
			var sy := t / maxf(b.size.y, 0.001)
			var sxz := clampf(0.105 / maxf(maxf(b.size.x, b.size.z), 0.001), 0.25, 2.0)
			var bs := Basis().scaled(Vector3(sxz, sy, sxz))
			var c := b.get_center()
			ing.transform = Transform3D(bs, Vector3(-c.x * sxz, y - b.position.y * sy, -c.z * sxz))
			y += t
		return
	for i in items.size():
		var ing := items[i]
		var flip := Basis(Vector3.RIGHT, 0.0 if ing.down == 0 else PI)
		var lift := 0.0 if ing.down == 0 else ing.half_height * 2.0
		ing.transform = Transform3D(flip, Vector3(-0.045 + 0.05 * (i % 3), 0.018 + lift, -0.035 + 0.06 * (i / 3)))

## A spoon of green parsley and garlic sauce beside the fish, keeping the skin clear.
func add_sauce() -> void:
	if sauce or kind != "plate": return
	sauce = true
	var m := MeshInstance3D.new()
	var c := CylinderMesh.new(); c.top_radius = 0.034; c.bottom_radius = 0.038; c.height = 0.004; c.radial_segments = 24
	var mat := StandardMaterial3D.new(); mat.albedo_color = Color(0.36, 0.45, 0.16); mat.roughness = 0.22
	m.mesh = c; m.material_override = mat
	m.position = Vector3(0.06, 0.02, 0.05); m.scale = Vector3(1.0, 1.0, 0.7)
	add_child(m); extras.append(m)
	var flecks := FoodDisplay.place(self, "res://assets/food/states/parsley__chopped.glb", "chopped", Vector3(0.06, 0.022, 0.05))
	if flecks:
		flecks.scale = Vector3.ONE * 0.45
		extras.append(flecks)

## A modest heap of crisps alongside.
func add_crisps() -> void:
	if crisps: return
	crisps = true
	var mat := StandardMaterial3D.new(); mat.albedo_color = Color(0.86, 0.68, 0.32); mat.roughness = 0.45
	var heap := Node3D.new(); heap.position = Vector3(0.0, 0.018, 0.0) if stack else Vector3(0.075, 0.018, 0.06); add_child(heap); extras.append(heap)
	var rng := RandomNumberGenerator.new(); rng.seed = 311
	for i in 16:
		var m := MeshInstance3D.new()
		var s := SphereMesh.new(); s.radius = 0.016; s.height = 0.006; s.radial_segments = 10; s.rings = 4
		m.mesh = s; m.material_override = mat
		var a := rng.randf() * TAU; var r := rng.randf() * 0.025
		m.position = Vector3(cos(a) * r, 0.003 + float(i) * 0.0012, sin(a) * r)
		m.rotation = Vector3(rng.randf_range(-0.6, 0.6), rng.randf() * TAU, rng.randf_range(-0.6, 0.6))
		heap.add_child(m)

## Four triangles off both diagonals, stood on their crust edge with a wooden pick through each.
func cut_quarters() -> bool:
	if not stack or cut or items.size() < 2: return false
	cut = true
	var pick_mat := StandardMaterial3D.new(); pick_mat.albedo_color = Color(0.78, 0.64, 0.42); pick_mat.roughness = 0.7
	var dirs := [Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(-1, 0, 0)]
	var half := 0.0
	for ing in items:
		for n in ing.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.is_visible_in_tree():
				var b := _to_plate(mi) * mi.get_aabb()
				half = maxf(half, maxf(absf(b.position.x), absf(b.end.x)))
	half = clampf(half, 0.03, 0.08)
	for k in 4:
		var q := Node3D.new(); q.name = "Quarter%d" % k
		var d: Vector3 = dirs[k]
		for ing in items:
			for n in ing.find_children("*", "MeshInstance3D", true, false):
				var mi := n as MeshInstance3D
				if not mi.is_visible_in_tree(): continue
				var xf := _to_plate(mi)
				var copy := MeshInstance3D.new(); copy.mesh = mi.mesh
				copy.transform = xf
				for s in mi.mesh.get_surface_count():
					var src := mi.get_active_material(s)
					if src is ShaderMaterial:
						var sm := (src as ShaderMaterial).duplicate() as ShaderMaterial
						sm.set_shader_parameter("quarter", k)
						sm.set_shader_parameter("clip_x", Vector4(xf.basis.x.x, xf.basis.y.x, xf.basis.z.x, xf.origin.x))
						sm.set_shader_parameter("clip_y", Vector4(xf.basis.x.y, xf.basis.y.y, xf.basis.z.y, xf.origin.y))
						sm.set_shader_parameter("clip_z", Vector4(xf.basis.x.z, xf.basis.y.z, xf.basis.z.z, xf.origin.z))
						sm.set_shader_parameter("inner_colour", _inner(ing.key))
						copy.set_surface_override_material(s, sm)
				q.add_child(copy)
		# stand it up: the outer crust edge goes down, the point at the centre goes up
		var centre_dir := -d
		var axis := centre_dir.cross(Vector3.UP).normalized()
		var pivot := Node3D.new()
		add_child(pivot)
		pivot.add_child(q)
		q.position = -d * half              # outer edge sits at the pivot
		pivot.basis = Basis(axis, PI * 0.5)
		pivot.position = Vector3(0, 0.018, 0) + d * 0.07
		var pick := MeshInstance3D.new()
		var pc := CylinderMesh.new(); pc.top_radius = 0.0015; pc.bottom_radius = 0.0015; pc.height = 0.075
		pick.mesh = pc; pick.material_override = pick_mat
		pick.position = Vector3(0, half * 0.55, 0) + d * 0.0
		pivot.add_child(pick)
		pick.global_position = pivot.global_position + Vector3(0, half * 0.6, 0)
		pick.global_basis = Basis()
		quarters.append(pivot)
	for ing in items:
		ing.visible = false
	return true

func _to_plate(n: Node3D) -> Transform3D:
	return global_transform.affine_inverse() * n.global_transform

static func _inner(key: String) -> Color:
	match key:
		"bread": return Color(0.9, 0.84, 0.68)
		"chicken": return Color(0.93, 0.89, 0.8)
		"bacon": return Color(0.78, 0.42, 0.36)
		"egg": return Color(0.96, 0.82, 0.32)
		"tomato": return Color(0.82, 0.22, 0.14)
		"lettuce": return Color(0.62, 0.78, 0.36)
	return Color(0.85, 0.8, 0.68)

## Soup colour from what went in.
func fill_soup(c: Color) -> void:
	if soup_mat: soup_mat.albedo_color = c
	if soup: soup.visible = true

## Scraped and washed: everything on it goes.
func clear_food() -> void:
	for ing in items:
		ing.queue_free()
	items.clear()
	for e in extras:
		e.queue_free()
	extras.clear()
	for q in quarters:
		q.queue_free()
	quarters.clear()
	if soup: soup.visible = false
	sauce = false; crisps = false; cut = false

## Up the lift: it cools on the way, then the guest eats or doesn't.
func send() -> Dictionary:
	if sent:
		return {"tray": "", "line": "That one's already gone up."}
	if items.is_empty():
		return {"tray": "", "line": "Nothing on the plate."}
	for ing in items:
		var c := CookSim.can_send(ing.food)
		if not c["ok"]:
			return {"tray": "", "line": c["line"]}
	var r := judge(3.0)
	sent = true
	var lines := {"clean": "The tray came back clean.", "mostly": "Most of it eaten.", "picked": "Picked at.", "untouched": "Untouched."}
	r["line"] = "Up to %s. %s" % [order["room"], lines.get(r["tray"], "")]
	return r

func judge(minutes: float) -> Dictionary:
	var foods := []
	var hot := 0.0
	for ing in items:
		foods.append(ing.food)
		hot += ing.food.core_c
	hot /= maxf(items.size(), 1)
	var arrive := CookSim.lift_cooling(hot, minutes, warm or with_bell, true)
	var r := CookSim.judge(foods, order, arrive)
	r["arrive_c"] = arrive
	return r
