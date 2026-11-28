"""Offline map art contact sheet, not a Godot screenshot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys,re,ast
root=Path(__file__).resolve().parents[1];a=root/'client/assets'
names=ast.literal_eval(re.search(r'^const MAP_NAMES = (\[.*\])$',(root/'client/main.gd').read_text(),re.M)[1]);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(font,26);label=ImageFont.truetype(font,17)
out=Image.new('RGB',(1340,914),'#19232b');d=ImageDraw.Draw(out);d.text((14,11),'ART-10F2  |  16 bản đồ · Bản xem tài nguyên',font=title,fill='white')
for i,name in enumerate(names[:16]):
    x=14+(i%4)*331;y=57+(i//4)*211
    d.text((x,y),f'{i:02d}  {name}',font=label,fill='#e6e7e8')
    im=Image.open(a/f'world_master_far{i}.png').convert('RGBA');im.alpha_composite(Image.open(a/f'world_master_mid{i}.png'))
    if i<15:im.alpha_composite(Image.open(a/f'world_master_near{i}.png'))
    else:im.alpha_composite(Image.open(a/'hub_city.png').crop((200,0,520,180)))
    r=(i//2 if i<6 else (i-6)%3)
    tile=Image.open(a/('hub_terrain.png' if i==15 else f'frontier_terrain{r}.png' if i>=12 else f'advanced_terrain{r}.png' if i>=9 else f'terrain{r}.png')).convert('RGBA')
    for tx in range(0,320,16):
        for ty in (140,156,172):
            xx=(tx//16%2)*64 if 12<=i<=14 else 0
            if ty!=140:xx+=32
            im.alpha_composite(tile.crop((xx,0,xx+32,32)).resize((16,16),Image.Resampling.NEAREST),(tx,ty))
    out.paste(im,(x,y+23))
out.save(sys.argv[1])
