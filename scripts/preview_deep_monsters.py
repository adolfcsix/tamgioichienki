"""Contact sheet of real atlas cells, not an in-engine screenshot."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
from deep_monster_art import NAMES,ASSETS
im=Image.open(ASSETS/'deep_monsters.png');out=Image.new('RGB',(1030,744),'#17282e');d=ImageDraw.Draw(out)
font=ImageFont.truetype('DejaVuSans.ttf',17);head=ImageFont.truetype('DejaVuSans.ttf',24);small=ImageFont.truetype('DejaVuSans.ttf',12)
d.text((24,12),'ART-10C / Deep region bestiary',font=head,fill='#e8d4a4');d.text((24,45),'Actual atlas frames • patrol / windup / strike / defeat',font=font,fill='#afc8bd')
for r,n in enumerate(NAMES):
    x=20+(r%4)*252;y=80+(r//4)*218
    d.rounded_rectangle((x,y,x+242,y+203),radius=8,fill='#243b40',outline='#4e696a');d.text((x+10,y+10),n,font=font,fill='#f0dfb4')
    for j,f in enumerate((0,5,6,10)):
        c=im.crop((f*96,r*64,(f+1)*96,(r+1)*64));xx=x+10+(j%2)*115;yy=y+37+(j//2)*79
        out.paste(c,(xx,yy),c);d.text((xx+8,yy+63),['Patrol','Windup','Strike','Defeat'][j],font=small,fill='#b3c5bd')
out.save(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'docs/evidence/art10c/preview.png')
