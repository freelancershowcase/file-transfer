extends SceneTree
## Walks the player forward for 3 s and checks it moved, stayed on the floor and inside the walls.
var k: Node; var p: CharacterBody3D; var f := 0; var start: Vector3
func _initialize() -> void:
	k = load("res://scenes/kitchen.tscn").instantiate(); root.add_child(k)
	p = k.get_node("Player")
func _physics_process(_d: float) -> bool:
	f += 1
	if f == 2:
		start = p.global_position; Input.action_press("move_forward")
	if f == 182:
		Input.action_release("move_forward")
		var moved := start.distance_to(p.global_position)
		var ok: bool = moved > 0.3 and p.global_position.y > -0.05 and p.global_position.y < 0.2 and abs(p.global_position.x) < 3.0 and abs(p.global_position.z) < 3.8
		print("WALK (stops at the prep table if collisions work) moved=%.2f m pos=%s on_floor=%s -> %s" % [moved, p.global_position, p.is_on_floor(), "PASS" if ok else "FAIL"])
		return true
	return false
