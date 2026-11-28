"""ART-09C: retouch existing pose atlases, including MIT-derived frog/slime.
Keep all source pose slots and ground anchors. No new combat semantics.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'client/assets'
SOURCES=['mob0','mob1','mob2','advanced_mob0','combat_forest_frog','combat_crystal_slime','elite_mob0','elite_mob1','elite_mob2']
PALETTES=[('#222b38','#5c7281','#a6bec2','#f4d39a'),('#203c31','#497d50','#a6cf84','#edf4b5'),('#302640','#74609d','#b6a1e3','#e9dcff')]

def cell(src,frame,w,h,row=0):
    return src.crop((frame*w,row*h,(frame+1)*w,(row+1)*h)).resize((2*w,2*h),Image.Resampling.NEAREST)

def facet(im):
    # Subpixel-scale lighting on existing pixels, without changing the silhouette.
    out=im.copy();p=im.load();q=out.load()
    for y in range(1,im.height-1):
        for x in range(1,im.width-1):
            r,g,b,a=p[x,y]
            if not a or max(r,g,b)<66:continue
            if not p[x,y-1][3]:k=20
            elif not p[x,y+1][3]:k=-14
            elif (x+2*y)%13==0 and max(r,g,b)-min(r,g,b)>16:k=9
            else:continue
            q[x,y]=(*(max(0,min(255,c+k)) for c in (r,g,b)),a)
    return out

def monster(base,race,role,frame):
    body=facet(base);x0,y0,x1,y1=base.getbbox();cx=(x0+x1)//2
    ink,mid,light,glow=PALETTES[race]
    if role is None or frame>=10:return body
    # Attach decorations to each source pose (no baked root movement).
    back=Image.new('RGBA',body.size);d=ImageDraw.Draw(back)
    top=max(2,y0+5);left=max(1,x0+3);right=min(94,x1-3)
    if role==0: # scout: small directional crest
        d.polygon([(cx-8,top+10),(cx-13,max(1,top-7)),(cx+2,top+1),(cx+8,top+11)],fill=mid,outline=ink)
        d.line((cx-11,max(2,top-5),cx+2,top+4),fill=light,width=2)
    elif role==1: # hunter: sweeping fins, long outline
        d.polygon([(left+12,top+15),(max(1,left-5),top+1),(left+19,top+5),(cx,top+16)],fill=mid,outline=ink)
        d.polygon([(right-17,top+17),(min(94,right+5),top+2),(right-3,top+19)],fill=mid,outline=ink)
        d.line((left+1,top+4,left+17,top+10),fill=light,width=2)
        d.line((right-1,top+6,right-12,top+14),fill=light,width=2)
    elif role==2: # guard: broad angular shoulder plates
        for x in [left+4,right-4]:
            d.polygon([(max(1,x-9),top+10),(x,top+2),(min(94,x+9),top+10),(min(94,x+7),top+27),(max(1,x-7),top+27)],fill=mid,outline=ink)
            d.line((max(2,x-6),top+10,x,top+5,min(93,x+6),top+10),fill=light,width=2)
    else: # elite: triple crown / crest
        d.polygon([(cx-18,top+16),(cx-16,max(1,top-7)),(cx-5,top+3),(cx,max(1,top-10)),(cx+8,top+4),(cx+17,max(1,top-6)),(cx+18,top+16)],fill=mid,outline=ink)
        d.line((cx-14,max(2,top-5),cx-5,top+6,cx,max(2,top-8),cx+8,top+6,cx+15,max(2,top-4)),fill=light,width=2)
    # Prevent decorations extending below the original feet.
    if y1<back.height:ImageDraw.Draw(back).rectangle((0,y1,back.width-1,back.height-1),fill=(0,0,0,0))
    back.alpha_composite(body)
    # Small role emblem, clipped to the original opaque body.
    badge=Image.new('RGBA',body.size);d=ImageDraw.Draw(badge);y=min(y1-5,max(y0+8,(y0+y1)//2))
    if role==2:d.polygon([(cx-7,y),(cx,y-6),(cx+7,y),(cx,y+8)],fill=ink,outline=light);d.line((cx,y-3,cx,y+5),fill=glow,width=2)
    elif role==3:d.polygon([(cx-5,y),(cx,y-5),(cx+5,y),(cx,y+5)],fill=glow,outline=ink)
    else:d.line((cx-5,y,cx+3,y-3),fill=light,width=2)
    badge.putalpha(ImageChops.multiply(badge.getchannel('A'),body.getchannel('A')));back.alpha_composite(badge)
    return back

def boss(base,phase,frame):
    body=facet(base)
    if frame>=10:return body
    ink='#332b39';light='#b9c9bd' if phase==0 else '#d6ac93';gold='#f6d58c' if phase==0 else '#ffad64'
    # Derive pose-local detail from the original stone palette (not a static overlay).
    p=base.load();q=body.load()
    for y in range(2,94):
        for x in range(2,126):
            r,g,b,a=p[x,y]
            if a and 65<=r<=180 and 65<=g<=185 and 55<=b<=165 and abs(r-g)<48:
                if (x+2*y)%29==0 and p[x-1,y][3] and p[x+1,y][3]:q[x,y]=(max(0,r-30),max(0,g-30),max(0,b-30),a)
    d=ImageDraw.Draw(body); y=frame%2*2
    d.line((55,57+y,64,52+y,73,57+y),fill=light,width=2)
    d.polygon([(60,57+y),(64,54+y),(68,57+y),(64,63+y)],fill=gold,outline=ink)
    for x in [38,88]:d.line((x-3,85,x+3,85),fill=gold,width=2)
    if phase==1:
        # Awakened stone horns: different silhouette while retaining the existing anchor.
        back=Image.new('RGBA',body.size);d=ImageDraw.Draw(back)
        for x,side in [(49,-1),(79,1)]:
            d.polygon([(x-6,26+y),(x+side*12,4),(x+side*5,19+y),(x+7,28+y)],fill='#75434a',outline=ink)
            d.line((x+side*11,6,x+side*4,20+y),fill=gold,width=2)
        back.alpha_composite(body);body=back
    return body

def build(out):
    sources=[Image.open(ASSETS/(n+'.png')).convert('RGBA') for n in SOURCES]
    sheet=Image.new('RGBA',(12*96,21*64))
    for row in range(21):
        race=row%3 if row<9 else (row-9)//4;role=None if row<9 else (row-9)%4
        src=sources[row if row<9 else (6+race if role==3 else 3+race)]
        for f in range(12):sheet.alpha_composite(monster(cell(src,f,48,32),race,role,f),(96*f,64*row))
    sheet.save(out/'regional_monsters.png')
    src=Image.open(ASSETS/'boss_phases.png').convert('RGBA');sheet=Image.new('RGBA',(12*128,2*96))
    for phase in range(2):
        for f in range(12):sheet.alpha_composite(boss(cell(src,f,64,48,phase),phase,f),(f*128,phase*96))
    sheet.save(out/'regional_boss.png')

if __name__=='__main__':build(ASSETS)
