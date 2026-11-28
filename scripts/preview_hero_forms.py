"""Offline contact sheet. Uses exact shipped pixels; not an engine capture."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
A=root/'client/assets'
base=Path(sys.argv[1]);out=Path(sys.argv[2]);old=Image.open(base/'regional_heroes.png');new=Image.open(A/'regional_heroes.png');gear=Image.open(A/'regional_hero_equipment.png')
canvas=Image.new('RGB',(1160,720),'#14212c');d=ImageDraw.Draw(canvas)
font=ImageFont.truetype('DejaVuSans.ttf',16);small=ImageFont.truetype('DejaVuSans.ttf',13);title=ImageFont.truetype('DejaVuSans.ttf',26)
def txt(x,y,t,f=font,c='#e7e1d4'):d.text((x,y),t,font=f,fill=c)
def crop(im,f,r):return im.crop((f*64,r*64,(f+1)*64,(r+1)*64))
def sprite(im,f,r,x,y,equip=False):
    c=crop(im,f,r)
    if equip:
        for slot in range(5):c.alpha_composite(crop(gear,f,r*5+slot))
    c=c.resize((128,128),Image.Resampling.NEAREST);canvas.paste(c,(x,y),c)
txt(24,18,'ART-10A / Racial form refinement',title)
txt(24,55,'Actual 64 px atlas cells, 2x nearest-neighbor. Before / after from RC2 and ART-10A.',small,'#abbcc7')
for i,h in enumerate(['Normal','Awakened / RC2','Awakened / 10A','Fusion / RC2','Fusion / 10A','Equipped','Strike / fusion']):txt(105+i*148,89,h,small)
for race,name in enumerate(['Nhân','Lục','Tinh']):
    y=120+race*180;d.rounded_rectangle((18,y,1142,y+163),8,fill='#223340');txt(30,y+12,name)
    for i,(im,r,f,e) in enumerate([(new,race,0,False),(old,race+3,0,False),(new,race+3,0,False),(old,race+6,0,False),(new,race+6,0,False),(new,race+6,0,True),(new,race+6,9,False)]):
        x=86+i*148;sprite(im,f,r,x,y+12,e);d.line((x+12,y+132,x+116,y+132),fill='#607281')
txt(24,674,'Geometry and pose-dependent gear masks updated; gameplay and ground anchors unchanged.',small)
txt(24,696,'Offline asset review only • Godot runtime acceptance pending.',small,'#d9bd86')
canvas.save(out)
