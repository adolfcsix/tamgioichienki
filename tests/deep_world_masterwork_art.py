"""Static asset and wiring gate; not Godot runtime acceptance."""
from pathlib import Path
from PIL import Image
import tempfile,sys
root=Path(__file__).resolve().parents[1];a=root/'client/assets';sys.path.insert(0,str(root/'scripts'))
from deep_world_masterwork import build
names=[f'deep_world_{layer}{r}.png' for r in range(3) for layer in ('far','mid','near')]
assert len({(a/n).read_bytes() for n in names})==9
for n in names:
    im=Image.open(a/n);assert im.mode=='RGBA' and im.size==(320,180)
    assert im.crop((0,0,1,180)).tobytes()==im.crop((319,0,320,180)).tobytes()
    alpha=im.getchannel('A')
    if '_far' in n:assert alpha.getextrema()==(255,255)
    else:
        assert alpha.getextrema()[0]==0 and alpha.getextrema()[1]>0
        assert alpha.getbbox()[1]>=40
        if '_mid' in n:assert alpha.getbbox()[3]<=140
with tempfile.TemporaryDirectory() as d:
    build(Path(d))
    assert all((a/n).read_bytes()==(Path(d)/n).read_bytes() for n in names)
s=(root/'client/main.gd').read_text();draw=s.split('func _draw() -> void:',1)[1]
for layer,factor in [('far','0.22'),('mid','0.38'),('near','0.55')]:
    assert f'load("res://assets/deep_world_{layer}%d.png" % i)' in s
    assert f'draw_world_layer(deep_world_{layer}[region_race],{factor})' in draw
assert 'var deep := map_id >= 16 and map_id <= 18' in draw
assert 'var region_race := map_id-16 if deep' in draw
assert draw.index('draw_world_layer(deep_world_near')<draw.index('EnvironmentFX.paint')<draw.index('var active_terrain: Texture2D')
assert 'var active_terrain: Texture2D = frontier_terrain[region_race] if frontier else terrain[theme_id]' in draw
assert 'for platform in state.get("platforms",[])' in draw and 'for block in state.get("solids",[])' in draw
print('PASS nine distinct periodic scenery textures, alpha bounds, deterministic generation, deep map routing, three parallax layers before authoritative terrain (static)')
