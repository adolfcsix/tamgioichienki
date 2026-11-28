"""Contact sheet composited from the real PNG assets. Not an engine screenshot."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'client/assets'
def load(name):return Image.open(A/name).convert('RGBA')
def cell(name,w,h,index):return load(name).crop((w*index,0,w*(index+1),h))
def paste(canvas,im,xy,size=None):
    if size:im=im.resize(size,Image.Resampling.NEAREST)
    canvas.alpha_composite(im,xy)
canvas=Image.new('RGBA',(960,920),'#17292c');d=ImageDraw.Draw(canvas)
try:font=ImageFont.truetype('DejaVuSans.ttf',20);small=ImageFont.truetype('DejaVuSans.ttf',14)
except OSError:font=small=ImageFont.load_default()
d.text((24,18),'HANH TRINH CHIEN BINH  /  WORLD ART',font=font,fill='#f3d697')
d.text((24,48),'Asset composition only • not a Godot screenshot',font=small,fill='#b7c8b8')
for i,name in enumerate(['WIND REALM','MOSS REALM','STONE REALM']):
    y=83+i*268;d.text((25,y),name,font=small,fill='#e9c88a')
    scene=Image.new('RGBA',(640,210));paste(scene,load(f'bg{i}.png'),(0,-70),(640,360));paste(scene,load(f'near{i}.png'),(0,-70),(640,360))
    for x in range(0,640,32):
        paste(scene,cell(f'terrain{i}.png',32,32,0),(x,150));paste(scene,cell(f'terrain{i}.png',32,32,1),(x,182))
    for x in range(340,500,32):paste(scene,cell(f'terrain{i}.png',32,32,0).crop((0,0,32,18)),(x,102))
    for f,x in enumerate([30,250,540]):paste(scene,cell(f'decor{i}.png',48,48,f),(x,70),(80,80))
    paste(scene,cell(f'hero{i}.png',32,32,0),(152,102),(48,48));paste(scene,cell('mentor.png',32,32,0),(205,102),(48,48));paste(scene,cell(f'mob{i}.png',48,32,0),(410,110),(60,40));paste(scene,cell('gate.png',32,36,0),(578,78),(64,72))
    paste(canvas,scene,(24,y+28))
    for f in range(12):
        px=690+f%4*63;py=y+28+f//4*64
        d.rounded_rectangle((px,py,px+56,py+56),radius=4,fill='#213a3a',outline='#49615a')
        paste(canvas,cell(f'hero{i}.png',32,32,f),(px+4,py+4),(48,48))
        d.text((px+3,py+44),str(f),font=small,fill='#f3d697')
canvas.convert('RGB').save(sys.argv[1] if len(sys.argv)>1 else str(ROOT/'docs/evidence/world/art-preview.png'))
