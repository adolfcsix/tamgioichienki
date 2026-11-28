from pathlib import Path
import json,sys,tempfile,shutil
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'client/assets';sys.path.insert(0,str(ROOT/'scripts'))
from wearable_masterwork import NAMES,build
meta=json.loads((A/'wearable_layout.json').read_text());assert set(meta)==set(NAMES)
count=0;empty=0;distinct=0
for name in NAMES:
    src=Image.open(A/(name+'.png'));packed=Image.open(A/('wearable_'+name+'.png'));cols=meta[name]['cols'];cells=meta[name]['cells']
    assert len(cells)==cols*(src.height//64)
    for i,e in enumerate(cells):
        x=i%cols*64;y=i//cols*64;cell=src.crop((x,y,x+64,y+64));bbox=cell.getbbox()
        if not bbox:assert not e;empty+=1;continue
        x2,y2,x3,y3,w,h,ox,oy,ax,ay=e
        assert bbox==(ox,oy,ox+w,oy+h) and cell.getpixel((ax,ay))[3]>0
        cropped=cell.crop(bbox)
        variants=[packed.crop((xx,yy,xx+w,yy+h)) for xx,yy in [(x2,y2),(x3,y3)]]
        for v in variants:assert v.getchannel('A').tobytes()==cropped.getchannel('A').tobytes()
        if len({v.tobytes() for v in variants+[cropped]})==3:distinct+=1
        count+=1
    assert packed.width<=1024 and packed.height<=4096
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)
    for n in NAMES:shutil.copy(A/(n+'.png'),dest)
    build(dest)
    for p in dest.glob('wearable_*'):assert p.read_bytes()==(A/p.name).read_bytes(),p.name
s=(ROOT/'client/main.gd').read_text();assert s.count('draw_wearable_layer(')==8
assert 'var wearable_bits := int(p[11]) if p.size() > 11 else 0' in s
assert 'if code <= 1:' in s and 'if tier >= 2 and entry.size() == 10:' in s
assert 'load_wearable_assets()' in s
print(f'PASS {count} populated pose-slot cells, {empty} empty cells; {distinct} three-way distinct finishes; alpha coverage, anchor, deterministic pack and seven render branches')
