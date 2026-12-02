import bpy, os
bpy.ops.wm.open_mainfile(filepath=os.environ["BLEND"])
for o in bpy.context.scene.objects:
    n=o.name.lower()
    if any(k in n for k in ['shelf','rack','spice','plank','board']) and o.type=='MESH':
        print("OBJ", o.name, "|", o.users_collection[0].name, "|", o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else None, "| z", round(o.matrix_world.translation.z,2), "| dims", tuple(round(d,2) for d in o.dimensions))
hz=[o for o in bpy.data.collections['03 Terrazzo floor'].objects]
import mathutils
xs=[];ys=[];zs=[]
for o in hz:
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c); xs.append(w.x); ys.append(w.y); zs.append(w.z)
print("FLOOR", round(min(xs),3),round(max(xs),3),round(min(ys),3),round(max(ys),3),round(min(zs),3),round(max(zs),3))
