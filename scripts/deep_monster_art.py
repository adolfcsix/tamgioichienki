"""ART-10C: twelve deep-region species, same twelve authoritative pose slots.
Original pixel geometry; two scout rows reuse existing MIT-derived pose atlases.
No baked ground translation, collision or combat changes.
"""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'client/assets'
NAMES=('Bão Dực','Phong Liệp','Nham Trấn','Bão Vương','Đầm Thiềm','Mộc Liệp','Rễ Vệ','Linh Mộc Vương','Uyên Nham','Tinh Sát','Hắc Tinh Vệ','Tinh Uyên Vương')
# ink, shadow, material, lit, edge, eye
PALETTES=(('#252c39','#435469','#708c9c','#a3c5ca','#f4d6a0','#fff3bb'),('#202f30','#325745','#56815b','#91bd72','#d0dda0','#f9e9a2'),('#29233e','#4b416e','#8274b1','#b0a0db','#e0d3fa','#c3ffef'))
BOB=(0,-2,0,-1,1,2,-2,0,1,0)
LEAN=(0,1,0,-1,-2,-3,3,2,-2,-1)

def source(name,f):
    with Image.open(ASSETS/(name+'.png')) as im:return im.convert('RGBA').crop((f*48,0,(f+1)*48,32))

def species(row,f):
    # Defeat compresses the actual species, preserving its colors and footprint.
    if f>=10 and row not in (4,8):
        base=species(row,8);base=base.crop(base.getbbox());base=base.resize((min(44,base.width+2),8 if f==10 else 5),Image.Resampling.NEAREST)
        out=Image.new('RGBA',(48,32));out.alpha_composite(base,((48-base.width)//2,31-base.height));return out
    if row in (4,8):
        return source('combat_forest_frog' if row==4 else 'combat_crystal_slime',f)
    im=Image.new('RGBA',(56,40)); d=ImageDraw.Draw(im)
    ink,shadow,mid,lit,edge,eye=PALETTES[row//4]; b=BOB[f]; l=LEAN[f]; step=(0,2,0,-2,0,0,2,1,0,0)[f];strike=f in (6,7);wind=f in (4,5)
    def P(pts,c,outline=ink):d.polygon([(round(x+l+4),round(y+b+4)) for x,y in pts],fill=c,outline=outline)
    def E(box,c,outline=ink):x,y,X,Y=box;d.ellipse((x+l+4,y+b+4,X+l+4,Y+b+4),fill=c,outline=outline)
    def L(pts,c,w=1):d.line([(x+l+4,y+b+4) for x,y in pts],fill=c,width=w)
    def foot(x,y,side):
        # limb endpoints fixed to ground; all poses preserve the ground anchor
        d.line([(x+l+4,y+b+4),(x+side*3+step+4,30),(x+side*4+step+4,33)],fill=ink,width=5)
        d.line([(x+l+4,y+b+4),(x+side*3+step+4,30),(x+side*4+step+4,33)],fill=mid,width=3)
        d.line((x+side*4+step+3,34,x+side*4+step+7,34),fill=ink,width=1)
    def gleam(x,y):L([(x,y),(x+2,y)],eye,1)
    if row in (0,3): # feathered raptor / crowned wyvern
        royal=row==3;wing=[4,1,6,3,12,14,0,5,8,5][f]
        P([(12,20),(2,16),(5,22),(12,25),(19,24)],shadow)
        P([(18,20),(6,wing+4),(13,wing),(21,wing+6),(26,20)],mid)
        for j in range(3):L([(8+j*4,wing+5),(16+j*3,wing+10),(20+j,19)],lit)
        if royal:P([(15,16),(10,4),(18,10),(21,2),(25,12),(29,5),(31,17)],edge)
        foot(18,23,-1);foot(28,23,1)
        E((12,15,32,26),mid); E((15,16,28,22),lit,None)
        P([(26,20),(26,12),(31,9),(37,12),(38,18),(32,24)],mid)
        P([(35,14),(43 if strike else 40,17),(36,20)],edge)
        P([(27,13),(31,5 if royal else 8),(35,12)],edge)
        gleam(33,14);L([(31,20),(35,21)],shadow)
        if royal:L([(16,24),(23,25),(30,22)],edge,2)
    elif row==1: # lean wind hound
        P([(13,21),(3,10),(5,18),(15,25)],shadow)
        for x,side in ((13,-1),(19,1),(29,-1),(34,1)):foot(x,22,side)
        P([(10,19),(15,13),(27,14),(35,19),(29,25),(16,25)],mid)
        P([(13,18),(19,15),(27,16),(30,20),(18,21)],lit,None)
        P([(27,19),(30,9),(34,14),(38,10),(40,17),(44 if strike else 42,20),(36,23)],mid)
        L([(30,11),(32,17),(29,21)],edge);gleam(36,17);L([(39,20),(43,20)],ink)
    elif row in (2,6,10): # boulder, rooted sentinel, shield automaton
        foot(17,23,-1);foot(30,23,1)
        if row==2:
            P([(10,15),(13,7),(24,5),(35,10),(38,21),(31,27),(15,26)],shadow)
            P([(13,9),(24,6),(31,11),(27,17),(14,16)],mid);P([(15,10),(23,8),(25,11),(17,13)],lit,None)
            P([(28,17),(39 if strike else 35,14),(43 if strike else 39,19),(38,25),(30,23)],mid)
            L([(12,17),(19,20),(17,25)],lit);L([(23,7),(25,14),(20,18)],ink);gleam(26,13)
        elif row==6:
            P([(13,26),(14,12),(10,7),(16,9),(19,3),(24,9),(30,5),(30,12),(35,10),(31,26)],shadow)
            P([(17,12),(22,8),(28,13),(26,24),(19,25)],mid)
            for j in range(3):L([(18+j*4,13),(17+j*4,20),(20+j*4,25)],lit)
            P([(14,14),(7,15),(3,22),(10,24),(17,19)],mid);P([(30,13),(40,15),(44 if strike else 40,24),(34,26),(28,20)],mid)
            P([(16,8),(11,3),(19,5),(21,10)],lit);P([(25,9),(31,2),(34,7),(30,12)],lit)
            gleam(22,15)
        else:
            P([(15,8),(23,3),(31,9),(33,24),(23,27),(14,23)],shadow)
            P([(17,10),(23,5),(29,10),(26,17),(19,17)],mid);L([(19,10),(23,7),(27,10)],edge)
            P([(5,13),(12,9),(18,15),(17,25),(10,28),(5,23)],mid);P([(7,15),(12,12),(15,16),(13,23),(9,25),(7,21)],lit)
            P([(30,13),(39 if strike else 36,10),(43 if strike else 39,16),(37,25),(30,22)],mid);L([(32,15),(37,14),(36,21)],edge)
            gleam(23,12);L([(21,21),(25,23)],eye,2)
    elif row==5: # leaf mantis
        for x,side in ((17,-1),(21,1),(30,1)):foot(x,23,side)
        P([(13,22),(8,13),(14,7),(23,12),(25,20),(19,25)],mid)
        L([(13,10),(17,16),(20,21)],lit);P([(21,23),(23,12),(30,8),(34,15),(31,23)],shadow)
        P([(27,13),(27,6),(32,4),(37,9),(34,15)],lit)
        P([(33,14),(39,10 if not strike else 14),(44,15 if strike else 5),(42,20),(34,23),(30,20)],mid)
        L([(34,17),(40,14),(42,10 if not strike else 15)],edge);gleam(32,8)
    elif row==7: # antlered forest sovereign
        for x,side in ((14,-1),(21,1),(30,-1),(34,1)):foot(x,22,side)
        P([(11,16),(7,11),(8,21),(16,25),(30,24),(34,18),(25,13)],mid)
        P([(12,16),(19,12),(28,15),(24,19),(16,20)],lit,None)
        P([(27,18),(29,9),(34,7),(39,10),(40,16),(34,23)],mid)
        L([(30,10),(26,4),(21,2)],edge,2);L([(26,5),(27,1)],edge,2);L([(35,9),(39,3),(43,2)],edge,2);L([(39,4),(37,1)],edge,2)
        P([(16,14),(10,6),(20,8),(24,14)],lit);P([(21,14),(20,4),(26,9),(28,15)],lit);gleam(35,12)
    elif row==9: # crystal scorpion
        for x,side in ((12,-1),(18,1),(24,-1),(29,1)):foot(x,23,side)
        L([(13,20),(7,16),(6,9),(11,5),(19,6)],ink,7);L([(13,20),(7,16),(6,9),(11,5),(19,6)],mid,4)
        P([(16,6),(22,3),(24,9),(19,12)],edge)
        E((10,17,31,25),mid);P([(14,18),(19,12),(24,17),(27,22),(19,24)],lit)
        P([(27,18),(34,14),(40,16),(36,20),(44 if strike else 41,23),(33,26),(28,22)],mid);L([(32,17),(37,17),(35,20)],edge);gleam(29,19)
    elif row==11: # crystalline basilisk
        foot(15,23,-1);foot(32,23,1)
        P([(14,23),(2,22),(7,16),(13,18),(19,22)],shadow)
        P([(12,20),(18,10),(29,11),(35,16),(32,26),(17,26)],mid)
        for x,y in ((16,6),(23,3),(30,7)):
            P([(x-4,y+10),(x-3,y+3),(x,y),(x+5,y+7),(x+3,y+13)],lit);L([(x,y+1),(x,y+9),(x-3,y+11)],edge)
        P([(29,15),(34,8),(40,12),(44 if strike else 42,19),(35,24),(29,21)],mid);P([(31,13),(35,8),(38,13),(35,17)],edge);gleam(38,15);L([(36,20),(41,19)],ink)
    if wind: # local charge glint; no false range telegraph
        x=38+l;y=16+b
        for xx in (x,x+1):
            if im.getpixel((xx,y))[3]:d.point((xx,y),fill=eye)
    # normalize vertical anchor without changing root x, never spill into adjacent cells
    bb=im.getbbox(); body=im.crop(bb)
    if body.width>46 or body.height>30:
        scale=min(46/body.width,30/body.height);body=body.resize((max(1,round(body.width*scale)),max(1,round(body.height*scale))),Image.Resampling.NEAREST)
    # Material-specific small highlights inside silhouette; preserve outline.
    pixels=body.load(); original=body.copy().load()
    from PIL import ImageColor
    material=ImageColor.getrgb(mid)
    for y in range(1,body.height-1):
        for x in range(1,body.width-1):
            if original[x,y][:3]!=material:continue
            if original[x,y-1][3] and original[x-1,y][3] and (x+2*y)%17==0:
                pixels[x,y]=(*tuple(min(255,c+15) for c in material),255)
    out=Image.new('RGBA',(48,32));out.alpha_composite(body,(max(1,min(47-body.width,bb[0]-4)),31-body.height));return out

def build(out=ASSETS):
    atlas=Image.new('RGBA',(96*12,64*12))
    for r in range(12):
        for f in range(12):atlas.alpha_composite(species(r,f).resize((96,64),Image.Resampling.NEAREST),(f*96,r*64))
    atlas.save(out/'deep_monsters.png')

if __name__=='__main__':build()
