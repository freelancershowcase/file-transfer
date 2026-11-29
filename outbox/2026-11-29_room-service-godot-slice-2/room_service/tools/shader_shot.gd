extends SceneTree
## Renders five potato halves along a browning sequence to check the cooking shader.
var f := 0
func _initialize() -> void:
	var w := Node3D.new(); root.add_child(w)
	var env := WorldEnvironment.new(); env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(0.3, 0.3, 0.29)
	env.environment.tonemap_mode = Environment.TONE_MAPPER_AGX; w.add_child(env)
	var sh: Shader = load("res://shaders/cooking_food.gdshader")
	var states := [[0.0, 0.9, 0.0], [0.3, 0.4, 0.0], [0.6, 0.15, 0.0], [0.9, 0.05, 0.0], [1.0, 0.0, 0.7]]
	for i in states.size():
		var m := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.04; s.height = 0.05; m.mesh = s
		var mat := ShaderMaterial.new(); mat.shader = sh
		mat.set_shader_parameter("raw_tint", Color(0.93, 0.85, 0.6))
		mat.set_shader_parameter("brown", states[i][0]); mat.set_shader_parameter("moisture", states[i][1]); mat.set_shader_parameter("burnt", states[i][2])
		m.material_override = mat; m.position = Vector3((i - 2) * 0.1, 0, 0); w.add_child(m)
	var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-50, -30, 0); w.add_child(l)
	var cam := Camera3D.new(); cam.position = Vector3(0, 0.08, 0.32); cam.look_at_from_position(cam.position, Vector3.ZERO); w.add_child(cam)
func _process(_d: float) -> bool:
	f += 1
	if f == 20:
		root.get_viewport().get_texture().get_image().save_png("/tmp/shader.png"); print("SHADER_SHOT"); return true
	return false
