"""Original pixel-art item atlas. Stable server IDs, 32px cells, 13 columns, 3 quality bands."""
from pathlib import Path
from PIL import Image, ImageDraw
ASSETS=Path(__file__).resolve().parents[1]/'client/assets'
CELL=32; COLS=13; COUNT=39
GEAR=set(range(2,7))|set(range(8,28))
PALETTES=[('#252d35','#53636a','#9caeaa','#e3e7cb'),('#342630','#8d543d','#ce9a57','#ffe2a0'),('#302431','#97563a','#dcaa69','#ffe4a0'),('#203c35','#4b7858','#99bf72','#e5e8aa'),('#292640','#655e98','#a6a9df','#d8f5f7')]

def equipment(i):
    if 2<=i<=6:return i,0
    if 8<=i<=11:return i-5,1
    if 12<=i<=23:return 3+(i-12)%4,2+(i-12)//4
    if i==24:return 2,1
    if 25<=i<=27:return 2,i-23
    raise ValueError(i)

def icon(i,q=0):
    im=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(im)
    def p(points,fill,outline=None):d.polygon(points,fill=fill,outline=outline)
    def l(points,fill,width=1):d.line(points,fill=fill,width=width)
    def r(coords,fill,outline=None):d.rectangle(coords,fill=fill,outline=outline)
    def e(coords,fill,outline=None):d.ellipse(coords,fill=fill,outline=outline)
    def gem(x,y,n,c,hi,edge):
        p([(x,y-n),(x+n,y-1),(x+n-2,y+n),(x-n+2,y+n),(x-n,y-1)],c,edge)
        p([(x,y-n+1),(x-2,y),(x,y+n-1),(x+n-1,y-1)],hi)
        l([(x-n+1,y-1),(x+2,y+1)],edge)
    if i in GEAR:
        slot,t=equipment(i); edge,base,mid,hi=PALETTES[t]
        if slot==2:
            p([(5,10),(8,6),(11,6),(11,4),(15,4),(17,7),(20,5),(24,8),(25,13),(22,18),(21,27),(9,27),(9,20),(5,16)],base,edge)
            p([(9,9),(13,7),(16,10),(20,8),(23,11),(21,18),(11,19)],mid,edge)
            for x in (11,15,19):l([(x,11),(x,15)],hi)
            r((10,21,21,25),mid,edge);l([(11,22),(20,22)],hi)
            if t: p([(8,10),(6,5),(12,7),(16,4),(20,7),(26,5),(23,12),(17,16),(12,14)],mid,edge)
        elif slot==3:
            p([(10,5),(13,6),(16,10),(19,6),(22,5),(28,11),(25,18),(22,16),(22,27),(10,27),(10,16),(7,18),(4,11)],base,edge)
            p([(10,8),(16,13),(22,8),(20,21),(12,21)],mid,edge);l([(16,14),(16,20)],hi)
            r((10,22,22,25),mid,edge);r((14,22,18,25),hi,edge)
            if t:p([(5,11),(7,5),(12,8),(11,15),(7,17)],mid,edge);p([(27,11),(25,5),(20,8),(21,15),(25,17)],mid,edge)
        elif slot==4:
            p([(8,5),(24,5),(25,12),(24,28),(18,28),(16,16),(14,28),(7,28),(7,12)],base,edge)
            r((8,6,23,9),mid,edge);r((14,6,18,9),hi,edge)
            p([(9,11),(14,12),(13,20),(9,24)],mid);p([(18,12),(23,11),(23,24),(19,20)],mid)
            if t:p([(7,15),(12,13),(15,18),(12,22),(7,20)],mid,edge);p([(25,15),(20,13),(17,18),(20,22),(25,20)],mid,edge)
        elif slot==5:
            for x in (4,16):
                p([(x+3,5),(x+10,5),(x+10,18),(x+12,21),(x+12,26),(x,26),(x,20),(x+3,16)],base,edge)
                r((x+3,7,x+9,12),mid,edge);l([(x+4,9),(x+8,9)],hi)
                r((x+1,22,x+11,24),mid,edge)
                if t:p([(x+1,15),(x+5,12),(x+10,15),(x+8,20),(x+3,19)],mid,edge)
        else:
            p([(7,8),(13,4),(22,5),(27,12),(26,23),(20,28),(9,26),(4,19)],base,edge)
            e((8,8,23,23),edge,mid);e((11,11,20,20),base,hi)
            l([(16,10),(16,21)],mid);l([(10,16),(21,16)],mid);l([(16,16),(21,11)],hi,2)
            if t:p([(5,7),(9,3),(12,7),(8,12)],mid,edge);p([(23,20),(28,19),(29,25),(23,28)],mid,edge)
        # Race-specific geometry, not a palette-only variant. Keep motifs in visible icon corners.
        if t==2:
            p([(3,17),(7,12),(10,17),(6,22)],mid,edge);l([(5,18),(8,15)],hi)
        if t==3:
            p([(3,20),(2,13),(7,9),(11,7),(10,14),(6,20)],mid,edge);l([(4,17),(8,11)],hi)
            p([(21,26),(27,18),(29,20),(26,27)],mid,edge)
        if t==4:
            gem(5,15,4,mid,hi,edge);gem(26,8,4,mid,hi,edge)
        if q:
            c,h=('#4989bf','#c5eeff') if q==1 else ('#9360bb','#f5d5ff')
            gem(25,25,4,c,h,'#25283b')
            if q==2:gem(25,3,2,c,h,'#25283b');l([(2,27),(2,24),(5,24)],h)
    elif i==1:
        for x,y in ((12,15),(20,20),(19,10)):
            e((x-6,y-5,x+6,y+5),'#45854f','#243c35');e((x-4,y-3,x+3,y+2),'#8cc96a');l([(x-3,y-2),(x,y-3)],'#d8ec9e')
        l([(16,7),(14,4),(10,4)],'#729d49',2)
    elif i==7:
        gem(16,16,12,'#647caa','#cde9ff','#293548');gem(8,22,5,'#52698c','#a7d7fa','#293548')
    else:
        k=i-28; race,role=divmod(k,4);edge,base,mid,hi=PALETTES[race+2]
        if k==0: # feather
            p([(4,27),(8,14),(16,5),(27,3),(25,13),(20,21),(11,24)],mid,edge);l([(4,27),(22,8)],hi,2)
            for j in range(4):l([(10+j*3,20-j*3),(9+j*3,14-j*2)],base)
        elif k in (1,9):
            p([(7,4),(23,5),(24,11),(19,23),(8,28),(13,18),(14,10)],mid,edge);l([(9,6),(20,7),(18,17),(12,25)],hi,2)
            if k==9:gem(21,9,5,base,hi,edge)
        elif k==2:
            p([(4,13),(10,5),(22,7),(28,18),(21,27),(7,25)],base,edge);p([(10,7),(19,10),(17,19),(8,22),(5,15)],mid);l([(19,10),(16,18),(20,25)],hi)
        elif k in (3,11):
            for j in (0,1,2):
                p([(16,2+j*3),(29-j*3,16),(16,30-j*3),(3+j*3,16)],base if j==0 else (mid if j==1 else hi),edge)
            e((12,12,20,20),hi,edge)
            if k==11:
                gem(16,16,6,mid,hi,edge);gem(5,8,3,mid,hi,edge);gem(26,24,3,mid,hi,edge)
        elif k==4:
            p([(4,7),(10,8),(14,3),(20,5),(24,4),(29,11),(25,17),(27,25),(19,28),(13,24),(5,27),(6,17),(2,12)],mid,edge)
            for x,y in [(9,13),(17,9),(20,19),(12,23)]:e((x,y,x+3,y+3),base)
        elif k==5:
            for a in [[(14,4),(17,10),(14,18),(7,27)],[(17,10),(23,12),(28,23)],[(14,18),(18,24),(16,29)],[(14,18),(7,16),(4,10)]]:
                l(a,edge,5);l(a,mid,3)
            l([(14,5),(17,10),(14,18),(7,27)],hi)
        elif k==6:
            p([(5,6),(24,4),(28,13),(23,28),(6,26),(3,15)],base,edge)
            for x in (8,14,21):l([(x,8),(x-2,15),(x+1,24)],mid,3);l([(x,8),(x-2,15)],hi)
        elif k==7:
            e((7,19,25,29),base,edge);l([(16,23),(16,9)],hi,3);p([(16,14),(5,13),(4,5),(12,6)],mid,edge);p([(16,12),(21,3),(28,4),(24,12)],mid,edge)
        elif k==8:
            gem(11,19,9,base,hi,edge);gem(21,13,9,mid,hi,edge)
        elif k==10:
            p([(4,7),(16,3),(28,7),(26,19),(16,29),(6,19)],base,edge);p([(8,10),(16,7),(24,10),(21,19),(16,24),(11,19)],mid,edge);gem(16,14,5,base,hi,edge)
    return im

def build(out=ASSETS):
    atlas=Image.new('RGBA',(CELL*COLS,CELL*9))
    for q in range(3):
        for i in range(1,COUNT+1):
            if q and i not in GEAR:continue
            n=i-1;atlas.alpha_composite(icon(i,q),((n%COLS)*CELL,(n//COLS+3*q)*CELL))
    atlas.save(out/'item_masterwork.png')
if __name__=='__main__':build()
