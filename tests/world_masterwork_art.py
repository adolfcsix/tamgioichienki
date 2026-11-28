"""ART-10F2 offline gate, not a Godot render or performance test."""
from pathlib import Path
from PIL import Image
import tempfile,sys
root=Path(__file__).resolve().parents[1];a=root/'client/assets';sys.path.insert(0,str(root/'scripts'))
from world_masterwork import build
names=[f'world_master_{layer}{i}.png' for i in range(16) for layer in ('far','mid','near') if not (i==15 and layer=='near')]
assert len(names)==47 and len({(a/n).read_bytes() for n in names})==47
for n in names:
    im=Image.open(a/n);assert im.mode=='RGBA' and im.size==(320,180),n
    assert im.crop((0,0,1,180)).tobytes()==im.crop((319,0,320,180)).tobytes(),n
    alpha=im.getchannel('A');bounds=alpha.getbbox()
    if '_far' in n:assert alpha.getextrema()==(255,255),n
    else:
        assert alpha.getextrema()[0]==0 and alpha.getextrema()[1]>0,n
        assert bounds[1]>=20,n
        if '_mid' in n:assert bounds[3]<=140,n
with tempfile.TemporaryDirectory() as d:
    build(Path(d),a)
    assert all((a/n).read_bytes()==(Path(d)/n).read_bytes() for n in names)
s=(root/'client/main.gd').read_text();draw=s.split('func _draw() -> void:',1)[1]
for layer,factor in [('far','0.22'),('mid','0.38'),('near','0.55')]:
    assert f'load("res://assets/world_master_{layer}%d.png" % i)' in s
    assert f'draw_world_layer(world_master_{layer}[map_id],{factor})' in draw
assert 'for i in range(16):\n\t\tworld_master_far.append' in s
assert 'if i < 15:\n\t\t\tworld_master_near.append' in s
assert 'if map_id == 15:\n\t\t\tdraw_texture_rect(hub_city' in draw
assert 'var deep := map_id >= 16 and map_id <= 18' in draw
assert draw.index('draw_world_layer(world_master_near')<draw.index('EnvironmentFX.paint')<draw.index('var active_terrain: Texture2D')
assert 'var active_terrain: Texture2D = frontier_terrain[region_race] if frontier else terrain[theme_id]' in draw
assert 'for platform in state.get("platforms",[])' in draw and 'for block in state.get("solids",[])' in draw
print('PASS 47 map-specific layers, unique assets, seam, alpha, deterministic build, map routing 0–18 and unchanged static terrain contract')
