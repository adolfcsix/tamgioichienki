"""Offline, reduced adaptations of PixelFX MIT source. See third_party/pixelfx.
Wing polygons/fold/flight and heart mask/outline from upstream (blob hashes in NOTICE).
No game logic, JavaScript runtime, or upstream font included.
"""
from math import sin,cos,pi,hypot,atan2
from PIL import Image,ImageDraw
TAU=2*pi
FORE=[(0,-1),(3,-6),(8,-11),(13,-12.5),(16.5,-10.5),(16.5,-6),(13,-1.5),(7,1),(2,1.5)]
HIND=[(0,1),(6,1.5),(11,4),(12.5,8.5),(10.5,12.5),(6.5,13.5),(3,11),(.5,6)]
BURSTS=[(0,.95),(1.5,2.55)]
HEART=['.#.#.','#####','.###.','..#..']

def fold(t):
    for a,b in BURSTS:
        if a<=t<b:return .14+.86*(.5+.5*cos((t-a)/(b-a)*round((b-a)*6.3)*TAU))
    return 1

def inside(pts,x,y):
    result=False
    for i,(xi,yi) in enumerate(pts):
        xj,yj=pts[i-1]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:result=not result
    return result

def edge(pts,x,y):
    result=999
    for i,(bx,by) in enumerate(pts):
        ax,ay=pts[i-1];dx,dy=bx-ax,by-ay
        u=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy or 1)))
        result=min(result,hypot(ax+u*dx-x,ay+u*dy-y))
    return result

def build(out):
    # 24 frames at 7.5 fps, original 3.2 s loop. Centered local flight path.
    atlas=Image.new('RGBA',(128*8,88*3))
    C=['#202c3d','#304d67','#376e84','#4e97a7','#8bc7bc','#d3ebad','#fff4c8']
    for f in range(24):
        t=f*3.2/24;a=t/3.2*TAU;w=fold(t)
        lift=sum(-3*sin(pi*max(0,min(1,(t-s)/(e-s)))) for s,e in BURSTS)
        cx=64+round(30*sin(a)+6*sin(3*a));cy=44+round(12*sin(2*a+.4)+lift)
        im=Image.new('RGBA',(128,88));d=ImageDraw.Draw(im)
        for x in range(-19,20):
            for y in range(-15,16):
                u=(abs(x+.5)-1)/w;v=y+.5
                for hind,pts in ((True,HIND),(False,FORE)):
                    if u<0 or not inside(pts,u,v):continue
                    e=edge(pts,u,v);r=hypot(u,v);ang=atan2(v,u)
                    c=C[0] if e<1 else C[2] if r<3 else C[3] if r<6 else C[4]
                    if not hind and (u-v*.45>14.2 or (r>12.5 and v<-4)):c=C[6] if any(hypot(u-sx,v-sy)<.9 for sx,sy in [(13.2,-10.2),(15.2,-8.4),(14.6,-5.6),(11.6,-11.4)]) else C[0]
                    elif hind and hypot(u-7.6,v-9.4)<2.2:c='#f4b95f'
                    elif any(abs(ang-va)*r<.45 for va in ([.5,1,1.45] if hind else [-1.2,-.75,-.3])) and r>3.5:c=C[1]
                    elif e<2.4 and v<-3:c=C[5]
                    d.point((cx+x,cy+y),fill=c)
        d.ellipse((cx-2,cy-3,cx+1,cy+4),fill=C[1]);d.line((cx,cy+4,cx,cy+9),fill=C[2],width=2)
        for s in (-1,1):
            d.line((cx,cy-4,cx+s*4,cy-9),fill=C[2]);d.point((cx+s*4,cy-9),fill=C[6])
        atlas.alpha_composite(im,((f%8)*128,(f//8)*88))
    atlas.save(out/'pixelfx_butterfly.png')
    # Shorter overlay for server-confirmed heal. Adapt upstream heart mask/outline and spiral hoop.
    atlas=Image.new('RGBA',(64*8,64)); C=['#689d79','#a7dd9e','#e7f5bc','#fffbe0']
    def heart(d,x,y):
        def at(i,j):return 0<=j<4 and 0<=i<5 and HEART[j][i]=='#'
        for j in range(-1,5):
            for i in range(-1,6):
                if at(i,j):d.point((x+i-2,y+j-2),fill=C[3] if i==1 and j==1 else C[2])
                elif any(at(i+dx,j+dy) for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]):d.point((x+i-2,y+j-2),fill=C[0])
    for f in range(8):
        im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im);t=f/7
        y=51-round(32*(.5-.5*cos(pi*t)));r=15-round(4*t)
        if f<7:d.ellipse((32-r,y-4,32+r,y+4),outline=C[1],width=1)
        for k in range(4):
            a=k*TAU/4+t*4.2; x=32+round(cos(a)*(14-5*t));my=50-round(28*t)-k*3
            if f>=4:heart(d,x,my)
            else:d.point((x,my),fill=C[3]);d.point((x,my+1),fill=C[1])
        atlas.alpha_composite(im,(f*64,0))
    atlas.save(out/'pixelfx_heal.png')
