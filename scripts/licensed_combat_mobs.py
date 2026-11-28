"""ART-06B: combat-ready variants of MIT model sources; see third_party notices.
Server position remains authoritative: no baked displacement or attack timing.
"""
from math import cos, sin, hypot
import json
from PIL import Image, ImageDraw, ImageColor
from open_model_assets import ROOT, render

# PixelFX frog.js: body union, eye, inverse pose transform, top lighting and spots.
# Port to an integer pixel painter, using explicit server-pose frame slots instead
# of the upstream decorative leap/fly timeline. New crest, palette and attack.
FROG_POSES = [(0,0,0),(.06,.03,0),(-.09,-.04,0),(.12,.10,1),(-.18,-.12,0),(-.24,-.15,0),(.18,.28,1),(.10,.12,1),(-.12,-.06,0),(.04,0,0)]
C=['#182c2b','#294839','#3c6545','#56844d','#85b468','#bbda87','#f2f6b9']
BL=['#6e7140','#b8b16a','#e8d69e']

def outline(im, color):
    color=ImageColor.getcolor(color,"RGBA"); result=im.copy(); pix=im.load(); dst=result.load()
    for y in range(1,im.height-1):
        for x in range(1,im.width-1):
            if not pix[x,y][3] and any(pix[x+dx,y+dy][3] for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))):
                dst[x,y]=color
    return result

def align(im):
    b=im.getbbox(); assert b
    cell=im.crop(b); assert cell.width<=46 and cell.height<=29,(cell.size,b)
    out=Image.new('RGBA',(48,32)); out.alpha_composite(cell,(b[0],31-cell.height));return out

def frog(f):
    im=Image.new('RGBA',(48,32)); d=ImageDraw.Draw(im)
    if f>=10:
        d.ellipse((9,22,38,28),fill=C[1],outline=C[0]);d.ellipse((13,23,32,26),fill=C[3]);d.line((27+f%2,24,31+f%2,24),fill=C[0]);return align(im)
    sq,rot,leg=FROG_POSES[f]; sx=1-.6*sq;sy=1+sq;cs,sn=cos(rot),sin(rot)
    def inbody(x,y):return ((x+1)/10.5)**2+((y+7)/6)**2<=1 or ((x-6)/6.2)**2+((y+8.6)/4.8)**2<=1
    def lit(x,y,k):return inbody(-4+(x+4)/k,-13+(y+13)/k)
    # Same inverse transform as PixelFX: rotate and squash around body centre.
    for py in range(2,29):
        for px in range(2,46):
            x=(px-23+.5)/1.25;y=(py-27+.5)/1.25;dy=y+7
            u=(x*cs+dy*sn)/sx;v=(-x*sn+dy*cs)/sy-7
            eye=hypot(u-5.5,v+13.2)<=3.2
            if not inbody(u,v) and not eye:continue
            if eye:
                color=C[1] if f==5 else '#433824' if abs(v+13)<.7 and abs(u-6)<1.8 else '#ffe195' if u<4.7 and v<-14 else '#c79b45' if hypot(u-5.5,v+13.2)<2.4 else '#685235'
            elif v>-5 and u>-6:color=BL[1] if v>-3 else BL[2]
            elif any(hypot(u-a,v-b)<r for a,b,r in [(-5,-10,1.6),(0,-11.5,1.3),(-8,-7,1.2),(3,-12.5,.9)]):color=C[2]
            elif not inbody(u+2,v+2.4):color=C[2]
            else:color=C[5] if lit(u,v,.5) else C[4] if lit(u,v,.8) else C[3]
            d.point((px,py),fill=color)
    # Hind thigh / shin and forward leg, using the folded or extended geometry.
    if leg:
        d.line([(15,21),(10,25),(6,28),(3,28)],fill=C[2],width=4);d.line([(15,21),(10,25),(6,27)],fill=C[4],width=2)
    else:
        d.ellipse((7,17,20,26),fill=C[2]);d.ellipse((8,17,18,23),fill=C[4]);d.line((12,25,23,27),fill=C[3],width=3)
    d.line((31,22,34,27),fill=C[3],width=3);d.line((32,27,37,27),fill=C[4],width=2)
    d.line((29,17,37,17),fill=C[1],width=1)
    # Original forest guardian leaf crest, not copied from source.
    d.polygon([(13,13),(9,6),(17,9),(21,3),(23,11),(18,14)],fill=C[1]);d.polygon([(13,12),(12,8),(17,11),(21,5),(21,12)],fill=C[5]);d.line((17,13,20,8),fill=C[3])
    if f in (4,5):d.ellipse((30,19,36,24),fill='#e4c781' if f==4 else '#f7e1a4',outline=C[1])
    if f in (6,7):
        # Compact tongue strike, cosmetic only; confined to the sprite cell.
        d.line((36,17,43 if f==6 else 40,14 if f==6 else 16),fill='#a54d56',width=3);d.line((36,16,43 if f==6 else 40,13 if f==6 else 15),fill='#eb9b8c')
    return align(outline(im,C[0]))

