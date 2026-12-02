import bpy, os, json
bpy.ops.wm.open_mainfile(filepath=os.environ["BLEND"])
out="/home/claude/rs-check/kitchen_test.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True, use_visible=True)
print("EXPORTED", os.path.getsize(out))
