class_name FoodDisplay
extends RefCounted
## Puts one cooking state of a food .glb on a surface. Pieces are named <id>__<state>__<piece>.

static func place(parent: Node3D, path: String, state: String, pos: Vector3, yaw_deg: float = 0.0) -> Node3D:
	var scene := load(path) as PackedScene
	if scene == null:
		push_error("FoodDisplay: can't load " + path)
		return null
	var inst := scene.instantiate() as Node3D
	var tag := "__" + state + "__"
	var keep: Array[MeshInstance3D] = []
	for n in inst.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if state == "" or mi.name.contains(tag) or str(mi.get_parent().name).contains(tag):
			keep.append(mi)
		else:
			mi.visible = false
	var holder := Node3D.new()
	holder.name = path.get_file().get_basename() + "_" + state
	parent.add_child(holder)
	holder.add_child(inst)
	# bounds of the kept pieces, in the holder's space
	var box := AABB()
	var first := true
	for mi in keep:
		var xf := Transform3D()
		var n: Node = mi
		while n != holder and n != null:
			if n is Node3D: xf = (n as Node3D).transform * xf
			n = n.get_parent()
		var b := xf * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	inst.position -= Vector3(box.get_center().x, box.position.y, box.get_center().z)
	holder.position = pos
	holder.rotation_degrees.y = yaw_deg
	return holder
