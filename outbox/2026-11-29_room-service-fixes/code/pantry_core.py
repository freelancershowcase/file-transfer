"""Finite Room Service pantry. Values marked proposed are production allocations, not canon.
No engine or Blender dependency. Quantities use the unit stated in STOCK.
"""
from copy import deepcopy
STOCK={
'onion':(12,'item'),'garlic':(4,'bulb'),'potato':(24,'item'),'carrot':(6,'item'),'tomato':(6,'item'),'tinned_tomato':(2400,'g'),'lettuce':(1,'head'),'parsley':(1,'bunch'),'rice':(2000,'g'),'lentils':(900,'g cooked'),'chickpeas':(800,'g cooked'),'roll':(4,'item'),'bread':(24,'slice'),'dry_bread':(400,'g'),'hake_fresh':(2,'portion'),'hake_reserved':(1,'portion'),'chicken':(2000,'g'),'bacon':(12,'strip'),'egg':(12,'item'),'milk':(500,'ml'),'apple':(2,'item'),'orange':(4,'item'),'lemon':(3,'item'),'oil':(1000,'ml'),'salt':(300,'g'),'sugar':(500,'g'),'cumin':(50,'g'),'paprika':(50,'g'),'cinnamon':(2,'stick'),'bay':(10,'leaf'),'pepper':(50,'g'),'veg_stock':(3000,'ml'),'fish_stock':(500,'ml'),'goat':(600,'g'),'pepper_blend':(100,'g'),'flan':(0,'item'),'lentil_base':(0,'portion')}
# Fix 29 Nov: night-one lentils leave one chilled portion; night two reheats it (script N2: no second pot).
# Fix 29 Nov: a recipe can name a fallback for an ingredient that has run out (rolls end before night two).
SUBSTITUTES={'roll':'bread'}
# Fix 29 Nov: keys with no template of their own in the .blend reuse a close template.
TEMPLATE_ALIAS={'lentils_reheat':'lentils','lentil_base':'lentils'}
# Recipe unit = one authored service; paired dishes explicitly name two servings.
RECIPES={
'hake_pair':dict(nights=[1],minutes=8,cost={'hake_fresh':2,'potato':4,'parsley':.2,'garlic':.1,'lemon':.5,'oil':30},method='sear'),
'club':dict(nights=[1,2],minutes=6,cost={'bread':3,'chicken':80,'bacon':2,'lettuce':.15,'tomato':.5,'egg':1},method='toast'),
'lentils':dict(nights=[1],minutes=25,cost={'lentils':250,'onion':.5,'carrot':1,'potato':1,'veg_stock':250,'oil':10,'cumin':1,'roll':1},method='simmer',batch_output={'lentil_base':1}),
'lentils_reheat':dict(nights=[2],minutes=8,cost={'lentil_base':1,'veg_stock':100,'oil':5,'cumin':.5,'roll':1},method='reheat'),
'omelette':dict(nights=[1],minutes=4,cost={'egg':2,'oil':5},method='fold'),
'garlic_chicken_pair':dict(nights=[2],minutes=30,cost={'chicken':400,'garlic':.6,'potato':3,'oil':25,'veg_stock':100},method='braise'),
'chickpea_rice_pair':dict(nights=[2],minutes=22,cost={'rice':150,'chickpeas':150,'tinned_tomato':120,'onion':.5,'veg_stock':300,'bay':1},method='simmer'),
'bread_soup':dict(nights=[3],minutes=20,cost={'dry_bread':60,'garlic':.25,'paprika':2,'veg_stock':300,'oil':15},method='simmer'),
'tomato_rice':dict(nights=[3,4,7],minutes=22,cost={'rice':80,'onion':.5,'tinned_tomato':100,'veg_stock':160,'oil':10},method='simmer'),
'fried_potatoes':dict(nights=[3],minutes=20,cost={'potato':2,'oil':30},method='parboil_then_fry'),
'baked_apple':dict(nights=[3,4],minutes=35,cost={'apple':1,'sugar':12,'cinnamon':1,'lemon':.2},method='core_then_bake'),
'oven_rice_pair':dict(nights=[3,4],minutes=40,cost={'rice':150,'chickpeas':150,'tomato':1,'garlic':.3,'potato':2,'veg_stock':300,'oil':20},method='bake'),
'graham_reserved_fish':dict(nights=[4],minutes=8,cost={'hake_reserved':1,'potato':2,'oil':10},method='sear'),
'caldillo_pair':dict(nights=[5],minutes=15,cost={'hake_reserved':1,'onion':1,'garlic':.25,'fish_stock':300,'orange':1,'dry_bread':40,'oil':20},method='poach'),
'onion_broth_pair':dict(nights=[5],minutes=25,cost={'onion':1,'garlic':.25,'veg_stock':300,'orange':1,'dry_bread':40,'oil':20},method='simmer'),
'cumin_orange_topping':dict(nights=[5],minutes=5,cost={'dry_bread':30,'cumin':1,'orange':.25,'oil':10},method='fry',knowledge=True),
'staff_goat':dict(nights=[6],minutes=240,cost={'goat':350,'onion':1,'tinned_tomato':150},method='long_simmer'),
'final_goat_stock':dict(nights=[7],minutes=240,cost={'goat':250,'onion':1},method='long_simmer'),
'pepper_infusion':dict(nights=[7],minutes=10,cost={'pepper_blend':4},method='infuse',requires='final_goat_stock'),
'plain_rice':dict(nights=[4,5,6,7],minutes=25,cost={'rice':60},method='simmer'),
'last_tomato_broth':dict(nights=[7],minutes=20,cost={'tinned_tomato':100,'onion':.5,'veg_stock':200},method='simmer'),
'flan_batch':dict(nights=[2],minutes=45,cost={'egg':3,'milk':500,'sugar':100},method='strain_water_bath_chill',batch_output={'flan':6}),
'flan_pair':dict(nights=[3,4,5],minutes=0,cost={'flan':2},method='unmould',already_cooked=True)}
CANON={'egg','milk','apple','hake_fresh','hake_reserved','goat','flan'}

