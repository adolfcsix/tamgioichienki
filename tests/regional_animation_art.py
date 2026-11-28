"""Offline atlas and integration checks; no Godot execution."""
from pathlib import Path
from PIL import Image
import numpy as np
import sys,tempfile
ROOT=Path(__file__).resolve().parents[1]; assets=ROOT/'client/assets'
sys.path.insert(0,str(ROOT/'scripts'))
from regional_animation_assets import build
for name,n,rows,minimum in [('regional_locomotion',16,9,14),('regional_motion',24,9,20),('regional_cast',15,6,12),('regional_finisher',17,3,11)]:
    h=Image.open(assets/(name+'.png'));g=Image.open(assets/(name+'_gear.png'))
    assert h.mode==g.mode=='RGBA' and h.size==(n*64,rows*64) and g.size==(n*64,rows*5*64)
    for r in range(rows):
        frames=[]
        for i in range(n):
            x=i*64;y=r*64;c=h.crop((x,y,x+64,y+64));a=np.array(c)[:,:,3]
            b=c.getbbox(); assert b and 0<b[0]<b[2]<64 and 0<b[1]<b[3]==60,(name,r,i,b)
            assert set(np.unique(a))=={0,255};frames.append(c.tobytes())
            masks=[]
            for slot in range(5):
                y=(r*5+slot)*64;o=g.crop((x,y,x+64,y+64));m=np.array(o)[:,:,3]
                assert np.all(m<=a) and (slot==4 or m.any()),(name,r,i,slot)
                masks.append(m>0)
            assert np.max(np.sum(masks[:4],axis=0))==1
        assert len(set(frames))>=minimum,(name,r,len(set(frames)))
    print(f'PASS {name}: {n*rows} body cells / {n*rows*5} gear cells; bounds, anchor, masks, pose diversity')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp))
    files=list(Path(tmp).glob('*.png'));assert len(files)==8
    for f in files: assert f.read_bytes()==(assets/f.name).read_bytes(),f.name
print('PASS eight atlases deterministically regenerated')
s=(ROOT/'client/main.gd').read_text();p=(ROOT/'client/project.godot').read_text()
assert 'regional_animation=true' in p and 'regional_hero and not native_player_enabled' in s
for name in ('regional_locomotion','regional_motion','regional_cast','regional_finisher'):
    for suffix in ('','_gear'): assert f'load("res://assets/{name}{suffix}.png")' in s
assert 'elif regional_animation_enabled and combo_frame < 0 and frame < 8:' in s
assert 'if not (native_player_enabled or regional_animation_enabled): return' in s
assert 'if int(p[6]) <= 0:' in s and 'finish_remaining = -1.0' in s
assert 'native_motion_poses.erase(actor)' in s and s.count('native_motion_poses.clear()')==2
assert 'hero_rect if regional_animation_enabled and not native_player_enabled' in s
print('PASS static integration: renderer precedence, motion cancellation, death priority, gear and ground anchor')
