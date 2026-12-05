import bpy, sys
sys.path.insert(0,'/home/claude/scripts'); import fixlib as F
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/v02_assembled.blend')
rig=F.O('Shahrazad_Rig')
F.fix_materials(); F.fix_robe_silhouette(); F.fix_sleeves()
F.slipper_procedural(rig, bpy.data.collections['08_Leather_Slippers'])
F.make_sash(rig, bpy.data.collections['06_Wrap_Robe'])
F.scale_head_meshes(rig); F.scale_head_bones(rig); F.scale_hands(rig)
F.rebuild_lapels(rig)
# old scarf goes; the shawl is rebuilt by simulation in stage C
for o in list(bpy.data.collections['05_Removable_Scarf'].objects): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/stageA.blend'); print('ok')