def migrate(s):
 """Add stock keys introduced after a save was made, at zero, so old saves keep loading."""
 for k in STOCK:s['stock'].setdefault(k,0.)
 return s

def new_game():
 return dict(version=1,night=1,stock={k:float(v[0]) for k,v in STOCK.items()},work={},jobs={},events=[],flags={'crust_known':False,'jar_opened':False,'flan_chilled':False},flan_served={},next_id=1)
def protected(s,key,recipe=None):
 batch_made=any(j['recipe']=='flan_batch' for j in s['jobs'].values())
 if not batch_made and recipe!='flan_batch':
  if key=='egg' and s['night']<=2:return 3
  if key=='milk' and s['night']<=2:return 500
 if key=='hake_reserved' and s['night']<4:return 1
 if key=='goat':return 600 if s['night']<6 else 250 if s['night']==6 else 0
 if key=='apple' and s['night']==3:return 1
 return 0

def transaction(s,event):s['events'].append(event)
def take(s,key,amount):
 amount=float(amount)
 if key not in STOCK or amount<=0:raise ValueError('Choose a positive stocked quantity')
 if key=='pepper_blend':
  if s['night']!=7:raise ValueError('Hope keeps this jar sealed until night seven')
  if not any(j['recipe']=='final_goat_stock' and j['state']>=2 for j in s['jobs'].values()):raise ValueError('The jar opens only for the final soup, once the goat stock is tender')
 if key=='flan' and not s['flags']['flan_chilled']:raise ValueError('Flans have not chilled')
 if s['stock'][key]-protected(s,key)+1e-8<amount:raise ValueError('Insufficient '+key)
 s['stock'][key]-=amount;uid='portion_'+str(s['next_id']);s['next_id']+=1
 if key=='pepper_blend':s['flags']['jar_opened']=True
 s['work'][uid]=dict(key=key,amount=amount,state=0,used=False,cut=0.,cook=0.)
 transaction(s,dict(action='take',key=key,amount=amount,uid=uid));return uid

