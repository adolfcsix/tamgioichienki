"""Offline source and geometry contracts; font metrics and visuals require Godot."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text()
rects=[]
for name in ('hud','hud_power','hud_gold'):
    m=re.search(rf'\b{name} = ui_label\(controls,"",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',s)
    assert m,name
    rects.append(tuple(map(int,m.groups())))
assert all(x+w<=250 and y+h<=53 for x,y,w,h in rects)
assert all(y+h<=ny for (_,y,_,h),(_,ny,_,_) in zip(rects,rects[1:]))
assert 'label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS' in s
assert 'hud.text = own_name' in s and 'hud_power.text = "Sức mạnh %d"' in s and 'hud_gold.text = "Vàng %d"' in s
print('PASS three bounded HUD rows, independent full numeric values and ellipsis')
assert 'map_label.clip_text = true' in s and 'map_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS' in s and 'map_label.tooltip_text = map_label.text' in s
assert 'Vector2(421,3),Vector2(149,25)' in s
print('PASS bounded map control with full map text available')
assert 'local_hero_row = int(p[2]) + motion_form(p) * 3' in s
assert 'Rect2(0,local_hero_row*64,64,64)' in s
assert {race+form*3 for race in range(3) for form in range(3)}==set(range(9))
print('PASS nine portrait rows for race/form with snapshot-only selection')
helper=s.split('func draw_world_caption(',1)[1].split('\nfunc ',1)[0]
assert 'center - Vector2(width * 0.5,0)' in helper
assert 'draw_string_outline(ThemeDB.fallback_font,origin,value,HORIZONTAL_ALIGNMENT_CENTER,width,font_size,3' in helper
assert 'draw_string(ThemeDB.fallback_font,origin,value,HORIZONTAL_ALIGNMENT_CENTER,width,font_size,ink)' in helper
# CONTENT-10D added an equipped title caption, also routed through the helper.
assert 'draw_world_caption(pos+Vector2(0,-65),str(p[10]),176,10,' in s
assert s.count('draw_world_caption(')==11
print('PASS ten world caption call sites (including equipped title) share outlined, centered text')
assert 'visual_consistency_smoke.gd' in (root/'scripts/verify_runtime.py').read_text()
print('PASS runtime layout smoke gate registered (not executed offline)')
