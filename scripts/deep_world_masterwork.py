"""ART-10F: original pixel scenery for the three deep regions; no collision geometry."""
from pathlib import Path
from PIL import Image, ImageDraw
from math import sin, pi
import random
A=Path(__file__).resolve().parents[1]/'client/assets'
W,H=320,180
PALETTES=[
    ('#303b56','#ad9b93','#d1b28a','#646778','#424e65','#303d53','#273748'),
    ('#244c4c','#9aaf87','#c9cda0','#597e6b','#385e51','#294b43','#203f3a'),
    ('#171c39','#65658c','#a69cb8','#4a4d76','#35395c','#292b4c','#20263e'),
]
def rgb(c):return tuple(bytes.fromhex(c[1:]))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def periodic_ridge(d,base,amp,phase,color,step=8):
    pts=[(x,round(base+amp*(.68*sin(2*pi*x/W+phase)+.32*sin(6*pi*x/W+phase*2)))) for x in range(0,W+1,step)]
    pts[-1]=(319,pts[0][1]);d.polygon(pts+[(319,179),(0,179)],fill=color)
def edge_equal(im):
    # Match the first and last columns of the repeated layer exactly.
    im.paste(im.crop((0,0,1,H)),(W-1,0));return im

def crystal(d,x,y,w,h,c,shade,light):
    pts=[(x-w//2,y),(x-w//2,y-h*2//3),(x,y-h),(x+w//2,y-h*2//3),(x+w//2,y)]
    d.polygon(pts,fill=c);d.polygon([(x,y-h),(x+w//2,y-h*2//3),(x+w//2,y),(x,y)],fill=shade)
    d.line([(x-w//2,y-h*2//3),(x,y-h),(x,y-5)],fill=light,width=1)
def tree(d,x,y,h,trunk,leaf,light):
    d.polygon([(x-7,y),(x-4,y-h+12),(x+4,y-h+10),(x+8,y)],fill=trunk)
    for dx,dy,r in [(-12,-h+19,13),(10,-h+13,15),(0,-h+3,17),(-17,-h+30,11),(17,-h+28,12)]:
        cx=x+dx;cy=y+dy;d.polygon([(cx-r,cy+6),(cx-r+5,cy-r//2),(cx,cy-r),(cx+r-3,cy-r//2),(cx+r,cy+5),(cx+4,cy+11),(cx-7,cy+10)],fill=leaf)
        d.line((cx-r+5,cy-r//2,cx,cy-r,cx+5,cy-r+3),fill=light)
    d.line((x-2,y-5,x-2,y-h+25),fill=light)
    for dx,dy in [(-15,-h+24),(-6,-h+6),(5,-h+17),(15,-h+29),(-11,-h+34),(1,-h+38)]:
        d.line((x+dx,y+dy,x+dx+4,y+dy-2),fill=light)
        d.point((x+dx+2,y+dy+3),fill=trunk)
def far(r):
    top,horizon,light,mist,rock,dark,near=PALETTES[r];im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):d.line((0,y,W-1,y),fill=mix(top,horizon,min(1,y/140)))
    rng=random.Random(100+r)
    if r==0:
        d.ellipse((220,20,254,54),fill=light)
        for y in (26,39,51):
            for x in (15,104,182):
                length=rng.randrange(24,68);d.polygon([(x,y),(x+length//5,y-2),(x+length//2,y-2),(x+length,y),(x+length*3//4,y+2),(x+5,y+2)],fill=mix(top,horizon,.62))
        # distant angular canyon peaks, each with lit cliff facets
        periodic_ridge(d,96,23,.3,mist,10)
        for x,y,w in [(20,68,64),(113,57,80),(226,69,73)]:
            d.polygon([(x-12,129),(x+w//3,y),(x+w//2,y+12),(x+w*2//3,y-6),(x+w,129)],fill=rock)
            d.polygon([(x+w//3,y),(x+w//2,y+12),(x+w//2,129),(x,129)],fill=mix(rock,mist,.65))
            d.line((x+w*2//3,y-6,x+w//2,y+12,x+w//2-8,93),fill=mist,width=2)
        periodic_ridge(d,132,12,1.5,dark)
    elif r==1:
        d.ellipse((126,20,159,53),fill=light)
        for i in range(19):
            x=i*17+5;hh=rng.randint(25,55);tree(d,x,121,hh,mist,mix(mist,rock,.25),mix(mist,horizon,.35))
        periodic_ridge(d,129,7,.8,rock)
        for x in range(5,315,17):
            d.line((x,133,x+rng.randrange(4,15),133),fill=mix(rock,horizon,.45))
        periodic_ridge(d,151,6,1.3,dark)
    else:
        # roof and floor of a cavern; distant geodes and thin veins, not stars.
        d.polygon([(0,0),(319,0),(319,48),(292,32),(269,56),(246,31),(207,43),(181,27),(149,53),(124,29),(96,42),(68,25),(41,51),(18,32),(0,48)],fill=dark)
        for x in (24,72,121,181,238,288):
            crystal(d,x,140,rng.randrange(18,35),rng.randrange(30,77),mist,rock,light)
        periodic_ridge(d,147,9,2.1,rock)
        for x,y in [(17,80),(86,63),(156,87),(242,77),(305,91)]:d.line((x,y,x+8,y-8,x+15,y-5),fill=mix(mist,light,.45))
    return edge_equal(im)

def mid(r):
    _,_,light,mist,rock,dark,near=PALETTES[r];im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);rng=random.Random(200+r)
    if r==0:
        for x,w,h in [(12,75,74),(116,55,43),(225,78,90)]:
            y=139;d.polygon([(x,y),(x+5,y-h+22),(x+18,y-h),(x+w-17,y-h+4),(x+w-6,y-h+29),(x+w,y)],fill=dark)
            d.polygon([(x+18,y-h),(x+w-17,y-h+4),(x+w-27,y-h+16),(x+10,y-h+20)],fill=rock)
            for yy in range(y-h+25,y-4,14):d.line((x+9,yy,x+w-12,yy-5),fill=rock,width=2)
            for xx in (x+21,x+w-22):d.line((xx,y-h+27,xx-8,y-8),fill=near,width=2)
            for yy in range(y-h+30,y-8,7):
                xx=x+rng.randrange(12,w-14);ln=rng.randrange(3,10)
                d.line((xx,yy,xx+ln,yy-2),fill=mix(dark,rock,.45))
            d.line((x+18,y-h,x+5,y-h+22,x+2,y-8),fill=mix(rock,mist,.5),width=1)
        # narrow waterfall visible behind the canyon ledge
        d.polygon([(151,96),(161,96),(158,138),(148,138)],fill='#658a97');d.line((154,101,151,137),fill='#9cb6ba',width=2)
    elif r==1:
        for x,h in [(33,75),(105,54),(205,85),(282,66)]:tree(d,x,139,h,dark,rock,mist)
        d.polygon([(68,135),(99,129),(154,133),(178,130),(230,135),(247,138),(64,138)],fill='#466e6a')
        for x in range(74,240,21):d.line((x,135,x+12,135),fill='#75918a')
        for x in (79,145,250):
            d.line((x,138,x-5,119),fill=near,width=2);d.ellipse((x-8,115,x-3,122),fill=mist)
    else:
        for x,w,h in [(29,35,69),(75,19,39),(148,49,86),(221,27,58),(282,34,74)]:
            crystal(d,x,139,w,h,rock,dark,mist)
            crystal(d,x+w//3,139,max(9,w//2),h//2,mist,rock,light)
            for dy in range(h//3,h*2//3,12):
                d.line((x-3,139-dy,x-7,142-dy),fill=mix(rock,light,.48))
        for x in (48,119,192,258):
            d.polygon([(x-12,139),(x-5,129),(x+4,126),(x+15,139)],fill=near)
    # Mid layer stays below the combat-space contrast; transparent outside silhouettes.
    im.putalpha(im.getchannel('A').point(lambda a: round(a*.78)));return edge_equal(im)

def near_layer(r):
    _,_,light,mist,rock,dark,near=PALETTES[r];im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
    # Decorative near ridge, no surface/collision meaning; ground renderer covers y>=140.
    periodic_ridge(d,136,4,1.7,near,5)
    rng=random.Random(300+r)
    for x in range(6,314,14):
        y=round(136+4*(.68*sin(2*pi*x/W+1.7)+.32*sin(6*pi*x/W+3.4)))+1
        if r==0:
            d.polygon([(x-4,y+2),(x,y-4),(x+6,y+3)],fill=dark);d.line((x,y-4,x+3,y),fill=rock)
        elif r==1:
            for dx in (-3,1,5):d.line((x,y+1,x+dx,y-rng.randrange(3,8)),fill=rock)
        else:crystal(d,x,y+4,7,rng.randrange(5,12),rock,dark,mist)
    return edge_equal(im)

def build(out=A):
    for r in range(3):
        for name,fn in [('far',far),('mid',mid),('near',near_layer)]:fn(r).save(out/f'deep_world_{name}{r}.png')
if __name__=='__main__':build()
