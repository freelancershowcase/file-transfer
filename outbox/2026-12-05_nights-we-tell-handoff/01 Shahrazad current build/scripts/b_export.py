import bpy, sys
src,dst=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', use_selection=False, export_apply=True, export_skins=True, export_morph=True, export_animations=False, export_yup=True)
print('ok')
