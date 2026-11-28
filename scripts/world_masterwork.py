"""ART-10F2: map-specific scenery, derived from project art and original pixel motifs.
No gameplay geometry; layers use existing 640x360 render space.
"""
from pathlib import Path
from PIL import Image, ImageDraw
from math import sin, pi
import random
from deep_world_masterwork import periodic_ridge, edge_equal, tree, crystal, mix
A=Path(__file__).resolve().parents[1]/'client/assets'
W,H=320,180
# Map IDs 0–15. Sky, horizon, light, distant ridge, middle, dark, near.
PROFILES=(
 ('#526b83','#dfc69e','#f5dfb1','#9ba6aa','#727c79','#4f6964','#405c53'), # Wind village
 ('#6d91a3','#c9d7af','#f3e6b4','#8da99b','#749681','#50775e','#426a4d'),
 ('#3b655e','#b8c99e','#dce0ae','#77978a','#537d69','#385c4a','#284c40'),
 ('#294e4d','#859f7c','#c7d5a0','#5a8373','#3f6c58','#294f43','#203d38'),
 ('#4c597a','#c4b7aa','#e9d1ad','#8d90a5','#676e88','#48556c','#3e495e'),
 ('#515772','#b0a6a4','#dfc7a2','#8989a2','#67647e','#494d69','#383f56'),
 ('#7d7b85','#e0bfa3','#ffe1af','#a1a0a0','#817e77','#5f7164','#49675b'),
 ('#4e776b','#d0d5a9','#f0e5b5','#91a892','#648d75','#486b56','#36574a'),
 ('#5c627e','#c7bfc7','#f0ddca','#9899b0','#777b97','#535c77','#434d68'),
 ('#405a73','#c3b6a1','#efdaa7','#788a99','#586e83','#394e65','#304558'),
 ('#2d5d54','#a7bc91','#d4e3ab','#6d9780','#477c65','#325b4e','#234738'),
 ('#343b64','#9896b5','#d4c9e8','#656d96','#4c527e','#333a60','#2a3153'),
 ('#3a4c68','#c0a48f','#f4cda2','#78869b','#536a80','#3e536c','#304356'),
 ('#284943','#91ad83','#d4d6a0','#5a816c','#3c6855','#2a4f42','#203e36'),
 ('#20233f','#797998','#bcb3e0','#4f5479','#3c4168','#2a3054','#252945'),
 ('#54677e','#e1cfb4','#f8e3be','#9ba6ad','#7d8995','#566875','#485a66'),
)
RACES=(0,0,1,1,2,2,0,1,2,0,1,2,0,1,2,0)
SETTLEMENTS={0,2,4,6,7,8,15}
HOMES={6,7,8}
def rgba(c,a=255):return tuple(bytes.fromhex(c[1:]))+(a,)
def ridge(d,b,a,p,c):periodic_ridge(d,b,a,p,c,step=8)
def build_far(i):
    top,horizon,light,mist,rock,dark,near=PROFILES[i];r=RACES[i];rng=random.Random(8100+i)
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):d.line((0,y,W-1,y),fill=mix(top,horizon,min(1,y/142)))
    if i==14:
        d.polygon([(0,0),(319,0),(319,36),(282,57),(254,30),(222,43),(189,26),(158,49),(117,22),(80,48),(43,24),(0,36)],fill=dark)
        for x in range(24,306,47):crystal(d,x,128,rng.randint(15,30),rng.randint(32,69),mist,rock,light)
    else:
        x=42+(i*53)%232;y=16+(i%4)*5;rad=12 if i in HOMES else 16
        d.ellipse((x-rad,y,x+rad,y+2*rad),fill=light)
        for j in range(6):
            cx=rng.randint(8,250);cy=rng.randint(19,69);w=rng.randint(18,57)
            d.polygon([(cx,cy),(cx+w//3,cy-3),(cx+w*2//3,cy-2),(cx+w,cy),(cx+w-4,cy+2),(cx+3,cy+2)],fill=mix(top,horizon,.54))
        ridge(d,101,10 if i in SETTLEMENTS else 22, i*.33,mist)
        if r==1:
            for cx in range(16,315,24):tree(d,cx,126,rng.randint(25,52),rock,mist,mix(mist,horizon,.45))
        elif r==2:
            for cx in range(18,300,55):
                h=rng.randint(22,49);d.polygon([(cx-17,122),(cx-5,122-h),(cx+10,122-h+7),(cx+24,122)],fill=rock)
                d.line((cx-5,122-h,cx+10,122-h+7,cx+18,121),fill=mist)
        else:
            for cx in range(22,300,70):
                h=rng.randint(22,48);d.polygon([(cx-24,127),(cx,127-h),(cx+13,127-h+13),(cx+37,127)],fill=rock)
                d.polygon([(cx,127-h),(cx+13,127-h+13),(cx+4,127)],fill=mist)
    ridge(d,135,6 if i in HOMES else 11,1+i*.43,dark)
    return edge_equal(im)
def pavilion(d,x,y,w,h,r,c,shade,light):
    top=y-h
    d.rectangle((x+5,top+16,x+w-5,y),fill=c,outline=shade)
    if r==0:
        d.polygon([(x,top+21),(x+w//2,top),(x+w,top+21),(x+w-4,top+25),(x+4,top+25)],fill=shade)
        d.line((x+3,top+20,x+w//2,top+3,x+w-3,top+20),fill=light,width=2)
        for xx in range(x+10,x+w-5,10):d.line((xx,top+27,xx,y),fill=shade,width=2)
    elif r==1:
        d.polygon([(x,top+22),(x+9,top+7),(x+w//3,top+10),(x+w//2,top),(x+w*3//4,top+7),(x+w,top+23),(x+w//2,top+17)],fill=shade)
        d.line((x+9,top+7,x+w//3,top+10,x+w//2,top,x+w*3//4,top+7),fill=light,width=2)
        d.line((x+9,top+26,x+4,y),fill=shade,width=3);d.line((x+w-9,top+26,x+w-4,y),fill=shade,width=3)
    else:
        d.rectangle((x,top+13,x+w,top+22),fill=shade);d.rectangle((x+7,top+7,x+w-7,top+13),fill=c)
        crystal(d,x+w//2,top+15,12,16,light,shade,light)
        d.line((x+3,top+14,x+w-3,top+14),fill=light)
    d.rectangle((x+w//2-6,y-18,x+w//2+6,y),fill=shade)
    for xx in (x+10,x+w-15):d.rectangle((xx,top+29,xx+5,top+37),fill=light)
def build_mid(i,src):
    _,_,light,mist,rock,dark,near=PROFILES[i];r=RACES[i];rng=random.Random(8200+i)
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
    if i in SETTLEMENTS:
        if i==15:
            for j,x in enumerate((12,73,132,199,266)):
                pavilion(d,x,138,42,54+j%3*15,j%3,rock,dark,mist)
        elif i in HOMES:
            for x in (40,226):tree(d,x,138,50 if r!=2 else 42,dark,rock,mist)
            pavilion(d,113,138,83,65,r,rock,dark,mist)
        else:
            for x,w,h in ((14,67,54),(118,85,73),(235,67,52)):
                pavilion(d,x,138,w,h,r,rock,dark,mist)
    elif i==1:
        for x,w,h in ((10,91,22),(101,110,30),(222,90,21)):
            d.polygon([(x,138),(x+12,138-h//2),(x+w//2,138-h),(x+w-12,138-h//2),(x+w,138)],fill=rock)
            d.line((x+12,138-h//2,x+w//2,138-h,x+w-12,138-h//2),fill=mist)
        for x in (22,136,274):tree(d,x,138,35,dark,rock,mist)
    elif r==1:
        for x in (28,94,169,248,291):tree(d,x,138,rng.randint(47,90),dark,rock,mist)
    elif r==2:
        for x in (28,98,170,240,290):crystal(d,x,138,rng.randint(18,36),rng.randint(34,83),rock,dark,mist)
    else:
        for x in (16,111,218):
            h=rng.randint(36,86);w=rng.randint(49,78)
            d.polygon([(x,138),(x+9,138-h+14),(x+w//3,138-h),(x+w-10,138-h+8),(x+w,138)],fill=dark)
            d.polygon([(x+w//3,138-h),(x+w-10,138-h+8),(x+w//2,138-h+19),(x+9,138-h+14)],fill=rock)
            for yy in range(138-h+25,130,12):d.line((x+12,yy,x+w-10,yy-4),fill=rock,width=2)
    # Preserve old silhouettes behind new structures. Opaque new forms prevent ghosting.
    name=f'regional_mid{i}.png' if i<12 else ('hub_mid.png' if i==15 else f'frontier_mid{r}.png')
    old=Image.open(src/name).convert('RGBA');old.putalpha(old.getchannel('A').point(lambda a:round(a*.30)))
    old.alpha_composite(im);old.putalpha(old.getchannel('A').point(lambda a:round(a*.89)))
    old.paste((0,0,0,0),(0,140,W,H))
    return edge_equal(old)
def build_near(i):
    _,_,light,mist,rock,dark,near=PROFILES[i];r=RACES[i];rng=random.Random(8300+i)
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);p=1.4+i*.21;ridge(d,137,3,p,near)
    for x in range(8,312,13):
        y=round(137+3*(.68*sin(2*pi*x/W+p)+.32*sin(6*pi*x/W+p*2)))+1
        if r==2:crystal(d,x,y+2,7,rng.randint(4,9),rock,dark,mist)
        else:
            for dx in (-3,2,5):d.line((x,y,x+dx,y-rng.randint(3,8)),fill=rock)
            if i in SETTLEMENTS and x%3==0:d.point((x+2,y-5),fill=light)
    return edge_equal(im)
def build(out=A,source=None):
    out=Path(out);src=Path(source) if source else out
    for i in range(16):
        build_far(i).save(out/f'world_master_far{i}.png')
        build_mid(i,src).save(out/f'world_master_mid{i}.png')
        if i!=15:build_near(i).save(out/f'world_master_near{i}.png')
if __name__=='__main__':build()
