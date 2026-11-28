"""Offline comparison of current textures + terrain, not Godot screenshots."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys, re, json
root=Path(__file__).resolve().parents[1]; assets=root/'client/assets'
client=(root/'client/main.gd').read_text(); terrain=(root/'server/src/WorldTerrain.java').read_text()
props=json.loads(re.search(r'const FRONTIER_PROPS = (\[.*?\n\])',client,re.S)[1].replace('],\n]',']\n]'))
def geometry(kind):
    section=terrain.split('FRONTIER_'+kind+'=List.of(',1)[1].split(';',1)[0]
    return [[tuple(map(int,s.split(','))) for s in re.findall(r'new (?:Platform|Solid)\((.*?)\)',row)] for row in section.strip().splitlines()]
platforms=geometry('PLATFORMS'); solids=geometry('SOLIDS')
def img(name):return Image.open(assets/f'{name}.png').convert('RGBA')
def scene(r,new):
    a=img(f'frontier_far{r}' if new else f'advanced_bg{r}');
    if new:a.alpha_composite(img(f'frontier_mid{r}'))
    a.alpha_composite(img(f'advanced_near{r}'));a=a.resize((640,360),Image.Resampling.NEAREST)
    t=img(f'advanced_terrain{r}')
    def tile(left,right,top,bottom):
        for x in range(left,right,32):
            for y in range(top,bottom,32):
                tw,th=min(32,right-x),min(32,bottom-y);off=0 if y==top else 32
                a.alpha_composite(t.crop((off,0,off+tw,th)),(x,y))
    tile(0,640,280,360)
    for x1,x2,y in platforms[r]:tile(x1,x2,y,y+18)
    for x1,x2,y1,y2 in solids[r]:tile(x1,x2,y1,y2)
    pr=img(f'advanced_props{r}')
    for x,i,h in (props[r] if new else [(125+i*245,i%3,80 if i%2==0 else 64) for i in range(6)]):
        w=round(h*4/3)
        if x-w/2>=640:continue
        a.alpha_composite(pr.crop((64*i,0,64*(i+1),48)).resize((w,h),Image.Resampling.NEAREST),(round(x-w/2),280-h))
    if new and r==1:
        a.alpha_composite(img('pixelfx_butterfly').crop((0,0,128,88)).resize((44,30),Image.Resampling.NEAREST),(328,132))
    return a
out=Image.new('RGB',(1316,1196),'#182128');d=ImageDraw.Draw(out)
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try: large=ImageFont.truetype(f,24); small=ImageFont.truetype(f,17)
except OSError:large=small=ImageFont.load_default()
d.text((12,10),'ART-08A / Frontier scenery',font=large,fill='white')
d.text((12,43),'Previous',font=small,fill='#a8b8c7');d.text((664,43),'Candidate / three layers',font=small,fill='#a8b8c7')
for r,name in enumerate(('Cao Nguyên Gió','Rừng Cổ Mộc','Hang Tinh Thạch')):
    y=69+r*373
    for new,x in [(False,12),(True,664)]:out.paste(scene(r,new).convert('RGB'),(x,y))
    d.text((20,y+8),name,font=small,fill='white',stroke_width=2,stroke_fill='#182128')
    d.text((672,y+8),name,font=small,fill='white',stroke_width=2,stroke_fill='#182128')
path=Path(sys.argv[1]) if len(sys.argv)>1 else root/'frontier_art_preview.png';out.save(path)
