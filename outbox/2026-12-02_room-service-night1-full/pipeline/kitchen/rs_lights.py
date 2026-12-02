import bpy, json
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-godot/kitchen/kitchen_game.blend")
out={"lights":[], "markers":[]}
for o in bpy.context.scene.objects:
    if o.type=='LIGHT':
        p=o.matrix_world.translation; d=o.matrix_world.to_3x3()@__import__('mathutils').Vector((0,0,-1))
        out["lights"].append(dict(name=o.name,type=o.data.type,energy=o.data.energy,color=list(o.data.color),pos=[p.x,p.y,p.z],dir=[d.x,d.y,d.z]))
    if 'marker' in o.name.lower() or 'WALK START' in o.name:
        p=o.matrix_world.translation; out["markers"].append(dict(name=o.name,pos=[p.x,p.y,p.z]))
json.dump(out,open('/home/claude/rs-godot/kitchen/scene_points.json','w'),indent=1)
print("POINTS", len(out["lights"]), len(out["markers"]))
