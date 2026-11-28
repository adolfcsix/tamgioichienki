"""Pose-aligned equipment finishes, packed tightly without expanding body masks.
All geometry derives from the project's existing visible gear layers.
"""
import json
from pathlib import Path
from PIL import Image, ImageColor
ROOT=Path(__file__).resolve().parents[1]
NAMES=('rig_equipment','regional_hero_equipment','regional_uppercut_equipment','regional_locomotion_gear','regional_motion_gear','regional_cast_gear','regional_finisher_gear','native_uppercut_gear','native_player_gear','native_motion_gear','native_cast_gear','native_animation_uppercut_gear')
PALETTES=(('#473845','#b38a58','#ffdfa0'),('#28483d','#649666','#dbf5ae'),('#353751','#7287bd','#d5f9ff'))
STEEL=('#303e50','#8395ab','#e4e9e8')
def race_for(name,row):
    if 'cast' in name:return row//3+1
    if 'uppercut' in name or 'finisher' in name:return 0
    return row%3

def finish(cell,tier,race,slot):
    """Inset bevels, panel seams and race-specific motifs within existing coverage."""
    out=cell.copy(); p=out.load(); a=cell.getchannel('A'); w,h=cell.size
    dark,mid,light=map(ImageColor.getrgb, STEEL if tier==2 else PALETTES[race]);
    def inside(x,y):return 0<=x<w and 0<=y<h and a.getpixel((x,y))>0
    for y in range(h):
        for x in range(w):
            r,g,b,alpha=cell.getpixel((x,y))
            if not alpha:continue
            # Preserve original light/shadow and dark border, then engrave panel geometry.
            if not inside(x-1,y) or not inside(x,y-1): col=light
            elif not inside(x+1,y) or not inside(x,y+1): col=dark
            else:
                lum=(r*3+g*6+b)//10
                col=tuple((m*2+c)//3 for m,c in zip(mid,(r,g,b)))
                if tier==2: seam=(y+slot*2)%5==0; edge=(x+slot)%6==0
                elif race==0: seam=(x+y+slot)%7==0;edge=(y-slot)%6==0
                elif race==1: seam=(x+2*y+slot)%7==0;edge=(2*x-y)%9==0
                else: seam=(x-y+slot)%6==0;edge=(x+y)%8==0
                if seam:col=light
                elif edge:col=dark
                elif lum>180:col=tuple((m+l)//2 for m,l in zip(mid,light))
            p[x,y]=(*col,alpha)
    return out

def build(out):
    meta={}
    for name in NAMES:
        source=Image.open(out/(name+'.png')).convert('RGBA'); cols=source.width//64;rows=source.height//64
        # Shelf pack with 1px gutter. Reuse identical cropped images within each atlas.
        width=1024; x=y=shelf=0; placements=[]; seen={}; entries=[]
        def pack(im):
            nonlocal x,y,shelf
            key=(im.size,im.tobytes())
            if key in seen:return seen[key]
            w,h=im.size
            if x+w+2>width:x=0;y+=shelf;shelf=0
            pos=(x+1,y+1);placements.append((im,pos));seen[key]=pos
            x+=w+2;shelf=max(shelf,h+2);return pos
        for row in range(rows):
            for f in range(cols):
                cell=source.crop((f*64,row*64,(f+1)*64,(row+1)*64)); bbox=cell.getbbox()
                if not bbox:entries.append([]);continue
                ox,oy,X,Y=bbox; crop=cell.crop(bbox);w,h=crop.size
                # Choose a visible pixel near the centre; never mark bare skin or background.
                visible=[(i,j) for j in range(h) for i in range(w) if crop.getpixel((i,j))[3]]
                ax,ay=min(visible,key=lambda p:(p[0]-(w-1)/2)**2+(p[1]-(h-1)/2)**2)
                p2=pack(finish(crop,2,race_for(name,row//5),row%5));p3=pack(finish(crop,3,race_for(name,row//5),row%5))
                entries.append([*p2,*p3,w,h,ox,oy,ax+ox,ay+oy])
        atlas=Image.new('RGBA',(width,max(1,y+shelf)))
        assert atlas.height<=4096,(name,atlas.size)
        for im,pos in placements:atlas.paste(im,pos)
        atlas.save(out/('wearable_'+name+'.png'))
        meta[name]={'cols':cols,'cells':entries}
    (out/'wearable_layout.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
if __name__=='__main__':build(ROOT/'client/assets')
