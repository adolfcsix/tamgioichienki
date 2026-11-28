"""ART-10G: deterministic signature/fusion impact atlas. Existing signature
art and licensed PixelFX hit sparks are reused; geometry is project-authored.
No gameplay timing or external dependency beyond existing Pillow pipeline.
"""
from pathlib import Path
from math import cos, sin, tau, pi
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'client/assets'
NAME='combat_masterwork_impacts.png'
CELL=96; FRAMES=6; ROWS=6
PALETTES=[((112,50,29),(255,150,61),(255,232,164)),((27,88,63),(101,217,121),(223,255,170)),((59,45,119),(155,131,255),(211,246,255))]

def cell(race,fused,i,source,spark):
    img=Image.new('RGBA',(CELL,CELL)); d=ImageDraw.Draw(img)
    dark,mid,light=PALETTES[race]; t=i/5; fade=round(255*(1-t*.87)); radius=10+round(29*t)+(4 if fused else 0)
    def ink(c,a=255):return (*c,round(a*fade/255))
    # Layered, bounded silhouettes: diagonal blades, leaf crescents, crystal facets.
    if race==0:
        for k in range(2 if fused else 1):
            angle=-.65+k*1.3
            pts=[]
            for q in range(11):
                a=-1.2+q*.24+angle; pts.append((round(48+radius*cos(a)),round(48+radius*sin(a))))
            d.line(pts,fill=ink(dark,190),width=7 if fused else 5)
            d.line(pts,fill=ink(mid,235),width=4)
            d.line([(x-1,y-1) for x,y in pts],fill=ink(light,245),width=1)
    elif race==1:
        for k in range(6 if fused else 4):
            a=tau*k/(6 if fused else 4)+t*.45
            x=48+radius*cos(a);y=48+radius*sin(a)
            ux,uy=cos(a),sin(a); vx,vy=-uy,ux
            pts=[(round(x+ux*4),round(y+uy*4)),(round(x-ux*4+vx*5),round(y-uy*4+vy*5)),(round(x-ux*13),round(y-uy*13)),(round(x-ux*4-vx*5),round(y-uy*4-vy*5))]
            d.polygon(pts,fill=ink(dark,210),outline=ink(mid,245));d.line([pts[0],pts[2]],fill=ink(light,210),width=1)
    else:
        n=8 if fused else 5
        pts=[(round(48+radius*cos(tau*k/n-pi/2)),round(48+radius*sin(tau*k/n-pi/2))) for k in range(n)]
        d.line(pts+[pts[0]],fill=ink(dark,190),width=5)
        d.line(pts+[pts[0]],fill=ink(mid,230),width=2)
        for x,y in pts:
            d.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],fill=ink(light,235))
    if fused:
        rr=radius-6
        d.ellipse((48-rr,48-rr,48+rr,48+rr),outline=ink(light,140),width=1)
    # Original signature artwork centered without changing its pixel data.
    core=source.crop((i*48,0,(i+1)*48,48)); img.alpha_composite(core,(24,24))
    if fused:
        # Source PixelFX impact, compact and faded, preserving local hit anchor.
        p=spark.crop((i*2*136,race*80,(i*2+1)*136,(race+1)*80)).resize((68,40),Image.Resampling.NEAREST)
        p.putalpha(p.getchannel('A').point(lambda a:a*fade//(255*2)))
        img.alpha_composite(p,(26,26))
    # All cells have a transparent safety border.
    img.paste((0,0,0,0),(0,0,CELL,1));img.paste((0,0,0,0),(0,CELL-1,CELL,CELL));img.paste((0,0,0,0),(0,0,1,CELL));img.paste((0,0,0,0),(CELL-1,0,CELL,CELL))
    return img

def build(out):
    atlas=Image.new('RGBA',(CELL*FRAMES,CELL*ROWS)); spark=Image.open(ASSETS/'skill_native_hit.png').convert('RGBA')
    for r in range(ROWS):
        source=Image.open(ASSETS/f'skill_signature{r%3}.png').convert('RGBA')
        for i in range(FRAMES): atlas.paste(cell(r%3,r>=3,i,source,spark),(i*CELL,r*CELL))
    atlas.save(out/NAME)
if __name__=='__main__':build(ASSETS)
