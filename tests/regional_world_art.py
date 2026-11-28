"""ART-08C static contract, not Godot acceptance."""
from pathlib import Path
from PIL import Image
import hashlib,json,re,subprocess,sys
root=Path(__file__).resolve().parents[1]; a=root/'client/assets'
paths=[a/f'regional_mid{i}.png' for i in range(12)]
assert len({p.read_bytes() for p in paths})==12
for p in paths:
    with Image.open(p) as im:
        assert im.size==(320,180) and im.mode=='RGBA'
        alpha=im.getchannel('A'); assert alpha.getextrema()[0]==0 and 0<alpha.getextrema()[1]<=255
        assert alpha.getbbox()[3]<=139 and alpha.getbbox()[0]>0 and alpha.getbbox()[2]<320
        assert im.crop((0,0,1,180)).tobytes()==im.crop((319,0,320,180)).tobytes()
print('PASS 12 distinct map midground layers, alpha, bounds and repeat edges')
with Image.open(a/'regional_homes.png') as im:
    assert im.size==(192,56) and im.mode=='RGBA'
    cells=[im.crop((i*64,0,(i+1)*64,56)) for i in range(3)]
    assert all(c.getbbox()[3]==56 for c in cells)
    assert len({c.getchannel('A').tobytes() for c in cells})==3
    with Image.open(a/'homes.png') as old:
        assert all(c.tobytes()!=old.crop((i*64,0,(i+1)*64,56)).tobytes() for i,c in enumerate(cells))
print('PASS three distinct facade silhouettes, aligned original 56px foot anchors')
s=(root/'client/main.gd').read_text(); props=json.loads(re.search(r'const REGIONAL_PROPS = (\[.*?\n\])',s,re.S)[1].replace('],\n]',']\n]'))
assert len(props)==12 and len({str(p) for p in props})==12
for i,group in enumerate(props):
    assert 4<=len(group)<=5
    for x,slot,h in group:
        assert 150<=x<=1300 and 0<=slot<=2 and 28<=h<=100
        if i in (0,2,4,6,7,8):assert x>=350 # preserve garden and mentor/keeper
assert 'map_id >= 0 and map_id < world_master_far.size()' in s
assert 'draw_world_layer(world_master_mid[map_id],0.38)' in s
assert 'elif map_id >= 0 and map_id < REGIONAL_PROPS.size():' in s
assert 'draw_texture_rect_region(regional_homes,Rect2(8-camera_x,GROUND-72,82,72)' in s
assert 'draw_world_layer(world_master_far[map_id],0.22)' in s
print('PASS map-scoped props and layer wiring; new per-map layers')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={p.name:sha(p) for p in a.glob('*.png')}
subprocess.run([sys.executable,str(root/'scripts/regional_world_art.py')],check=True)
assert before=={p.name:sha(p) for p in a.glob('*.png')}
print('PASS deterministic regional asset generation and preservation of other assets')
