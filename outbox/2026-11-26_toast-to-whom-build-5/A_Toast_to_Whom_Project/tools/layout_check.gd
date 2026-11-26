extends Node
## godot --headless --path . res://tools/layout_check.tscn
## For every scene: is anyone standing inside furniture? Can Camille reach every conversation spot?
func _ready() -> void:
	var game = load("res://game.tscn").instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	var space = game.get_world_3d().direct_space_state
	var cast_bodies := []
	for k in game.cast.people:
		cast_bodies.append(game.cast.people[k]["body"].get_rid())
	cast_bodies.append(game.body.get_rid())
	var problems := 0
	print("TABLE TOP ", game.cast.table_top)
	for scene in game.cast.data["scenes"]:
		var parts = scene.split("/")
		game.cast.stage_scene(parts[0])
		if parts.size() > 1:
			game.cast.stage_scene(parts[0], parts[1])
		for k in game.cast.people:
			var p = game.cast.people[k]
			if p["mark"] == "" or p["pose"] != "standing":
				continue
			var m = game.cast.data["marks"][p["mark"]]
			var shape := CylinderShape3D.new()
			shape.radius = 0.18
			shape.height = 1.2
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = shape
			q.transform = Transform3D(Basis(), Vector3(m["x"], 0.8, m["z"]))
			q.exclude = cast_bodies
			var hits = space.intersect_shape(q, 4)
			if not hits.is_empty():
				problems += 1
				print("OVERLAP ", scene, " ", k, " at ", p["mark"], " touches ", hits[0]["collider"].get_parent().name)
	# every standing mark, including the welcome walk route
	for mk in game.cast.data["marks"]:
		var m = game.cast.data["marks"][mk]
		if m["pose"] != "standing":
			continue
		var shape := CylinderShape3D.new()
		shape.radius = 0.16
		shape.height = 1.2
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = shape
		q.transform = Transform3D(Basis(), Vector3(m["x"], 0.8, m["z"]))
		q.exclude = cast_bodies
		var hits = space.intersect_shape(q, 4)
		if not hits.is_empty():
			problems += 1
			print("OVERLAP mark ", mk, " touches ", hits[0]["collider"].name)
	# every place mark: is there room for Camille to stand within reach?
	for loc in game.PLACES:
		var where: String = game.PLACES[loc]
		var center := Vector2.ZERO
		if where.begins_with("mark:"):
			var m = game.cast.data["marks"][where.substr(5)]
			center = Vector2(m["x"], m["z"])
		else:
			var b = game._world_box(game.by_name[where])
			center = Vector2(b.get_center().x, b.get_center().z)
		var free := 0
		for i in 24:
			var a := TAU * i / 24.0
			for r in [0.8, 1.2, 1.6]:
				var pt: Vector2 = center + Vector2(cos(a), sin(a)) * r
				var shape := CylinderShape3D.new()
				shape.radius = 0.22
				shape.height = 1.4
				var q := PhysicsShapeQueryParameters3D.new()
				q.shape = shape
				q.transform = Transform3D(Basis(), Vector3(pt.x, 0.8, pt.y))
				q.exclude = cast_bodies
				if space.intersect_shape(q, 1).is_empty() and abs(pt.x) < 3.2 and pt.y > -4.0 and pt.y < 4.9:
					game.body.global_position = Vector3(pt.x, 0.02, pt.y)
					if game.near_place(loc):
						free += 1
		print("REACH ", loc, " standing spots within reach: ", free)
		if free == 0:
			problems += 1
	print("LAYOUT PROBLEMS ", problems)
	get_tree().quit()
