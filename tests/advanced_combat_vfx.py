"""Offline atlas integrity and static wiring; not a Godot runtime test."""
from pathlib import Path
import sys,tempfile
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from advanced_combat_vfx import ASSETS,SHOTS,AURA,SLAM,build,crop
shots,aura,slam=[Image.open(ASSETS/n) for n in (SHOTS,AURA,SLAM)]
assert [a.size for a in (shots,aura,slam)]==[(576,192),(960,480),(1152,800)]
assert all(a.mode=='RGBA' for a in (shots,aura,slam))
def alpha(im):return im.getchannel('A')
def bounded(im):
    b=alpha(im).getbbox();w,h=im.size
    assert b and 0<b[0]<b[2]<w and 0<b[1]<b[3]<h,b
for r in range(4):
    cells=[crop(shots,i,r,96,48) for i in range(6)]
    for c in cells:bounded(c)
    assert len({c.tobytes() for c in cells})==6
for i in range(6):assert len({alpha(crop(shots,i,r,96,48)).tobytes() for r in range(4)})==4
print('PASS 24 bounded flight cells, four distinct alpha silhouettes per frame')
source=Image.open(ASSETS/'regional_form_aura.png').convert('RGBA')
for r in range(6):
    cells=[crop(aura,i,r,80,80) for i in range(12)]
    assert len({c.tobytes() for c in cells})==12
    for i,c in enumerate(cells):
        old=crop(source,i,r,80,80)
        assert not ImageChops.subtract(alpha(old),alpha(c)).getbbox()
        assert c.tobytes()!=old.tobytes()
        assert all(x==y for x,y in zip(old.getdata(),c.getdata()) if x[3]==255)
print('PASS 72 aura cells; old alpha coverage and opaque pixels preserved')
for r in range(5):
    cells=[crop(slam,i%6,r*2+i//6,192,80) for i in range(12)]
    for c in cells:bounded(c)
    assert len({c.tobytes() for c in cells})==12
for i in range(11):assert len({alpha(crop(slam,i%6,r*2+i//6,192,80)).tobytes() for r in range(5)})==5
print('PASS 60 slam cells, five distinct silhouettes through 11 active accent frames')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp))
    for n in (SHOTS,AURA,SLAM):assert (Path(tmp)/n).read_bytes()==(ASSETS/n).read_bytes()
print('PASS three deterministic atlas files')
s=(ROOT/'client/main.gd').read_text();p=(ROOT/'client/project.godot').read_text()
assert 'advanced_combat_vfx=true' in p
assert all(f'{n} = null' in s for n in ('advanced_signature_flight','advanced_form_aura','advanced_boss_slam'))
assert 'if advanced_signature_flight != null and int(fx["skill"]) == 2 and int(fx["race"]) in [1,2]:' in s
assert 'int(fx["race"])-1+(2 if bool(fx.get("fusion_technique",false)) else 0)' in s
assert 'Rect2(mini(5,int(age/delay*6.0))*96,flight_row*48,96,48)' in s
assert 'advanced_form_aura if advanced_form_aura != null else regional_form_aura' in s
assert 'advanced_boss_slam != null and slam_row >= 0' in s and 'floori(float(slam_row)/3.0)' in s
assert 'Rect2(cell.position+Vector2(0,variant*160),cell.size)' in s
assert 'if boss_slam: draw_texture_rect_region(boss_slam,destination,cell)' in s and 'if boss_debris: draw_texture_rect_region(boss_debris,destination,cell)' in s
assert 'var delay := 0.16' in s and 'effects.size() < 48' in s and 'effects[i]["age"] > 0.85' in s
assert 'draw_circle(Vector2(sx,sy),radius' in s and 'var wave_frame := clampi(int(age/0.25*12.0),0,11)' in s
print('PASS static flight mapping, fallbacks, unchanged lifetime, Boss warning and recovery timing')
