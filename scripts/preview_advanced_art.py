"""Compose actual assets, not an engine screenshot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse
root=Path(__file__).resolve().parents[1]
a=root/'client/assets'
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=root/'advanced_art_preview.png');args=p.parse_args()
canvas=Image.new('RGB',(1056,780),'#17282d');d=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try: title=ImageFont.truetype(font,25); small=ImageFont.truetype(font,16)
except OSError: title=small=ImageFont.load_default()
d.text((24,18),'ADVANCED REGIONS / SOURCE ART',font=title,fill='#f4dfb7')
for i,name in enumerate(['HEM GIO / THACH DUC','RUNG LINH MOC / MOC VE','VUC TINH THACH / TINH GIAP']):
 y=68+i*231; scene=Image.open(a/f'advanced_bg{i}.png').convert('RGBA').resize((352,198),Image.Resampling.NEAREST)
 near=Image.open(a/f'advanced_near{i}.png').resize((352,198),Image.Resampling.NEAREST);scene.alpha_composite(near)
 tile=Image.open(a/f'advanced_terrain{i}.png').crop((0,0,32,32));props=Image.open(a/f'advanced_props{i}.png');mob=Image.open(a/f'advanced_mob{i}.png')
 for x in range(0,352,32):scene.alpha_composite(tile,(x,154));scene.alpha_composite(tile,(x,186))
 for f in range(3):scene.alpha_composite(props.crop((64*f,0,64*(f+1),48)),(18+f*123,106))
 scene.alpha_composite(mob.crop((0,0,48,32)).resize((72,48),Image.Resampling.NEAREST),(147,107))
 canvas.paste(scene.convert('RGB'),(24,y));d.text((400,y+2),name,font=small,fill='#f4dfb7')
 for f in range(12):
  c=mob.crop((48*f,0,48*(f+1),32)).resize((96,64),Image.Resampling.NEAREST);x=400+(f%6)*103;yy=y+32+(f//6)*78
  d.rounded_rectangle((x,yy,x+96,yy+64),radius=5,fill='#263c40');canvas.paste(c,(x,yy),c)
 d.line((24,y+212,1030,y+212),fill='#405555')
args.output.parent.mkdir(parents=True,exist_ok=True);canvas.save(args.output)
