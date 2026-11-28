"""Pose-specific back accessories for existing tier-3 chest gear, no new items.
Original pixel geometry, anchored to existing chest coverage; draw behind the body.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
PAIRS={
 'rig_equipment':'rig_heroes','regional_hero_equipment':'regional_heroes',
 'regional_uppercut_equipment':'regional_uppercut_hero','regional_locomotion_gear':'regional_locomotion',
 'regional_motion_gear':'regional_motion','regional_cast_gear':'regional_cast',
 'regional_finisher_gear':'regional_finisher','native_uppercut_gear':'native_uppercut_hero',
 'native_player_gear':'native_player','native_motion_gear':'native_motion',
 'native_cast_gear':'native_cast','native_animation_uppercut_gear':'native_animation_uppercut',
}

def accessory(chest,body,race):
    im=Image.new('RGBA',(64,64)); box=chest.getbbox()
    if not box or not body.getbbox(): return im
    l,t,r,b=box
    # Find a point on the rear upper torso, not on a hand or the head.
    a=chest.getchannel('A'); y=min(b-1,t+max(2,(b-t)//3))
    points=[x for x in range(l,r) if a.getpixel((x,y))]
    if not points:return im
    x=min(points)+2
    # Stride and crouch shift the trail, but the garment never crosses the foot anchor.
    lean=max(-3,min(3,round((l+r)/2-32)))
    tail=max(2,x-12-lean); end=min(56,y+17)
    d=ImageDraw.Draw(im)
    if race==0:
        d.polygon([(x+3,y-2),(x-2,y-1),(tail,y+5),(tail-2,end),(tail+5,end-4),(x+1,y+7)],fill='#30283e')
        d.polygon([(x+1,y),(tail+1,y+6),(tail,end-2),(tail+4,end-6),(x-1,y+6)],fill='#a94736')
        d.line([(x,y+1),(tail+2,y+6),(tail+1,end-3)],fill='#f4c47b',width=1)
        d.line([(tail+3,end-7),(tail+5,end-8),(x-1,y+5)],fill='#d67450')
    elif race==1:
        d.polygon([(x+3,y-2),(x-3,y-2),(tail-1,y+1),(tail+2,y+6),(tail-2,y+10),(tail+3,y+12),(tail+1,end),(x,y+11),(x+2,y+4)],fill='#213d39')
        d.polygon([(x,y),(tail+1,y+2),(tail+5,y+7),(tail+1,y+10),(tail+5,y+12),(tail+3,end-3),(x-1,y+9)],fill='#588b55')
        d.line([(x,y+1),(tail+5,y+7),(tail+3,end-4)],fill='#cbe59d')
        d.line([(tail+5,y+7),(tail+1,y+3)],fill='#9cc980')
        d.line([(tail+5,y+12),(tail+1,y+10)],fill='#9cc980')
    else:
        d.polygon([(x+3,y-2),(x-2,y-3),(tail-2,y-4),(tail+1,y+2),(tail-3,y+7),(tail+3,y+9),(tail+1,end-2),(x-1,y+12),(x+2,y+5)],fill='#303552')
        d.polygon([(x,y-1),(tail,y-2),(tail+4,y+3),(tail,y+6),(tail+5,y+8),(tail+4,end-5),(x-1,y+9)],fill='#657eab')
        d.line([(tail,y-2),(tail+4,y+3),(x,y-1)],fill='#c6f3ff')
        d.line([(tail,y+6),(tail+5,y+8),(tail+4,end-5)],fill='#9be4f1')
        d.line([(x,y+2),(tail+5,y+8)],fill='#9b9bd8')
    # Explicit bounds, including fallback sprites with unusual attack poses.
    im.paste((0,0,0,0),(0,0,2,64)); im.paste((0,0,0,0),(62,0,64,64));im.paste((0,0,0,0),(0,57,64,64))
    return im

def build(out):
    width=1024; x=y=shelf=0; placements=[]; seen={}; meta={}
    def pack(im):
        nonlocal x,y,shelf
        box=im.getbbox()
        if not box:return []
        ox,oy,r,b=box; crop=im.crop(box);w,h=crop.size;key=(crop.size,crop.tobytes())
        if key not in seen:
            if x+w+2>width:x=0;y+=shelf;shelf=0
            seen[key]=(x+1,y+1);placements.append((crop,seen[key]));x+=w+2;shelf=max(shelf,h+2)
        return [*seen[key],w,h,ox,oy]
    for gear,hero in PAIRS.items():
        g=Image.open(out/(gear+'.png')).convert('RGBA');h=Image.open(out/(hero+'.png')).convert('RGBA');cols=h.width//64;rows=h.height//64
        assert g.size==(h.width,h.height*5)
        cells=[]
        for row in range(rows):
            for f in range(cols):
                chest=g.crop((f*64,(row*5+1)*64,(f+1)*64,(row*5+2)*64));body=h.crop((f*64,row*64,(f+1)*64,(row+1)*64))
                cells.append([pack(accessory(chest,body,race)) for race in range(3)])
        meta[hero]={'cols':cols,'cells':cells}
    atlas=Image.new('RGBA',(width,max(1,y+shelf)));assert atlas.height<=4096,atlas.size
    for crop,pos in placements:atlas.paste(crop,pos)
    atlas.save(out/'cosmetic_mantles.png');(out/'cosmetic_mantles.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
if __name__=='__main__':build(ROOT/'client/assets')
