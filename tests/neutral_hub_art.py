from pathlib import Path
from PIL import Image
import hashlib, subprocess, sys
root=Path(__file__).resolve().parents[1]; a=root/'client/assets'
mid=Image.open(a/'hub_mid.png'); city=Image.open(a/'hub_city.png'); tile=Image.open(a/'hub_terrain.png')
assert mid.size==(320,180) and mid.mode=='RGBA'
assert mid.getchannel('A').getbbox()[3]==140
assert mid.crop((0,0,1,180)).tobytes()==mid.crop((319,0,320,180)).tobytes()
print('PASS hub skyline bounds and repeat edges')
assert city.size==(720,180) and city.mode=='RGBA' and city.getchannel('A').getbbox()[3]==140
# No architectural overlap at portal and entry, open center at guide's feet.
for x in (20,60,360,690): assert city.getpixel((x,135))[3]==0
assert all(city.crop((x,70,x+55,140)).getchannel('A').getbbox() for x in (78,206,493,593))
assert tile.size==(64,32) and tile.getchannel('A').getextrema()==(255,255)
print('PASS city anchors, clear guide/portal/entry, four districts and terrain atlas')
s=(root/'client/main.gd').read_text()
for n in ('hub_city','hub_terrain'):assert f'load("res://assets/{n}.png")' in s
assert 'draw_world_layer(world_master_mid[map_id],0.38)\n\t\tif map_id == 15:' in s
assert 'draw_texture_rect(hub_city,Rect2(-camera_x,0,MAP_WIDTH,360),false)' in s
assert 'if map_id == 15: active_terrain = hub_terrain' in s
assert 'draw_specialist(720.0-camera_x,0,"Sứ giả Hòa Ước")' in s
assert 'elif map_id != 15:\n\t\tfor i in range(6)' in s
print('PASS map-scoped wiring, old guide and no fallback props in hub')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={p.name:sha(p) for p in a.glob('*.png')}
subprocess.run([sys.executable,str(root/'scripts/neutral_hub_art.py')],check=True)
assert before=={p.name:sha(p) for p in a.glob('*.png')}
print('PASS deterministic art generation and preservation of all other PNGs')
