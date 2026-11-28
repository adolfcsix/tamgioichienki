"""Contact sheet from actual mob atlases; never a runtime screenshot."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
canvas=Image.new('RGB',(1120,542),'#16282b');d=ImageDraw.Draw(canvas)
font=ImageFont.truetype('DejaVuSans.ttf',15);heading=ImageFont.truetype('DejaVuSans.ttf',26)
d.text((24,16),'COMBAT ART / Monster motion library',font=heading,fill='#f6e4b6')
d.text((24,52),'Original 48 x 32 pixel atlas cells • 3 regions • 12 poses each',font=font,fill='#b1c6bf')
for j,(label,count) in enumerate([('PATROL / CHASE',4),('WINDUP',2),('STRIKE',2),('HURT',2),('DEFEAT',2)]):
    start=[0,4,6,8,10][j];d.text((104+start*82,86),label,font=font,fill='#e2c583')
for r,name in enumerate(['Meadow','Moss forest','Stone valley']):
    y=125+r*124;d.text((18,y+32),name,font=font,fill='#e9d8b5');atlas=Image.open(root/'client/assets'/f'mob{r}.png').convert('RGBA')
    for f in range(12):
        x=104+f*82;d.rounded_rectangle((x,y,x+76,y+88),radius=4,fill='#223b3b',outline='#536b61')
        cell=atlas.crop((f*48,0,(f+1)*48,32)).resize((72,48),Image.Resampling.NEAREST)
        canvas.paste(cell,(x+2,y+17),cell);d.line((x+4,y+65,x+72,y+65),fill='#6b7f69');d.text((x+29,y+69),str(f+1),font=font,fill='#afc4b5')
d.text((24,510),'Asset contact sheet — not an in-engine screenshot.',font=font,fill='#b1c6bf')
canvas.save(sys.argv[1] if len(sys.argv)>1 else str(root/'docs/evidence/terrain2/art-preview.png'))
