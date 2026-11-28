"""Offline atlas checks. Runtime texture validation is in frontier_art_smoke.gd."""
from pathlib import Path
import sys,tempfile,re
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from deep_monster_art import ASSETS,NAMES,build,source
im=Image.open(ASSETS/'deep_monsters.png');assert im.mode=='RGBA' and im.size==(1152,768)
frames=[[im.crop((f*96,r*64,(f+1)*96,(r+1)*64)) for f in range(12)] for r in range(12)]
for r,fs in enumerate(frames):
    assert len({c.tobytes() for c in fs})>=8,(r,'pose variety')
    for f,c in enumerate(fs):
        x,y,X,Y=c.getbbox();assert Y==62 and x>=0 and X<=96 and y>=0,(r,f,c.getbbox())
        assert set(c.getchannel('A').tobytes())=={0,255}
        if r not in (4,8):assert x>=2 and X<=94 and y>=2,(r,f,c.getbbox())
    assert fs[10].getbbox()[3]-fs[10].getbbox()[1] < fs[0].getbbox()[3]-fs[0].getbbox()[1]
print('PASS 144 poses: alpha, ground anchor, pose variety, defeat silhouette')
for f in range(10):
    assert len({fs[f].getchannel('A').tobytes() for fs in frames})==12,(f,'species silhouettes')
print('PASS 120 living silhouettes: 12 distinct species per pose')
for r,name in ((4,'combat_forest_frog'),(8,'combat_crystal_slime')):
    for f in range(12):assert frames[r][f].tobytes()==source(name,f).resize((96,64),Image.Resampling.NEAREST).tobytes()
print('PASS 24 MIT-derived poses unchanged')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp));assert (Path(tmp)/'deep_monsters.png').read_bytes()==(ASSETS/'deep_monsters.png').read_bytes()
print('PASS deterministic atlas bytes')
java=(ROOT/'server/src/DeepRegions.java').read_text();species=re.findall(r'List.of\("([^"\n]+)","([^"\n]+)","([^"\n]+)","([^"\n]+)","([^"\n]+)"\)',java)
assert tuple(n for row in species for n in (row[0],row[1],row[3],row[4]))==NAMES
s=(ROOT/'client/main.gd').read_text();assert 'deep := map_id >= 16 and map_id <= 18' in s
assert 'if regional_monster_art_enabled and deep_monsters and deep and not profile.is_empty() and role >= 0 and role <= 3:' in s
assert 'return clampi(race,0,2)*4+clampi(role,0,3)' in s and 'Rect2(mob_frame*96,deep_row*64,96,64)' in s
assert 'elif regional_monster_art_enabled and regional_monsters:' in s
assert 'game.deep_monsters.get_size() == Vector2(1152,768)' in (ROOT/'client/tests/frontier_art_smoke.gd').read_text()
print('PASS static species mapping, legacy fallback and runtime test registration')
