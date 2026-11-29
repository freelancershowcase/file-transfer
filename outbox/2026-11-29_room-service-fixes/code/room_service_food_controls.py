bl_info={'name':'Room Service Food Controls','author':'Room Service','version':(1,0,0),'blender':(4,3,0),'location':'View3D sidebar > Room Service','category':'Object','description':'Finite pantry and authored cutting/cooking controls for Hotel Levante'}
import bpy,json,math,types
from mathutils import Vector

def core():
 m=types.ModuleType('rs_pantry_core');t=bpy.data.texts.get('RS Pantry Core')
 if t is None:
  # Fix 29 Nov: installed as an add-on with another file open, fall back to pantry_core.py next to this script.
  try:
   import importlib,os,sys
   here=os.path.dirname(os.path.abspath(__file__))
   if here not in sys.path:sys.path.insert(0,here)
   return importlib.import_module('pantry_core')
  except Exception:raise RuntimeError('Open the supplied interactive kitchen first')
 exec(t.as_string(),m.__dict__);return m

def load_state():
 s=json.loads(bpy.context.scene['rs_pantry']);c=core()
 return c.migrate(s) if hasattr(c,'migrate') else s
def save_state(s):bpy.context.scene['rs_pantry']=json.dumps(s);sync(s)
def collection(name):
 c=bpy.data.collections.get(name)
 if not c:c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c)
 return c

def instantiate(template,uid,loc):
 """Copy objects and driver targets while sharing meshes and materials."""
 c=collection('RS Active Food');srcs=[template,*template.children_recursive];mapping={}
 for src in srcs:
  ob=src.copy();ob.data=src.data;ob.name=uid+' | '+src.name;c.objects.link(ob);mapping[src]=ob
 for src,ob in mapping.items():
  ob.parent=mapping.get(src.parent)
  if ob.animation_data:
   for fc in ob.animation_data.drivers:
    for v in fc.driver.variables:
     for target in v.targets:
      if target.id in mapping:target.id=mapping[target.id]
 root=mapping[template];root.location=loc;root['rs_uid']=uid;root['state']=0
 for ob in mapping.values():
  if ob.type=='MESH' and ob.data.shape_keys:
   # Shared mesh shape keys cannot target two independent roots. Wobble is local per food copy.
   if ob.data.shape_keys.animation_data:
    ob.data=ob.data.copy()
    for fc in ob.data.shape_keys.animation_data.drivers:
     for v in fc.driver.variables:
      for target in v.targets:
       if target.id in mapping:target.id=mapping[target.id]
 bpy.context.view_layer.update();return root

def template(key,recipe=False):
 marker='rs_recipe_root' if recipe else 'rs_food_root';field='recipe_key' if recipe else 'ingredient_key'
 parent=bpy.data.collections.get('RS Recipe Templates' if recipe else 'RS Food Templates')
 if parent is None:raise RuntimeError('Open the supplied interactive kitchen first')
 key=getattr(core(),'TEMPLATE_ALIAS',{}).get(key,key)
 found=next((o for o in parent.all_objects if o.get(marker) and o[field]==key),None)
 if found is None:raise ValueError('No 3D template for '+key)
 return found
def anchor(name):return bpy.data.objects['RS Anchor '+name].location.copy()
def root_for(uid):return next((o for o in collection('RS Active Food').objects if o.get('rs_uid')==uid),None)
def select(root):
 for o in bpy.context.selected_objects:o.select_set(False)
 root.select_set(True);bpy.context.view_layer.objects.active=root

def sync(s):
 c=core();displays=bpy.data.collections.get('RS Pantry Displays')
 for root in (displays.objects if displays else []):
  key=root.get('rs_stock_key')
  if key:
   root['remaining']=s['stock'].get(key,0);unit=root.get('rs_unit_index',0)
   visible=s['stock'][key]>unit if key=='apple' else s['stock'][key]>1e-8
   # The first apple display is embedded among the produce, the second has index 1.
   for ch in root.children:
    show=visible and (s['stock'][key]>ch.get('rs_stock_unit',-1))
    ch.hide_viewport=not show;ch.hide_render=not show
  key=root.get('rs_fill_key')
  if key:
   fraction=max(0,s['stock'][key]/max(.001,c.STOCK[key][0]));root.scale.z=max(.0001,fraction);root.location.z=root['base_z']+root['full_height']*fraction/2
 for uid,p in s['work'].items():
  r=root_for(uid)
  if r:
   r['state']=4 if p['used'] else p['state'];r['cut_progress']=p['cut'];r['cook_progress']=p['cook']
   for ch in r.children:
    if p['used']:ch.hide_set(True)
 for uid,j in s['jobs'].items():
  r=root_for(uid)
  if not r:continue
  if not r.get('sent'):r['state']=j['state']
  r['cook_progress']=j['cook'];r['cut_progress']=j['cut']
  if j['recipe']=='flan_batch':
   r['flan_remaining']=s['stock']['flan'] if j['chilled'] else 6;r['chilled']=j['chilled']
   if j['chilled']:r.location=(2.23,-3.13,1.085)
 batch_exists=any(j['recipe']=='flan_batch' for j in s['jobs'].values())
 remaining=s['stock']['flan']
 moulds=sorted([o for o in bpy.data.objects if o.name.startswith('Individual fluted flan mould')],key=lambda o:o.name)
 for i,o in enumerate(moulds):
  hidden=batch_exists and i<remaining;o.hide_render=hidden;o.hide_viewport=hidden
 # Original spice seal is never silently opened by a generic cook action.
 seal=bpy.data.objects.get('Unbroken paper tamper seal')
 if seal:seal.hide_render=s['flags']['jar_opened'];seal.hide_viewport=s['flags']['jar_opened']
 for ob in bpy.data.objects:
  if ob.get('rs_uid'):ob.update_tag()
 bpy.context.view_layer.update()

