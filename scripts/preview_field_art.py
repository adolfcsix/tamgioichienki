"""Asset composition for the three new combat scenes; not a Godot screenshot."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]; assets=ROOT/'client/assets'
def load(name):return Image.open(assets/name).convert('RGBA')
def cell(name,w,h,index):return load(name).crop((w*index,0,w*(index+1),h))
def paste(canvas,im,xy,size=None):
    canvas.alpha_composite(im.resize(size,Image.Resampling.NEAREST) if size else im,xy)
canvas=Image.new('RGBA',(960,832),'#17292c');d=ImageDraw.Draw(canvas)
try:large=ImageFont.truetype('DejaVuSans.ttf',24);small=ImageFont.truetype('DejaVuSans.ttf',15)
except OSError:large=small=ImageFont.load_default()
d.text((24,18),'HANH TRINH CHIEN BINH / COMBAT FIELDS',font=large,fill='#f4e0ad')
d.text((24,53),'Original asset composition — not a Godot runtime screenshot',font=small,fill='#b2c5bc')
for i,title in enumerate(['WIND MEADOW','MOSS FOREST','STONE VALLEY']):
    y=90+i*240;d.text((24,y),title,font=small,fill='#ebc888')
    scene=Image.new('RGBA',(640,194));paste(scene,load(f'bg{i}.png'),(0,-88),(640,360));paste(scene,load(f'near{i}.png'),(0,-88),(640,360))
    for x in range(0,640,32):
        paste(scene,cell(f'terrain{i}.png',32,32,0),(x,154));paste(scene,cell(f'terrain{i}.png',32,32,1),(x,186))
    for x in range(352,512,32):paste(scene,cell(f'terrain{i}.png',32,32,0).crop((0,0,32,18)),(x,106))
    for f,x in enumerate([40,270,515]):paste(scene,cell(f'field{i}.png',64,48,f),(x,74),(106,80))
    paste(scene,cell(f'hero{i}.png',32,32,2),(205,106),(48,48));paste(scene,cell(f'mob{i}.png',48,32,1),(310,114),(60,40));paste(scene,cell(f'mob{i}.png',48,32,3),(558,114),(60,40))
    paste(canvas,scene,(24,y+25))
    for f in range(3):
        px=688+f%2*126;py=y+25+f//2*100
        d.rounded_rectangle((px,py,px+115,py+88),radius=5,fill='#213c3d',outline='#4f6359')
        paste(canvas,cell(f'field{i}.png',64,48,f),(px+4,py+3),(106,80))
canvas.convert('RGB').save(sys.argv[1] if len(sys.argv)>1 else str(ROOT/'docs/evidence/ai/art-preview.png'))
