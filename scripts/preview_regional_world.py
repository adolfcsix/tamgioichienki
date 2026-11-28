"""Offline atlas composition; not Godot screenshots. Server geometry parsed read-only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,re,sys
root=Path(__file__).resolve().parents[1]; assets=root/'client/assets'
s=(root/'client/main.gd').read_text(); server=(root/'server/src/WorldTerrain.java').read_text()
props=json.loads(re.search(r'const REGIONAL_PROPS = (\[.*?\n\])',s,re.S)[1].replace('],\n]',']\n]'))
names=json.loads(re.search(r'const MAP_NAMES = (\[.*?\])',s)[1])
def geometry(name):
    section=re.search(r'\b'+name+r'\s*=\s*List.of\((.*?)\);',server,re.S)[1]
    return [[tuple(map(int,v.split(','))) for v in re.findall(r'new (?:Platform|Solid)\((.*?)\)',line)] for line in section.splitlines() if 'new ' in line]
p=geometry('MAPS');b=geometry('SOLIDS');ap=geometry('ADVANCED_PLATFORMS');ab=geometry('ADVANCED_SOLIDS')
assert (len(p),len(b),len(ap),len(ab))==(6,6,3,3)
def im(name):return Image.open(assets/f'{name}.png').convert('RGBA')
def compose(i):
    race=i//2 if i<6 else i-6 if i<9 else i-9
    advanced=i>=9; home=6<=i<=8; settlement=home or (i<6 and i%2==0)
    prefix='advanced_' if advanced else ''
    a=im(f'{prefix}bg{race}');a.alpha_composite(im(f'regional_mid{i}'));a.alpha_composite(im(f'{prefix}near{race}'));a=a.resize((640,360),Image.Resampling.NEAREST)
    t=im(f'{prefix}terrain{race}')
    def tile(left,right,top,bottom):
        for x in range(left,right,32):
            if x>=640:continue
            for y in range(top,bottom,32):
                w,h=min(32,right-x),min(32,bottom-y);off=0 if y==top else 32
                a.alpha_composite(t.crop((off,0,off+w,h)),(x,y))
    tile(0,640,280,360)
    if not home:
        for x1,x2,y in (ap[race] if advanced else p[i]):tile(x1,x2,y,y+18)
        for x1,x2,y1,y2 in (ab[race] if advanced else b[i]):tile(x1,x2,y1,y2)
    pr=im(f'{"decor" if settlement else "advanced_props" if advanced else "field"}{race}');cellw=48 if settlement else 64
    for x,slot,h in props[i]:
        w=round(h*cellw/48)
        if x-w/2>=640:continue
        a.alpha_composite(pr.crop((slot*cellw,0,(slot+1)*cellw,48)).resize((w,h),Image.Resampling.NEAREST),(round(x-w/2),280-h))
    if settlement:
        house=im('regional_homes').crop((race*64,0,(race+1)*64,56));a.alpha_composite(house.resize((82,72),Image.Resampling.NEAREST),(8,208))
        tree=im('recovery_trees').crop((48,0,96,56));a.alpha_composite(tree.resize((64,72),Image.Resampling.NEAREST),(88,208))
    return a.convert('RGB')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
large=ImageFont.truetype(font,25); small=ImageFont.truetype(font,17)
out=Image.new('RGB',(1316,1142),'#182128');d=ImageDraw.Draw(out)
d.text((12,12),'ART-08C / 12 regional identities — offline composition',font=large,fill='white')
order=[0,2,4,1,3,5,6,7,8,9,10,11]
for j,i in enumerate(order):
    x=12+j%3*436;y=55+j//3*270
    out.paste(compose(i).resize((424,239),Image.Resampling.NEAREST),(x,y))
    d.text((x+6,y+6),f'{i:02}  {names[i]}',font=small,fill='white',stroke_width=2,stroke_fill='#182128')
    d.text((x,y+242),'Làng' if i in (0,2,4) else 'Nhà riêng' if i in (6,7,8) else 'Vùng nâng cao' if i>=9 else 'Vùng luyện cấp',font=small,fill='#a8b8c7')
out.save(sys.argv[1])
