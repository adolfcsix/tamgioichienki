"""ART-08D: deterministic original pixel architecture + existing project facade derivatives."""
from pathlib import Path
from PIL import Image, ImageDraw
A=Path(__file__).resolve().parents[1]/'client/assets'

def build(out=A):
    # Distant towers: transparent edges for periodic parallax; low contrast behind actors.
    mid=Image.new('RGBA',(320,180)); d=ImageDraw.Draw(mid)
    for i,(x,w,h) in enumerate([(9,34,48),(49,30,76),(88,48,57),(141,38,90),(186,45,63),(239,28,80),(275,33,52)]):
        y=140-h; c=['#576d78','#506674','#607681'][i%3]
        d.rectangle((x,y+8,x+w,139),fill=c)
        d.polygon([(x-3,y+8),(x+w//2,y),(x+w+3,y+8)],fill='#485e6d')
        for wx in range(x+6,x+w-4,10):
            for wy in range(y+16,132,16): d.rectangle((wx,wy,wx+3,wy+6),fill='#748992')
    mid.save(out/'hub_mid.png')
    # 720px world-aligned panorama, drawn at 2x. Clear ground line at y=140.
    city=Image.new('RGBA',(720,180)); d=ImageDraw.Draw(city)
    stone='#78838a'; shade='#4d5d67'; light='#b4b6a8'; gold='#c6a46a'
    def masonry(x,y,w,h):
        d.rectangle((x,y,x+w,y+h),fill=stone,outline=shade)
        for yy in range(y+8,y+h,8):
            d.line((x+1,yy,x+w-1,yy),fill='#65747d')
            for xx in range(x+((yy//8)%2)*7+7,x+w,14):d.line((xx,yy-7,xx,yy),fill='#65747d')
    def window(x,y):
        d.rounded_rectangle((x,y,x+9,y+17),radius=4,fill='#344955',outline=light)
        d.line((x+4,y+4,x+4,y+15),fill='#a49876')
    def roof(x,y,w,c,highlight):
        d.polygon([(x-6,y+13),(x+w//2,y),(x+w+6,y+13),(x+w,y+19),(x,y+19)],fill=c,outline=shade)
        d.line((x-3,y+12,x+w//2,y+2,x+w+3,y+12),fill=highlight,width=2)
        for xx in range(x+5,x+w,9):d.line((xx,y+14,xx-2,y+18),fill=highlight)
    # Three pavilions use existing ART-08C facade roof silhouettes as decorative insets.
    src=Image.open(out/'regional_homes.png').convert('RGBA')
    for race,x,w,h in [(0,78,86,62),(1,206,76,72),(2,493,88,77)]:
        y=139-h; masonry(x,y,w,h)
        if race==0:
            for yy in range(y+4,137,6):
                d.rectangle((x+2,yy,x+w-2,yy+4),fill='#987e69')
                d.line((x+2,yy,x+w-2,yy),fill='#b6a087')
            for xx in (x+3,x+w//2-1,x+w-6):d.rectangle((xx,y+2,xx+3,137),fill='#655548')
            d.line((x+4,y+6,x+29,y+34),fill='#655548',width=3)
            d.line((x+w-5,y+6,x+w-30,y+34),fill='#655548',width=3)
        elif race==1:
            for xx in (x+3,x+w-6):
                d.line((xx,y+2,xx+3,y+23,xx-1,y+42,xx+2,138),fill='#426a56',width=3)
                for yy in range(y+7,136,11):
                    d.ellipse((xx-3,yy,xx+4,yy+5),fill='#709a74')
            d.rectangle((x+2,y+3,x+w-2,y+7),fill='#769981')
        else:
            for xx in (x+4,x+w-10):
                d.rectangle((xx,y+3,xx+5,137),fill='#a2afba')
                d.polygon([(xx+2,y+10),(xx+6,y+17),(xx+2,y+25),(xx-2,y+17)],fill='#8eb7c9',outline='#627f99')
        roof(x,y-18,w,['#87584c','#3b6759','#596982'][race],['#d4a074','#87b38a','#a8bed2'][race])
        for wx in (x+10,x+w-20):window(wx,y+15)
        d.rounded_rectangle((x+w//2-10,111,x+w//2+10,139),radius=7,fill='#354953',outline=light)
        inset=src.crop((race*64,0,(race+1)*64,25)).resize((32,13),Image.Resampling.NEAREST)
        city.alpha_composite(inset,(x+w//2-16,y-3))
        d.rectangle((x-3,137,x+w+3,139),fill=light)
    # Central open ceremonial arch: clear transparent opening behind the real guide.
    for x in (322,386):
        masonry(x,83,12,56);d.rectangle((x-3,80,x+15,84),fill=light);d.rectangle((x-3,135,x+15,139),fill=light)
        d.rectangle((x+3,91,x+8,119),fill=gold)
    d.arc((322,49,398,121),180,360,fill=shade,width=12)
    d.arc((322,49,398,121),180,360,fill=light,width=8)
    d.arc((327,54,393,116),180,360,fill=gold,width=2)
    d.polygon([(360,40),(368,49),(360,58),(352,49)],fill=gold,outline=shade)
    # Stall at east side, open front; banners and small planters distinguish plaza.
    x=593; masonry(x,105,53,34)
    d.rectangle((x+4,110,x+49,130),fill='#344955')
    for xx in range(x-4,x+57,8):d.rectangle((xx,97,min(xx+7,x+57),108),fill=('#b78865' if (xx-x+4)//8%2==0 else '#d7c5a2'))
    d.rectangle((x-4,108,x+57,111),fill=shade);d.rectangle((x,131,x+53,135),fill=light)
    for x,c in [(48,'#b78b58'),(183,'#668e72'),(425,'#8b91bb'),(658,'#b78b58')]:
        d.rectangle((x,96,x+2,139),fill=shade);d.polygon([(x+3,98),(x+16,98),(x+16,117),(x+9,112),(x+3,117)],fill=c)
        d.line((x+4,99,x+14,99),fill=gold)
    for x in (177,294,414,472,651):
        d.rectangle((x,132,x+13,139),fill='#7b7769',outline=shade)
        d.ellipse((x+1,122,x+12,134),fill='#4b775e');d.line((x+4,124,x+7,122,x+10,126),fill='#83a17a')
    city.save(out/'hub_city.png')
    # Ground atlas retains the existing 32px surface/body contract.
    tile=Image.new('RGBA',(64,32),'#56636a');d=ImageDraw.Draw(tile)
    d.rectangle((0,0,31,3),fill='#c4c0ac');d.rectangle((0,4,31,15),fill='#929b99');d.rectangle((0,16,31,31),fill='#78868a')
    d.line((0,15,31,15),fill='#4b5962');d.line((0,31,31,31),fill='#4b5962')
    for x in (0,16):d.line((x,4,x,14),fill='#596971')
    for x in (8,24):d.line((x,16,x,30),fill='#596971')
    for y in (7,15,23,31):
        d.line((32,y,63,y),fill='#43535c')
        for x in range(36+(y//8%2)*8,64,16):d.line((x,y-6,x,y),fill='#43535c')
    tile.save(out/'hub_terrain.png')
if __name__=='__main__':build()
