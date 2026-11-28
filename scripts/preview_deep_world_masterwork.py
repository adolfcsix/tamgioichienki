"""Offline scenery composition only; not a screenshot of gameplay."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
A=Path(__file__).resolve().parents[1]/'client/assets'
out=Image.new('RGB',(1000,966),'#19232b');d=ImageDraw.Draw(out)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(font,24);small=ImageFont.truetype(font,17)
d.text((20,14),'ART-10F  |  Cảnh quan vùng chuyên sâu',font=f,fill='white')
d.text((20,53),'Trước',font=small,fill='#aabdc9');d.text((510,53),'Sau',font=small,fill='#aabdc9')
for r,name in enumerate(['Hẻm Bão','Đầm Linh Mộc','Mỏ Tinh Uyên']):
 y=83+r*291;d.text((20,y),name,font=small,fill='white')
 for old in (True,False):
  if old:
   names=['frontier_cavern_far' if r==2 else f'frontier_far{r}',f'frontier_mid{r}',f'frontier_near{r}']
  else:names=[f'deep_world_{x}{r}' for x in ('far','mid','near')]
  im=Image.open(A/(names[0]+'.png')).convert('RGBA')
  for n in names[1:]:im.alpha_composite(Image.open(A/(n+'.png')).convert('RGBA'))
  im=im.resize((480,270),Image.Resampling.NEAREST)
  tile=Image.open(A/f'frontier_terrain{r}.png').convert('RGBA')
  for x in range(0,480,24):
   for ty in (210,234,258):
    xx=(x//24%2)*64+(0 if ty==210 else 32);im.alpha_composite(tile.crop((xx,0,xx+32,32)).resize((24,24),Image.Resampling.NEAREST),(x,ty))
  out.paste(im.resize((470,264),Image.Resampling.NEAREST),(20 if old else 510,y+24))
out.save(sys.argv[1])
