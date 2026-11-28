"""ART-10G3: derivatives of existing licensed uppercut and form release.
Phase accents are local pixel geometry. No gameplay or timeline changes.
"""
from pathlib import Path
from math import sin, cos, tau
from PIL import Image, ImageDraw
from advanced_combat_vfx import ASSETS, PALETTES, crop, border
FINISH='cinematic_finisher.png'; RELEASE='cinematic_form_release.png'; PHASE='cinematic_boss_phase.png'

def accents(size, center, race, i, count, intense=False):
    im=Image.new('RGBA',size); d=ImageDraw.Draw(im); mid,light=PALETTES[race]
    t=i/(count-1); fade=round(210*(1-t)**1.3); radius=12+round(25*t); cx,cy=center
    n=8 if intense else 5
    for k in range(n):
        a=tau*k/n+t*.38; x=round(cx+radius*cos(a)); y=round(cy+radius*sin(a)); u=cos(a); v=sin(a)
        if race == 0:
            d.line([(x-round(5*u),y-round(5*v)),(x,y),(x+round(9*u),y+round(9*v))],fill=(*mid,fade),width=3)
            d.line((x,y,x+round(7*u),y+round(7*v)),fill=(*light,fade),width=1)
        elif race==4:
            d.line([(x-5,y+4),(x-2,y-3),(x+2,y+1),(x+4,y-7)],fill=(*mid,fade),width=3)
            d.point((x+4,y-7),fill=(*light,fade))
        elif race==1:
            d.polygon([(x-5,y),(x,y-3),(x+5,y),(x,y+3)],fill=(*mid,fade));d.line((x-4,y,x+4,y),fill=(*light,fade))
        elif race==2:
            d.polygon([(x,y-5),(x+4,y),(x,y+5),(x-4,y)],fill=(*mid,fade),outline=(*light,fade))
        else:
            d.polygon([(x-4,y+2),(x-3,y-3),(x+3,y-4),(x+5,y+2),(x,y+4)],fill=(*mid,fade),outline=(*light,fade))
    return border(im)

def build(out):
    out=Path(out)
    src=Image.open(ASSETS/'skill_native_uppercut.png').convert('RGBA'); finish=Image.new('RGBA',(132*15,128))
    for i in range(15):
        im=accents((132,128),(62,57),0,i,15,True);im.alpha_composite(crop(src,i+3,0,132,128));finish.paste(im,(i*132,0))
    finish.save(out/FINISH)
    src=Image.open(ASSETS/'regional_form_release.png').convert('RGBA'); release=Image.new('RGBA',src.size)
    for r in range(6):
        for i in range(8):
            im=accents((96,96),(48,49),r%3,i,8,r>=3);im.alpha_composite(crop(src,i,r,96,96));release.paste(im,(i*96,r*96))
    release.save(out/RELEASE)
    phase=Image.new('RGBA',(96*8,96*10))
    for r in range(10):
        for i in range(8):
            im=accents((96,96),(48,48),r//2,i,9,r%2==1); d=ImageDraw.Draw(im); mid,light=PALETTES[r//2];rad=12+3*i;fade=round(125*(1-i/8))
            d.arc((48-rad,48-rad,48+rad,48+rad),195,345,fill=(*mid,fade),width=2)
            if r%2:d.arc((48-rad-5,48-rad-5,48+rad+5,48+rad+5),15,165,fill=(*light,fade),width=1)
            phase.paste(border(im),(i*96,r*96))
    phase.save(out/PHASE)
if __name__=='__main__':build(ASSETS)
