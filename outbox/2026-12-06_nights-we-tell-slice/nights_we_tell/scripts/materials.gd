extends RefCounted
## Rebuilds the room's Blender materials from assets/materials.json.
## The GLB keeps material names; layered Blender setups (image x tint, noise ramps)
## do not survive glTF, so this applies the recorded image, tint, tiling and colour.

var lib: Dictionary = {}
var cache: Dictionary = {}
var tex_dir := "res://assets/textures/"


func load_lib(path: String) -> void:
	var f := FileAccess.open(path, FileAccess.READ)
	if f:
		lib = JSON.parse_string(f.get_as_text())


func apply(root: Node) -> int:
	var n := 0
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = mi.mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var m := mesh.surface_get_material(i)
			if m == null:
				continue
			var key := m.resource_name
			if key.ends_with("| baked") or not lib.has(key):
				continue
			mi.set_surface_override_material(i, _build(key, m))
			n += 1
	return n


func _build(key: String, original: Material) -> Material:
	if cache.has(key):
		return cache[key]
	var e: Dictionary = lib[key]
	var mat := StandardMaterial3D.new()
	mat.resource_name = key
	mat.roughness = e.get("roughness", 0.6)
	mat.metallic = e.get("metallic", 0.0)
	if e.has("texture"):
		var tex = load(tex_dir + e["texture"])
		if tex:
			mat.albedo_texture = tex
		var t: Array = e.get("tint", [1, 1, 1])
		mat.albedo_color = Color(t[0], t[1], t[2]).linear_to_srgb()
		var coords: String = e.get("coords", "UV")
		var s: Array = e.get("scale", [1, 1, 1])
		if coords == "Object" or coords == "Generated":
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3(s[0], s[2], s[1])
		else:
			mat.uv1_scale = Vector3(s[0], s[1], 1)
		if e.get("alpha", false):
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			mat.alpha_scissor_threshold = 0.4
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	elif e.has("color"):
		var c: Array = e["color"]
		mat.albedo_color = Color(c[0], c[1], c[2]).linear_to_srgb()
		if original is BaseMaterial3D and original.albedo_texture:
			mat.albedo_texture = original.albedo_texture
	if e.has("emission"):
		var em: Array = e["emission"]
		mat.emission_enabled = true
		mat.emission = Color(em[0], em[1], em[2]).linear_to_srgb()
		mat.emission_energy_multiplier = clampf(e.get("emission_energy", 1.0), 0.5, 6.0)
	cache[key] = mat
	return mat
