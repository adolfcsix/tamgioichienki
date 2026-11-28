"""Compose the original atlas cells (not a Godot gameplay screenshot)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse
root=Path(__file__).resolve().parents[1];assets=root/'client/assets'
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
canvas=Image.new('RGB',(1100,780),'#17282d');d=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try: title=ImageFont.truetype(font,28); small=ImageFont.truetype(font,17); tiny=ImageFont.truetype(font,13)
except OSError:title=small=tiny=ImageFont.load_default()
d.text((24,17),'ELITE / ORIGINAL SOURCE ATLAS',font=title,fill='#f4dfb7')
d.text((24,52),'Normal vs elite · 12 poses per region · nearest-neighbor scale',font=small,fill='#aebeb3')
labels=['Idle A','Idle B','Stride A','Stride B','Windup A','Windup B','Strike A','Strike B','Hit A','Hit B','Fall A','Fall B']
for r,name in enumerate(['THACH DUC / CLIFF WYVERN','MOC VE / ANCIENT GUARDIAN','TINH GIAP / CRYSTAL SHELL']):
 y=88+r*225;d.text((24,y),name,font=small,fill='#f4dfb7')
 normal=Image.open(assets/f'advanced_mob{r}.png');elite=Image.open(assets/f'elite_mob{r}.png')
 for i,(a,txt) in enumerate([(normal,'Normal'),(elite,'Elite')]):
  x=24+i*150;d.rounded_rectangle((x,y+30,x+144,y+146),radius=5,fill='#2b3d40');c=a.crop((0,0,48,32)).resize((144,96),Image.Resampling.NEAREST);canvas.paste(c,(x,y+38),c);d.text((x+5,y+152),txt,font=tiny,fill='#d8d5bc')
 for f in range(12):
  x=343+(f%6)*123;yy=y+28+(f//6)*91;d.rounded_rectangle((x,yy,x+112,yy+68),radius=4,fill='#293c40');c=elite.crop((48*f,0,48*(f+1),32)).resize((96,64),Image.Resampling.NEAREST);canvas.paste(c,(x+8,yy+2),c);d.text((x+4,yy+69),labels[f],font=tiny,fill='#b8c8b8')
 d.line((24,y+215,1075,y+215),fill='#405555')
args.output.parent.mkdir(parents=True,exist_ok=True);canvas.save(args.output)
