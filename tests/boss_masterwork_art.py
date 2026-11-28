"""Offline ART-10D atlas contract; Godot execution is separate."""
from pathlib import Path
import sys,tempfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from boss_masterwork_assets import ASSETS,NAMES,build
im=Image.open(ASSETS/'boss_masterwork.png');assert im.mode=='RGBA' and im.size==(1536,1440)
frames=[[im.crop((f*128,r*96,(f+1)*128,(r+1)*96)) for f in range(12)] for r in range(15)]
for r,fs in enumerate(frames):
    assert len({c.tobytes() for c in fs})==12,r
    for f,c in enumerate(fs):
        x,y,X,Y=c.getbbox();assert Y==94 and x>=2 and X<=127 and y>=1,(r,f,c.getbbox())
        assert set(c.getchannel('A').tobytes())=={0,255}
    assert all(fs[f].getbbox()[1]>fs[0].getbbox()[1]+20 for f in (10,11)),r
print('PASS 180 atlas cells: 12 different poses per row, alpha, ground anchor, collapsed defeat')
for k in range(5):
    for f in range(10): assert len({frames[k*3+p][f].getchannel('A').tobytes() for p in range(3)})==3,(k,f)
for p in range(3):
    for f in range(10): assert len({frames[k*3+p][f].getchannel('A').tobytes() for k in range(5)})==5,(p,f)
print('PASS 150 living cells: all three phase silhouettes and five variant silhouettes distinct')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp));assert (Path(tmp)/'boss_masterwork.png').read_bytes()==(ASSETS/'boss_masterwork.png').read_bytes()
print('PASS deterministic atlas bytes')
s=(ROOT/'client/main.gd').read_text();server=(ROOT/'server/src/BossEncounter.java').read_text()+(ROOT/'server/src/Dungeon.java').read_text()
for name in NAMES:assert f'"{name}"' in server and f'"{name}"' in s
assert 'boss_masterwork_row(map_id,str(m[23]) if m.size() >= 25 else "",phase)' in s
assert 'return variant*3+clampi(phase-1,0,2)' in s and 'if variant < 0: return -1' in s
assert 'elif regional_monster_art_enabled and regional_boss:' in s and 'Rect2(mob_frame*128,art_row*96,128,96)' in s
assert 'game.boss_masterwork.get_size() == Vector2(1536,1440)' in (ROOT/'client/tests/frontier_art_smoke.gd').read_text()
assert 'build_boss_masterwork(out)' in (ROOT/'scripts/create_assets.py').read_text()
print('PASS static profile selection, original fallback, full asset pipeline and Godot gate registration')
