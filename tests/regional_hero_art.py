"""Offline atlas checks. Does not execute Godot."""
from pathlib import Path
import tempfile,sys
from PIL import Image, ImageChops
import numpy as np
ROOT=Path(__file__).resolve().parents[1];assets=ROOT/'client/assets'
sys.path.insert(0,str(ROOT/'scripts'))
from regional_hero_art import build
from hero_rig_assets import render

def verify(body,gear,legacy,n,rows):
    h=Image.open(assets/body);g=Image.open(assets/gear);old=Image.open(assets/legacy)
    assert h.mode==g.mode=='RGBA' and h.size==(64*n,64*rows) and g.size==(64*n,64*rows*5)
    for row in range(rows):
        frames=[]
        for f in range(n):
            x=f*64;y=row*64;b=(x,y,x+64,y+64);c=h.crop(b);a=np.array(c)[:,:,3]
            assert c.tobytes()!=old.crop(b).tobytes(),(row,f)
            x0,y0,x1,y1=c.getbbox();assert 0<x0<x1<64 and 0<y0<y1==60,(row,f,c.getbbox())
            assert set(np.unique(a))=={0,255}
            frames.append(c.tobytes())
            masks=[]
            for slot in range(5):
                yy=(row*5+slot)*64;o=g.crop((x,yy,x+64,yy+64));m=np.array(o)[:,:,3]
                assert np.all(m<=a) and (slot==4 or m.any()),(row,f,slot)
                masks.append(m>0)
            assert np.max(np.sum(masks[:4],axis=0))==1
        assert len(set(frames))==n
    print(f'PASS {rows*n} body frames and {rows*n*5} gear cells; anchors, mask subsets, distinct frames and opaque pixel edges: {body}')
verify('regional_heroes.png','regional_hero_equipment.png','rig_heroes.png',18,9)
verify('regional_uppercut_hero.png','regional_uppercut_equipment.png','native_uppercut_hero.png',2,3)
# Default generator retained: compare every original base cell, not just source strings.
with Image.open(assets/'rig_heroes.png') as old,Image.open(assets/'rig_equipment.png') as gear:
    for row in range(9):
        for f in range(18):
            c,ls=render(row%3,row//3,f)
            x=f*64;y=row*64
            assert c.tobytes()==old.crop((x,y,x+64,y+64)).tobytes()
            for slot,l in enumerate(ls):
                y=(row*5+slot)*64
                assert l.tobytes()==gear.crop((x,y,x+64,y+64)).tobytes()
print('PASS original generator retains all 162 legacy body and 810 gear cells')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp))
    for file in Path(tmp).glob('*.png'):
        assert file.read_bytes()==(assets/file.name).read_bytes(),file.name
print('PASS deterministic regeneration of four new atlases')
s=(ROOT/'client/main.gd').read_text();p=(ROOT/'client/project.godot').read_text()
for new,old in [('regional_heroes','rig_heroes'),('regional_hero_equipment','rig_equipment'),('regional_uppercut_hero','native_uppercut_hero'),('regional_uppercut_equipment','native_uppercut_gear')]:
    assert f'load("res://assets/{new}.png" if regional_hero else "res://assets/{old}.png")' in s
assert 'regional_hero=true' in p and 'native_player=false' in p
print('PASS static paired atlas selection and legacy opt-out; native SVG experiment unchanged')
