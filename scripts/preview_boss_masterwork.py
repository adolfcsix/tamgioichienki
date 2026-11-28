from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
from boss_masterwork_assets import ASSETS,NAMES
im=Image.open(ASSETS/'boss_masterwork.png');out=Image.new('RGB',(1110,920),'#17232c');d=ImageDraw.Draw(out)
head=ImageFont.truetype('DejaVuSans.ttf',26);body=ImageFont.truetype('DejaVuSans.ttf',16);small=ImageFont.truetype('DejaVuSans.ttf',13)
d.text((22,15),'ART-10D / Boss Masterwork',font=head,fill='#ebd7b2');d.text((22,49),'Actual atlas cells • phases, wind-up, strike and defeat',font=body,fill='#afc1c9')
for j,label in enumerate(['Phase I','Phase II','Phase III','Wind-up III','Strike III','Defeat III']):d.text((247+j*141,83),label,font=small,fill='#afc1c9')
for k,n in enumerate(NAMES):
 y=110+k*157;d.rounded_rectangle((14,y,1095,y+146),radius=9,fill='#22323c',outline='#465763');d.text((26,y+12),n if k!=4 else 'Thạch Tâm Hộ Chủ',font=body,fill='#ebd7b2');d.text((26,y+37),['Hẻm Bão','Đầm Linh Mộc','Mỏ Tinh Uyên','Phó bản • Thường','Phó bản • Cuồng Nộ'][k],font=small,fill='#afc1c9')
 for j,(p,f) in enumerate([(0,0),(1,0),(2,0),(2,5),(2,6),(2,10)]):
  r=k*3+p;c=im.crop((f*128,r*96,(f+1)*128,(r+1)*96));x=238+j*141;out.paste(c,(x,y+32),c);d.line((x+4,y+126,x+124,y+126),fill='#53606b')
out.save(Path(sys.argv[1]))
