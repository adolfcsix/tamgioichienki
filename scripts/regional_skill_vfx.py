"""Cosmetic, cell-local retouch of existing licensed/project atlases.
Original opaque pixels, source timing, dimensions and anchors are unchanged.
"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageChops
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'client/assets'
GOLD=(255,172,76); GREEN=(108,235,166); VIOLET=(167,130,255); CYAN=(110,211,255)
# source, cell width/height, palettes (one per row or one repeated), radius
SPECS=[('native_laser_bolt',128,32,(GOLD,GREEN,VIOLET),2),
       ('native_hit',136,80,(GOLD,GREEN,VIOLET),2),
       ('native_uppercut',132,128,(GOLD,),3),
       ('pixelfx_arcane_orb',96,80,(CYAN,),2),
       ('combat_projectiles',40,32,(CYAN,GREEN,VIOLET),1),
       ('signature0',48,48,(GOLD,),2),('signature1',48,48,(GREEN,),2),
       ('signature2',48,48,(VIOLET,),2),('pixelfx_heal',64,64,(GREEN,),2)]
def retouch(cell,color,radius):
    alpha=cell.getchannel('A')
    # Only transparent source pixels receive light; all source pixels remain exact.
    spread=alpha.filter(ImageFilter.MaxFilter(2*radius+1)).filter(ImageFilter.GaussianBlur(radius))
    halo=spread.point(lambda a: a*72//255)
    halo=ImageChops.multiply(halo,alpha.point(lambda a: 255 if a==0 else 0))
    # No new glow at cell edges, no adjacent frame contamination.
    halo.paste(0,(0,0,cell.width,1));halo.paste(0,(0,cell.height-1,cell.width,cell.height))
    halo.paste(0,(0,0,1,cell.height));halo.paste(0,(cell.width-1,0,cell.width,cell.height))
    result=Image.new('RGBA',cell.size,(*color,0));result.putalpha(halo)
    result.paste(cell,mask=alpha.point(lambda a: 255 if a else 0))
    return result

def build(out):
    for name,w,h,palettes,radius in SPECS:
        src=Image.open(ASSETS/(name+'.png')).convert('RGBA');sheet=Image.new('RGBA',src.size)
        for y in range(0,src.height,h):
            for x in range(0,src.width,w):
                sheet.paste(retouch(src.crop((x,y,x+w,y+h)),palettes[(y//h)%len(palettes)],radius),(x,y))
        sheet.save(out/('skill_'+name+'.png'))
if __name__=='__main__':build(ASSETS)
