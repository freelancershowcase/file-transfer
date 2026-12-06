import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; src,hairfile,dst,name=a[:4]; sx,sy,sz=map(float,a[4:7])
bpy.ops.wm.open_mainfile(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith(('Loose waves','Loose temple')): bpy.data.objects.remove(o)
with bpy.data.libraries.load(hairfile) as (fr, to): to.objects=['Hair','Dummy']
H=to.objects[0]; D=to.objects[1]
sc=bpy.context.scene; sc.collection.objects.link(H); sc.collection.objects.link(D); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(H.evaluated_get(dg)); mw=H.matrix_world.copy()
bpy.data.objects.remove(H)
DP=np.array([D.matrix_world@v.co for v in D.data.vertices]); bpy.data.objects.remove(D)
dtop=DP[:,2].max(); dy=DP[DP[:,2]>dtop-0.05][:,1].mean()
arm=bpy.data.objects[name+'_Rig']; head=bpy.data.objects[name+' | portrait sculpt']
HPt=np.array([head.matrix_world@v.co for v in head.data.vertices]); htop=HPt[:,2].max(); hy=HPt[HPt[:,2]>htop-0.01][:,1].mean()
for v in me.vertices:
    w=np.array(mw@v.co); v.co=((w[0])*sx, (w[1]-dy)*sy+hy, (w[2]-dtop)*sz+htop+0.004)
me.materials.clear()
m=bpy.data.materials.new(name+' | hair'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.028,0.014,0.009,1); b.inputs['Roughness'].default_value=0.42; b.inputs['Coat Weight'].default_value=0.15
me.materials.append(m)
for p in me.polygons: p.use_smooth=True
o=bpy.data.objects.new(name+' | hair', me)
c=bpy.data.collections.get('04_Loose_Waves') or sc.collection
c.objects.link(o)
g=o.vertex_groups.new(name='Head'); g.add(list(range(len(me.vertices))),1.0,'REPLACE')
o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted()
md=o.modifiers.new('Armature','ARMATURE'); md.object=arm
P=np.array([v.co for v in me.vertices]); print('hair bbox', P.min(0).round(3), P.max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True); print('ok')
