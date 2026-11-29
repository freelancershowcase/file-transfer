# Room Service: apply the 29 Nov code fixes to your kitchen file.
# 1. Put pantry_core.py and room_service_food_controls.py from this folder next to your .blend file.
# 2. In Blender open Hotel_Levante_Kitchen_Interactive_Food.blend, go to the Scripting tab,
#    Text > Open this file, then Run Script.
# 3. Save the .blend (Ctrl+S).
import bpy, os
folder = bpy.path.abspath("//")
for name, fn in [("RS Pantry Core", "pantry_core.py"), ("RS Food Controls", "room_service_food_controls.py")]:
    path = os.path.join(folder, fn)
    if not os.path.exists(path):
        raise FileNotFoundError("Put " + fn + " next to the .blend first: " + path)
    t = bpy.data.texts.get(name) or bpy.data.texts.new(name)
    t.clear()
    t.write(open(path, encoding="utf-8").read())
exec(bpy.data.texts["RS Food Controls"].as_string(), {"__name__": "__main__"})
print("Room Service fixes applied. Now save the file.")
