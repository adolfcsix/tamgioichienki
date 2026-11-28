"""Native-player candidate: exact source SVG, full idle/walk clips, existing game
combat pose mapping. Same z-ordered SVG geometry drives body and equipment masks.
No new model geometry. The full upstream renderer is not bundled.
"""
import copy, io, json, math, subprocess, xml.etree.ElementTree as ET
from PIL import Image
import numpy as np
import cairosvg
from native_character_assets import (ROOT, NS, BONES, SLOTS, ANIM, pose, matrices, render,
    clip_times, apply, matrix_angle, solve_two_bone, foot_offset)
from hero_rig_assets import COLORS, GEAR, POSES, tone

SIZE=64; ANCHOR=59; FRAMES=24

def palette(race,form):
    hair,skin,shirt,pants,accent=COLORS[form][race]
    def dark(c): return '#%02x%02x%02x'%tone(c,.68)
    return {'#6b3d2e':hair,'#f0b98c':skin,'#c8845e':dark(skin),
            '#3b5dc9':shirt,'#29366f':dark(shirt),'#73464c':accent,
            '#4a5a85':pants,'#333c57':dark(pants)}

def point_chain(pos,ang,root,mid,end,target,end_angle=0):
    world=matrices(pos,ang);parent,p1=BONES[root];p2=BONES[mid][1]
    pe=BONES[end][1] if end else (p2[0],p2[1]+5)
    hip=apply(world[parent],p1); pa=matrix_angle(world[parent]);
    a,b,_,_=solve_two_bone(hip,target,math.dist(p1,p2),math.dist(p2,pe),-1)
    ang[root]=math.degrees(a-math.atan2(p2[1]-p1[1],p2[0]-p1[0]))-pa
    ang[mid]=math.degrees(b-math.atan2(pe[1]-p2[1],pe[0]-p2[0]))-pa-ang[root]
    if end:ang[end]=end_angle-pa-ang[root]-ang[mid]

def action_world(frame,source=None):
    # Adapter for actions absent from the source hero.anim.json; reuse the game's existing poses,
    # or the verified native PixelFX uppercut targets for its two contact/recovery frames.
    lean,crouch,fx,bx,fl,bl,fa,ba,fe,be=POSES[frame]
    if source:
        lean,crouch=source['lean'],source['crouch'];fx,bx=source['ffx'],source['fbx'];fl,bl=-source.get('ffy',0),-source.get('fby',0)
    pos={'hips':(0,crouch*.65),'torso':(lean*.5,0)};ang={'torso':lean*2,'head':-lean}
    for side,dx,lift,a,e in [('f',fx,fl,fa,fe),('b',bx,bl,ba,be)]:
        point_chain(pos,ang,'thigh_'+side,'shin_'+side,'foot_'+side,(32+dx*.7,ANCHOR-foot_offset('foot_'+side,0)-lift*.65))
        if source:
            point_chain(pos,ang,'arm_'+side,'fore_'+side,None,(32+source[side+'x']*.7,ANCHOR+source[side+'y']*.8))
        else:
            ang['arm_'+side]=-a;ang['fore_'+side]=a-e
    return matrices(pos,ang)

# Slot id is semantic, independent of palette; source z-order resolves overlaps.
MASK_COLORS=['#ff0000','#00ff00','#0000ff','#ffff00','#000000']
def slot_id(bone,el):
    c=el.get('class','')
    if bone.startswith('fore_'):return 0
    if 'c-tunic' in c or 'c-belt' in c:return 1
    if 'c-pants' in c:return 2
    if 'c-boot' in c:return 3
    return 4

def mask_image(world):
    svg=ET.Element(NS+'svg',{'width':'64','height':'64','viewBox':'0 0 64 64'})
    for _,bone,el in SLOTS:
        m=world[bone];slot=copy.deepcopy(el);slot.attrib.pop('class',None)
        slot.set('fill',MASK_COLORS[slot_id(bone,el)])
        if 'c-out' in el.get('class',''):slot.set('stroke','#000000');slot.set('stroke-width','1')
        slot.set('transform',f'matrix({m[0,0]:.9f} {m[1,0]:.9f} {m[0,1]:.9f} {m[1,1]:.9f} {m[0,2]:.9f} {m[1,2]:.9f})');svg.append(slot)
    a=np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(svg)))).convert('RGBA'))
    colors=np.array([tuple(bytes.fromhex(c[1:])) for c in MASK_COLORS],dtype=np.int32)
    return ((a[:,:,:3].astype(np.int32)[:,:,None,:]-colors[None,None,:,:])**2).sum(3).argmin(2)

def align(img,layers,fallen):
    if fallen:
        img=img.rotate(90); layers=[l.rotate(90) for l in layers]
    b=img.getbbox();dx=round((64-b[0]-b[2])/2) if fallen else 0;dy=ANCHOR-b[3]
    def move(i):
        d=Image.new('RGBA',(64,64));d.paste(i,(dx,dy));return d
    return move(img),[move(l) for l in layers]

def body_layers(world,pal,tags,fallen):
    im=render(world,pal);a=np.asarray(im);layers=[]
    for n,(dark,light) in enumerate(GEAR[:4]):
        visible=(tags==n)&(a[:,:,3]==255)
        out=np.zeros_like(a);shade=np.array(tuple(bytes.fromhex(dark[1:])),dtype=np.uint8);hi=np.array(tuple(bytes.fromhex(light[1:])),dtype=np.uint8)
        out[visible,:3]=shade;out[visible & (a[:,:,:3].mean(2)>125),:3]=hi;out[visible,3]=255
        layers.append(Image.fromarray(out))
    badge=np.zeros_like(a);x,y=map(round,apply(world['torso'],(33,31)))
    for dy in range(-1,2):
        for dx in range(-1,2):
            xx,yy=x+dx,y+dy
            if 0<=xx<64 and 0<=yy<64 and tags[yy,xx]==1 and a[yy,xx,3]==255:
                badge[yy,xx]=(*bytes.fromhex(GEAR[4][1 if dx==0 or dy==0 else 0][1:]),255)
    layers.append(Image.fromarray(badge))
    return align(im,layers,fallen)

def build(out):
    js=ROOT/'third_party/pixelfx/native/src/fx/melee/uppercut.js'
    source=dict(json.loads(subprocess.check_output(['node','--input-type=module','-e',f'import {{act}} from {json.dumps(js.as_uri())}; console.log(JSON.stringify(act.poses.filter(p=>[0.076,0.6].includes(p[0])).map(p=>[p[0],p[1]])));'])))
    worlds=[pose(ANIM['clips'][k],t) for k in ('idle','walk') for t in clip_times(ANIM['clips'][k]['frames'],True)]
    worlds += [action_world(f,source.get(.076 if f==16 else .6) if f in (16,17) else None) for f in range(6,18)]
    assert len(worlds)==FRAMES
    masks=[mask_image(w) for w in worlds]
    hero=Image.new('RGBA',(FRAMES*64,9*64));gear=Image.new('RGBA',(FRAMES*64,45*64))
    for form in range(3):
        for race in range(3):
            row=form*3+race
            for f,w in enumerate(worlds):
                im,layers=body_layers(w,palette(race,form),masks[f],f==17)
                hero.paste(im,(f*64,row*64))
                for s,layer in enumerate(layers):gear.paste(layer,(f*64,(row*5+s)*64))
    hero.save(out/'native_player.png');gear.save(out/'native_player_gear.png')

if __name__=='__main__':build(ROOT/'client/assets')
