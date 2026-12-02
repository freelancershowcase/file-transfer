extends SceneTree
func _initialize() -> void:
	var k = load("res://scenes/kitchen.tscn").instantiate()
	root.add_child(k)
	await process_frame
	for n in k.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			var m: Material = n.get_surface_override_material(i)
			if m == null: m = n.mesh.surface_get_material(i)
			if m is StandardMaterial3D and (m.resource_name.contains("stainless") or m.resource_name.contains("Charcoal")):
				print(n.name, " | ", m.resource_name, " metallic=", m.metallic, " rough=", m.roughness, " albedo=", m.albedo_color, " tex=", m.albedo_texture != null, " mr_tex=", m.metallic_texture != null, " tri=", m.uv1_triplanar)
				break
	quit()