def reserve(s,recipe,ticket):
 r=RECIPES[recipe]
 if s['night'] not in r['nights']:raise ValueError('Recipe unavailable on this night')
 if ticket in s['jobs']:raise ValueError('Ticket already reserved; no repeated crafting')
 if r.get('knowledge') and not s['flags']['crust_known']:raise ValueError('Ask 309 for the topping first')
 if recipe=='flan_batch' and any(j['recipe']=='flan_batch' for j in s['jobs'].values()):raise ValueError('Only one six-flan batch exists')
 if recipe=='flan_pair':
  if not s['flags']['flan_chilled']:raise ValueError('Bake and chill the flans first')
  if s['flan_served'].get(str(s['night']),0)>=2:raise ValueError('Two flans already reserved for this night')
 if r.get('requires') and not any(j['recipe']==r['requires'] and j['state']>=2 for j in s['jobs'].values()):raise ValueError('Tender final stock must exist before spice infusion')
 # Transactional planning: use already debited prepared portions first, then pantry.
 plan={};withdraw={}
 for key,cost in r['cost'].items():
  need=cost
  for uid,p in s['work'].items():
   if p['key']==key and not p['used'] and p['state']<4 and p['amount']>0:
    used=min(p['amount'],need);plan[uid]=plan.get(uid,0)+used;need-=used
    if need<1e-8:break
  if s['stock'][key]-protected(s,key,recipe)+1e-8<need:
   sub=SUBSTITUTES.get(key)
   if sub and need>0 and s['stock'][sub]-protected(s,sub,recipe)-withdraw.get(sub,0)+1e-8>=need:withdraw[sub]=withdraw.get(sub,0)+need;continue
   raise ValueError('Insufficient '+key+'; choose the available substitute')
  withdraw[key]=withdraw.get(key,0)+max(0,need)
 for uid,used in plan.items():
  p=s['work'][uid];p['amount']-=used
  if p['amount']<1e-8:p['used']=True
 for key,qty in withdraw.items():s['stock'][key]-=qty
 if recipe=='flan_pair':s['flan_served'][str(s['night'])]=s['flan_served'].get(str(s['night']),0)+2
 if recipe=='pepper_infusion':s['flags']['jar_opened']=True
 s['jobs'][ticket]=dict(recipe=recipe,state=0,minutes=0,cut=0.,cook=0.,chilled=False,output_committed=False)
 transaction(s,dict(action='reserve',recipe=recipe,ticket=ticket,pantry_withdrawal=withdraw,transferred=plan));return ticket

def prepare(s,ticket):
 j=s['jobs'][ticket]
 if j['state']!=0:raise ValueError('Prepare this ticket once')
 j['cut']=1.;j['state']=2 if RECIPES[j['recipe']].get('already_cooked') else 1;transaction(s,dict(action='prepare',ticket=ticket))
def cook(s,ticket,minutes):
 j=s['jobs'][ticket];r=RECIPES[j['recipe']]
 if j['state']!=1:raise ValueError('Prepare the reserved ticket before cooking')
 if minutes<=0:raise ValueError('Advance a positive cook time')
 j['minutes']+=minutes;j['cook']=min(1.,j['minutes']/max(1,r['minutes']))
 if j['minutes']>=r['minutes']:
  j['state']=2
  if r.get('batch_output') and not j['output_committed']:
   # Output still inaccessible until explicit chilling.
   for key,qty in r['batch_output'].items():s['stock'][key]+=qty
   j['output_committed']=True
 transaction(s,dict(action='cook',ticket=ticket,minutes=minutes))
def chill(s,ticket):
 j=s['jobs'][ticket]
 if j['recipe']!='flan_batch' or j['state']<2:raise ValueError('Bake the six-flan batch before chilling')
 j['chilled']=True;s['flags']['flan_chilled']=True;transaction(s,dict(action='chill',ticket=ticket,story_ellipsis=True))
def plate(s,ticket):
 j=s['jobs'][ticket]
 if j['state']!=2:raise ValueError('Finish cooking before plating')
 if j['recipe']=='flan_batch':raise ValueError('Chill the batch, then reserve the named flan pair')
 j['state']=3;transaction(s,dict(action='plate',ticket=ticket))
def serve(s,ticket):
 j=s['jobs'][ticket]
 if j['state']!=3:raise ValueError('Plate before serving')
 j['state']=4;transaction(s,dict(action='serve',ticket=ticket,returned_food_restocked=False))
def advance(s):
 if s['night']>=7:raise ValueError('Final night already reached')
 s['night']+=1;n=s['night'];expired=[]
 keys=(['apple'] if n==5 else [])+(['egg','bacon','lettuce','bread'] if n==4 else [])+(['roll','hake_fresh'] if n==2 else [])+(['flan'] if n==6 else [])+(['lentil_base'] if n==3 else [])
 # Reservation window closes after night five; leftover fish goes to logged disposal.
 if n==6:keys+=['hake_reserved']
 for key in keys:
  q=s['stock'][key]
  if q:expired.append((key,q));s['stock'][key]=0
  for p in s['work'].values():
   if p['key']==key and not p['used']:p['used']=True;p['state']=4
 transaction(s,dict(action='advance_night',night=n,closure_or_expiry=expired,refill=False))
