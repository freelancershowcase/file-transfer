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

func _fix_materials(node: Node) -> void:
	if node is MeshInstance3D and node.mesh:
		for i in node.mesh.get_surface_count():
			var mat := node.mesh.surface_get_material(i)
			if mat is StandardMaterial3D and mat.resource_name.ends_with("_triplanar"):
				var m: StandardMaterial3D = mat.duplicate()
				m.uv1_triplanar = true
				m.uv1_world_triplanar = true
				var s := 1.0
				for key in TRIPLANAR_SCALE:
					if m.resource_name.begins_with(key):
						s = TRIPLANAR_SCALE[key]
				m.uv1_scale = Vector3(s, s, s)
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
		b.light_energy = 1.1 + 0.12 * sin(_t * 7.3 + i * 1.7) + 0.06 * sin(_t * 17.1 + i)
