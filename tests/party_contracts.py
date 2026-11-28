"""Static geometry and protocol contracts; does not execute GDScript."""
from pathlib import Path
import re
r=Path(__file__).resolve().parents[1];s=(r/'client/main.gd').read_text();m=(r/'server/src/Main.java').read_text()
body=s.split('func build_party_panel()',1)[1].split('\nfunc ',1)[0]
rects=[tuple(map(int,g)) for g in re.findall(r'\b(?:button|ui_label)\(party_panel,"[^"]*",Vector2\((\d+),(\d+)\),Vector2\((\d+),(\d+)\)',body)]+[(12,124,416,30)]
assert len(rects)==18,len(rects)
assert all(x>=0 and y>=0 and x+w<=440 and y+h<=336 for x,y,w,h in rects)
assert all(not(a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]) for i,a in enumerate(rects) for b in rects[i+1:])
print('PASS 18 declared party panel control rectangles disjoint and bounded')
for name in ['toggle_details','toggle_world','toggle_journal','toggle_skill_book','open_npc','attack','pickup_nearest','_unhandled_input','_process']:
    assert 'party_panel.visible' in s.split('func '+name+'(',1)[1].split('\nfunc ',1)[0],name
assert 'party_panel.hide()' in s.split('func disconnect_game()',1)[1].split('\nfunc ',1)[0]
assert 'party_smoke.gd' in (r/'scripts/verify_runtime.py').read_text()
print('PASS modal guards, disconnect cleanup, Godot gate registration')
assert 'Party.command(p,s,now)' in m and 'Party.disconnect(player)' in m and 'Party.prune(now)' in m and 'Party.json(p,now)' in m
assert 'PARTY|%s|%s' in s and 'PARTY|%s|%d' in s and 'Menu !' in s
print('PASS authoritative party protocol, scoped snapshot and invitation notification')
