"""Offline HUD geometry/contrast/source contracts; no actual engine or touch simulation."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'client/main.gd').read_text()
m=(ROOT/'client/classic_movement.gd').read_text()
settings=(ROOT/'client/project.godot').read_text()
assert 'window/stretch/aspect="keep"' in settings and 'window/handheld/orientation=0' in settings
assert 'viewport_width=640' in settings and 'viewport_height=360' in settings
rects=[]
for name in ('attack_button','blast_button','signature_button','pet_attack_button','pet_orb_button','bean_button','cast_button','pickup_button','npc_button','quick_menu_button'):
    r=re.search(rf'{name} = button\(play_controls,"[^"]*",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',s)
    rects.append(tuple(map(int,r.groups())))
assert all(w>=44 and h>=44 for x,y,w,h in rects)
caption=tuple(map(int,re.search(r'skill_caption_plate.position = Vector2\((\d+),(\d+)\)\n\tskill_caption_plate.size = Vector2\((\d+),(\d+)\)',s).groups()))
rects.append(caption)
for w,h in [(640,360),(1280,720),(1366,768),(1920,1080),(2400,1080),(1024,768),(360,640)]:
    scale=min(w/640,h/360);ox=(w-640*scale)/2;oy=(h-360*scale)/2
    scaled=[(ox+x*scale,oy+y*scale,a*scale,b*scale) for x,y,a,b in rects]
    assert all(x>=0 and y>=0 and x+a<=w+1e-6 and y+b<=h+1e-6 for x,y,a,b in scaled)
    assert all(not(x<u+c and u<x+a and y<v+d and v<y+b) for i,(x,y,a,b) in enumerate(scaled) for u,v,c,d in scaled[i+1:])
print('PASS modeled 7 viewport sizes, 10 action hit areas >=44 logical px, no caption overlap')
def luminance(h):
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return sum(a*b for a,b in zip((.2126,.7152,.0722),[(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in rgb]))
def contrast(a,b):
    hi,lo=sorted((luminance(a),luminance(b)),reverse=True);return (hi+.05)/(lo+.05)
for color in ('f4ead1','f4c9a0'):
    ratio=contrast(color,'18282b');assert ratio>=4.5;print(f'PASS caption contrast {color}: {ratio:.2f}:1')
assert contrast('ffffff','101b20')>=4.5
assert 'meter_width := 151.0*float(current_value)/float(max_value)' in s
assert 'current_value := clampi(int(state.get(bar[1],0)),0,max_value)' in s
assert 'get_string_size(meter_text,HORIZONTAL_ALIGNMENT_LEFT,-1,meter_font).x > 143.0' in s
assert 'HORIZONTAL_ALIGNMENT_CENTER,143,meter_font,3,Color("101b20")' in s
assert 'selected_skill_caption.clip_text = true' in s and 'skill_caption_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE' in s
assert 'badge.clip_text = true' in s and 'quest_label.clip_text = true' in s
assert 'selected_skill_caption.text = skill_name + " · " + status_text' in s
print('PASS bounded meters, snapshot-derived caption and non-intercepting UI source contracts')
assert 'captures[id] = "blocked_action" if b.disabled or captures.values().has(b) else b' in m
assert 'if captured is Button and not cancelled and active and is_visible_in_tree()' in m
assert 'not captured.disabled and action_at(point) == captured' in m
assert 'movement_input.action_buttons.append_array([pickup_button,npc_button,quick_menu_button])' in s
assert 'move.capture_release(8,Vector2(312,328)) and not game.quick_menu.visible' in (ROOT/'client/tests/classic_movement_smoke.gd').read_text()
assert 'Song Tâm Chấn · 2.4s' in (ROOT/'client/tests/action_interface_smoke.gd').read_text()
print('PASS same-action ownership, disabled-at-press, context routing and registered runtime cases (not executed)')
