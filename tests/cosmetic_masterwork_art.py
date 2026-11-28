"""Offline asset, layering and runtime wiring checks (not an engine test)."""
from pathlib import Path
import sys,json,tempfile,shutil
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'client/assets';sys.path.insert(0,str(ROOT/'scripts'))
from cosmetic_masterwork import PAIRS,build,accessory
meta=json.loads((A/'cosmetic_mantles.json').read_text());atlas=Image.open(A/'cosmetic_mantles.png');assert atlas.mode=='RGBA' and atlas.width<=1024 and atlas.height<=4096
count=visible=distinct=0;min_visible=4096
for gear,hero in PAIRS.items():
    g=Image.open(A/(gear+'.png'));h=Image.open(A/(hero+'.png'));cols=h.width//64;rows=h.height//64;layout=meta[hero];assert layout['cols']==cols and len(layout['cells'])==cols*rows
    for row in range(rows):
        for f in range(cols):
            chest=g.crop((f*64,(row*5+1)*64,(f+1)*64,(row*5+2)*64));body=h.crop((f*64,row*64,(f+1)*64,(row+1)*64));layers=[]
            for race,e in enumerate(layout['cells'][row*cols+f]):
                assert len(e)==6,(gear,row,f,race)
                x,y,w,hh,ox,oy=e;assert 0<x<x+w<atlas.width and 0<y<y+hh<atlas.height
                assert 2<=ox<ox+w<=62 and 0<=oy<oy+hh<=57
                im=Image.new('RGBA',(64,64));im.alpha_composite(atlas.crop((x,y,x+w,y+hh)),(ox,oy));assert im.tobytes()==accessory(chest,body,race).tobytes()
                # Attachment intersects the chest; the original body is rendered on top.
                assert ImageChops.multiply(im.getchannel('A'),chest.getchannel('A')).getbbox(),(gear,row,f,race,'attachment')
                combined=im.copy();combined.alpha_composite(body)
                assert not ImageChops.subtract(body.getchannel('A'),combined.getchannel('A')).getbbox()
                exposed=ImageChops.subtract(combined.getchannel('A'),body.getchannel('A'));pixels=4096-exposed.histogram()[0];min_visible=min(min_visible,pixels)
                if pixels:visible+=1
                layers.append(combined.getchannel('A').tobytes());count+=1
            if len(set(layers))==3:distinct+=1
assert count==4230 and visible>=4180 and distinct>=1390
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)
    for gear,hero in PAIRS.items():
        for n in (gear,hero):shutil.copy(A/(n+'.png'),dest)
    build(dest)
    for name in ('cosmetic_mantles.png','cosmetic_mantles.json'):assert (dest/name).read_bytes()==(A/name).read_bytes()
s=(ROOT/'client/main.gd').read_text();assert s.count('draw_equipment_mantle(')==8;assert s.count('draw_wearable_layer(')==8
assert 'if (mask & 2) == 0 or ((bits >> 8) & 3) != 3: return' in s
assert 'if equipment_glint and rank >= 6 and ms >= 0:' in s
assert 'load_equipment_cosmetics()' in s
lines=s.splitlines()
for i,line in enumerate(lines):
    if line.lstrip().startswith('draw_equipment_mantle('):
        # Exactly the same body, destination and frame are used for the accessory and body.
        assert line.strip().split(',mask,wearable_bits,int(p[2]))')[0].replace('draw_equipment_mantle(','draw_texture_rect_region(')+')'==lines[i+1].strip()
print(f'PASS {count} aligned accessory cells, {visible} visibly expand body silhouette, {distinct} poses with three distinct combined silhouettes, min exposed {min_visible} pixels; attachment, bounds, deterministic pack, seven render branches')
