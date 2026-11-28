"""Offline source/geometry checks, not a substitute for Godot execution."""
from pathlib import Path
from itertools import combinations
from PIL import Image
r=Path(__file__).resolve().parents[1];s=(r/'client/main.gd').read_text()
def body(name):return s.split('func '+name+'(',1)[1].split('\nfunc ',1)[0]
def check(rects,w,h):
    assert all(x>=0 and y>=0 and x+a<=w and y+b<=h for x,y,a,b in rects)
    for (x,y,a,b),(u,v,c,d) in combinations(rects,2):assert not(x<u+c and u<x+a and y<v+d and v<y+b)
check([(12,8,312,24),(332,6,56,27),(12,40,64,64),(88,40,298,70),(12,111,374,25),(12,140,120,34),(138,140,120,34),(264,140,120,34)],400,186)
check([(12,8,404,24),(428,6,56,27),(12,40,48,48),(74,40,402,44),*[(12+56*(i%4),94+62*(i//4),50,54) for i in range(7)],(242,94,242,48),(242,144,242,42),(242,190,100,28),(350,190,134,28),(242,226,116,30),(364,226,120,30)],496,270)
assert 'Vector2(400,186)' in body('configure_npc_layout') and 'Vector2(496,270)' in body('configure_npc_layout')
print('PASS declared dialogue and shop rectangles, compact mode covers 44.4% less area')
for file,rect in [('mentor.png',(0,0,32,32)),('merchant.png',(0,0,32,32)),('forge.png',(0,0,48,32)),('specialists.png',(64,0,32,32)),('native_character.png',(0,0,64,64))]:
    im=Image.open(r/'client/assets'/file).convert('RGBA');x,y,w,h=rect
    assert x+w<=im.width and y+h<=im.height and im.crop((x,y,x+w,y+h)).getbbox()
assert 'npc_portrait.texture = portrait' in body('configure_npc_layout')
print('PASS five nonempty portrait source regions reused from project atlases')
roles=['hub','guide','forge','keeper','trainer','shop','mentor']
for mode in roles:
    assert f'"{mode}"' in body('npc_near') and f'"{mode}"' in body('open_npc') and f'"{mode}"' in body('update_npc')
assert 'not npc_near(npc_mode)' in body('npc_choice') and 'not npc_near(npc_mode)' in body('update_npc')
assert 'npc_panel.visible' in body('open_npc') and 'send_line("INPUT|0|0")' in body('open_npc')
assert 'shop_pending = ""' in body('close_npc') and 'shop_confirm.hide()' in body('close_npc')
print('PASS seven role routes, proximity/death gate, movement and pending confirmation cleanup')
for cmd in ['QUEST','TRAIN_SKILL','HUB_INFO']: assert f'send_line("{cmd}")' in body('npc_choice')
assert 'journal_action.disabled' in body('update_npc') and 'skill_train_button.disabled' in body('update_npc')
for route in ['toggle_journal()','toggle_skill_book()','toggle_details()','toggle_warehouse()']:assert route in body('npc_choice')
assert 'choices[choice].disabled' in body('npc_choice') and 'choices[choice].visible' in body('npc_choice')
print('PASS existing quest/training/warehouse commands and disabled action gates')
assert 'not npc_near("shop")' in body('confirm_shop') and 'npc_near("shop")' in body('build_ui')
assert 'shop_buy.disabled = true' in body('update_npc') and 'shop_sell.disabled = true' in body('update_npc')
assert 'npc_choice(0)' in (r/'client/tests/runtime_smoke.gd').read_text()
assert 'classic_npc_smoke.gd' in (r/'scripts/verify_runtime.py').read_text()
print('PASS merchant revalidation and dedicated runtime smoke registration')
