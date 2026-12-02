import bpy
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-blend/kitchen_food.blend")
for name,path in [('RS Pantry Core','/home/claude/rs-fix/pantry_core.py'),('RS Food Controls','/home/claude/rs-fix/room_service_food_controls.py')]:
    t=bpy.data.texts[name]; t.clear(); t.write(open(path).read())
bpy.ops.wm.save_as_mainfile(filepath="/home/claude/rs-fix/Hotel_Levante_Kitchen_Interactive_Food.blend", compress=True, copy=False)
print("saved")
