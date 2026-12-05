"""Shahrazad v04 base: generator body (Ara 3D Gen / MakeHuman CC0) + her approved stylised head, hair and face controls."""
import bpy, bmesh, sys, numpy as np, mathutils
sys.path.insert(0,'/home/claude/scripts'); import fixlib as F
a=sys.argv[sys.argv.index('--')+1:]; GLB,V03,OUT=a[0],a[1],a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; body=[o for o in bpy.data.objects if o.type=='MESH'][0]
arm.name='Shahrazad_Rig'; body.name='Shahrazad | body'
# --- bring in the approved head, face parts and hair from v03 ---
want=[]
with bpy.data.libraries.load(V03, link=False) as (src, dst):
    dst.collections=[c for c in src.collections if c in ('02_Head_and_Face','04_Loose_Waves')]
oldrig=bpy.data.objects.get('Shahrazad_Rig.001')
for c in dst.collections:
    bpy.context.scene.collection.children.link(c)
parts=[o for c in dst.collections for o in c.objects if o.type=='MESH']
for o in parts:
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
    for m in list(o.modifiers):
        if m.type=='ARMATURE': o.modifiers.remove(m)
bpy.context.view_layer.update()
# --- measure both heads ---
def wsum(obj, names):
    idx={g.index for g in obj.vertex_groups if g.name in names}
    allg={g.index for g in obj.vertex_groups if arm.data.bones.get(g.name)}
    w=np.zeros(len(obj.data.vertices)); t=np.zeros(len(obj.data.vertices))
    for v in obj.data.vertices:
        for g in v.groups:
            if g.group in allg: t[v.index]+=g.weight
            if g.group in idx: w[v.index]+=g.weight
    return np.where(t>0,w/np.maximum(t,1e-9),0)
bco=np.array([body.matrix_world@v.co for v in body.data.vertices])
hw=wsum(body,{'Head','Jaw','LeftEye','RightEye','HeadTop_End'})
gh=bco[hw>0.6]; g_crown=gh[:,2].max(); g_chin=gh[gh[:,1]<-0.05][:,2].min(); g_front=gh[:,1].min()
head=F.O('Shahrazad | portrait sculpt'); hco=F.get_co(head)
o_crown=hco[:,2].max(); o_chin=hco[hco[:,1]<-0.05][:,2].min(); o_front=hco[:,1].min()
s=(g_crown-g_chin)/(o_crown-o_chin)*1.02
print('gen chin/crown',g_chin,g_crown,'ours',o_chin,o_crown,'scale',s)
piv_o=np.array([0, o_front, o_chin]); piv_g=np.array([0, g_front+0.004, g_chin-0.004])
for o in parts:
    co=F.get_co(o); F.set_co(o, piv_g+(co-piv_o)*s)
GRAFT=(float(s),[float(x) for x in piv_o],[float(x) for x in piv_g])
# --- remove the generator's own head (keep the neck) ---
bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
kill_mats={i for i,m in enumerate(body.data.materials) if m and m.name in ('Eyes','Eyebrows','Eyelashes','Teeth','Tongue','Mouth')}
ochin_new=g_chin-0.004
kill=[f for f in bm.faces if f.material_index in kill_mats or all(hw[v.index]>0.35 for v in f.verts)]
bmesh.ops.delete(bm, geom=kill, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(body.data); bm.free(); body.data.update()
# --- blend the neck edge onto the stylised head ---
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
hb=BVHTree.FromObject(head, dg)
bm=bmesh.new(); bm.from_mesh(body.data)
ring=[v for v in bm.verts if v.is_boundary and v.co.z>1.35]
moved={v.index:(v.co.copy()) for v in ring}
for v in ring:
    loc,n,i,d=hb.find_nearest(v.co)
    if loc is not None: v.co=loc+ (v.co-loc).normalized()*0.0005 if (v.co-loc).length>1e-6 else loc
# soften the two rows below the edge
for step,f in ((1,0.6),(2,0.3)):
    for v in list(bm.verts):
        if v.is_boundary: continue
        nb=[e.other_vert(v) for e in v.link_edges if e.other_vert(v).index in moved]
        if nb and v.co.z>1.35:
            tgt=sum((x.co for x in nb),mathutils.Vector())/len(nb); v.co=v.co.lerp(tgt+ (v.co-tgt)*0.6, f*0.5); moved[v.index]=v.co.copy()
bm.to_mesh(body.data); bm.free(); body.data.update()
# shape keys on the body must follow the edited basis
if body.data.shape_keys:
    base=body.data.shape_keys.key_blocks[0]
    for kb in body.data.shape_keys.key_blocks[1:]:
        if kb.relative_key==base: pass
# --- rebind head parts to the generator rig ---
rename={'head':'Head','jaw':'Jaw','eye.L':'LeftEye','eye.R':'RightEye','neck':'Neck'}
for o in parts:
    for g in list(o.vertex_groups):
        tgt=rename.get(g.name,'Head' if g.name.startswith('hair') else None)
        if tgt is None: continue
        if tgt in o.vertex_groups and o.vertex_groups[tgt]!=g:
            dstg=o.vertex_groups[tgt]
            for v in o.data.vertices:
                for gg in v.groups:
                    if gg.group==g.index: dstg.add([v.index],gg.weight,'ADD')
            o.vertex_groups.remove(g)
        else: g.name=tgt
    o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted()
    m=o.modifiers.new('Armature','ARMATURE'); m.object=arm
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_move_to_index(modifier='Armature',index=0)
# --- face controls: same custom properties, drivers point at the new rig ---
props=['Blink_L','Blink_R','Brows_Up','Brows_Knit','Smile','Thoughtful','Speech_A','Speech_E','Speech_I','Speech_O','Speech_U','Speech_MBP','Speech_FV','Speech_LTDN','Speech_SZSh','Scarf_Fit']
for p in props: arm[p]=0.0
arm['Scarf_Fit']=1.0; arm['GraftS']=GRAFT[0]; arm['GraftPo']=GRAFT[1]; arm['GraftPg']=GRAFT[2]; arm['Asset']='Shahrazad v04 · Ara 3D Gen body + approved stylised head'
for o in parts:
    sk=o.data.shape_keys
    if sk and sk.animation_data:
        for fc in sk.animation_data.drivers:
            for v in fc.driver.variables:
                for t in v.targets:
                    if t.id and t.id.name.startswith('Shahrazad_Rig') and t.id!=arm: t.id=arm
for o in list(bpy.data.objects):
    if o.name.startswith('Shahrazad_Rig.') : bpy.data.objects.remove(o)
# --- skin: generator body tinted towards the head's painted skin ---
F.merge_dup_materials()
sk=bpy.data.materials.get('Skin')
if sk:
    tex=[n for n in sk.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
    im=tex[0].image; px=np.array(im.pixels[:]).reshape(-1,4)[::97,:3]
    avg=px.mean(0)  # linear values in Blender
    tgt=np.array(F.lin((185,118,88)))
    t=tuple(float(x) for x in np.clip(tgt/np.maximum(avg,1e-4),0.2,3.0)); print('skin tint',t)
    F.tint_material('Skin', mult=t)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('ok', flush=True)
