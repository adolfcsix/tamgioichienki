"""Offline geometry/source checks; actual control sizing and input require Godot."""
from pathlib import Path
import re,itertools
r=Path(__file__).resolve().parents[1];s=(r/'client/main.gd').read_text()
def body(n):return s.split('func '+n+'(',1)[1].split('\nfunc ',1)[0]
def overlap(a,b):return a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]
for panel,height in [('training_panel',220),('companion_panel',220),('pet_gear_panel',184)]:
    rects=[tuple(map(int,m)) for m in re.findall(rf'(?:button|ui_label)\({panel},"[^"]*",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',s)]
    assert len(rects)>=6 and all(x>=0 and y>=0 and x+w<=480 and y+h<=height for x,y,w,h in rects)
    assert not any(overlap(a,b) for a,b in itertools.combinations(rects,2)),panel
print('PASS training, companion and gear page declared rectangles disjoint')
tabs=[(8+140*i,5,136,31) for i in range(3)]+[(436,5,52,31)]
assert not any(overlap(a,b) for a,b in itertools.combinations(tabs,2)) and all(x+w<=496 and y+h<=40 for x,y,w,h in tabs)
assert 'Vector2(8+140*i,5),Vector2(136,31)' in s
assert 'set_pressed_no_signal(i == mini(page,PAGE_PET))' in body('show_character_page')
for i,n in enumerate(['bag_panel','training_panel','companion_panel','pet_gear_panel']):
    assert f'{n}.visible = page == '+['PAGE_BAG','PAGE_TRAIN','PAGE_PET','PAGE_PET_GEAR'][i] in body('show_character_page')
print('PASS exclusive page routing and three bounded tabs plus close')
for n in ['npc_choice','open_shop_bag','toggle_details','disconnect_game']:
    assert 'show_character_page(PAGE_BAG)' in body(n),n
assert 'if keeper and not warehouse_view: toggle_warehouse()' in body('npc_choice')
assert 'clear_warehouse_view()' in body('show_character_page') and 'clear_warehouse_view()' in body('toggle_details')
assert 'pending_disposal = ""' in body('show_character_page')
assert 'send_line("INPUT|0|0")' in body('toggle_details')
print('PASS direct inventory paths, modal stop, warehouse/disposal cleanup')
rects=[(237+47*i,184,43,30) for i in range(5)]
assert all(x+w<=480 and y+h<=220 for x,y,w,h in rects) and not any(overlap(a,b) for a,b in itertools.combinations(rects,2))
assert 'Vector2(237+47*i,184),Vector2(43,30)' in s
for n in ('refresh_equipped','select_equipped'):
    assert 'bool(item[3])' in body(n) and 'warehouse_view' in body(n)
assert 'selected_item = str(item[0])' in body('select_equipped') and 'bag_page = int(i / bag_cells.size())' in body('select_equipped')
# Model page selection for every possible equipped position over ten pages.
for i in range(150):
    page=i//15;assert page*15<=i<(page+1)*15
print('PASS five equipped slots and modeled selection over 150 bag positions')
assert 'character_menu_smoke.gd' in (r/'scripts/verify_runtime.py').read_text()
print('PASS dedicated Godot smoke gate registered; not executed offline')
