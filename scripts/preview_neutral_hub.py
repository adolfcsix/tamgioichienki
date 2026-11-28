"""Offline composition of actual map 15 art; no actors, portals, HUD or runtime claims."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
A=Path(__file__).resolve().parents[1]/'client/assets'
def im(n):return Image.open(A/f'{n}.png').convert('RGBA')
def view(camera):
    a=Image.new('RGBA',(640,360))
    for name,factor in [('bg0',.22),('hub_mid',.38)]:
        layer=im(name).resize((640,360),Image.Resampling.NEAREST); off=int(camera*factor)%640
        for x in (-off,640-off):a.alpha_composite(layer,(x,0))
    a.alpha_composite(im('hub_city').resize((1440,360),Image.Resampling.NEAREST),(-camera,0))
    t=im('hub_terrain')
    for x in range(-(camera%32),640,32):
        for j in range(3):a.alpha_composite(t.crop((0 if j==0 else 32,0,32 if j==0 else 64,32)),(x,280+32*j))
    return a.convert('RGB')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
large=ImageFont.truetype(font,24); small=ImageFont.truetype(font,17)
out=Image.new('RGB',(1312,812),'#182128');d=ImageDraw.Draw(out)
d.text((12,12),'ART-08D / Thành Hòa Ước — offline asset composition',font=large,fill='white')
for i,(camera,label) in enumerate([(0,'Tây thành · kiến trúc gỗ và lá'),(400,'Quảng trường · cổng hòa ước'),(800,'Đông thành · kiến trúc đá và khu chợ')]):
    x=12+(i%2)*648;y=52+(i//2)*378
    out.paste(view(camera),(x,y));d.text((x+8,y+8),label,font=small,fill='white',stroke_width=2,stroke_fill='#182128')
d.text((670,470),'MAP 15 / ZONE 1',font=large,fill='#d8b77b');d.text((670,512),'Không thay đổi va chạm hoặc NPC.\nẢnh tĩnh, không phải ảnh chụp Godot.',font=small,fill='#d1dce3',spacing=10)
out.save(sys.argv[1])
