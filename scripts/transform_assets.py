"""Original ascended hero palettes; reduced PixelFX MIT charge-up ring/streak equations.
See third_party/pixelfx/NOTICE.md. No upstream dummy, font or runtime.
"""
from math import cos,sin,pi
from PIL import Image,ImageDraw,ImageColor

BASE=[('#302e42','#be7845'),('#254f49','#754d83'),('#b8c6d8','#5374a1')]
ASC=[('#e8bc5c','#a14e36'),('#b0df94','#376e66'),('#e2c7ff','#67519c')]
AURA=[('#8a6135','#e0ab52','#fff0ad'),('#356e58','#7fd5a2','#dfffc8'),('#5f478f','#ad8ceb','#f6dcff')]

def tone(c,k):return tuple(min(255,round(v*k)) for v in ImageColor.getrgb(c))

def recolor(im,race):
    im=im.convert('RGBA');table={}
    for old,new,levels in zip(BASE[race],ASC[race],[(1,1.35,1.25),(1,1.35,.7,1.4)]):
        for k in levels:table[tone(old,k)]=tone(new,k)
    im.putdata([(*table.get(p[:3],p[:3]),p[3]) for p in im.getdata()]);return im

def build(out):
    for race in range(3):recolor(Image.open(out/f'hero{race}.png'),race).save(out/f'transform_hero{race}.png')
    recolor(Image.open(out/'combo_hero.png'),0).save(out/'transform_combo.png')
    atlas=Image.new('RGBA',(80*12,80*3))
    for race,colors in enumerate(AURA):
        for f in range(12):
            im=Image.new('RGBA',(80,80));d=ImageDraw.Draw(im);t=f/12
            # Charge-up's inward rings: contracting quadratic curve, bright leading edge.
            for k in range(2):
                q=(t+k*.5)%1;r=round(7+23*(1-q*q));cy=53-round(10*q)
                d.ellipse((40-r,cy-r//3,40+r,cy+r//3),outline=colors[1 if q<.7 else 2],width=1)
            # Inward spiral streaks, bounded to the cell; fixed phase offsets, no random jitter.
            for k in range(10):
                q=(t+k/10)%1;a=k*2*pi/10+q*.55;rad=32*(1-.75*q)
                x=40+cos(a)*rad;y=42+sin(a)*rad*.88
                x2=40+cos(a-.12)*(rad+3);y2=42+sin(a-.12)*(rad+3)*.88
                d.line((round(x2),round(y2),round(x),round(y)),fill=colors[0 if q<.35 else 1],width=1)
                d.point((round(x),round(y)),fill=colors[2])
            atlas.alpha_composite(im,(f*80,race*80))
    atlas.save(out/'pixelfx_transform_aura.png')
