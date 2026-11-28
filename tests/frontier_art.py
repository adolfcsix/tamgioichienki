"""Offline asset and wiring contract; does not claim Godot rendering."""
from pathlib import Path
from PIL import Image
import hashlib, json, re, subprocess, sys
root=Path(__file__).resolve().parents[1]; assets=root/'client/assets'
paths=[assets/f'frontier_{layer}{r}.png' for r in range(3) for layer in ('far','mid')]
for p in paths:
    with Image.open(p) as im:
        assert im.mode=='RGBA' and im.size==(320,180)
        assert im.crop((0,0,1,180)).tobytes()==im.crop((319,0,320,180)).tobytes(),p
        if 'far' in p.name: assert im.getchannel('A').getextrema()==(255,255)
        else:
            assert im.getbbox() and im.getbbox()[3]<=139
            assert im.getchannel('A').getextrema()==(0,194)
assert len({p.read_bytes() for p in paths})==6
print('PASS six distinct frontier layers; dimensions, opacity and periodic boundaries')
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in assets.glob('*.png')}
subprocess.run([sys.executable,str(root/'scripts/frontier_world_art.py')],check=True)
assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in assets.glob('*.png')}
print('PASS deterministic frontier asset rebuild and unchanged existing PNGs')
s=(root/'client/main.gd').read_text(); props=json.loads(re.search(r'const FRONTIER_PROPS = (\[.*?\n\])',s,re.S)[1].replace('],\n]',']\n]'))
assert len(props)==3 and len({str(p) for p in props})==3
for group in props:
    assert len(group)==5
    for x,slot,h in group: assert 220<=x<=1280 and 0<=slot<=2 and 32<=h<=84
assert 'var frontier := (map_id >= 12 and map_id <= 14) or deep' in s
assert 'draw_world_layer(world_master_far[map_id],0.22)' in s and 'draw_world_layer(world_master_mid[map_id],0.38)' in s and 'draw_world_layer(world_master_near[map_id],0.55)' in s and 'draw_world_layer(deep_world_near[region_race],0.55)' in s
assert 'if px+pw/2.0 < 0.0 or px-pw/2.0 > 640.0: continue' in s
assert 'if logged and map_id == 13 and not private_home:' in s
assert 'draw_texture_rect_region(butterfly_atlas,Rect2(bx-22' in s
print('PASS three frontier-only layouts, culling and licensed forest fauna wiring (static)')
