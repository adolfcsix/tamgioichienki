"""Original directional glyphs on palette sampled from existing classic skill frames."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'client/assets/ui'
DIRECTIONS=[(x,y) for y in (-1,0,1) for x in (-1,0,1)]

def build():
    normal=Image.open(OUT/'skill_normal.png').convert('RGBA')
    selected=Image.open(OUT/'skill_selected.png').convert('RGBA')
    rim=normal.getpixel((22,2)); highlight=normal.getpixel((22,3)); green=selected.getpixel((22,2))
    pad=Image.new('RGBA',(90*9,90))
    for i,(x,y) in enumerate(DIRECTIONS):
        cell=Image.new('RGBA',(90,90));d=ImageDraw.Draw(cell)
        d.ellipse((1,1,88,88),fill=(25,19,14,180),outline=(83,38,19,235),width=3)
        d.ellipse((5,5,84,84),outline=rim,width=2)
        d.arc((7,7,82,82),200,340,fill=highlight,width=2)
        d.ellipse((27,27,62,62),fill=(23,53,69,215),outline=(151,88,38,230),width=2)
        for vx,vy,poly in [(0,-1,[(45,9),(34,23),(40,23),(40,28),(50,28),(50,23),(56,23)]),(0,1,[(45,80),(34,66),(40,66),(40,61),(50,61),(50,66),(56,66)]),(-1,0,[(9,45),(23,34),(23,40),(28,40),(28,50),(23,50),(23,56)]),(1,0,[(80,45),(66,34),(66,40),(61,40),(61,50),(66,50),(66,56)])]:
            active=(vx!=0 and vx==x) or (vy!=0 and vy==y)
            d.polygon(poly,fill=green if active else (248,222,171,220),outline=(31,25,16,255))
        cx,cy=45+9*x,45+9*y
        d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=green if (x or y) else (151,108,65,245),outline=(24,35,24,255),width=2)
        pad.alpha_composite(cell,(90*i,0))
    jump=Image.new('RGBA',(88,44))
    for i,frame in enumerate([normal,selected]):
        tile=frame.copy();d=ImageDraw.Draw(tile)
        d.arc((9,12,34,36),175,350,fill=(255,231,171,255),width=3)
        d.polygon([(22,8),(12,21),(18,21),(18,27),(26,27),(26,21),(32,21)],fill=(255,239,187,255),outline=(42,31,17,255))
        jump.alpha_composite(tile,(44*i,0))
    return pad,jump

if __name__=='__main__':
    for name,im in zip(('movement_pad','movement_jump'),build()): im.save(OUT/f'{name}.png')
