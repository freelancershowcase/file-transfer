import bpy, os, collections
bpy.ops.wm.open_mainfile(filepath=os.environ["BLEND"])
c=collections.Counter(); tri=collections.Counter()
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        for s in o.material_slots:
            if s.material: c[s.material.name]+=1
for m,n in c.most_common(): print("MAT", n, m, [nd.type for nd in bpy.data.materials[m].node_tree.nodes if nd.type.startswith('TEX')][:4])
print("COLL", [ (col.name, len(col.objects)) for col in bpy.data.collections][:40])
print("LIGHTS", [(o.name, o.data.type, round(o.data.energy,1), tuple(round(x,2) for x in o.data.color)) for o in bpy.context.scene.objects if o.type=='LIGHT'])
print("NAMES", [o.name for o in bpy.context.scene.objects if any(k in o.name.lower() for k in ['floor','shelf','shelv','wall'])][:30])
