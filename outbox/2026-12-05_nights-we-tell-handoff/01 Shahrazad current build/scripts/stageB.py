import bpy, sys, numpy as np
sys.path.insert(0,'/home/claude/scripts'); import fixlib as F, simlib as S
frames=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 60
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/stageA.blend')
robe=F.O('Robe | wrap bodice and skirt')
# pin: everything above the tie holds; fabric frees up smoothly down to the hip
g=robe.vertex_groups.get('Pin') or robe.vertex_groups.new(name='Pin')
co=F.get_co(robe)
for i,c in enumerate(co):
    w=np.clip((c[2]-0.90)/(F.Z_TIE-0.02-0.90),0,1)**1.3
    g.add([i], float(w), 'REPLACE')
for m in robe.modifiers:
    if m.type=='SOLIDIFY': m.show_viewport=False
bpy.context.view_layer.update()
deps=['Robe | outer wrap panel','Robe | wrap selvedge','Robe | hem piping','Wrap | embroidered hem','Robe | waist tie ends']
for n in deps:
    o=F.O(n)
    for m in o.modifiers:
        if m.type=='SOLIDIFY': m.show_viewport=False
    S.surface_bind(o, robe)
import bmesh, mathutils
def capsule(name, x):
    bm=bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.085, radius2=0.075, depth=0.72)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=(x,0.0,0.47); return o
caps=[capsule('LegProxy.L',0.095),capsule('LegProxy.R',-0.095)]
bpy.context.view_layer.update()
cols=S.add_collision(['LegProxy.L','LegProxy.R'], outer=0.02, inner=0.01)
for m in robe.modifiers:
    if m.type=='SOLIDIFY': m.show_viewport=False
S.cloth(robe, pin_group='Pin', mass=0.3, tension=40, bending=6.0, shear=12, quality=10, air=3.0, dist=0.003)
S.run(frames)
for n in deps:
    o=F.O(n); S.apply_mod(o,'SDef')
    for m in o.modifiers:
        if m.type=='SOLIDIFY': m.show_viewport=True
S.apply_mod(robe,'Cloth')
for m in robe.modifiers:
    if m.type=='SOLIDIFY': m.show_viewport=True
robe.vertex_groups.remove(robe.vertex_groups['Pin'])
S.remove_collision(cols)
for c in caps: bpy.data.objects.remove(c)
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/stageB.blend'); print('ok')
