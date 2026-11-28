"""Offline asset contact sheet, not a gameplay screenshot."""
from pathlib import Path
from PIL import Image, ImageDraw
import sys
root=Path(__file__).resolve().parents[1]/'client/assets'
im=Image.new('RGB',(760,510),'#192e2e');d=ImageDraw.Draw(im)
d.text((20,18),'SPECIALIST NPCs  /  original asset atlas',fill='#f2d7a1')
a=Image.open(root/'specialists.png')
for i in range(4):
 c=a.crop((i*32,0,(i+1)*32,32)).resize((96,96),Image.Resampling.NEAREST); x=20+i*126
 d.rounded_rectangle((x,40,x+110,156),radius=8,fill='#30463d',outline='#77836b');im.paste(c,(x+7,45),c);d.text((x+6,140),('Trainer' if i<2 else 'Keeper')+' '+str(i%2+1),fill='#e8d7ae')
d.text((20,180),'EQUIPMENT LAYERS  /  base vs. five equipped slots',fill='#f2d7a1')
for race in range(3):
 hero=Image.open(root/f'hero{race}.png');gear=Image.open(root/f'equipment{race}.png')
 d.text((20,211+race*96),['Human','Verdant','Astral'][race],fill='#e8d7ae')
 for j,(frame,mask) in enumerate([(0,0),(0,31),(3,31),(7,31),(9,31),(11,31)]):
  sprite=hero.crop((frame*32,0,frame*32+32,32))
  for slot in range(5):
   if mask&(1<<slot):sprite.alpha_composite(gear.crop((frame*32,slot*32,frame*32+32,slot*32+32)))
  sprite=sprite.resize((80,80),Image.Resampling.NEAREST);x=100+j*105;y=202+race*96
  d.rounded_rectangle((x,y,x+90,y+85),radius=6,fill='#31463d');im.paste(sprite,(x+5,y+2),sprite)
for i,label in enumerate(['Base','Equipped','Walk','Flight','Strike','Down']):d.text((100+i*105,491),label,fill='#e8d7ae')
im.save(sys.argv[1] if len(sys.argv)>1 else 'equipment-preview.png')
