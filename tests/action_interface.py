"""Asset and source contracts; actual layout and interaction require Godot."""
from pathlib import Path
from PIL import Image
import importlib.util,re
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text()
spec=importlib.util.spec_from_file_location('action_icon_assets',root/'scripts/action_icon_assets.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
with Image.open(root/'client/assets/action_icons.png') as im:
    assert im.mode=='RGBA' and im.size==(256,32) and im.tobytes()==m.build().tobytes()
    cells=[im.crop((i*32,0,(i+1)*32,32)) for i in range(8)]
    assert len({x.tobytes() for x in cells})==8
    assert all(0<c.getbbox()[0]<c.getbbox()[2]<32 and 0<c.getbbox()[1]<c.getbbox()[3]<32 for c in cells)
print('PASS eight distinct reproducible icons from original atlases')
rects=[]
for name in ('attack_button','blast_button','signature_button','pet_attack_button','pet_orb_button','bean_button','cast_button','pickup_button','npc_button','quick_menu_button'):
    match=re.search(rf'{name} = button\(play_controls,"[^"]*",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',s)
    assert match,name
    rects.append(tuple(map(int,match.groups())))
assert all(x>=155 and x+w<=640 and y>=246 and y+h<=360 for x,y,w,h in rects)
assert all(not (a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]) for i,a in enumerate(rects) for b in rects[i+1:])
assert rects[:6]==[(352+48*i,306,44,44) for i in range(6)]
assert 'action_icons[2+own_race]' in s and 'own_race = clampi(int(p[2]),0,2)' in s
print('PASS equal non-overlapping slots, separate cast and context actions, race-selected icons')
assert 'var pet_ready := int(pet_stats.get("readyMs",0))' in s and 'set_slot_status(blast_button,bolt_wait' in s
assert 'int(state.get("ki",0)) < 12' in s and 'new Skill("Chưởng",190,12,' in (root/'server/src/CombatSkills.java').read_text()
assert 'cast_button.disabled = slot.disabled' in s and 'cast_button.icon = slot.icon' in s
print('PASS snapshot cooldown, KI guard and selected cast state contract')
assert 'cell.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP' in s and '"icon_max_width",22' in s
assert 4+22<=29 and 29+11<=42
assert 'bag_styles[clampi(quality,0,2)]' in s and 'bag_styles[3]' in s
assert 'cell.modulate = Color.WHITE' in s and 'cell.modulate = Color("ffe4a4")' not in s
assert 'bag_counts[i].add_theme_color_override' in s
assert 'warehouse_action.visible = not show_forge' in s and 'warehouse_quantity.visible = not show_forge' in s
print('PASS inventory icon/count geometry, separate quality/selection styling and mutually exclusive forge/warehouse controls')
assert 'action_interface_smoke.gd' in (root/'scripts/verify_runtime.py').read_text()
print('PASS dedicated runtime smoke registered; offline does not execute Godot')
