extends Node3D
## Real-size props from Yas's model set, placed on the kitchen's surfaces. Positions are Godot metres.
const P := "res://assets/props/"
# [file, position, yaw degrees]
const PROPS := [
	# a stack of warm plates and cutlery waiting on the pass
	["plate.glb", Vector3(2.45, 0.927, 2.35), 0.0],
	["plate.glb", Vector3(2.45, 0.952, 2.35), 7.0],
	["plate.glb", Vector3(2.45, 0.977, 2.35), 3.0],
	["fork.glb", Vector3(2.62, 0.927, 2.05), 90.0],
	["fork.glb", Vector3(2.64, 0.927, 2.09), 92.0],
	# a whisky glass back from a room, left by the bell
	["whiskey_glass.glb", Vector3(2.40, 0.927, 1.85), 0.0],
	# Dani's break at the lift landing: takeaway coffee and a donut
	["coffee_cup.glb", Vector3(1.15, 0.927, -3.05), 30.0],
	["donut.glb", Vector3(1.32, 0.927, -3.12), 0.0],
	# cooking wine by the range, and two on the jar shelf
	["wine_bottles.glb", Vector3(2.72, 1.538, -2.15), 90.0],
	# a pumpkin delivered with the morning veg, on the floor by the entrance
	["pumpkin.glb", Vector3(-1.95, 0.0, 3.78), 20.0],
	# a few eating apples on the dessert table
	["apple.glb", Vector3(-1.72, 0.927, 3.36), 0.0],
	["apple.glb", Vector3(-1.62, 0.927, 3.40), 70.0],
	["apple.glb", Vector3(-1.67, 0.927, 3.27), 140.0],
	# small things kept from the home-kitchen model: enamel canisters and green bottles on the wall shelf,
	# prep bowls on the utility cabinet, tea towels over the prep table and the oven bar, a cake stand on
	# the pass and a crock on the dessert table
	["hk_canister_large.glb", Vector3(2.70, 1.538, -1.55), 0.0],
	["hk_canister_small.glb", Vector3(2.70, 1.538, -1.33), 0.0],
	["hk_bottle_wide.glb", Vector3(2.70, 1.538, -1.08), 0.0],
	["hk_bottle_slim.glb", Vector3(2.72, 1.538, -0.9), 20.0],
	["hk_mixing_bowl.glb", Vector3(-2.45, 0.905, 2.25), 0.0],
	["hk_mixing_bowl.glb", Vector3(-2.3, 0.905, 3.28), 0.0],
	["hk_tea_towel_a.glb", Vector3(0.72, 0.56, -1.0), 0.0],
	["hk_tea_towel_b.glb", Vector3(-1.74, 0.55, -0.2), 90.0],
	["hk_cake_stand.glb", Vector3(2.45, 0.927, -0.18), 0.0, 0.8],
	["hk_crock.glb", Vector3(-0.98, 0.927, 3.22), 15.0],
]

func _ready() -> void:
	for row in PROPS:
		var scene := load(P + str(row[0])) as PackedScene
		if scene == null:
			push_error("missing prop " + str(row[0]))
			continue
		var n := scene.instantiate() as Node3D
		n.position = row[1]
		n.rotation_degrees.y = row[2]
		if row.size() > 3: n.scale = Vector3.ONE * float(row[3])
		add_child(n)
