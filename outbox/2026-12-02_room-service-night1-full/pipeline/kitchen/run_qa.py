import bpy, sys, runpy
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-blend/kitchen_food.blend")
print("blender", bpy.app.version_string, "file version", bpy.data.version)
print("texts", [t.name for t in bpy.data.texts])
runpy.run_path("/home/claude/rs-blend/verify_blender_controls.py", run_name="__main__")
