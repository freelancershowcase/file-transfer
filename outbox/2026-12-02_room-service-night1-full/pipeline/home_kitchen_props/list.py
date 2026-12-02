import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath="/home/claude/rs-assets/user_models/kitchen/Kitchen.obj", use_split_groups=True)
objs=[o for o in bpy.data.objects if o.type=='MESH']
from mathutils import Vector
import math
rows=[]
for o in objs:
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=Vector((min(v.x for v in bb),min(v.y for v in bb),min(v.z for v in bb))); mx=Vector((max(v.x for v in bb),max(v.y for v in bb),max(v.z for v in bb)))
    d=mx-mn
    mats=[m.name for m in o.data.materials if m][:2]
    rows.append((max(d),o.name,tuple(round(x,1) for x in d),tuple(round(x,1) for x in (mn+mx)/2),len(o.data.vertices),mats))
rows.sort()
allmx=max(r[0] for r in rows); print("N",len(rows),"largest",allmx)
for r in rows: print("O",r)
