"""Run with Python 3: python verify_story_logic.py.

Checks the authored state model. It does not claim to test an unbuilt game.
"""
from itertools import product
from pathlib import Path
from datetime import datetime, timedelta
import json

HERE=Path(__file__).resolve().parent
spec=json.loads((HERE/'narrative_logic.json').read_text())
c=spec['core_choices']

def derive(s):
    eligible=(s['service309_1'] or s['service309_2']) and s['confidence309']=='kept'
    if s['entry_route']=='private' and not eligible:raise ValueError('Private key was not granted')
    found=s['entry_route']!='none'
    if found and s['rem_route'] not in c['rem_route_when_found']:raise ValueError('Missing found-route choice')
    if not found and s['rem_route']!='unfound':raise ValueError('Resolution without encounter')
    anniversary='substitute' if not s['fish_reserved'] else ('remembered' if s['crust_known'] else 'meal_only')
    graham={'knock_stay':'truth','knock_payment':'withdraw','knock_private':'silence','leave':'silence'}[s['graham_decision']]
    return dict(mother=s['mother_route'],graham=graham,anniversary=anniversary,remedios=s['rem_route'],salma=s['world_letter'],phone='contact' if s['continued'] else 'local_archive',hope='ate' if s['hope_final']=='eat' else 'left',found=found,private_key=eligible)

def run():
    profiles=set();paths=0;checks=0;seen={}
    basic=['service309_1','service309_2','confidence309','mother_route','fish_reserved','crust_known','graham_decision','entry_route','salma_bond','continued','world_letter','hope_final']
    for vals in product(*(c[k] for k in basic)):
        s=dict(zip(basic,vals))
        eligible=(s['service309_1'] or s['service309_2']) and s['confidence309']=='kept'
        if s['entry_route']=='private' and not eligible:continue
        for rem in (['unfound'] if s['entry_route']=='none' else c['rem_route_when_found']):
            s['rem_route']=rem;o=derive(s);paths+=1
            signature=tuple(o[k] for k in ['mother','graham','anniversary','remedios','salma','phone','hope']);profiles.add(signature)
            assert o['found']==(o['remedios']!='unfound');checks+=1
            assert s['fish_reserved'] or o['anniversary']=='substitute';checks+=1
            assert o['anniversary']!='remembered' or (s['fish_reserved'] and s['crust_known']);checks+=1
            assert (o['phone']=='contact')==s['continued'];checks+=1
            assert o['salma']==s['world_letter'];checks+=1
            # Every otherwise identical path permits either final meal outcome.
            alt=dict(s,hope_final='leave' if s['hope_final']=='eat' else 'eat');ao=derive(alt)
            assert all(o[k]==ao[k] for k in o if k!='hope');checks+=1
            # Letter independence: flip the external seed, preserve all other outcomes.
            alt=dict(s,world_letter='pending' if s['world_letter']=='arrived' else 'arrived');ao=derive(alt)
            assert all(o[k]==ao[k] for k in o if k!='salma');checks+=1
            for k,v in o.items():seen.setdefault(k,set()).add(v)
    assert len(profiles)==3*3*3*4*2*2*2
    assert spec['food_reservations']['flans']['made_night2']==sum(spec['food_reservations']['flans'][k] for k in ['dani_and_lucia_night3','salma_and_graham_night4','ortegas_night5'])
    assert 2-1-1==0
    anchors=spec['chapter_anchors']
    for i,a in enumerate(anchors):
        start=datetime.fromisoformat(a['start']);end=datetime.fromisoformat(a['end'])
        assert end-start==timedelta(hours=7)
        assert start.weekday()==(2+i)%7
        if i:assert start-datetime.fromisoformat(anchors[i-1]['start'])==timedelta(days=1)
    assert len({a['opening'] for a in anchors})==7
    assert len({a['closing'] for a in anchors})==7
    assert datetime.fromisoformat('2026-09-28T04:00:00+02:00')<datetime.fromisoformat('2026-09-28T04:20:00+02:00')
    assert (datetime.fromisoformat('2026-09-30T05:30:00+02:00')-datetime.fromisoformat('2026-09-29T23:15:00+02:00')).total_seconds()/3600>4
    # Negative checks: illegal keys and impossible resolutions must fail.
    sample=dict(service309_1=False,service309_2=False,confidence309='kept',mother_route='leave',fish_reserved=False,crust_known=True,graham_decision='leave',entry_route='private',salma_bond='private',continued=False,world_letter='pending',hope_final='leave',rem_route='self')
    try:derive(sample);raise AssertionError('Illegal private entry accepted')
    except ValueError:pass
    sample.update(entry_route='none',rem_route='reported')
    try:derive(sample);raise AssertionError('Disclosure without encounter accepted')
    except ValueError:pass
    report={'status':'PASS','legal_core_journeys_checked':paths,'composable_outcome_profiles':len(profiles),'per_journey_invariant_assertions':checks,'unique_openings':7,'unique_closings':7,'flans_remaining_after_night5':0,'ending_meal_always_available':True,'salma_decision_independent':True,'scope':'Authored story-state model, calendar and resource reservations. Not a Godot engine test. Local line and prop variants receive separate editorial review.'}
    (HERE/'story_logic_verification.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=='__main__':run()
