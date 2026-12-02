class_name PotStation
extends PanStation
## A two-litre saucepan on the back burner. Soften onion in a little oil, add the vegetables and lentils,
## pour in the stock, simmer until the potato yields. CookSim treats it as a liquid once the stock is in.

var broth: MeshInstance3D
var broth_mat: StandardMaterial3D
var stock_ml := 0.0

func _init() -> void:
	pan = CookSim.Cookware.new("saucepan", "dry", 20.0)

func _ready() -> void:
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color(0.6, 0.6, 0.6); steel.metallic = 0.9; steel.roughness = 0.28
	var shell := MeshInstance3D.new()
	var cyl := CylinderMesh.new(); cyl.top_radius = 0.1; cyl.bottom_radius = 0.1; cyl.height = 0.12; cyl.radial_segments = 48
	shell.mesh = cyl; shell.position.y = 0.06; shell.material_override = steel
	add_child(shell)
	broth = MeshInstance3D.new()
	var bd := CylinderMesh.new(); bd.top_radius = 0.094; bd.bottom_radius = 0.094; bd.height = 0.004; bd.radial_segments = 48
	broth_mat = StandardMaterial3D.new(); broth_mat.albedo_color = Color(0.74, 0.6, 0.3)
	broth_mat.roughness = 0.3
	broth.mesh = bd; broth.material_override = broth_mat; broth.position.y = 0.122; broth.visible = false
	add_child(broth)
	var rim := MeshInstance3D.new()
	var tor := TorusMesh.new(); tor.inner_radius = 0.096; tor.outer_radius = 0.104
	rim.mesh = tor; rim.material_override = steel; rim.position.y = 0.12
	add_child(rim)
	var handle := MeshInstance3D.new()
	var hb := BoxMesh.new(); hb.size = Vector3(0.18, 0.02, 0.028)
	var black := StandardMaterial3D.new(); black.albedo_color = Color(0.07, 0.065, 0.06); black.roughness = 0.6
	handle.mesh = hb; handle.position = Vector3(0.0, 0.1, 0.19); handle.rotation_degrees.y = 90.0
	handle.material_override = black
	add_child(handle)
	oil_disc = MeshInstance3D.new()
	var od := CylinderMesh.new(); od.top_radius = 0.094; od.bottom_radius = 0.094; od.height = 0.002
	var oil := StandardMaterial3D.new()
	oil.albedo_color = Color(0.78, 0.62, 0.22, 0.28); oil.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	oil.roughness = 0.35; oil.metallic_specular = 0.45
	oil_disc.mesh = od; oil_disc.material_override = oil; oil_disc.position.y = 0.012; oil_disc.visible = false
	add_child(oil_disc)
	flame = MeshInstance3D.new()
	var ft := TorusMesh.new(); ft.inner_radius = 0.045; ft.outer_radius = 0.06
	flame_mat = StandardMaterial3D.new()
	flame_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flame_mat.albedo_color = Color(0.35, 0.55, 1.0, 0.8); flame_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	flame_mat.emission_enabled = true; flame_mat.emission = Color(0.3, 0.5, 1.0)
	flame.mesh = ft; flame.material_override = flame_mat; flame.position.y = -0.02; flame.scale = Vector3(1, 0.25, 1)
	add_child(flame)
	light = OmniLight3D.new(); light.light_color = Color(1.0, 0.6, 0.3); light.omni_range = 0.8
	add_child(light)
	smoke = _particles(Color(0.55, 0.54, 0.52, 0.18), 0.3)
	steam = _particles(Color(0.92, 0.92, 0.9, 0.22), 0.4)
	steam.position.y = 0.14
	surface_y = 0.012
	body = StaticBody3D.new(); body.collision_layer = 1 << (Ingredient.LAYER - 1); body.collision_mask = 0
	var cs := CollisionShape3D.new(); var sh := CylinderShape3D.new(); sh.radius = 0.11; sh.height = 0.13
	cs.shape = sh; cs.position.y = 0.065; body.add_child(cs); add_child(body)
	body.set_meta("pan", self)
	_update_visuals()

func add_stock(ml := 500.0) -> void:
	stock_ml += ml
	pan.medium = "stock"
	oil_disc.visible = false
	broth.visible = true
	_arrange()

func _arrange() -> void:
	var n := contents.size()
	var y := surface_y + 0.004
	if pan.liquid(): y = 0.08
	for i in n:
		var ing := contents[i]
		var a := TAU * float(i) / float(maxi(n, 1))
		var r := 0.0 if n == 1 else 0.045
		ing.transform = Transform3D(Basis().scaled(Vector3.ONE * 0.7), Vector3(cos(a) * r, y, sin(a) * r))

func tick(dt: float) -> void:
	super.tick(dt)
	if pan.liquid():
		# the broth thickens and browns as the lentils give up starch
		var t := 0.0
		for ing in contents:
			if ing.key == "potato": t = maxf(t, clampf((ing.food.core_c - 60.0) / 35.0, 0.0, 1.0))
		broth_mat.albedo_color = Color(0.74, 0.6, 0.3).lerp(Color(0.36, 0.25, 0.14), maxf(t, 0.35))
		want_steam = pan.temp_c > 85.0
		want_smoke = false

## Ladle everything into the bowl. Returns false if there's nothing to ladle.
func ladle_into(bowl: PlateStation) -> bool:
	if not pan.liquid() or contents.is_empty(): return false
	for ing in contents.duplicate():
		remove(ing)
		bowl.add(ing)
	bowl.fill_soup(broth_mat.albedo_color)
	broth.visible = false
	pan.medium = "dry"
	stock_ml = 0.0
	return true

func _update_beds() -> void:
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka == null: return
	var at := global_position + Vector3(0, 0.1, 0)
	ka.bed("gas2", "gas_flame_low" if pan.heat > 0 else "", at, 0.3 + 0.1 * pan.heat)
	if pan.liquid():
		ka.bed("pot", "simmer_light_uncovered" if pan.temp_c > 90.0 else "", at, 0.6)
	elif sizzle > 0.02:
		ka.bed("pot", "fry_settled_crackle", at, clampf(0.3 + sizzle, 0.0, 0.9))
	else:
		ka.set_level("pot", 0.0)
