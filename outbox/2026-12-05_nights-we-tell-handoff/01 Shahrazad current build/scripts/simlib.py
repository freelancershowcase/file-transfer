import bpy, bmesh, math, numpy as np, mathutils, sys
sys.path.insert(0,'/home/claude/scripts'); import fixlib as F
O=F.O

def add_collision(names, outer=0.004, inner=0.002):
    out=[]
    for n in names:
        o=O(n)
        if not o: continue
        if not any(m.type=='COLLISION' for m in o.modifiers):
            o.modifiers.new('Collision','COLLISION')
        c=o.collision; c.thickness_outer=outer; c.thickness_inner=inner; c.cloth_friction=8; c.damping=0.6
        out.append(o)
    return out

def remove_collision(objs):
    for o in objs:
        for m in list(o.modifiers):
            if m.type=='COLLISION': o.modifiers.remove(m)

def cloth(o, pin_group=None, mass=0.3, tension=15, bending=1.0, shear=5, self_coll=False, quality=8, air=1.0, dist=0.004, shrink=0.0):
    m=o.modifiers.new('Cloth','CLOTH')
    # cloth must evaluate before solidify; armature is at rest so put cloth right after it
    idx=[i for i,mm in enumerate(o.modifiers) if mm.type=='ARMATURE']
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_move_to_index(modifier='Cloth', index=(idx[0]+1) if idx else 0)
    s=m.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=tension; s.compression_stiffness=tension
    s.shear_stiffness=shear; s.bending_stiffness=bending; s.air_damping=air; s.shrink_min=shrink
    if pin_group: s.vertex_group_mass=pin_group; s.pin_stiffness=1.0
    cs=m.collision_settings; cs.collision_quality=4; cs.distance_min=dist; cs.use_self_collision=self_coll
    cs.self_distance_min=0.004; cs.self_friction=5
    return m

def run(frames):
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='CLOTH': m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    for f in range(1,frames+1):
        sc.frame_set(f)
        if f%10==0: print('frame',f, flush=True)

def apply_mod(o, name):
    bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier=name)

def surface_bind(dep, target):
    m=dep.modifiers.new('SDef','SURFACE_DEFORM'); m.target=target; m.falloff=4
    idx=[i for i,mm in enumerate(dep.modifiers) if mm.type=='ARMATURE']
    with bpy.context.temp_override(object=dep, active_object=dep):
        bpy.ops.object.modifier_move_to_index(modifier='SDef', index=(idx[0]+1) if idx else 0)
        bpy.ops.object.surfacedeform_bind(modifier='SDef')
    return m
