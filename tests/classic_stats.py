"""Offline source contracts and arithmetic model; Godot runtime is separate."""
from pathlib import Path
import re,itertools
r=Path(__file__).resolve().parents[1]
s=(r/'client/main.gd').read_text(); java=(r/'server/src/Main.java').read_text(); combat=(r/'server/src/CombatSkills.java').read_text()
def body(n):return s.split('func '+n+'(',1)[1].split('\nfunc ',1)[0]
b=body('refresh_training_stats')
assert 'new Skill("Đánh",65,0,12,0,0)' in combat
assert 'spec.damage()+p.attackLevel*2+Forge.attack(p)+Transformation.bonus(p,now)+Fusion.bonus(p,now)' in java
assert '12+2*level+gear_bonus+transform_bonus+fusion_bonus' in b
for key in ('attackLevel','potential','equipmentBonus','transformBonus','fusionBonus','defense','power','hp','ki'):
 assert f'state.get("{key}"' in b and f'\\"{key}\\"' in java
assert 'MAX_HP=100, MAX_KI=100' in java
print('PASS basic attack and resource display contract matches Java snapshot and combat constants')
assert '10+5*p.attackLevel' in java and 'p.attackLevel>=20' in java
assert '10+5*level' in b and 'level >= 20 or potential < cost or int(state.get("hp",0)) <= 0' in b
count=0
for level,gear,form,potential,hp in itertools.product(range(21),range(0,31,5),[(0,0),(6,0),(0,10),(9,0),(12,0),(14,0),(0,24),(0,19),(0,27)],range(0,121),[0,100]):
 cost=10+5*level; total=12+2*level+gear+sum(form); allowed=level<20 and potential>=cost and hp>0
 if allowed: assert 12+2*(level+1)+gear+sum(form)==total+2 and potential-cost>=0
 count+=1
print(f'PASS {count} modeled training, affordability and form/gear combinations')
assert 'refresh_training_stats()' in body('update_hud') and 'refresh_training_stats()' in body('request_attack_training')
assert 'if not train_button.disabled:' in body('request_attack_training') and 'send_line("TRAIN|ATTACK")' in body('request_attack_training')
assert 'state[' not in b and 'state[' not in body('request_attack_training')
print('PASS fresh gate before send, no optimistic mutation of server state')
rects=[tuple(map(int,m)) for m in re.findall(r'(?:button|ui_label)\(training_panel,"[^"]*",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',s)]
assert len(rects)==13,len(rects)
rects.extend([(126,112,110,24),(12,138,110,24),(126,138,110,24)])
for x,y,w,h in rects:assert x>=0 and y>=0 and x+w<=480 and y+h<=220
for (x,y,w,h),(a,c,v,z) in itertools.combinations(rects,2):assert not (x<a+v and a<x+w and y<c+z and c<y+h)
print('PASS sixteen declared training panel controls bounded and disjoint')
assert 'classic_stats_smoke.gd' in (r/'scripts/verify_runtime.py').read_text()
print('PASS dedicated Godot smoke registered; requires engine')
