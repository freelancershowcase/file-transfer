import bpy, runpy
bpy.ops.wm.open_mainfile(filepath="/home/claude/rs-apply/Hotel_Levante_Kitchen_Interactive_Food.blend")
exec(bpy.data.texts["RS Food Controls"].as_string(), {"__name__": "__main__"})   # old version registered first
runpy.run_path("/home/claude/rs-apply/apply_fixes_in_blender.py")
s=bpy.context.scene; s.rs_food_recipe='lentils_reheat'; print('enum has lentils_reheat OK')
import json; st=json.loads(s['rs_pantry']); print('state keys ok' if 'stock' in st else 'bad')
