"""Original directional projectile and combo impact atlases. Cosmetic only."""
from PIL import Image, ImageDraw
import math


def build(out):
    # Three rows: standard Ki, green healing signature, purple heavy signature.
    shots=Image.new('RGBA',(40*6,32*3))
    palettes=[('#285e93','#66c9e8','#f0ffff'),('#285e4d','#8cde9a','#efffd0'),('#514087','#b5a2ff','#fff2ff')]
    for row,(dark,mid,light) in enumerate(palettes):
        for f in range(6):
            cell=Image.new('RGBA',(40,32)); d=ImageDraw.Draw(cell)
            r=5+f%3; cy=16; cx=25
            d.polygon([(2+f,cy),(15,cy-r-2),(cx,cy-r-3),(37,cy),(cx,cy+r+3),(15,cy+r+2)],fill=dark)
            d.polygon([(8+f,cy),(cx,cy-r),(34,cy),(cx,cy+r)],fill=mid)
            d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=mid)
            if row==1:
                d.polygon([(cx-7,cy-6),(cx+1,cy-10),(cx+7,cy-5),(cx,cy)],fill=light)
                d.line((cx-6,cy+6,cx+5,cy-5),fill=light,width=2)
            elif row==2:
                d.polygon([(cx-r,cy),(cx,cy-r-2),(cx+r+2,cy),(cx,cy+r+2)],fill=light)
                d.line((5,cy-6-f%2,17,cy-6-f%2),fill=mid)
            else:
                d.ellipse((cx-4,cy-4,cx+5,cy+4),fill=light)
            d.point((4+f,cy-3-f%2),fill=mid)
            shots.alpha_composite(cell,(f*40,row*32))
    shots.save(out/'combat_projectiles.png')
    # 3 distinct impact rows, 5 frames per hit. Asymmetric arcs, final shock ring.
    hits=Image.new('RGBA',(48*5,48*3))
    for row in range(3):
        for f in range(5):
            cell=Image.new('RGBA',(48,48));d=ImageDraw.Draw(cell); r=8+f*3
            colors=[('#9b4437','#e9a45c','#fff2b6'),('#a64e33','#f7bf66','#fff6ce'),('#956137','#ffcb6e','#fff8d9')][row]
            dark,mid,bright=colors
            if row<2:
                sign=1 if row==0 else -1
                pts=[(24-r,24+sign*r//2),(21,24-sign*4),(24+r,24-sign*r//2),(28,24+sign*4)]
                d.polygon(pts,fill=dark)
                d.line((24-r+2,24+sign*r//2,24+r-2,24-sign*r//2),fill=mid,width=3)
                if f<3:d.line((24-r+5,24+sign*r//2,24+r-4,24-sign*r//2),fill=bright,width=2)
            else:
                d.ellipse((24-r,24-r,24+r,24+r),outline=dark,width=3)
                d.arc((24-r+2,24-r+2,24+r-2,24+r-2),200,340,fill=mid,width=2)
                if f<3:d.polygon([(24,24-r),(28,20),(24+r,24),(28,28),(24,24+r),(20,28),(24-r,24),(20,20)],fill=bright)
            for k in range(6 if row<2 else 8):
                a=k*math.tau/(6 if row<2 else 8)+row*.3
                x=round(24+math.cos(a)*(r+2)); y=round(24+math.sin(a)*(r+2))
                if 2<=x<=45 and 2<=y<=45:d.line((x,y,x+round(math.cos(a)),y+round(math.sin(a))),fill=bright if f<2 else mid)
            hits.alpha_composite(cell,(48*f,48*row))
    hits.save(out/'combo_impacts.png')
