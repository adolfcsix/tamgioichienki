"""Contact sheet using the exact packed runtime cells (not a Godot screenshot)."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json,sys
A=Path(__file__).resolve().parents[1]/'client/assets'
name='regional_hero_equipment'; meta=json.loads((A/'wearable_layout.json').read_text())[name];gear=Image.open(A/(name+'.png'));packed=Image.open(A/('wearable_'+name+'.png'));hero=Image.open(A/'regional_heroes.png')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fonts=[ImageFont.truetype(font,16),ImageFont.truetype(bold,22),ImageFont.truetype(font,12)]
w,h=948,765;sheet=Image.new('RGB',(w,h),'#171e2b');d=ImageDraw.Draw(sheet)
d.text((26,20),'WEARABLE EQUIPMENT  /  ART-10E2',font=fonts[1],fill='#f0e6d1');d.text((26,54),'Actual pose-aligned sprite layers  •  normal, awakened, fused',font=fonts[0],fill='#a6b7ca')
for j,label in enumerate(['Training','Martial','Racial','Racial • awakened','Racial • fused']):d.text((148+j*157,93),label,font=fonts[2],fill='#b5c9d9')
for race,title in enumerate(['NHAN / Human','LUC / Verdant','TINH / Astral']):
    y=123+race*205;d.text((22,y+10),title,font=fonts[2],fill='#e7d7b4')
    for j,(tier,form) in enumerate([(1,0),(2,0),(3,0),(3,1),(3,2)]):
        x=143+j*157;d.rounded_rectangle((x,y,x+145,y+190),radius=10,fill='#283444',outline='#425164')
        for k,f in enumerate([0,9]):
            row=race+form*3;im=hero.crop((f*64,row*64,(f+1)*64,(row+1)*64))
            for slot in range(5):
                iy=row*5+slot;entry=meta['cells'][iy*meta['cols']+f]
                if not entry:continue
                if tier==1:im.alpha_composite(gear.crop((f*64,iy*64,(f+1)*64,(iy+1)*64)))
                else:
                    x2,y2,x3,y3,w2,h2,ox,oy,ax,ay=entry;px,py=(x2,y2) if tier==2 else (x3,y3);im.alpha_composite(packed.crop((px,py,px+w2,py+h2)),(ox,oy))
                    if tier==3:im.putpixel((ax,ay),(255,225,160,255))
            sp=im.resize((112,112),Image.Resampling.NEAREST) if k==0 else im.resize((76,76),Image.Resampling.NEAREST)
            sheet.paste(sp,(x+(145-sp.width)//2,y+3+k*110),sp)
d.text((26,744),'Coverage and animation anchors preserved. All three finishes use existing equipment silhouettes.',font=fonts[2],fill='#a6b7ca')
sheet.save(sys.argv[1] if len(sys.argv)>1 else 'wearable-preview.png')
