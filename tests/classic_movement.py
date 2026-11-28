"""Offline assets/geometry, reference direction model, integration contracts; no engine execution."""
from pathlib import Path
from PIL import Image
import importlib.util,re
r=Path(__file__).resolve().parents[1]
s=(r/'client/main.gd').read_text(); m=(r/'client/classic_movement.gd').read_text()
spec=importlib.util.spec_from_file_location('art',r/'scripts/classic_movement_assets.py');art=importlib.util.module_from_spec(spec);spec.loader.exec_module(art)
for name,expected,cell,count in zip(('movement_pad','movement_jump'),art.build(),(90,44),(9,2)):
    with Image.open(r/f'client/assets/ui/{name}.png') as im:
        assert im.size==(cell*count,cell) and im.tobytes()==expected.tobytes()
        assert len({im.crop((i*cell,0,(i+1)*cell,cell)).tobytes() for i in range(count)})==count
print('PASS reproducible 9 direction frames and 2 jump frames')
rects=[tuple(map(int,re.search(rf'const {n} := Rect2\((\d+),(\d+),(\d+),(\d+)\)',m).groups())) for n in ('PAD','JUMP')]
for name in ('attack_button','blast_button','signature_button','pet_attack_button','pet_orb_button','bean_button','cast_button','pickup_button','npc_button','quick_menu_button'):
    rects.append(tuple(map(int,re.search(rf'{name} = button\(play_controls,"[^"]*",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',s).groups())))
assert all(x>=0 and y>=0 and x+w<=640 and y+h<=360 for x,y,w,h in rects)
assert all(not(a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]) for i,a in enumerate(rects) for b in rects[i+1:])
assert sum(w*h for x,y,w,h in rects[:2]) < 4*43*42+90*42
print('PASS declared 12 control rectangles disjoint, movement footprint reduced')
def direction(x,y):
    v=max(abs(x),abs(y)); sign=lambda n:(n>0)-(n<0)
    return (0,0) if v<9 else (sign(x) if abs(x)>=v*.5 else 0,sign(y) if abs(y)>=v*.5 else 0)
seen=set()
for x in range(-100,101):
    for y in range(-100,101):
        d=direction(x,y);seen.add(d)
        assert d==tuple(-a for a in direction(-x,-y)) and d==direction(y,x)[::-1]
        assert (d==(0,0))==(max(abs(x),abs(y))<9)
assert len(seen)==9 and 'magnitude < 9.0' in m and m.count('magnitude*0.5')==2
print('PASS 40401 modeled offsets, dead zone, diagonal symmetry and 9 directions')
for token in ('pad_owner == NO_OWNER','if id == pad_owner:','captures.erase(id)','if captured is Button and not cancelled','not captured.disabled and action_at(point) == captured','InputEventScreenTouch','InputEventScreenDrag','InputEvent.DEVICE_ID_EMULATION','event.canceled','emulated_blocked'):
    assert token in m,token
assert 'movement_input.action_buttons.assign(skill_slots + [bean_button,cast_button])' in s
assert 'touch_x = value.x' in s and 'touch_y = value.y' in s and 'send_line("JUMP")' in s
print('PASS source contracts for independent capture, cancelled releases, touch action routing and unchanged protocol')
assert 'if not is_visible_in_tree(): reset()' in m and 'captures.clear()' in m
assert 'movement_input.active = false\n\t\t\tmovement_input.reset()' in s
assert 'movement_input.active = false\n\t\tmovement_input.reset()' in s
assert 'movement_input.active = has_focus' in s
assert 'if movement_input != null: movement_input.reset()' in s
assert 'KEY_J: send_line("JUMP")' in s
assert 'classic_movement_smoke.gd' in (r/'scripts/verify_runtime.py').read_text()
print('PASS modal/focus/disconnect/map cleanup and keyboard preservation; Godot smoke registered')