def active_root(context):
 r=context.object
 while r and not r.get('rs_uid'):r=r.parent
 return r

def safe_op(fn,self,context):
 try:return fn(context)
 except (ValueError,KeyError,RuntimeError,StopIteration) as e:self.report({'ERROR'},str(e));return {'CANCELLED'}

class RS_OT_take(bpy.types.Operator):
 bl_idname='rsfood.take';bl_label='Take ingredient from pantry';bl_options={'REGISTER','UNDO'}
 def execute(self,context):return safe_op(self.run,self,context)
 def run(self,context):
  s=load_state();uid=core().take(s,context.scene.rs_food_ingredient,context.scene.rs_food_amount)
  r=instantiate(template(context.scene.rs_food_ingredient),uid,anchor('Prep'));save_state(s);select(r);return {'FINISHED'}
class RS_OT_reserve(bpy.types.Operator):
 bl_idname='rsfood.reserve';bl_label='Reserve recipe for ticket';bl_options={'REGISTER','UNDO'}
 def execute(self,context):return safe_op(self.run,self,context)
 def run(self,context):
  s=load_state();key=context.scene.rs_food_recipe;uid=context.scene.rs_food_ticket.strip()
  if not uid:raise ValueError('Give this service a ticket ID')
  core().reserve(s,key,uid);r=instantiate(template(key,True),uid,anchor('Dessert' if key=='flan_batch' else 'Prep'));r['is_recipe']=True;save_state(s);select(r);return {'FINISHED'}
class RS_OT_action(bpy.types.Operator):
 bl_idname='rsfood.action';bl_label='Food action';bl_options={'REGISTER','UNDO'}
 action:bpy.props.StringProperty()
 def execute(self,context):return safe_op(self.run,self,context)
 def run(self,context):
  s=load_state();r=active_root(context)
  if not r:raise ValueError('Select an active ingredient or recipe root')
  uid=r['rs_uid'];c=core();act=self.action
  if uid in s['work']:
   p=s['work'][uid]
   if p['used']:raise ValueError('This portion was already transferred or spent')
   if act=='prepare':p['cut']=1.;p['state']=1
   elif act=='cook':p['state']=3;p['cook']=1.;r.location=anchor('Pan')
   elif act=='serve':p['state']=4;p['used']=True
   else:raise ValueError('Use recipe controls for this action')
   c.transaction(s,dict(action='portion_'+act,uid=uid))
  else:
   j=s['jobs'][uid];key=j['recipe'];rec=c.RECIPES[key]
   if act=='prepare':c.prepare(s,uid);r.location=anchor('Oven' if rec['method'] in ['bake','core_then_bake','strain_water_bath_chill'] else 'Pan')
   elif act=='cook':c.cook(s,uid,context.scene.rs_food_minutes)
   elif act=='finish':c.cook(s,uid,max(1,rec['minutes']-j['minutes']))
   elif act=='chill':c.chill(s,uid)
   elif act=='plate':c.plate(s,uid);r.location=anchor('Plate')
   elif act=='serve':
    c.serve(s,uid);r['sent']=True;r['state']=3;r.location=(1.15,4.0,1.14)
   elif act=='return':
    if j['state']!=4:raise ValueError('Serve this ticket before returning its used plate')
    r['sent']=False;r['state']=4;r.location=anchor('Plate')
   else:raise ValueError('Unknown food action')
  save_state(s);return {'FINISHED'}
class RS_OT_night(bpy.types.Operator):
 bl_idname='rsfood.night';bl_label='Advance to next night';bl_options={'REGISTER','UNDO'}
 def execute(self,context):return safe_op(self.run,self,context)
 def run(self,context):s=load_state();core().advance(s);save_state(s);return {'FINISHED'}
