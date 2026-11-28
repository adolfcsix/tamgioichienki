"""Cell-local derivatives of the existing MIT PixelFX charge-up and orb atlases.
No external runtime or downloaded model. See third_party/pixelfx/NOTICE.md.
"""
from pathlib import Path
from math import cos, sin, tau
from PIL import Image, ImageDraw
from regional_skill_vfx import retouch
ROOT=Path(__file__).resolve().parents[1]; ASSETS=ROOT/'client/assets'
COLORS=((255,181,76),(113,237,159),(177,143,255))

def build(out):
    old=Image.open(ASSETS/'pixelfx_transform_aura.png').convert('RGBA')
    orb=Image.open(ASSETS/'pixelfx_arcane_orb.png').convert('RGBA')
    aura=Image.new('RGBA',(12*80,6*80)); release=Image.new('RGBA',(8*96,6*96))
    for form in range(2):
        for race,col in enumerate(COLORS):
            row=form*3+race
            for i in range(12):
                cell=retouch(old.crop((i*80,race*80,(i+1)*80,(race+1)*80)),col,2)
                if form:
                    # Paired phase-offset orbits derived from existing arcane orb.
                    layer=Image.new('RGBA',(80,80));d=ImageDraw.Draw(layer)
                    for k in range(2):
                        a=tau*(i/12+k/2);x=round(40+30*cos(a));y=round(43+17*sin(a))
                        index=(i*2+k*12)%24; part=orb.crop(((index%8)*96,(index//8)*80,(index%8+1)*96,(index//8+1)*80)).resize((16,13),Image.Resampling.NEAREST)
                        layer.alpha_composite(part,(x-8,y-6))
                        d.point((x,y),fill=(*col,180))
                    cell.alpha_composite(layer)
                aura.paste(cell,(i*80,row*80))
            for i in range(8):
                # Finite expanding release, inverse of the charge-up's contracting ring.
                t=i/7; cell=Image.new('RGBA',(96,96));d=ImageDraw.Draw(cell)
                opacity=round(190*(1-t));r=round(10+32*(1-(1-t)**2));cy=75-round(7*t)
                if opacity:
                    d.ellipse((48-r,cy-r//4,48+r,cy+r//4),outline=(*col,opacity),width=2)
                    if form:
                        d.ellipse((48-r,49-r//2,48+r,49+r//2),outline=(204,231,255,opacity//2),width=1)
                    for k in range(12 if form else 8):
                        a=tau*k/(12 if form else 8)+t*.35
                        x=round(48+cos(a)*r);y=round(49+sin(a)*r*.72)
                        d.line((x,y,round(x-4*cos(a)),round(y-4*sin(a))),fill=(*col,opacity),width=1)
                release.paste(cell,(i*96,row*96))
    aura.save(out/'regional_form_aura.png');release.save(out/'regional_form_release.png')
if __name__=='__main__':build(ASSETS)
