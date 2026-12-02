import bpy, os
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-godot/kitchen/kitchen_game.blend")
sc=bpy.context.scene
for i,cn in enumerate(["01 Doorway mood reference"]):
    sc.camera=bpy.data.objects[cn]; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'
    sc.render.resolution_x=800; sc.render.resolution_y=450; sc.render.resolution_percentage=100
    sc.render.filepath=f"/home/claude/rs-check/kopt_{i}.png"; bpy.ops.render.render(write_still=True)
print("RENDERED")
