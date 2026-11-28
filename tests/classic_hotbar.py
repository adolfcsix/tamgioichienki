"""Offline frame and source contracts, not a substitute for Godot input tests."""
from pathlib import Path
from PIL import Image
import importlib.util,re
r=Path(__file__).resolve().parents[1];s=(r/'client/main.gd').read_text()
spec=importlib.util.spec_from_file_location('frames',r/'scripts/skill_slot_assets.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for k in m.PALETTES:
    with Image.open(r/f'client/assets/ui/skill_{k}.png') as im:
        assert im.size==(44,44) and im.tobytes()==m.frame(k).tobytes()
assert len({m.frame(k).tobytes() for k in m.PALETTES})==5
print('PASS five reproducible distinct pixel frames')
with Image.open(r/'client/assets/classic_action_icons.png') as im:
    assert im.size==(256,32) and im.tobytes()==m.classic_icons().tobytes()
    assert len({im.crop((32*i,0,32*(i+1),32)).tobytes() for i in range(8)})==8
assert 'res://assets/classic_action_icons.png' in s
print('PASS eight distinct composed skill icons derived from existing project art')
assert 'skill_slots = [attack_button,blast_button,signature_button,pet_attack_button,pet_orb_button]' in s
for i,n in enumerate(['attack_button','blast_button','signature_button','pet_attack_button','pet_orb_button']):
    assert re.search(rf'{n} = button\(play_controls,.*func\(\): select_skill\({i}\)\)',s)
assert 'func cast_selected() -> void:\n\tif not cast_button.disabled: attack(selected_skill)' in s
assert 'KEY_SPACE: cast_selected()' in s and all(f'KEY_{i}: keyboard_cast({i})' in s for i in range(5))
assert 'select_skill(skill_order[index])\n\tcast_selected()' in s
assert 'send_line("PET_ATTACK|%d|%d" % [nearest,skill-3])' in s
print('PASS selection separated from execution; keyboard and wire skill IDs preserved')
assert 'slot_style("selected_locked" if selected else "locked")' in s
assert 'set_slot_status(signature_button,signature_status' in s and 'set_slot_status(bean_button,str(state.get("beans",0))' in s
assert 'style_action_slot(skill_slots[i],i == selected_skill)' in s
print('PASS selection, locked state and snapshot badges have separate rendering')
assert 'quick_menu.position = Vector2(155,162)' in s and 'quick_menu.size = Vector2(190,142)' in s
for name in ['portal_button','zone_button','home_button']:
    assert f'{name} = button(quick_menu,' in s
for name in ['toggle_world','toggle_details','toggle_journal','open_npc','disconnect_game']:
    body=s.split('func '+name+'(',1)[1].split('\nfunc ',1)[0]
    assert 'if quick_menu.visible: toggle_quick_menu()' in body
assert 'quick_menu.hide()' in s
print('PASS hidden utility menu, modal and disconnect cleanup')
assert 'select_skill(0)' in s.split('func disconnect_game()',1)[1].split('\nfunc ',1)[0]
assert 'var badge := ui_label(b,' in s and 'l.mouse_filter = Control.MOUSE_FILTER_IGNORE' in s
print('PASS session reset and non-intercepting status labels')
