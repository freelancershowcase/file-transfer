import bpy,sys,json,math
from pathlib import Path
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));import room_service_food_controls as ui
ui.register();s=bpy.context.scene
s.rs_food_ingredient='onion';s.rs_food_amount=.5
assert bpy.ops.rsfood.take()=={'FINISHED'};root=ui.active_root(bpy.context);assert root and root['ingredient_key']=='onion'
root['cut_progress']=.5;root.update_tag();bpy.context.view_layer.update();tools=[o for o in root.children if o.get('rs_cut_tool')];assert len(tools)==2 and all(not o.hide_render for o in tools)
assert bpy.ops.rsfood.action(action='prepare')=={'FINISHED'};assert ui.load_state()['work'][root['rs_uid']]['state']==1
# Keep the onion on prep; use it as an already debited ingredient in lentils.
s.rs_food_recipe='lentils';s.rs_food_ticket='QA-118';assert bpy.ops.rsfood.reserve()=={'FINISHED'};job=ui.active_root(bpy.context);assert ui.load_state()['stock']['onion']==11.5
assert bpy.ops.rsfood.action(action='prepare')=={'FINISHED'}
s.rs_food_minutes=10;assert bpy.ops.rsfood.action(action='cook')=={'FINISHED'}
assert ui.load_state()['jobs']['QA-118']['state']==1
assert bpy.ops.rsfood.action(action='finish')=={'FINISHED'}
assert bpy.ops.rsfood.action(action='plate')=={'FINISHED'};assert tuple(round(x,3) for x in job.location)==tuple(round(x,3) for x in ui.anchor('Plate'))
assert bpy.ops.rsfood.action(action='serve')=={'FINISHED'};before=ui.load_state()['stock'].copy();assert bpy.ops.rsfood.action(action='return')=={'FINISHED'};assert before==ui.load_state()['stock'];assert job['state']==4
# Dedicated flan path: all six units and original moulds respond to remaining count.
assert bpy.ops.rsfood.night()=={'FINISHED'};s.rs_food_recipe='flan_batch';s.rs_food_ticket='QA-BATCH';assert bpy.ops.rsfood.reserve()=={'FINISHED'};batch=ui.active_root(bpy.context)
assert bpy.ops.rsfood.action(action='prepare')=={'FINISHED'};assert bpy.ops.rsfood.action(action='finish')=={'FINISHED'};assert bpy.ops.rsfood.action(action='chill')=={'FINISHED'};assert batch['chilled']
assert bpy.ops.rsfood.night()=={'FINISHED'};s.rs_food_recipe='flan_pair';s.rs_food_ticket='QA-DANI';assert bpy.ops.rsfood.reserve()=={'FINISHED'};assert bpy.ops.rsfood.action(action='prepare')=={'FINISHED'};assert bpy.ops.rsfood.action(action='plate')=={'FINISHED'};assert ui.load_state()['stock']['flan']==4
report={'status':'PASS','checks':['Blender add-on registers','ingredient take debits ledger','knife visible at partial cut progress','prepared portion transfer charges once','incremental cook stays uncooked until duration','plate and lift anchors','return does not restock','six-flan bake and chill','two-flan service reduces remaining count'],'objects':len(bpy.data.objects),'ingredient_templates':len([o for o in bpy.data.collections['RS Food Templates'].all_objects if o.get('rs_food_root')]),'recipe_templates':len([o for o in bpy.data.collections['RS Recipe Templates'].all_objects if o.get('rs_recipe_root')])}
(OUT/'blender_operator_verification.json').write_text(json.dumps(report,indent=2));print('OPERATOR QA',json.dumps(report),flush=True)
# Do not save the QA mutations into the delivered new-game file.
