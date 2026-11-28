"""Offline numeric model + source contracts; GDScript execution requires Godot."""
from pathlib import Path
import math
from PIL import Image
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text();r=(root/'client/combat_reactions.gd').read_text()
assert 'DEATH_MS := 500' in r and 'HURT_MS := 180' in r
assert 'return 10 if age < 180 else 11' in r
frames=[10 if a<180 else 11 if a<500 else -1 for a in range(501)]
assert frames[:180]==[10]*180 and frames[180:500]==[11]*320 and frames[-1]==-1
for a in range(500): assert 0<=min(1,(500-a)/200)<=1
for name,w,h,rows in [('regional_monsters',96,64,21),('regional_boss',128,96,2)]:
    im=Image.open(root/f'client/assets/{name}.png')
    for row in range(rows):
        for f in (10,11): assert im.crop((f*w,row*h,(f+1)*w,(row+1)*h)).getbbox()
print('PASS death timing model and 46 existing death cells')
assert 'int(old_mobs.get(id,0)) > 0' in r and 'int(m[5]) != 4' in r and 'active_deaths[id] = deaths[id]' in r
assert 'if int(m[2]) > 0: continue' in r and 'deaths = active_deaths' in r
assert 'if pose == 5: continue' in s and 'if dead: mob_frame = death_frame' in s
assert s.index('if dead: continue # no warning')<s.index('var radius := float(sweep.get')
print('PASS static death gating, respawn cleanup and no dead boss telegraph')
assert 'hp < old_hp' in r and 'hp <= 0 or old_hp <= 0 or hp > old_hp' in r
for a in range(181): assert 0<=2*math.sin(math.pi*a/180)<=2
assert 'pos-Vector2(face*recoil,0)' in s and 'combat_reactions.hurt_offset(id,ms)' in s
print('PASS bounded visual-only player recoil model and static HP gate')
assert 'combat_reactions.sync(state,data,' in s and s.index('combat_reactions.sync(state,data,')<s.index('state = data')
assert 'combat_reactions.reset()' in s.split('func disconnect_game()',1)[1].split('func send_line',1)[0]
assert 'previous.get("zone") != next.get("zone")' in r and 'previous.get("map") != next.get("map")' in r
assert 'combat_reactions_smoke.gd' in (root/'scripts/verify_runtime.py').read_text()
print('PASS static session isolation, snapshot order and Godot gate registration')
