"""Asset and source checks only. Run the Godot gate separately."""
from pathlib import Path
import sys,tempfile
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from regional_monster_art import SOURCES,ASSETS,cell,build
mob=Image.open(ASSETS/'regional_monsters.png');boss=Image.open(ASSETS/'regional_boss.png')
assert mob.mode==boss.mode=='RGBA' and mob.size==(1152,1344) and boss.size==(1536,192)
for im,w,h,rows,anchor in [(mob,96,64,21,62),(boss,128,96,2,94)]:
    for r in range(rows):
        frames=[im.crop((w*f,h*r,w*(f+1),h*(r+1))) for f in range(12)]
        assert all(c.getbbox() and c.getbbox()[3]==anchor for c in frames)
        assert len(set(c.tobytes() for c in frames))>=6
        assert all(set(c.getchannel('A').tobytes())=={0,255} for c in frames)
print('PASS 252 monster and 24 boss cells; pose variation, alpha and ground anchor')
for r in range(21):
    src=Image.open(ASSETS/(SOURCES[r if r<9 else (6+(r-9)//4 if (r-9)%4==3 else 3+(r-9)//4)]+'.png'))
    for f in range(12):
        a=cell(src,f,48,32).getchannel('A');b=mob.crop((96*f,64*r,96*(f+1),64*(r+1))).getchannel('A')
        assert not ImageChops.subtract(a,b).getbbox()
        if r<9 or f>=10:assert a.tobytes()==b.tobytes()
print('PASS original body pixels preserved; base/death silhouettes unchanged')
for race in range(3):
    for f in range(10):
        silhouettes=[mob.crop((f*96,(9+race*4+role)*64,(f+1)*96,(10+race*4+role)*64)).getchannel('A').tobytes() for role in range(4)]
        assert len(set(silhouettes))>=3,(race,f)
print('PASS frontier role silhouettes differentiated')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp))
    for name in ('regional_monsters.png','regional_boss.png'):assert (Path(tmp)/name).read_bytes()==(ASSETS/name).read_bytes()
print('PASS deterministic regeneration of two new atlases')
s=(ROOT/'client/main.gd').read_text();p=(ROOT/'client/project.godot').read_text()
for n in ('regional_monsters','regional_boss'):assert f'load("res://assets/{n}.png")' in s
assert 'regional_monster_art=true' in p and 'Rect2(mob_frame*96,row*64,96,64)' in s and 'Rect2(mob_frame*128,96 if phase >= 2 else 0,128,96)' in s
assert 'return 9+clampi(race,0,2)*4+(3 if elite else clampi(role,0,2))' in s
assert 'if pose == 5: continue' in s and 'if area_stage == 1:' in s
print('PASS static atlas selection and legacy fallback; existing pose and warning contract retained')
