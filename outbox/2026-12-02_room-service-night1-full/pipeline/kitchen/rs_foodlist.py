import bpy, os
bpy.ops.wm.open_mainfile(filepath=os.environ["BLEND"])
roots=[o for o in bpy.data.objects if o.get('rs_food_root')]
for r in roots[:40]:
    kids=r.children_recursive
    tris=sum(sum(len(p.vertices)-2 for p in k.data.polygons) for k in kids if k.type=='MESH')
    states=sorted(set(k.get('rs_state', k.name.split('|')[0][:14]) for k in kids if k.type=='MESH'))[:6]
    print("ROOT", r['ingredient_key'], len(kids), tris, [c.name for c in r.children][:6])
