import bpy, json, sys
import os; path=os.environ["BLEND"]
bpy.ops.wm.open_mainfile(filepath=path)
tris=0; heavy=[]; meshes=0; seen=set(); unique_tris=0
for ob in bpy.context.scene.objects:
    if ob.type=='MESH' and ob.data:
        meshes+=1; m=ob.data
        t=sum(len(p.vertices)-2 for p in m.polygons); tris+=t; heavy.append((t,ob.name[:40]))
        if m.name not in seen: seen.add(m.name); unique_tris+=t
heavy.sort(reverse=True)
mats=bpy.data.materials
img=sum(1 for m in mats if m.use_nodes and m.node_tree and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes))
mods={}
for ob in bpy.context.scene.objects:
    for md in getattr(ob,'modifiers',[]): mods[md.type]=mods.get(md.type,0)+1
print("INSPECT"+json.dumps(dict(file=path.split('/')[-1],objects=len(bpy.context.scene.objects),mesh_objects=meshes,unique_meshes=len(seen),triangles_base=tris,triangles_unique=unique_tris,materials=len(mats),mats_with_images=img,images=len(bpy.data.images),modifiers=mods,heaviest=heavy[:6],cameras=sum(1 for o in bpy.context.scene.objects if o.type=='CAMERA'),lights=sum(1 for o in bpy.context.scene.objects if o.type=='LIGHT'),hidden=sum(1 for o in bpy.context.scene.objects if o.hide_render))))
