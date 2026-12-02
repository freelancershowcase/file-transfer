import bpy, runpy, sys
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-fix/Hotel_Levante_Kitchen_Interactive_Food.blend")
runpy.run_path("/home/claude/rs-fix/verify_blender_controls.py", run_name="__main__")
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-fix/Hotel_Levante_Kitchen_Interactive_Food.blend")
import room_service_food_controls as ui
s=bpy.context.scene
s.rs_food_recipe='lentils'; s.rs_food_ticket='N1-118'; assert bpy.ops.rsfood.reserve()=={'FINISHED'}
for a in ['prepare','finish','plate','serve','return']: assert bpy.ops.rsfood.action(action=a)=={'FINISHED'}, a
assert ui.load_state()['stock']['lentil_base']==1
assert bpy.ops.rsfood.night()=={'FINISHED'}
s.rs_food_recipe='lentils_reheat'; s.rs_food_ticket='N2-118'; assert bpy.ops.rsfood.reserve()=={'FINISHED'}
for a in ['prepare','finish','plate','serve']: assert bpy.ops.rsfood.action(action=a)=={'FINISHED'}, a
st=ui.load_state()['stock']; assert st['lentil_base']==0 and st['roll']==0
print('NIGHT2 LENTILS PASS')
