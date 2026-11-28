"""ART-10B: original companion geometry, using the existing 12-pose timeline.
48px cells; stage rows 0..2; gear rows stage*2+slot. Visual only.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor, ImageChops

INK='#222735'
PALETTES=[('#493344','#f2bd90','#a75c36','#f3ce83','#42536c'),('#28594b','#acd595','#477a65','#d3e8a3','#354b49'),('#687a9c','#ddb092','#65588c','#bceaff','#3a405e')]
BOB=[0,1,0,1,0,1,1,0,0,1]
STEP=[0,0,-3,-1,3,1,-2,2,-2,1]
def shade(c,k):return tuple(round(min(255,x*k)) for x in ImageColor.getrgb(c))
def render(race,stage,f):
    hair,skin,cloth,trim,boots=PALETTES[race]
    im=Image.new('RGBA',(48,48)); br=im.copy(); guard=im.copy()
    d=ImageDraw.Draw(im); b=ImageDraw.Draw(br); g=ImageDraw.Draw(guard)
    def limb(a,z,col,w):
        d.line([a,z],fill=INK,width=w+2);d.line([a,z],fill=col,width=w)
    def cuff(x,y):
        b.rectangle((x-2,y-3,x+2,y),fill=shade(cloth,.7),outline=INK)
        b.line((x-1,y-2,x+1,y-2),fill=trim);b.point((x,y-1),fill='#fff0c7')
    def plate(x,y):
        if race==0: pts=[(x-8,y),(x+8,y),(x+7,y+7),(x,y+10),(x-7,y+7)]
        elif race==1: pts=[(x,y-1),(x+8,y+3),(x+5,y+8),(x,y+11),(x-5,y+8),(x-8,y+3)]
        else: pts=[(x-8,y+1),(x-3,y-1),(x+3,y-1),(x+8,y+1),(x+5,y+8),(x-5,y+8)]
        g.polygon(pts,fill=shade(boots,1.2),outline=INK);g.line((x-5,y+2,x+5,y+2),fill=trim)
        g.polygon([(x,y+3),(x+2,y+5),(x,y+7),(x-2,y+5)],fill=trim)
        if stage: g.line((x-4,y+6,x-2,y+8),fill=shade(trim,.7));g.line((x+4,y+6,x+2,y+8),fill=shade(trim,.7))
    if f==11:
        d.polygon([(5,43),(10,36),(22,36),(32,40),(43,40),(44,47),(5,47)],fill=INK)
        d.rounded_rectangle((7,37,21,45),radius=3,fill=skin,outline=INK);d.polygon([(7,42),(7,36),(14,34),(20,36),(19,39),(12,38)],fill=hair,outline=INK)
        d.rectangle((22,39,33,46),fill=cloth);d.line((23,39,32,39),fill=trim);d.rectangle((34,41,42,46),fill=boots)
        d.line((13,42,16,42),fill=INK);d.line((25,45,30,45),fill=shade(cloth,.65))
        if stage:d.polygon([(22,38),(29,36-stage),(34,39),(30,41)],fill=trim,outline=INK)
        cuff(26,45);g.rectangle((26,39,32,43),fill=boots,outline=INK);g.line((27,40,31,40),fill=trim)
        for layer in (br,guard):layer.putalpha(ImageChops.multiply(layer.getchannel("A"),im.getchannel("A")))
        return im,br,guard
    resting=f==10; bob=0 if resting else BOB[f]; step=0 if resting else STEP[f]*2; lift=5 if f in (6,7) else 0
    # All grounded poses end at y=47, airborne poses at y=42.
    foot=47-lift; hip=34+bob-(3 if resting else 0); chest=23+bob-(0 if not resting else -3)
    head=9+bob+(6 if resting else 0)-stage
    if resting:
        d.ellipse((10,37,37,47),fill=INK);d.polygon([(12,39),(35,39),(33,45),(13,45)],fill=boots);d.line((16,44,31,44),fill=shade(trim,.7))
    else:
        for x,dx in [(19,step),(28,-step)]:
            limb((x,hip),(x+dx,foot-3),boots,6);d.rectangle((x+dx-3,foot-3,x+dx+4,foot),fill=INK);d.line((x+dx-2,foot-2,x+dx+3,foot-2),fill=trim)
    # Stage-specific mantle: cloth tails, leaf wings, or crystal shoulder fins.
    if stage:
        if race==0:
            d.polygon([(14,chest),(9-stage,chest+5),(6-stage,chest+15),(15,chest+11)],fill=shade(cloth,.8),outline=INK);d.line((10-stage,chest+6,8-stage,chest+12),fill=trim)
        elif race==1:
            d.polygon([(16,chest),(6-stage,chest+1),(8,chest+10),(13,chest+13),(17,chest+8)],fill=hair,outline=INK);d.line((9,chest+4,15,chest+9),fill=trim)
        else:
            d.polygon([(15,chest),(7-stage,chest-3),(9,chest+8),(15,chest+11)],fill=hair,outline=INK);d.line((10,chest-1,12,chest+6),fill=trim)
    d.polygon([(16-stage,chest),(31+stage,chest),(35+stage,hip),(12-stage,hip)],fill=INK)
    d.polygon([(17-stage,chest+1),(30+stage,chest+1),(33+stage,hip-1),(14-stage,hip-1)],fill=cloth)
    d.line((17-stage,chest+2,20,chest+7),fill=trim,width=2);d.line((30+stage,chest+2,25,chest+7),fill=shade(cloth,.65),width=2)
    d.rectangle((15-stage,hip-3,32+stage,hip-1),fill=shade(boots,.85));d.rectangle((23,hip-3,25,hip-1),fill=trim)
    left=(12+step//2,chest+9);right=(40,24+bob) if f==8 else (36,29+bob) if f==9 else (36-step//2,chest+9)
    if resting:left=(16,38);right=(31,38)
    for a,z in [((17-stage,chest+3),left),((30+stage,chest+3),right)]:
        limb(a,z,skin,5);d.point((z[0]-1,z[1]-1),fill=shade(skin,1.17));cuff(*z)
    # Round child-like head, deliberately distinct species silhouettes.
    d.rounded_rectangle((12,head,35,head+18),radius=6,fill=skin,outline=INK,width=2)
    d.line((15,head+9,15,head+14),fill=shade(skin,.76),width=2)
    if race==0:
        pts=[(11,head+8),(12,head-2),(17,head-5),(20,head-2),(25,head-7-stage),(28,head-3),(35,head-5-stage),(37,head+5),(31,head+8),(25,head+3),(19,head+7)]
    elif race==1:
        pts=[(11,head+8),(9-stage,head+1),(16,head-4-stage),(22,head),(25,head-7-stage),(31,head-3),(38+stage,head+2),(32,head+8),(24,head+4),(18,head+8)]
        d.polygon([(13,head+8),(7,head+5),(9,head+14),(14,head+13)],fill=skin,outline=INK)
    else:
        pts=[(11,head+7),(11,head-1),(17,head-4-stage),(23,head-2),(29,head-6-stage),(36,head-2),(38,head+7),(32,head+8),(28,head+3),(19,head+6)]
    pts=[(x,max(1,y)) for x,y in pts];d.polygon(pts,fill=hair,outline=INK)
    d.line((16,max(2,head),22,max(2,head-2),28,max(2,head)),fill=shade(hair,1.4),width=2)
    d.line((15,head+6,32,head+6),fill=shade(hair,.7),width=2)
    if stage==2:
        if race==0:d.polygon([(15,head+7),(24,head+5),(33,head+7),(31,head+9),(17,head+9)],fill=trim,outline=INK)
        elif race==1:d.polygon([(22,head+5),(26,max(1,head-5)),(30,head+2),(28,head+7)],fill=trim,outline=INK)
        else:d.polygon([(22,head+6),(26,max(1,head-5)),(30,head+6),(26,head+9)],fill=trim,outline=INK)
    else:d.point((25,head+6),fill=trim)
    for x in (24,31):
        d.rectangle((x,head+10,x+1,head+12),fill=INK);d.point((x,head+10),fill='#fff3dc')
    d.line((28,head+15,31,head+14),fill=shade(skin,.58))
    if stage==2:d.line((17,head+13,19,head+14),fill=shade(skin,.68))
    plate(24,chest+1)
    # The head is foreground; do not paint chest armour over the face.
    g.rectangle((0,0,47,head+18),fill=(0,0,0,0))
    for layer in (br,guard):layer.putalpha(ImageChops.multiply(layer.getchannel("A"),im.getchannel("A")))
    return im,br,guard

def build(out):
    for race in range(3):
        atlas=Image.new('RGBA',(576,144));gear=Image.new('RGBA',(576,288))
        for stage in range(3):
            for f in range(12):
                sprite,br,gd=render(race,stage,f)
                atlas.alpha_composite(sprite,(48*f,48*stage))
                for slot,layer in enumerate((br,gd)):gear.alpha_composite(layer,(48*f,48*(stage*2+slot)))
        atlas.save(out/f'companion_growth{race}.png');gear.save(out/f'companion_growth_gear{race}.png')
if __name__=='__main__':build(Path(__file__).resolve().parents[1]/'client/assets')
