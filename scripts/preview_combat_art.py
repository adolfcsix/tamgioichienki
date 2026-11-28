"""Build a contact sheet from actual game textures, not a gameplay screenshot."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]; a=root/'client/assets'
canvas=Image.new('RGB',(960,810),'#18272c'); d=ImageDraw.Draw(canvas)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
head=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
d.text((24,18),'COMBAT ART / ORIGINAL PIXEL ATLASES',font=head,fill='#f2d49e')
d.text((24,52),'Contact sheet • actual textures • nearest-neighbour scaling',font=font,fill='#b3c8c4')
hero=Image.open(a/'combo_hero.png');gear=Image.open(a/'combo_equipment.png')
for f in range(6):
 x=140+f*132; y=95
 d.rounded_rectangle((x,y,x+116,y+208),radius=6,fill='#263b3e')
 d.text((x+8,y+8),f'Hit {f//2+1} / {"A" if f%2==0 else "B"}',font=font,fill='#e5c793')
 cell=hero.crop((f*32,0,(f+1)*32,32));canvas.paste(cell.resize((80,80),Image.Resampling.NEAREST),(x+18,y+31),cell.resize((80,80),Image.Resampling.NEAREST))
 for slot in range(5):cell.alpha_composite(gear.crop((f*32,slot*32,(f+1)*32,(slot+1)*32)))
 im=cell.resize((80,80),Image.Resampling.NEAREST);canvas.paste(im,(x+18,y+115),im)
d.text((24,137),'Base pose',font=font,fill='#c0d3cc');d.text((24,225),'All gear',font=font,fill='#c0d3cc')
d.text((24,320),'COMBO IMPACTS',font=head,fill='#f2d49e'); hits=Image.open(a/'combo_impacts.png')
for r in range(3):
 d.text((24,372+r*70),f'Hit {r+1}',font=font,fill='#d4c7ac')
 for f in range(5):
  x=150+f*147;y=345+r*70;d.rounded_rectangle((x,y,x+130,y+65),radius=5,fill='#263b3e');c=hits.crop((48*f,48*r,48*(f+1),48*(r+1))).resize((64,64),Image.Resampling.NEAREST);canvas.paste(c,(x+33,y),c)
d.text((24,566),'DIRECTIONAL PROJECTILES',font=head,fill='#f2d49e'); shots=Image.open(a/'combat_projectiles.png')
for r,label in enumerate(['Standard Ki','Healing','Heavy']):
 d.text((24,616+r*62),label,font=font,fill='#d4c7ac')
 for f in range(6):
  x=150+f*130;y=596+r*62;d.rounded_rectangle((x,y,x+116,y+56),radius=5,fill='#263b3e');c=shots.crop((40*f,32*r,40*(f+1),32*(r+1))).resize((60,48),Image.Resampling.NEAREST);canvas.paste(c,(x+28,y+4),c)
canvas.save(sys.argv[1] if len(sys.argv)>1 else 'combat_art_preview.png')
