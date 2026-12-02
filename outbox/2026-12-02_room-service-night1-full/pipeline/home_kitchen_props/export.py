import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath="/home/claude/rs-assets/user_models/kitchen/Kitchen.obj", use_split_groups=True)
OUT="/home/claude/work/room_service/assets/props/"
pick={"Line72":("hk_mixing_bowl",(0.88,0.86,0.8),0.3,0.0),"Line51":("hk_canister_large",(0.84,0.79,0.66),0.35,0.0),
      "Line52":("hk_canister_small",(0.84,0.79,0.66),0.35,0.0),"Line12":("hk_bottle_wide",(0.08,0.18,0.11),0.08,0.0),
      "Line13":("hk_bottle_slim",(0.08,0.18,0.11),0.08,0.0),"Plane01":("hk_tea_towel_a",(0.88,0.86,0.8),0.85,0.0),
      "Plane02":("hk_tea_towel_b",(0.86,0.83,0.76),0.85,0.0),"Line75":("hk_cake_stand",(0.93,0.91,0.86),0.25,0.0),
      "Line76":("hk_crock",(0.42,0.2,0.12),0.55,0.0)}
objs={o.name:o for o in bpy.data.objects if o.type=='MESH'}
for n,(out,col,rough,met) in pick.items():
    for o in bpy.data.objects: o.select_set(False)
    o=objs[n]
    me=o.data.copy(); ob=bpy.data.objects.new(out, me); bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world=o.matrix_world.copy()
    # inches to metres, origin at the bottom centre
    bb=[ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn=Vector((min(v.x for v in bb),min(v.y for v in bb),min(v.z for v in bb))); mx=Vector((max(v.x for v in bb),max(v.y for v in bb),max(v.z for v in bb)))
    c=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z))
    me.transform(ob.matrix_world); ob.matrix_world.identity()
    for v in me.vertices: v.co=(v.co-c)*0.0254
    m=bpy.data.materials.new(out); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*[x**2.2 for x in col],1); b.inputs["Roughness"].default_value=rough
    if "bottle" in out: b.inputs["Alpha"].default_value=0.75
    me.materials.clear(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    for x in bpy.data.objects: x.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.gltf(filepath=OUT+out+".glb", use_selection=True, export_format='GLB')
    d=mx-mn
    print("EXP",out,tuple(round(x*0.0254,3) for x in d))