# Agent Sprite Forge slime pixelspec: use actual layered body and eye poses,
# retain squash/stretch, add original crystalline carapace and combat poses.
def crystal(spec,f):
    im=Image.new('RGBA',(48,32));d=ImageDraw.Draw(im)
    if f>=10:
        d.polygon([(9,26),(13,22),(22,25),(30,21),(38,25),(40,28),(8,28)],fill='#483b68',outline='#231f38');d.line((14+f%2,24,19+f%2,26),fill='#bb9fe4',width=2);return align(im)
    pose_ids=[0,1,2,3,1,1,3,0,1,2]
    palette={**spec['palette'],'k':'#292338','d':'#51416c','g':'#8971b1','l':'#c6afe4','H':'#fff5da'}
    body=render(spec,spec['frames'][pose_ids[f]],palette);body=body.crop(body.getbbox())
    dims=[(28,17),(31,15),(28,18),(25,20),(33,14),(34,13),(29,19),(35,15),(32,14),(28,16)]
    body=body.resize(dims[f],Image.Resampling.NEAREST);im.alpha_composite(body,((48-body.width)//2,29-body.height))
    d=ImageDraw.Draw(im);top=29-body.height
    # Crystal plates accent silhouette and telegraph by rotating forward.
    lean=3 if f in (6,7) else 0
    for x,h,w in [(14,6,6),(22,9,8),(31,5,6)]:
        y=top+5;peak=max(2,y-h);d.polygon([(x-w//2,y+2),(x-w//2,peak+3),(x+lean,peak),(x+w//2,y-1),(x+w//2,y+2)],fill='#3c3157',outline='#292338');d.polygon([(x-w//2+1,y),(x-w//2+1,peak+3),(x+lean,peak+1),(x+1,y+1)],fill='#e4d4f9' if f in (4,5) else '#bba1e6');d.line((x+1,y+1,x+lean,peak+1),fill='#9172bc')
    if f in (6,7):d.polygon([(38,22),(43,17),(45,18),(42,24),(37,25)],fill='#d7c2ef',outline='#493662')
    # Distinct eye state: normal, windup and recovery.
    d.rectangle((25,21,27,22),fill='#fff2c7' if f in (4,5) else '#32273f');d.rectangle((31,21,33,22),fill='#fff2c7' if f in (4,5) else '#32273f')
    return align(im)

def build(out):
    spec=json.loads((ROOT/'third_party/agent-sprite-forge/models.json').read_text())['slime']
    for name,fn in [('combat_forest_frog',frog),('combat_crystal_slime',lambda f:crystal(spec,f))]:
        atlas=Image.new('RGBA',(576,32))
        for f in range(12):atlas.alpha_composite(fn(f),(48*f,0))
        atlas.save(out/(name+'.png'))

if __name__=='__main__':build(ROOT/'client/assets')
