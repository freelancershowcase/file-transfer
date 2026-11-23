import bpy, sys
src,cam,out=sys.argv[1],sys.argv[2],sys.argv[3]; q=sys.argv[4] if len(sys.argv)>4 else 'preview'
bpy.ops.wm.open_mainfile(filepath=src); S=bpy.context.scene
S.camera=bpy.data.objects[cam]
if q=='preview': S.render.resolution_percentage=50; S.cycles.samples=32
S.render.filepath=out; bpy.ops.render.render(write_still=True); print('DONE',out)
