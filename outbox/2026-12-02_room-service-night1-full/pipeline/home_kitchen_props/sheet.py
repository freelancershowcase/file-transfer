import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath="/home/claude/rs-assets/user_models/kitchen/Kitchen.obj", use_split_groups=True)
names=["Line80","Line75","Line79","Line82","Line12","Line13","Line76","Box21","Line14","Line08","Line72","Line73","Line10","Line51","Line52","Plane01","Plane02","Line81","Box26","Box09","Foliage02","Foliage01","Line97","ChamferBox03"]
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'; scene.display.shading.color_type='MATERIAL'
scene.render.resolution_x=300; scene.render.resolution_y=300
cam=bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera=cam
objs={o.name:o for o in bpy.data.objects if o.type=='MESH'}
import os; os.makedirs("/tmp/hk/r",exist_ok=True)
for o in objs.values(): o.hide_render=True
for n in names:
    o=objs.get(n)
    if not o: continue
    o.hide_render=False
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    c=sum(bb,Vector())/8; r=max((v-c).length for v in bb)
    d=Vector((1,-1.3,0.9)).normalized()
    cam.location=c+d*r*2.8
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=r*20
    scene.render.filepath=f"/tmp/hk/r/{n}.png"
    bpy.ops.render.render(write_still=True)
    o.hide_render=True
print("DONE")
