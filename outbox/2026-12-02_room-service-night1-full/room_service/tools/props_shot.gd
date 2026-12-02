extends SceneTree
## Rendered shots of placed props and characters. Args: -- <out_dir>
var f := 0
var cam: Camera3D
var out := "/tmp/props"
var shots := [
	["h1_shelf_canisters_bottles", Vector3(1.75, 1.75, -1.2), Vector3(2.72, 1.6, -1.25)],
	["h2_prep_towel", Vector3(0.6, 1.3, 0.0), Vector3(0.7, 0.75, -1.05)],
	["h3_dessert_stand_crock", Vector3(-0.9, 1.55, 2.2), Vector3(-1.2, 0.95, 3.15)],
	["h4_sink_bowls", Vector3(-1.6, 1.6, 2.4), Vector3(-2.45, 0.95, 2.6)],
]
var i := 0
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 0: out = a[0]
	DirAccess.make_dir_recursive_absolute(out)
	var k := (load("res://scenes/night1_cook.tscn") as PackedScene).instantiate(); root.add_child(k)
	cam = Camera3D.new(); cam.fov = 55; root.add_child(cam)
func _process(_d: float) -> bool:
	f += 1
	if f < 40: return false
	if i >= shots.size(): return true
	var s: Array = shots[i]
	if (f - 40) % 12 == 0:
		cam.make_current(); cam.global_transform = Transform3D(Basis(), s[1]).looking_at(s[2], Vector3.UP)
	elif (f - 40) % 12 == 11:
		root.get_viewport().get_texture().get_image().save_png(out + "/" + s[0] + ".png"); print("SHOT ", s[0]); i += 1
	return false
