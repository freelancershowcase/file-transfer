import bpy, os, math, mathutils
bpy.ops.wm.open_mainfile(filepath=os.environ["BLEND"])
sc=bpy.context.scene
keys=["hake_fresh","potato","lemon","egg","onion","garlic","parsley","roll","chicken","lentils","tomato","lettuce","bacon","carrot","bread"]
roots={o['ingredient_key']:o for o in bpy.data.objects if o.get('rs_food_root')}
# hide everything, then show chosen roots laid out on a grid
for o in sc.objects: o.hide_render=True
placed=[]
for i,k in enumerate(keys):
    r=roots.get(k)
    if not r: continue
    r.location=mathutils.Vector(((i%5)*0.32-0.64, -(i//5)*0.32+0.32, 0)); r['state']=0
    for o in [r,*r.children_recursive]:
        if o.type=='MESH' and not o.name.startswith('Cut tool') and o.visible_get(): o.hide_render=False
    placed.append(k)
bpy.context.view_layer.update()
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam)
cam.data.type='ORTHO'; cam.data.ortho_scale=1.75; cam.location=(0,-1.2,1.2); cam.rotation_euler=(math.radians(45),0,0); sc.camera=cam
for loc,e in [((-1,-1,2),150),((1.2,-0.5,1.5),70)]:
    l=bpy.data.objects.new("l",bpy.data.lights.new("l",'AREA')); l.data.energy=e; l.data.size=1.5; l.location=loc; sc.collection.objects.link(l)
    l.rotation_euler=(mathutils.Vector((0,0,0))-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new("w"); sc.world.use_nodes=True; sc.world.node_tree.nodes["Background"].inputs[0].default_value=(0.32,0.31,0.3,1)
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'; sc.render.resolution_x=1200; sc.render.resolution_y=800
sc.render.filepath="/home/claude/rs-check/food_lineup.png"; bpy.ops.render.render(write_still=True); print("FOOD", placed)
