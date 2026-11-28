"""Static atlas review, not an in-engine screenshot."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
root=Path(__file__).resolve().parents[1];assets=root/'client/assets'
old=Image.open(assets/'rig_heroes.png');new=Image.open(assets/'regional_heroes.png');gear=Image.open(assets/'regional_hero_equipment.png');upper=Image.open(assets/'regional_uppercut_hero.png')
sheet=Image.new('RGB',(1090,708),'#17232e');d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('DejaVuSans.ttf',16);small=ImageFont.truetype('DejaVuSans.ttf',12);title=ImageFont.truetype('DejaVuSans.ttf',24)
def text(x,y,t,f=font,c='#e6dfcd'):d.text((x,y),t,font=f,fill=c)
def sprite(atlas,frame,row,x,y,scale=2,with_gear=False):
    a=atlas.crop((frame*64,row*64,(frame+1)*64,(row+1)*64));
    if with_gear:
        for slot in range(5):a.alpha_composite(gear.crop((frame*64,(row*5+slot)*64,(frame+1)*64,(row*5+slot+1)*64)))
    a=a.resize((64*scale,64*scale),Image.Resampling.NEAREST);sheet.paste(a,(x,y),a)
text(22,16,'ART-09A / Regional hero silhouettes',title);text(22,50,'Actual atlas pixels • original rig poses • 2x nearest-neighbor',small,'#a5b5bf')
headers=['Legacy','New / Normal','New / Ascended','New / Fusion','Equipped','Attack','Defeated']
for i,h in enumerate(headers):text(100+i*138,83,h,small)
for race,label in enumerate(['Nhân giới','Lục giới','Tinh giới']):
    y=110+race*168;d.rounded_rectangle((15,y,1075,y+151),8,fill='#233341');text(22,y+8,label,small)
    for i,(atlas,f,row,eq) in enumerate([(old,0,race,False),(new,0,race,False),(new,0,3+race,False),(new,0,6+race,False),(new,0,race,True),(upper,0,0,False) if race==0 else (new,9,race,False),(new,11,race,False)]):
        x=85+i*138;sprite(atlas,f,row,x,y+8,2,eq);d.line((x+10,y+128,x+118,y+128),fill='#637480')
text(22,630,'Same 64 × 64 cells, ground anchor y=60; equipment uses pose-specific masks.',small)
text(22,655,'Static review only. Godot runtime not yet accepted.',small,'#d9bd86')
sheet.save(Path(sys.argv[1]) if len(sys.argv)>1 else root/'regional_hero_preview.png')
