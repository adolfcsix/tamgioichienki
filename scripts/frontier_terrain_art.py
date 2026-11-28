"""Original terrain derivatives: reuse advanced palette, cliff and crystal props.
Fixed pixel grid; no external downloads or authoritative geometry.
"""
from pathlib import Path
from PIL import Image, ImageDraw
from advanced_assets import PALETTES
from frontier_world_art import grade
import random, math


def terrain(r):
    _,_,far,near,light,soil,glow=PALETTES[r]
    rng=random.Random(8800+r)
    atlas=Image.new('RGBA',(128,32))
    for variant in range(2):
        for top in (True,False):
            im=Image.new('RGBA',(32,32),soil); d=ImageDraw.Draw(im)
            # Layered angular strata, roots or mineral veins. Top is always y=0.
            for y in (9,20,30):
                points=[(0,y),(7,y-3),(15,y+1),(23,y-2),(31,y)]
                d.line(points,fill=near,width=2)
                d.line([(x,min(31,z+2)) for x,z in points],fill=far,width=1)
            for _ in range(17):
                x,y=rng.randrange(2,30),rng.randrange(6,31)
                d.line((x,y,min(x+2,31),y),fill=far if _%3 else light)
            if r==1:
                for x in (6+variant*3,23-variant*2):
                    d.line([(x,4),(x-3,12),(x+2,19),(x-2,30)],fill=near,width=3)
                    d.line([(x+1,5),(x-2,12),(x+3,19)],fill=light)
            elif r==2:
                for x,y in ((8+variant*2,12),(23,25)):
                    d.polygon([(x-4,y),(x,y-5),(x+4,y),(x+1,y+4)],fill=far)
                    d.line((x,y-4,x-2,y),fill=glow)
            else:
                d.line([(3,5),(12,12),(9,21),(20,29)],fill=near,width=2)
            if top:
                d.rectangle((0,0,31,3),fill=near)
                d.line((0,0,31,0),fill=light,width=1)
                for x in range(2,31,5):
                    h=rng.randrange(2,7)
                    d.polygon([(x,3),(x+2,3+h),(x+4,3)],fill=near)
                    d.point((x,1),fill=glow if r==2 else light)
            atlas.paste(im,(variant*64+(0 if top else 32),0))
    return atlas


def cavern(out):
    rng=random.Random(8814)
    im=Image.new('RGBA',(320,180));d=ImageDraw.Draw(im)
    for y in range(180):
        k=math.sin(y/180*math.pi)
        d.line((0,y,319,y),fill=(round(22+17*k),round(24+20*k),round(43+33*k),255))
    # Repeating distant rock buttresses, no sky or sun.
    for x in (28,97,176,249):
        w=rng.randrange(25,39); h=rng.randrange(64,101)
        d.polygon([(x-w,0),(x+w,0),(x+w//2,48),(x+5,h),(x-8,h+7),(x-w//2,47)],fill='#292943')
        d.line([(x-w//2,0),(x-7,48),(x-8,h+7)],fill='#42405b',width=2)
        d.polygon([(x-20,180),(x-10,142),(x+8,120),(x+24,180)],fill='#34334f')
    for x in range(8,315,13):
        y=rng.randrange(60,125); d.point((x,y),fill='#5b6284')
    # Continuous rock roof, bounded to far-background depth.
    pts=[(x,25+round(8*math.cos(x/320*math.tau*4)+5*math.sin(x/320*math.tau*7))) for x in range(0,321,8)]
    d.polygon([(0,0),(320,0),*reversed(pts)],fill='#171b30')
    d.line(pts,fill='#4d4a69',width=2)
    im.paste(im.crop((0,0,1,180)),(319,0))
    return im


def near(r,out):
    _,_,far,shadow,light,soil,glow=PALETTES[r]
    rng=random.Random(8912+r);im=Image.new('RGBA',(320,180));d=ImageDraw.Draw(im)
    # Recompose existing project silhouettes rather than inventing more actors.
    src=Image.open(out/f'advanced_props{r}.png').convert('RGBA')
    for x in (16,86,156,226,294):
        slot=2 if r==1 else 0
        cell=src.crop((slot*64,0,(slot+1)*64,48))
        h=rng.randrange(23,42); w=min(32,round(h*4/3))
        cell=grade(cell.resize((w,h),Image.Resampling.NEAREST),(.70,.76,.85))
        cell.putalpha(cell.getchannel('A').point(lambda a: round(a*.72)))
        im.alpha_composite(cell,(min(x,318-w),140-h))
    if r==2:
        for x,w,h in ((19,15,40),(71,21,58),(142,12,32),(205,19,50),(284,17,43)):
            d.polygon([(x-w,0),(x+w,0),(x+4,h-9),(x,h),(x-5,h-10)],fill='#25273e')
            d.line([(x-w+4,0),(x-4,h-10),(x,h)],fill='#555473',width=2)
    return im


def build(out):
    for r in range(3):
        terrain(r).save(out/f'frontier_terrain{r}.png')
        near(r,out).save(out/f'frontier_near{r}.png')
    cavern(out).save(out/'frontier_cavern_far.png')

if __name__=='__main__':
    build(Path(__file__).resolve().parents[1]/'client/assets')
