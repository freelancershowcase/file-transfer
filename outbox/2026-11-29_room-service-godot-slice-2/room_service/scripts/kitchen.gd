@tool
extends Node3D
## Kitchen setup for the night 1 slice.
## Materials baked in Blender whose names end in "_triplanar" get world-space triplanar mapping here,
## because the joined kitchen meshes don't share one clean UV layout.

const TRIPLANAR_SCALE := {
	"Worn concrete": 0.5,      # one repeat every 2 m
	"Brushed stainless": 1.0,  # one repeat every 1 m
	"End grain": 2.0,          # beech grain, one repeat every 50 cm
}

@onready var burners: Array[Node] = [$BurnerLight1, $BurnerLight2]
var _t := 0.0

func _ready() -> void:
	_fix_materials($Model)
	if not Engine.is_editor_hint():
		_add_collisions($Model)

## Furniture collision straight from the kitchen meshes, so Hope can't walk through counters.
## Hidden meshes (the exported steam) and thin hanging things are skipped.
func _add_collisions(node: Node) -> void:
	if node is MeshInstance3D and node.visible and node.mesh:
		var size: Vector3 = node.get_aabb().size
		if size.length() > 0.15:
			node.create_trimesh_collision()
	for child in node.get_children():
		_add_collisions(child)

func _fix_materials(node: Node) -> void:
	if node is MeshInstance3D and node.mesh:
		for i in node.mesh.get_surface_count():
			var mat: Material = node.mesh.surface_get_material(i)
			if mat and mat.resource_name.contains("vapour"):
				# Blender's volume steam can't export; it becomes particles in Godot later.
				node.visible = false
				return
			if mat is StandardMaterial3D and mat.resource_name.begins_with("Pale celadon"):
				# glTF loses the tile's green; use the identity's Tile colour (#A9BBAE).
				var tm: StandardMaterial3D = mat.duplicate()
				tm.albedo_color = Color("a9bbae")
				node.set_surface_override_material(i, tm)
				continue
			if mat is StandardMaterial3D and mat.resource_name.ends_with("_triplanar"):
				var m: StandardMaterial3D = mat.duplicate()
				m.uv1_triplanar = true
				m.uv1_world_triplanar = true
				var s := 1.0
				for key in TRIPLANAR_SCALE:
					if m.resource_name.begins_with(key):
						s = TRIPLANAR_SCALE[key]
				m.uv1_scale = Vector3(s, s, s)
				if m.resource_name.contains("stainless"):
					# Fully metallic steel turns black in a dim room with little to reflect.
					# Partly metallic keeps the brushed grey the Blender renders show.
					m.metallic_texture = null
					m.metallic = 0.55
				node.set_surface_override_material(i, m)
	for child in node.get_children():
		_fix_materials(child)

func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	# Low gas flames waver a little; never a strobe.
	_t += delta
	for i in burners.size():
		var b := burners[i] as OmniLight3D
		b.light_energy = 0.35 + 0.04 * sin(_t * 7.3 + i * 1.7) + 0.02 * sin(_t * 17.1 + i)
