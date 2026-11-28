"""Baked articulated 2D hero rig. MIT-derived pivot/stride data from Agent Sprite Forge.
Original geometry, two-link solver, palette, poses and visible gear masks. No runtime rig dependency.
"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor

REF=json.loads((Path(__file__).resolve().parents[1]/'third_party/agent-sprite-forge/hero_rig_reference.json').read_text())
P=REF['pivots']; W=64; ANCHOR=60; N=18
INK='#222638'
# normal, ascended, fused; three races. Same geometry, different silhouettes by race/form.
COLORS=[
 [('#342c40','#f0bb91','#b86a3c','#434d75','#dcb96c'),('#24514a','#a5ce91','#86518d','#315c53','#bcd88b'),('#b8c6db','#d9a583','#496fa4','#3e425f','#b0e1eb')],
 [('#e8bc5c','#f0bb91','#ac4d38','#554c70','#fff0ad'),('#b0df94','#a5ce91','#376e66','#345f50','#dcffc9'),('#e2c7ff','#d9a583','#67519c','#424262','#f5deff')],
 [('#ffe2a1','#f0bb91','#3b7887','#4b536e','#fce8a1'),('#d4f4da','#a5ce91','#325a94','#315d60','#d6f8e1'),('#f4d7ac','#d9a583','#8b4679','#514363','#f4d4fa')]]
GEAR=[('#9d663c','#e2bb78'),('#526b81','#bdd7d8'),('#685345','#bb9464'),('#826443','#e2b979'),('#244e4a','#bce9ad')]
# Distinct regional gear materials.
REGIONAL_GEAR=[GEAR,
    [('#3c6653','#a9df96'),('#314f48','#8ebd7f'),('#30473f','#8aa98b'),('#3d5141','#b5cb83'),('#32684d','#caffb4')],
    [('#4c5176','#b5e5f1'),('#384b69','#91cce0'),('#353c59','#a8addc'),('#414964','#a8d7e8'),('#465f86','#e0fbff')]]
def tone(c,k):return tuple(max(0,min(255,round(v*k))) for v in ImageColor.getrgb(c))
def xy(a):return tuple(round(v) for v in a)
def offset(a,dx,dy):return (a[0]+dx,a[1]+dy)
def knee(a,b,l1,l2):
    # Analytic two-bone IK: clamp unreachable targets, bend toward right.
    dx,dy=b[0]-a[0],b[1]-a[1]; dist=max(.001,math.hypot(dx,dy)); ux,uy=dx/dist,dy/dist
    d=max(abs(l1-l2)+.01,min(l1+l2-.01,dist)); along=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-along*along))
    return (a[0]+ux*along+uy*h,a[1]+uy*along-ux*h),(a[0]+ux*d,a[1]+uy*d)
def limb(a,angle,length):
    r=math.radians(angle);return (a[0]+math.sin(r)*length,a[1]+math.cos(r)*length)
# pose indexes compatible with existing network FX, including 6 contact/recovery combo frames.
# lean, crouch, front foot dx, back foot dx, front lift, back lift, shoulder arm angles, elbow angles.
POSES=[(0,0,2,-2,0,0,-22,24,65,-35),(0,1,2,-2,0,0,-15,30,55,-45),
 (1,1,-7,8,0,2,38,-42,-30,55),(2,0,0,0,0,5,-5,12,25,-25),
 (1,1,8,-7,2,0,-40,38,55,-30),(2,0,0,0,5,0,12,-5,-25,25),
 (2,-3,6,-5,5,8,-42,55,50,-55),(1,-1,-3,8,8,5,-58,42,85,-20),
 (-2,3,-5,7,0,0,-60,42,88,-35),(5,2,10,-7,0,0,88,-55,88,-15),(1,2,3,-3,0,0,35,-22,45,35),
 (0,0,2,-2,0,0,-22,24,65,-35),
 (5,2,10,-7,0,0,88,-55,95,-10),(1,2,4,-4,0,0,32,-24,58,25),
 (3,3,-6,9,0,0,122,-72,140,24),(0,2,2,-3,0,0,18,-33,65,38),
 (4,2,10,-6,0,0,142,-65,152,-12),(1,1,4,-3,0,0,40,-25,58,25)]

def render(race,form,frame,native_pose=None,ik_solver=None,regional=False,pose_override=None):
    hair,skin,shirt,pants,accent=COLORS[form][race]
    lean,crouch,fx,bx,fl,bl,fa,ba,fe,be=POSES[frame] if pose_override is None else pose_override
    if native_pose is not None:
        # Coordinate adapter: reuse source pose targets on our existing silhouette/gear.
        # Source root lift is visual-only; keep the authoritative ground anchor.
        lean=native_pose['lean'];crouch=native_pose['crouch']
        fx,bx=native_pose['ffx'],native_pose['fbx']
        fl,bl=-native_pose.get('ffy',0),-native_pose.get('fby',0)
    # Sample original upstream hip cycle at four legacy walk indexes.
    if pose_override is None and 2<=frame<=5: crouch=REF['walk']['hips_y'][(frame-2)*2]//2
    im=Image.new('RGBA',(W,W)); tags=Image.new('L',(W,W)); d=ImageDraw.Draw(im); td=ImageDraw.Draw(tags)
    def line(points,col,width,tag=0):
        pts=[xy(p) for p in points]; d.line(pts,fill=col,width=width);td.line(pts,fill=tag,width=width)
    def poly(points,col,tag=0):
        pts=[xy(p) for p in points];d.polygon(pts,fill=col);td.polygon(pts,fill=tag)
    def ellipse(box,col,tag=0):
        box=tuple(round(v) for v in box);d.ellipse(box,fill=col);td.ellipse(box,fill=tag)
    def tube(a,b,color,width,tag):
        line([a,b],INK,width+2);line([a,b],color,width,tag)
        r=width/2;ellipse((a[0]-r,a[1]-r,a[0]+r,a[1]+r),color,tag)
        ellipse((b[0]-r,b[1]-r,b[0]+r,b[1]+r),color,tag)
        line([offset(a,-1,-1),offset(b,-1,-1)],tone(color,1.22) if isinstance(color,str) else color,1,tag)
    hip=offset(P['hips'],lean*.35,crouch-2)
    # Back/front limbs share the exact solver and tagged geometry used for overlay masks.
    for front,dx,lift in [(False,bx,bl),(True,fx,fl)]:
        key='f' if front else 'b';a=offset(hip,P['thigh_'+key][0]-32,0)
        target=(32+dx,56-lift); length=P['shin_'+key][1]-P['thigh_'+key][1]+1.8
        k,end=knee(a,target,length,length)
        if front: front_leg=(a,k,end)
        else:
            tube(a,k,tone(pants,.68),6,3);tube(k,end,tone(pants,.68),5,3)
            ex,ey=end;poly([(ex-4,ey-1),(ex+4,ey-1),(ex+7,ey+2),(ex+7,ey+3),(ex-4,ey+3)],INK)
            poly([(ex-3,ey),(ex+4,ey),(ex+6,ey+2),(ex-3,ey+2)],'#635b66',4)
    shoulder=(32+lean,hip[1]-12)
    def arm(front,angle,elbow):
        a=offset(shoulder,5 if front else -4,4)
        if native_pose is not None:
            key='f' if front else 'b'
            target=(32+native_pose[key+'x'],ANCHOR+native_pose[key+'y'])
            r1,_,h,_=ik_solver(a,target,8,8,-1 if front else 1)
            e=(a[0]+8*math.cos(r1),a[1]+8*math.sin(r1))
        else: e=limb(a,angle,8);h=limb(e,elbow,8)
        tube(a,e,shirt if front else tone(shirt,.65),6,2)
        tube(e,h,skin if front else tone(skin,.75),5,0)
        r=3;ellipse((h[0]-r-1,h[1]-r-1,h[0]+r+1,h[1]+r+1),INK);ellipse((h[0]-r,h[1]-r,h[0]+r,h[1]+r),skin if front else tone(skin,.75),1)
        line([offset(h,-1,-2),offset(h,2,-2)],tone(skin,1.16),1,1)
    if regional and form:
        # Accessories track the shoulder behind the moving limbs.
        sx,sy=shoulder
        sway=max(-3,min(3,round((fx-bx)/5)))
        if race==0:
            for i in range(form):
                x=sx-6;y=sy+i*5
                poly([(x,y-1),(x-7,y+1),(x-11+sway,y+7),(x-4,y+5),(x,y+3)],INK)
                poly([(x-1,y+1),(x-6,y+2),(x-9+sway,y+6),(x-4,y+4)],accent,2)
        elif race==1:
            for i in range(1+form):
                x=sx-7-i*2;y=sy+i*3
                poly([(x+2,y-2),(x-6,y-4),(x-8+sway,y+4),(x-1,y+8),(x+3,y+2)],INK)
                poly([(x+1,y-1),(x-5,y-2),(x-6+sway,y+3),(x-1,y+6),(x+1,y+2)],tone(shirt,1.1+i*.16),2)
                line([(x-4,y),(x-1,y+3),(x+1,y+2)],accent,1,2)
        else:
            for i in range(1+form):
                x=sx-9-i*2;y=sy+i*4
                poly([(x+3,y+4),(x-4,y-1),(x-5,y-7),(x+1,y-3),(x+4,y+1)],INK)
                poly([(x+1,y+2),(x-3,y-1),(x-3,y-5),(x,y-2)],tone(hair,.78),2)
                line([(x-3,y-4),(x-1,y-1),(x+1,y+1)],accent,1,2)
    arm(False,ba,be)
    a,k,end=front_leg;tube(a,k,pants,7,3);tube(k,end,pants,6,3);ex,ey=end
    poly([(ex-5,ey-1),(ex+4,ey-1),(ex+8,ey+2),(ex+8,ey+3),(ex-5,ey+3)],INK)
    poly([(ex-4,ey),(ex+4,ey),(ex+6,ey+1),(ex+6,ey+2),(ex-4,ey+2)],'#877a78',4)
    line([(ex-3,ey),(ex+4,ey)],'#b4aaa1',1,4)
    sx,sy=shoulder;hx,hy=hip
    poly([(sx-7,sy-1),(sx-2,sy-4),(sx+5,sy-3),(sx+9,sy+2),(hx+6,hy+3),(hx-7,hy+3),(sx-9,sy+4)],INK)
    poly([(sx-6,sy),(sx-2,sy-3),(sx+4,sy-2),(sx+7,sy+2),(hx+5,hy+1),(hx-6,hy+1),(sx-7,sy+4)],shirt,2)
    poly([(sx-5,sy),(sx-1,sy-2),(sx+1,sy+7),(hx-3,hy)],tone(shirt,1.28),2)
    line([(sx+5,sy+2),(hx+3,hy-1)],tone(shirt,.7),2,2)
    line([(hx-6,hy),(hx+5,hy)],accent,2,2)
    if regional:
        # Clothing panels follow the existing shoulder/hip joints. Same semantic
        # garment tag, so an equipped shirt covers the new art exactly.
        if race==0:
            # Crossed martial-arts jacket and tied sash.
            poly([(sx-5,sy-1),(sx-1,sy-2),(hx+2,hy-1),(hx,hy)],tone(shirt,.64),2)
            line([(sx+3,sy),(hx-2,hy-2)],tone(shirt,1.40),1,2)
            line([(hx-5,hy),(hx+5,hy)],accent,2,2)
        elif race==1:
            # Leaf-shaped shoulder mantle and a curved chest seam.
            poly([(sx-7,sy+1),(sx-4,sy-4),(sx+2,sy-2),(sx-1,sy+4),(sx-5,sy+6)],tone(shirt,.67),2)
            line([(sx-5,sy+3),(sx-3,sy),(sx,sy-1)],accent,1,2)
            poly([(hx-5,hy-3),(hx-2,hy-6),(hx+1,hy-3),(hx-2,hy)],tone(shirt,1.35),2)
        else:
            # Faceted mineral cuirass, short angular pauldrons.
            poly([(sx-8,sy+1),(sx-5,sy-4),(sx+1,sy-2),(sx-1,sy+3)],INK,2)
            poly([(sx-6,sy),(sx-4,sy-2),(sx-1,sy-1),(sx-2,sy+2)],tone(shirt,1.5),2)
            poly([(sx+2,sy+1),(sx+5,sy+4),(hx+2,hy-1),(hx-1,hy-4)],tone(shirt,.62),2)
            line([(sx+2,sy+2),(hx+1,hy-3)],accent,1,2)
    # Radar badge is anchored to visible chest, not a fixed screen location.
    badge=(round(sx+2),round(sy+5))
    # Distinct head silhouette and asymmetrical face at 3/4 angle.
    cx,cy=sx+1,max(18,sy-10)
    ellipse((cx-10,cy-10,cx+10,cy+10),INK);ellipse((cx-9,cy-9,cx+9,cy+9),skin)
    poly([(cx-7,cy+2),(cx-3,cy+7),(cx+4,cy+8),(cx+8,cy+3),(cx+5,cy+8),(cx-3,cy+9)],tone(skin,.76))
    if race==1:poly([(cx-8,cy),(cx-14,cy-4),(cx-11,cy+4),(cx-6,cy+5)],INK);poly([(cx-8,cy),(cx-12,cy-2),(cx-10,cy+3)],skin)
    if race==0:shape=[(-11,1),(-12,-7),(-7,-13),(-3,-11),(1,-16),(5,-11),(10,-13),(12,-5),(8,-3),(4,-6),(0,-2),(-6,-5),(-7,2)]
    elif race==1:shape=[(-11,0),(-12,-6),(-8,-11),(-4,-14),(0,-10),(4,-13),(10,-9),(12,-4),(6,-5),(0,-3),(-6,-4),(-8,2)]
    else:shape=[(-11,0),(-12,-6),(-8,-12),(-1,-13),(5,-10),(10,-13),(12,-6),(8,-3),(3,-6),(-2,-3),(-7,-4),(-8,2)]
    if form:shape=[(x,y-(2+form) if y<-9 else y) for x,y in shape]
    poly([offset((cx,cy),x,y*.78 if y<0 else y) for x,y in shape],INK)
    poly([offset((cx,cy),x,y*.78 if y<0 else y) for x,y in [(-9,-2),(-10,-6),(-6,-11),(-3,-9),(1,-13-form),(5,-9),(9,-10),(10,-6),(6,-5),(2,-7),(-3,-4),(-7,-5)]],hair)
    line([offset((cx,cy),-8,-7),offset((cx,cy),-5,-9),offset((cx,cy),-1,-7)],tone(hair,1.28),2)
    line([offset((cx,cy),3,-8-form*.7),offset((cx,cy),7,-6)],tone(hair,1.25),1)
    if form==2:line([offset((cx,cy),-8,-3),offset((cx,cy),-4,-3)],accent,2)
    for ex in (1,6):
        line([offset((cx,cy),ex,0),offset((cx,cy),ex+2,0)],INK,2)
        line([offset((cx,cy),ex,1),offset((cx,cy),ex,2)],'#fff2df',1)
    line([offset((cx,cy),4,5),offset((cx,cy),7,4)],tone(skin,.57),1)
    if race==2:line([offset((cx,cy),-6,-3),offset((cx,cy),-4,-5)],accent,1)
    if regional:
        # Head details are part of the body, not equipment or an overlay.
        # Preserve the source pivots/grounding; distinct motifs travel with every pose.
        if race==0:
            poly([offset((cx,cy),x,y) for x,y in [(-10,-5),(-8,-11),(-4,-8),(0,-14),(3,-9),(8,-11),(9,-5),(3,-6),(-2,-3),(-7,-4)]],INK)
            poly([offset((cx,cy),x,y) for x,y in [(-8,-6),(-7,-9),(-4,-6),(0,-12),(2,-7),(7,-9),(7,-6),(2,-5),(-2,-4)]],hair)
            line([offset((cx,cy),-7,-7),offset((cx,cy),-4,-5)],tone(hair,1.65),1)
            line([offset((cx,cy),0,-10),offset((cx,cy),2,-7)],tone(hair,1.55),1)
            line([offset((cx,cy),-6,-3),offset((cx,cy),5,-3)],accent,2)
            line([offset((cx,cy),-9,-3),offset((cx,cy),-12,-5)],accent,1)
        elif race==1:
            # Asymmetric leaf crest and long pointed ear.
            poly([offset((cx,cy),x,y) for x,y in [(-10,-4),(-12,-12),(-7,-9),(-3,-16),(0,-10),(5,-13),(9,-8),(5,-5),(-3,-4)]],INK)
            poly([offset((cx,cy),x,y) for x,y in [(-9,-6),(-10,-10),(-6,-7),(-3,-13),(-1,-8),(4,-11),(7,-8),(3,-6),(-3,-5)]],hair)
            line([offset((cx,cy),-3,-12),offset((cx,cy),-4,-6)],tone(hair,1.6),1)
            poly([offset((cx,cy),x,y) for x,y in [(-8,-1),(-15,-5),(-12,4),(-7,6)]],INK)
            poly([offset((cx,cy),x,y) for x,y in [(-9,0),(-13,-3),(-11,3),(-8,4)]],skin)
            line([offset((cx,cy),-11,2),offset((cx,cy),-9,3)],accent,1)
        else:
            # Angular crystal crown, with three distinct mineral facets.
            poly([offset((cx,cy),x,y) for x,y in [(-11,-3),(-12,-9),(-8,-13),(-4,-11),(0,-16),(4,-11),(9,-13),(11,-6),(6,-4),(-3,-5)]],INK)
            poly([offset((cx,cy),x,y) for x,y in [(-10,-5),(-10,-9),(-8,-11),(-5,-7),(-2,-6)]],tone(hair,.75))
            poly([offset((cx,cy),x,y) for x,y in [(-4,-7),(0,-14),(3,-10),(2,-6)]],hair)
            poly([offset((cx,cy),x,y) for x,y in [(4,-6),(8,-11),(9,-7),(6,-5)]],tone(hair,.83))
            line([offset((cx,cy),0,-12),offset((cx,cy),0,-8)],accent,1)
            line([offset((cx,cy),-7,1),offset((cx,cy),-5,4)],accent,1)
        # Form-specific insignia, distinct at the actual pixel scale.
        if form==1:
            line([offset((cx,cy),-3,-5),offset((cx,cy),-1,-5)],'#fff2cc',1)
        elif form==2:
            line([offset((cx,cy),-5,-5),offset((cx,cy),-1,-5)],accent,2)
            line([offset((cx,cy),-3,-6),offset((cx,cy),-3,-4)],'#fff2df',1)
        if form:
            if race==0:
                crest=[(-11,-5),(-14,-11),(-10,-10),(-10,-15),(-5,-12),(-3,-6)]
                inner=[(-11,-7),(-12,-10),(-9,-9),(-9,-13),(-6,-10),(-5,-7)]
            elif race==1:
                crest=[(-8,-7),(-12,-16),(-6,-14),(-3,-10),(1,-16),(4,-13),(2,-6)]
                inner=[(-7,-8),(-10,-14),(-6,-12),(-3,-8),(1,-14),(2,-12),(1,-7)]
            else:
                crest=[(-5,-8),(-4,-14),(0,-17),(4,-13),(5,-7),(0,-4)]
                inner=[(-3,-9),(-3,-13),(0,-15),(3,-12),(3,-8),(0,-6)]
            poly([offset((cx,cy),x,y) for x,y in crest],INK)
            poly([offset((cx,cy),x,y) for x,y in inner],hair)
            if race==2:line([offset((cx,cy),0,-14),offset((cx,cy),0,-7)],accent,1)
            if form==2:
                outer=[(3,-8),(7,-15),(12,-12),(10,-9),(13,-6),(7,-4)]
                fill=[(5,-8),(7,-13),(10,-11),(8,-9),(11,-7),(7,-6)]
                poly([offset((cx,cy),x,y) for x,y in outer],INK)
                poly([offset((cx,cy),x,y) for x,y in fill],hair)
    arm(True,fa,fe)
    overlays=[Image.new('RGBA',(W,W)) for _ in range(5)]
    for y in range(W):
        for x in range(W):
            tag=tags.getpixel((x,y));p=im.getpixel((x,y))
            if tag in (1,2,3,4) and p[3]:
                dark,light=(REGIONAL_GEAR[race] if regional else GEAR)[tag-1]
                if regional:
                    lo=ImageColor.getrgb(dark);hi=ImageColor.getrgb(light)
                    v=max(.12,min(.92,(sum(p[:3])/3-45)/150))
                    col=tuple(round(a+(b-a)*v) for a,b in zip(lo,hi))
                else:
                    col=ImageColor.getrgb(light if (sum(p[:3])/3>125 or (x+y)%7==0) else dark)
                overlays[tag-1].putpixel((x,y),(*col,255))
    for dy in range(-1,2):
        for dx in range(-1,2):
            x,y=badge[0]+dx,badge[1]+dy
            if tags.getpixel((x,y))==2:overlays[4].putpixel((x,y),(*ImageColor.getrgb((REGIONAL_GEAR[race] if regional else GEAR)[4][1 if dx==0 or dy==0 else 0]),255))
    if frame==11:
        # Rigid whole-body fall (all layers transformed identically), then ground-align.
        box=im.getbbox();im=im.rotate(90,expand=False);box=im.getbbox();shift=(round((64-box[0]-box[2])/2),ANCHOR-box[3]);
        def reposition(src):
            dst=Image.new('RGBA',(W,W));dst.alpha_composite(src,shift);return dst
        im=reposition(im);overlays=[reposition(o.rotate(90,expand=False)) for o in overlays]
    else:
        # Plant at existing ground anchor; jump poses preserve feet relative to server position.
        shift=ANCHOR-im.getbbox()[3]
        def reposition(src):
            dst=Image.new('RGBA',(W,W));dst.alpha_composite(src,(0,shift));return dst
        im=reposition(im);overlays=[reposition(o) for o in overlays]
    return im,overlays

def build(out):
    heroes=Image.new('RGBA',(N*W,9*W));gear=Image.new('RGBA',(N*W,45*W))
    for form in range(3):
        for race in range(3):
            for frame in range(N):
                hero,overlays=render(race,form,frame);heroes.alpha_composite(hero,(frame*W,(form*3+race)*W))
                # Store each form separately to preserve occlusion and defeated anchor.
                for slot,layer in enumerate(overlays):gear.alpha_composite(layer,(frame*W,((form*3+race)*5+slot)*W))
    heroes.save(out/'rig_heroes.png');gear.save(out/'rig_equipment.png')
