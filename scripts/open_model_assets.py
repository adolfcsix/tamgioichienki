"""Licensed model data and reduced PixelFX orb port. See third_party notices."""
import json
from pathlib import Path
from math import sin, cos, pi, ceil
from PIL import Image, ImageDraw, ImageColor
ROOT=Path(__file__).resolve().parents[1]
TAU=2*pi

def render(spec, frame, palette):
    # Layer composition and exterior 4-neighbour outline, adapted to Pillow.
    # PixelSpec data from Agent Sprite Forge (MIT).
    w,h=spec['canvas']; im=Image.new('RGBA',(w+2,h+2))
    for layer in sorted(spec['layers'],key=lambda x:x['z']):
        ov=frame.get('layers',{}).get(layer['name'],{})
        rows=ov.get('rows',layer['rows']); rows=spec['poses'][rows] if isinstance(rows,str) else rows
        x,y=layer['origin'];x+=1+ov.get('dx',0);y+=1+ov.get('dy',0)
        for j,row in enumerate(rows):
            for i,char in enumerate(row):
                if char in '. ': continue
                assert 0<=x+i<im.width and 0<=y+j<im.height,(spec['canvas'],x+i,y+j)
                im.putpixel((x+i,y+j),(*ImageColor.getrgb(palette[char]),255))
    outline=im.copy()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x,y))[3]: continue
            if any(0<=x+dx<im.width and 0<=y+dy<im.height and im.getpixel((x+dx,y+dy))[3] for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))):
                outline.putpixel((x,y),(*ImageColor.getrgb(palette['k']),255))
    return outline

# Direct port of RINGS, setup and ring position/bead timing from PixelFX
# arcane-orb.js (MIT Patch & Hugo Duprez), with simplified pixel painter.
RINGS=[dict(r=31,sy=.24,rot=.36,beads=3,turn=2,c=0),dict(r=27,sy=.3,rot=-.55,beads=2,turn=-3,c=1)]

def orb_frame(f):
    im=Image.new('RGBA',(96,80)); d=ImageDraw.Draw(im)
    C=['#272039','#3e325d','#564477','#7756a1','#9b78cc','#c6a9eb','#e8d7ff','#fff8ed']
    ph=f/24;cx=48;cy=40+sin(ph*TAU)*2;RAD=17
    def dot(x,y,c):d.point((round(x),round(y)),fill=c)
    def ring(R,near):
        rot=R['rot']+.12*sin(ph*TAU+R['c']);cr,sr=cos(rot),sin(rot);n=ceil(R['r']*TAU*1.5)
        def pos(g):
            lx=cos(g)*R['r'];ly=sin(g)*R['r']*R['sy']
            return cx+lx*cr-ly*sr,cy+lx*sr+ly*cr
        for j in range(n):
            g=j/n*TAU
            if (sin(g)>0)!=near:continue
            dot(*pos(g),C[5] if near else C[3])
        for b in range(R['beads']):
            g=ph*TAU*R['turn']+b*TAU/R['beads']
            for k in range(7):
                gg=g-(1 if R['turn']>0 else -1)*k*.07
                if (sin(gg)>0)!=near:continue
                dot(*pos(gg),C[7] if k==0 else C[6] if k<3 else C[5])
    for R in RINGS:ring(R,False)
    d.ellipse((cx-RAD,cy-RAD,cx+RAD,cy+RAD),fill=C[1],outline=C[4],width=2)
    for s0,main in ((0,True),(pi,True),(pi/2,False),(3*pi/2,False)):
        for i in range(65):
            u=.08+i*.012;a=ph*TAU*2+s0+u*3.4;r=u*RAD*.92
            dot(cx+cos(a)*r,cy+sin(a)*r,C[7] if main and u<.3 else C[6] if main and u<.55 else C[5] if main else C[4])
    pulse=.85+.15*sin(ph*TAU*3)
    for radius,col in ((3.6*pulse+1,C[5]),(2.8*pulse,C[6]),(1.7*pulse,C[7])):
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=col)
    for R in RINGS:ring(R,True)
    for i in range(40):
        a=3.5+i*.03;dot(cx+cos(a)*(RAD-2.4),cy+sin(a)*(RAD-2.4),C[7] if 3.85<a<4.35 else C[6])
    return im

def regional_detail(cell,name,variant):
    # Original accessory stamps: keep the licensed base model and create project-specific accents.
    d=ImageDraw.Draw(cell);x0,y0,x1,y1=cell.getbbox();cx=(x0+x1)//2
    ink='#302b3b'
    if name=='slime':
        if variant==0:
            d.polygon([(cx-4,y0+5),(cx-7,y0+1),(cx-3,y0+2),(cx,y0+5)],fill='#d5bd81',outline=ink)
        elif variant==1:
            d.polygon([(cx,y0+4),(cx+1,y0),(cx+5,y0+1),(cx+3,y0+4)],fill='#d9e7a2',outline='#375443')
        else:
            d.polygon([(cx-2,y0+5),(cx,y0),(cx+3,y0+4),(cx+1,y0+6)],fill='#ecd3ff',outline='#513d74')
    else:
        # A different headband, leaf pin, or crystal brooch for each regional traveller.
        if variant==0:
            d.line((x0+2,y0+3,x1-3,y0+3),fill='#e2c27e',width=1)
        elif variant==1:
            d.line((x0+2,y0+4,x0+4,y0+1),fill='#b9df91',width=2)
        else:
            d.polygon([(cx-1,y0+3),(cx+1,y0+1),(cx+3,y0+3),(cx+1,y0+5)],fill='#d6b8fa',outline='#654c87')
    return cell

def build(out):
    models=json.loads((ROOT/'third_party/agent-sprite-forge/models.json').read_text())
    for name,spec in models.items():
        # Three palette variants, keeping upstream geometry/poses. Ground-align per cell.
        variants=({'d':'#375d66','g':'#79a7a0','l':'#c3d5ab'}, {'d':'#325d4d','g':'#6ea66b','l':'#c0d99b'}, {'d':'#514370','g':'#9075b5','l':'#c9b7e9'}) if name=='slime' else ({'t':'#809caa','T':'#425e74','b':'#dbbc7c'},{'t':'#83a67d','T':'#47694e','b':'#d1b16f'},{'t':'#9a86b4','T':'#5e4b79','b':'#c6b1df'})
        atlas=Image.new('RGBA',(32*4,32*3))
        for v,overrides in enumerate(variants):
            for f,frame in enumerate(spec['frames']):
                cell=regional_detail(render(spec,frame,{**spec['palette'],**overrides}),name,v);bbox=cell.getbbox();cell=cell.crop(bbox)
                atlas.alpha_composite(cell,(f*32+(32-cell.width)//2,v*32+31-cell.height))
        atlas.save(out/f'forge_{name}.png')
    atlas=Image.new('RGBA',(96*8,80*3))
    for f in range(24):atlas.alpha_composite(orb_frame(f),((f%8)*96,(f//8)*80))
    atlas.save(out/'pixelfx_arcane_orb.png')

if __name__=='__main__':build(ROOT/'client/assets')