class RS_OT_reset(bpy.types.Operator):
 bl_idname='rsfood.reset';bl_label='Reset authoring rehearsal to new game';bl_options={'REGISTER','UNDO'}
 def invoke(self,context,event):return context.window_manager.invoke_confirm(self,event)
 def execute(self,context):
  for o in list(collection('RS Active Food').objects):bpy.data.objects.remove(o,do_unlink=True)
  save_state(core().new_game());return {'FINISHED'}
class RS_OT_knowledge(bpy.types.Operator):
 bl_idname='rsfood.learn';bl_label='Record 309 recipe knowledge';bl_options={'REGISTER','UNDO'}
 def execute(self,context):
  s=load_state()
  if s['night']<5:self.report({'ERROR'},'This clue is learned on night five');return {'CANCELLED'}
  s['flags']['crust_known']=True;save_state(s);return {'FINISHED'}
class RS_PT_food(bpy.types.Panel):
 bl_label='Room Service Food';bl_idname='RS_PT_food';bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Room Service'
 def draw(self,context):
  l=self.layout
  if 'rs_pantry' not in context.scene:l.label(text='Open the interactive kitchen .blend');return
  s=load_state();l.label(text='Finite pantry | Night '+str(s['night'])+' / 7')
  l.prop(context.scene,'rs_food_ingredient',text='Ingredient');key=context.scene.rs_food_ingredient;c=core();l.label(text=f"Remaining: {s['stock'][key]:g} {c.STOCK[key][1]}")
  l.prop(context.scene,'rs_food_amount',text='Quantity');l.operator('rsfood.take')
  l.separator();l.prop(context.scene,'rs_food_recipe',text='Recipe');l.prop(context.scene,'rs_food_ticket',text='Ticket ID');l.operator('rsfood.reserve')
  r=active_root(context)
  if r:
   l.separator();l.label(text=r['rs_uid']);l.prop(r,'["state"]',text='Visual state');l.prop(r,'["cut_progress"]',text='Cut progress');l.prop(r,'["cook_progress"]',text='Cook progress')
   row=l.row();row.operator('rsfood.action',text='Prepare / Cut').action='prepare'
   l.prop(context.scene,'rs_food_minutes',text='Simulated minutes');row=l.row();row.operator('rsfood.action',text='Advance cook').action='cook';row.operator('rsfood.action',text='Finish cook').action='finish'
   row=l.row();row.operator('rsfood.action',text='Chill batch').action='chill';row.operator('rsfood.action',text='Plate').action='plate'
   row=l.row();row.operator('rsfood.action',text='Send in lift').action='serve';row.operator('rsfood.action',text='Return used plate').action='return'
  l.separator();l.operator('rsfood.learn');l.operator('rsfood.night');l.operator('rsfood.reset')
  l.label(text='Authored geometry states; no live food fracture.',icon='INFO')
classes=[RS_OT_take,RS_OT_reserve,RS_OT_action,RS_OT_night,RS_OT_reset,RS_OT_knowledge,RS_PT_food]
def register():
 # Fix 29 Nov: remember the classes we registered so running the script twice replaces them cleanly.
 for old in bpy.app.driver_namespace.get('rs_food_classes',[]):
  try:bpy.utils.unregister_class(old)
  except RuntimeError:pass
 for cl in classes:
  old=getattr(bpy.types,cl.__name__,None)
  if old:
   try:bpy.utils.unregister_class(old)
   except RuntimeError:pass
  bpy.utils.register_class(cl)
 bpy.app.driver_namespace['rs_food_classes']=list(classes)
 c=core();bpy.types.Scene.rs_food_ingredient=bpy.props.EnumProperty(items=[(k,k.replace('_',' ').title(),v[1]) for k,v in c.STOCK.items()],default='onion')
 bpy.types.Scene.rs_food_recipe=bpy.props.EnumProperty(items=[(k,k.replace('_',' ').title(),v['method']) for k,v in c.RECIPES.items()],default='hake_pair')
 bpy.types.Scene.rs_food_amount=bpy.props.FloatProperty(default=1,min=.01)
 bpy.types.Scene.rs_food_minutes=bpy.props.IntProperty(default=10,min=1)
 bpy.types.Scene.rs_food_ticket=bpy.props.StringProperty(default='N1-204')
 # Fix 29 Nov: only sync when the interactive kitchen is the open file, so enabling the add-on elsewhere doesn't fail.
 try:
  if 'rs_pantry' in bpy.context.scene:sync(load_state())
 except (AttributeError,RuntimeError,KeyError):pass
def unregister():
 for cl in reversed(classes):bpy.utils.unregister_class(cl)
 for p in ['rs_food_ingredient','rs_food_recipe','rs_food_amount','rs_food_minutes','rs_food_ticket']:
  if hasattr(bpy.types.Scene,p):delattr(bpy.types.Scene,p)
if __name__=='__main__':register()
