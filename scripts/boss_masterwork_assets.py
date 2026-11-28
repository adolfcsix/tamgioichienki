"""ART-10D: original pixel-art bosses; 12 poses, three phases per variant.
No changes to hitboxes, timing, or server profiles. Legacy sentinel is retained.
"""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'client/assets'
NAMES=('Phong Bạo Long','Cổ Mộc Thần','Tinh Uyên Ma Giáp','Thạch Tâm Hộ Chủ','Thạch Tâm Hộ Chủ - Cuồng Nộ')
PALETTES=[('#202b3a','#384b62','#688fa6','#b7d9df','#f6da86'),('#202f2c','#405646','#729359','#c4d08b','#f5e9a3'),('#29243f','#494266','#8b76ae','#c8b7ec','#86e6ff'),('#312b33','#5a5358','#a29a86','#e3caaa','#ffdd82'),('#38232e','#693a44','#a65d55','#e8a379','#ffed9b')]

def draw_pose(kind,phase,f):
    im=Image.new('RGBA',(128,96)); d=ImageDraw.Draw(im)
    ink,shade,mid,light,core=PALETTES[kind]
    # Per-pose articulated offsets. Feet stay at y=93.
    bob=(0,-2,-1,1,-4,-7,5,2,-2,1,0,0)[f]
    arm=(0,3,-2,2,-10,-17,12,6,-3,4,0,0)[f]
    lean=(0,1,3,0,-4,-5,8,4,-4,-2,0,0)[f]
    cx=64+lean; y=46+bob
    def poly(p,fill=mid,hi=True):
        d.polygon(p,fill=ink); d.polygon([(int((x*9+sum(a for a,b in p)/len(p))/10),int((z*9+sum(b for a,b in p)/len(p))/10)) for x,z in p],fill=fill)
        if hi: d.line(p[:2],fill=light,width=2)
    def limb(a,b,w,fill=mid):
        d.line([a,b],fill=ink,width=w+4);d.line([a,b],fill=fill,width=w);d.line([(a[0]-1,a[1]-1),(b[0]-1,b[1]-1)],fill=light,width=2)
    def gem(x,z,w,h):
        poly([(x,z-h),(x+w,z),(x,z+h),(x-w,z)],shade,False)
        d.polygon([(x,z-h+2),(x+w-2,z),(x,z+1),(x-w+2,z)],fill=core)
        d.line((x,z-h+3,x,z+h-3),fill=light,width=1)
    if f>=10:
        # Distinct collapsed anatomy, not a shrunken living frame.
        spread=0 if f==10 else 4
        if kind==0:
            poly([(9,89),(22,70),(44,75),(55,65),(76,73),(90,70),(113,89),(118,93),(9,93)],shade)
            poly([(18,87),(35,67-spread),(52,85),(70,73),(100,90),(95,93),(18,93)],mid)
            poly([(76,82),(91,76),(109,82),(116,89),(94,91)],light,False)
        elif kind==1:
            poly([(9,93),(19,79),(34,80),(45,67),(69,70),(79,83),(105,76),(118,93)],shade,False)
            for x in (27,45,75,93): poly([(x-10,88),(x,69+spread),(x+10,88),(x,92)],mid)
        else:
            for x,z,w in [(23,86,15),(46,77+spread,17),(70,83,16),(96,86,19)]:
                poly([(x-w,z+7),(x-w+3,z-6),(x,z-10),(x+w,z-3),(x+w-3,93),(x-w,93)],mid)
            if kind==2: gem(73,76+spread,6,10)
        d.line((47,88,54,85,60,90),fill=core if f==10 else shade,width=2)
        return im
    # Three phase-dependent silhouettes: additions only to pose-local anatomy.
    if kind==0:
        # Long-bodied storm drake, wings swept differently for wind-up and strike.
        wing_y=max(3,20+bob+arm); wing_span=18-4*phase
        poly([(cx-7,y+8),(wing_span,wing_y+13),(wing_span+4,wing_y),(cx-16,wing_y+7),(cx+5,y-12),(cx+11,y+11)],shade)
        poly([(cx+5,y+6),(108,wing_y+9),(119,wing_y+28),(98,wing_y+22),(cx+18,y+15)],mid)
        d.line((cx-9,y+6,wing_span+8,wing_y+8,cx-24,y-12),fill=light,width=2)
        poly([(10,82),(19,64),(39,67),(cx-18,y+13),(cx-12,y+27),(32,82),(17,86)],mid)
        if phase: poly([(19,64),(9,58-phase*3),(14,75),(27,73)],light)
        poly([(cx-29,y+5),(cx-16,y-10),(cx+16,y-12),(cx+27,y+8),(cx+19,y+25),(cx-16,y+26)],mid)
        for dx in (-16,13):
            limb((cx+dx,y+15),(cx+dx-3+arm//4,86),10,shade);poly([(cx+dx-11+arm//4,93),(cx+dx-9+arm//4,84),(cx+dx+5+arm//4,84),(cx+dx+9+arm//4,93)],light)
        hx=min(100,cx+25+arm//3);hy=max(17,y-15+arm//3)
        poly([(cx+7,y-5),(hx-11,hy),(hx+1,hy-10),(hx+14,hy-2),(hx+20,hy+8),(hx+6,hy+14),(hx-10,hy+9)],mid)
        poly([(hx-6,hy-5),(hx-9,max(3,hy-15-phase*2)),(hx+2,hy-7)],light)
        d.line((hx+5,hy+1,hx+10,hy+2),fill=core,width=3);d.line((hx+6,hy+9,hx+16,hy+8),fill=ink,width=2)
        for i in range(phase+1): gem(cx-15+i*10,y-10-i*2,3,5+phase)
        d.line((cx-19,y+8,cx-5,y+14,cx+15,y+9),fill=light,width=2)
    elif kind==1:
        # Ancient tree spirit with roots, branching antlers, and bark plates.
        for side in (-1,1):
            x=cx+side*13
            poly([(x-9,y+15),(x+9,y+15),(x+side*14,83),(x+side*26,92),(x-9,93)],shade)
            for z in range(phase+2):
                tip=(cx+side*(20+z*8),max(8,19-z*5+bob))
                limb((cx+side*10,y-8),tip,5,mid)
                poly([(tip[0]-6,tip[1]+4),(tip[0],max(2,tip[1]-7)),(tip[0]+7,tip[1]+1),(tip[0]+2,tip[1]+9)],light)
            ex=cx+side*(38+arm//4);ey=y+arm*side//2+8
            limb((cx+side*16,y-5),(ex,ey),14,mid)
            poly([(ex-8,ey-3),(ex+8,ey-3),(ex+11,ey+12),(ex-5,ey+15),(ex-11,ey+5)],shade)
            for i in range(phase+1):poly([(ex-9+i*7,ey-2),(ex-7+i*7,ey-11),(ex-2+i*7,ey-1)],light)
        poly([(cx-19,y-11),(cx-12,y-22),(cx+11,y-22),(cx+19,y-10),(cx+16,y+27),(cx-16,y+27)],mid)
        for dx in (-10,9):d.line((cx+dx,y-6,cx+dx-3,y+8,cx+dx+2,y+22),fill=shade,width=3)
        poly([(cx-14,y-23),(cx-7,y-30),(cx+9,y-30),(cx+15,y-19),(cx+9,y-9),(cx-10,y-9)],shade)
        for dx in (-7,5):d.line((cx+dx,y-18,cx+dx+4,y-18),fill=core,width=3)
        gem(cx,y+7,7+phase,9+phase)
    else:
        # Crystal armored colossus or dungeon guardian: separate anatomy and weapons.
        is_crystal=kind==2; hard=kind==4
        for side in (-1,1):
            x=cx+side*15
            poly([(x-11,y+14),(x+10,y+14),(x+13,81),(x+18,91),(x+14,93),(x-16,93),(x-12,82)],shade)
            poly([(x-8,74),(x+8,74),(x+11,86),(x-9,87)],mid)
            ex=max(19,min(109,cx+side*(38+(arm//4))));ey=y+side*arm//2+4
            poly([(cx+side*16,y-14),(ex-9,ey-13),(ex+10,ey-12),(ex+13,ey+8),(ex,ey+14),(cx+side*18,y+8)],mid)
            if is_crystal:
                for i in range(phase+2):gem(ex-8+i*6,ey-14-i*2,4,6+phase*2)
                poly([(ex-12,ey+3),(ex+12,ey+3),(ex+15,ey+18),(ex,ey+25),(ex-15,ey+18)],shade)
                gem(ex,ey+13,5,8)
            else:
                # Fists / fortress shoulder plates; hard adds angular spines.
                poly([(ex-11,ey-12),(ex-3,ey-20-(phase*2 if hard else 0)),(ex+11,ey-12),(ex+13,ey+2),(ex-13,ey+3)],shade)
                poly([(ex-11,ey+2),(ex+11,ey+2),(ex+14,ey+18),(ex-9,ey+21)],mid)
                for i in range(3): d.line((ex-7+i*7,ey+11,ex-7+i*7,ey+17),fill=shade,width=2)
                if hard:
                    # Jagged furnace armor, unlike the rounded normal guardian.
                    poly([(ex+side*5,ey-12),(ex+side*12,ey-28-phase*2),(ex+side*15,ey-13),(ex+side*9,ey-5)],shade)
                if phase or hard:gem(ex,ey-7,5,6+phase)
        poly([(cx-24,y-10),(cx-16,y-21),(cx+16,y-21),(cx+24,y-10),(cx+18,y+25),(cx-18,y+25)],shade)
        poly([(cx-19,y-7),(cx,y-12),(cx+19,y-7),(cx+14,y+16),(cx,y+22),(cx-14,y+16)],mid)
        gem(cx,y+4,10+phase*2,12+phase*2)
        hy=y-24
        poly([(cx-15,hy+9),(cx-15,hy-4),(cx-8,hy-12),(cx+9,hy-12),(cx+15,hy-4),(cx+15,hy+9),(cx,hy+15)],mid)
        for side in (-1,1):
            x=cx+side*12
            if is_crystal or hard or phase:poly([(x-5,hy+1),(x+side*(4+phase*3),max(2,hy-12-phase*3)),(x+7,hy+1)],light)
            d.line((cx+side*3,hy+3,cx+side*10,hy+3),fill=core,width=3)
        if phase==2:
            for side in (-1,1):gem(cx+side*20,y-12,5,11)
    return im

def build(out=ASSETS):
    sheet=Image.new('RGBA',(128*12,96*15))
    for kind in range(5):
        for phase in range(3):
            for f in range(12):sheet.alpha_composite(draw_pose(kind,phase,f),(f*128,(kind*3+phase)*96))
    sheet.save(out/'boss_masterwork.png')
if __name__=='__main__':build()
