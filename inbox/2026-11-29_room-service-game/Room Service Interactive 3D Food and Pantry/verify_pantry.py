import sys,json,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pantry_core import *
checks=0
def expect_error(fn):
 global checks
 try:fn();raise AssertionError('Illegal operation accepted')
 except ValueError:checks+=1
s=new_game();expect_error(lambda:take(s,'egg',10));expect_error(lambda:take(s,'hake_reserved',1));expect_error(lambda:take(s,'goat',1));expect_error(lambda:take(s,'pepper_blend',1))
# A prepared portion transfers into a recipe without being charged twice.
s=new_game();take(s,'onion',.5);reserve(s,'lentils','118');assert s['stock']['onion']==11.5;checks+=1
expect_error(lambda:reserve(s,'lentils','118'));expect_error(lambda:plate(s,'118'));prepare(s,'118');cook(s,'118',10);expect_error(lambda:plate(s,'118'));cook(s,'118',15);plate(s,'118');before=deepcopy(s['stock']);serve(s,'118');assert before==s['stock'];checks+=1
# Fish branch cannot consume both the last-fish dinner and its anniversary version.
s=new_game();advance(s);advance(s);advance(s);reserve(s,'graham_reserved_fish','311');advance(s);before=deepcopy(s);expect_error(lambda:reserve(s,'caldillo_pair','402'));assert s==before;checks+=1
reserve(s,'onion_broth_pair','402');expect_error(lambda:reserve(s,'cumin_orange_topping','402top'));s['flags']['crust_known']=True;reserve(s,'cumin_orange_topping','402top')
# One batch, exactly six, no serving before bake+chill; never replenishes after night five.
s=new_game();advance(s);expect_error(lambda:take(s,'flan',1));reserve(s,'flan_batch','batch');prepare(s,'batch');cook(s,'batch',45);assert s['stock']['flan']==6;expect_error(lambda:take(s,'flan',1));chill(s,'batch');expect_error(lambda:reserve(s,'flan_batch','batch2'))
for n in [3,4,5]:
 advance(s);reserve(s,'flan_pair','pair'+str(n));prepare(s,'pair'+str(n));plate(s,'pair'+str(n));serve(s,'pair'+str(n));expect_error(lambda:reserve(s,'flan_pair','extra'+str(n)))
assert s['stock']['flan']==0;advance(s);assert s['stock']['flan']==0;checks+=1
# Apples: one preserved for night four, no ghost apple on night five.
s=new_game();advance(s);advance(s);reserve(s,'baked_apple','apple1');expect_error(lambda:reserve(s,'baked_apple','apple2'));advance(s);advance(s);assert s['stock']['apple']==0;checks+=1
# Goat: final-night portion remains reserved; prolonged simmer precedes spice.
s=new_game()
for i in range(5):advance(s)
reserve(s,'staff_goat','staff');expect_error(lambda:take(s,'goat',1));advance(s);expect_error(lambda:reserve(s,'pepper_infusion','hope'));reserve(s,'final_goat_stock','stock');prepare(s,'stock');cook(s,'stock',30);expect_error(lambda:plate(s,'stock'));cook(s,'stock',210);reserve(s,'pepper_infusion','hope');assert s['flags']['jar_opened'];checks+=1
# Random artist actions must keep stock non-negative and advance must not increase inputs.
random.seed(309)
for trial in range(100):
 s=new_game()
 for n in range(1,8):
  for _ in range(15):
   key=random.choice(list(STOCK));before=deepcopy(s)
   try:take(s,key,random.choice([1,10,100]))
   except ValueError:assert s==before
   assert min(s['stock'].values())>=-1e-8;checks+=1
  if n<7:
   before=deepcopy(s['stock']);advance(s);assert all(s['stock'][k]<=v+1e-8 for k,v in before.items());checks+=1
report={'status':'PASS','assertions':checks,'random_rehearsals':100,'coverage':['no negative inventory','transaction rollback','prepared portion transfer','future story reserves','single six-flan batch','fish mutually exclusive branch','knowledge gate','no returns restocked','chapter advance never refills','long goat cook before infusion'],'scope':'Pure Python finite pantry and authored recipe-state tests. Blender model and operators receive separate checks.'}
(Path(__file__).resolve().parent/'pantry_test_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
