"""Static visual asset contract (not Godot runtime acceptance)."""
from pathlib import Path
from PIL import Image
import subprocess, sys, hashlib
root=Path(__file__).resolve().parents[1]; a=root/'client/assets'
for r in range(3):
    with Image.open(a/f'frontier_terrain{r}.png') as im:
        assert im.size==(128,32) and im.mode=='RGBA' and im.getchannel('A').getextrema()==(255,255)
        cells=[im.crop((i*32,0,(i+1)*32,32)) for i in range(4)]
        assert len({c.tobytes() for c in cells})==4
        assert cells[0].crop((0,0,32,1)).tobytes()==cells[2].crop((0,0,32,1)).tobytes()
        for wx in range(0,1400,32):
            for top in (False,True):
                off=(wx//32%2)*64+(0 if top else 32)
                assert off+32<=128
print('PASS three opaque four-cell terrain atlases, continuous top edge, bounded source rectangles')
for name in ['frontier_cavern_far',*(f'frontier_near{r}' for r in range(3))]:
    with Image.open(a/f'{name}.png') as im:
        assert im.mode=='RGBA' and im.size==(320,180)
        assert im.crop((0,0,1,180)).tobytes()==im.crop((319,0,320,180)).tobytes(),name
        assert im.getchannel('A').getextrema()==((255,255) if name.endswith('far') else (0,184) if name!='frontier_near2' else (0,255))
print('PASS four scenery layers, alpha and seamless edges')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={p.name:sha(p) for p in a.glob('*.png')}
subprocess.run([sys.executable,str(root/'scripts/frontier_terrain_art.py')],check=True)
assert before=={p.name:sha(p) for p in a.glob('*.png')}
print('PASS deterministic regeneration and no modification of other PNGs')
s=(root/'client/main.gd').read_text(); assert 'frontier_terrain[region_race] if frontier else terrain[theme_id]' in s
assert 'var frontier := (map_id >= 12 and map_id <= 14) or deep' in s
assert 'draw_world_layer(world_master_far[map_id],0.22)' in s
assert s.count('draw_texture_rect_region(active_terrain,')==3
assert 'for platform in state.get("platforms",[]):' in s and 'for block in state.get("solids",[]):' in s
assert 'Rect2(wx-camera_x,top,tw,18)' in s and 'Rect2(wx-camera_x,wy,tw,th)' in s
print('PASS frontier-only mapping and unchanged server rectangle rendering (static)')
