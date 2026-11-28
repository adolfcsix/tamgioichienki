"""ART-10G2: local derivatives of bundled PixelFX / project VFX.
No new external assets, no gameplay inputs. Generate cell-locally, preserving anchors.
"""
from pathlib import Path
from math import sin, cos, tau
from PIL import Image, ImageDraw
ASSETS=Path(__file__).resolve().parents[1]/'client/assets'
SHOTS='advanced_signature_flight.png'; AURA='advanced_form_aura.png'; SLAM='advanced_boss_slam.png'
PALETTES=[((255,152,65),(255,232,165)),((105,224,144),(220,255,180)),((160,139,255),(221,245,255)),((207,166,113),(255,226,174)),((255,104,65),(255,211,126))]

def crop(im,x,y,w,h):return im.crop((x*w,y*h,(x+1)*w,(y+1)*h))
def border(im):
    w,h=im.size
    for b in [(0,0,w,1),(0,h-1,w,h),(0,0,1,h),(w-1,0,w,h)]:im.paste((0,0,0,0),b)
    return im

def leaf(d,x,y,s,mid,light):
    d.polygon([(x+s,y),(x,y-s//2),(x-s,y),(x,y+s//2)],fill=mid)
    d.line((x-s+1,y,x+s-1,y),fill=light)

def flight(race,fusion,i,projectile,bolt):
    im=Image.new('RGBA',(96,48));d=ImageDraw.Draw(im);mid,light=PALETTES[race]
    # Moving accents trail the trajectory anchor at (48,24); original cores retained.
    t=i/5
    if race==1:
        for k in range(3 if fusion else 2):
            x=12+k*11+i%3; y=24+round(10*sin(tau*(t+k/3)))
            leaf(d,x,y,8,(*mid,160),(*light,235))
        core=crop(projectile,i,1,40,32)
        im.alpha_composite(core,(28,8))
        if fusion:
            d=ImageDraw.Draw(im);d.arc((23,6,72,42),190,350,fill=(*light,210),width=2);d.arc((23,6,72,42),10,170,fill=(*mid,190),width=2)
    else:
        core=crop(bolt,min(14,i*3),2,128,32).resize((77,19),Image.Resampling.NEAREST)
        im.alpha_composite(core,(0,14)) # native tip x≈65; anchor is x=65
        for k in range(3 if fusion else 2):
            x=12+k*12+i%3;y=24+(-1 if k%2 else 1)*(11+i%2)
            d.polygon([(x-5,y),(x,y-4),(x+8,y),(x,y+4)],fill=(*mid,175),outline=(*light,230))
        if fusion:
            d.line([(4,24),(17,10),(43,10),(62,24),(43,38),(17,38),(4,24)],fill=(*mid,185),width=2)
    return border(im)

def aura_cell(source,r,i):
    im=crop(source,i,r,80,80);layer=Image.new('RGBA',(80,80));d=ImageDraw.Draw(layer)
    race=r%3;fusion=r>=3;mid,light=PALETTES[race]
    for k in range(4 if fusion else 2):
        a=tau*(i/12+k/(4 if fusion else 2));x=round(40+29*cos(a));y=round(47+22*sin(a))
        if race==0:
            d.line([(x-3,y+5),(x,y-4),(x+2,y)],fill=(*mid,150),width=2);d.point((x,y-4),fill=(*light,210))
        elif race==1:leaf(d,x,y,5,(*mid,150),(*light,200))
        else:d.polygon([(x,y-5),(x+4,y),(x,y+5),(x-4,y)],fill=(*mid,150),outline=(*light,200))
    # Original aura over decoration, so core is untouched and no extra draw.
    layer.alpha_composite(im);return layer

def slam_cell(wave,debris,r,i):
    im=crop(wave,i%6,i//6,192,80);im.alpha_composite(crop(debris,i%6,i//6,192,80))
    layer=Image.new('RGBA',(192,80));d=ImageDraw.Draw(layer);mid,light=PALETTES[r];t=i/11
    fade=round(220*(1-t));reach=20+round(64*min(1,i/5))
    for side in (-1,1):
        for k in range(3):
            x=96+side*round(reach*(k+1)/3);y=54-round(20*sin(tau*(.5*t+.08*k)))
            if r==0:
                d.line([(x-side*13,y+6),(x,y),(x+side*8,y-9)],fill=(*mid,fade),width=3);d.line([(x-side*9,y+5),(x,y),(x+side*5,y-7)],fill=(*light,fade),width=1)
            elif r==1:
                d.line([(x,56),(x-side*4,y),(x+side*6,y-9)],fill=(*mid,fade),width=3);leaf(d,x+side*5,y-7,5,(*mid,fade),(*light,fade))
            elif r==2:
                d.polygon([(x-5,56),(x-3,y),(x+2,y-12),(x+6,y),(x+5,56)],fill=(*mid,fade),outline=(*light,fade))
            elif r==3:
                d.polygon([(x-8,56),(x-5,y-4),(x+4,y-7),(x+8,56)],fill=(*mid,fade),outline=(*light,fade))
            else:
                d.line([(x-6,56),(x-3,y),(x+1,y-13),(x+5,y-5),(x+8,56)],fill=(*mid,fade),width=3);d.line([(x-3,55),(x+1,y-13)],fill=(*light,fade),width=1)
    im.alpha_composite(layer);return border(im)

def build(out):
    out=Path(out)
    p=Image.open(ASSETS/'skill_combat_projectiles.png').convert('RGBA');b=Image.open(ASSETS/'skill_native_laser_bolt.png').convert('RGBA')
    shot=Image.new('RGBA',(576,192))
    for r in range(4):
        for i in range(6):shot.paste(flight(1+r%2,r>=2,i,p,b),(i*96,r*48))
    shot.save(out/SHOTS)
    src=Image.open(ASSETS/'regional_form_aura.png').convert('RGBA');a=Image.new('RGBA',src.size)
    for r in range(6):
        for i in range(12):a.paste(aura_cell(src,r,i),(i*80,r*80))
    a.save(out/AURA)
    wave=Image.open(ASSETS/'boss_ground_slam.png').convert('RGBA');debris=Image.open(ASSETS/'boss_slam_debris.png').convert('RGBA');s=Image.new('RGBA',(1152,800))
    for r in range(5):
        for i in range(12):s.paste(slam_cell(wave,debris,r,i),((i%6)*192,(r*2+i//6)*80))
    s.save(out/SLAM)
if __name__=='__main__':build(ASSETS)
