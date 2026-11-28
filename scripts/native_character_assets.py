"""Bake the actual MIT hero SVG + animation data, not a redrawn model.
A limited offline adapter for the pinned hero example only, using upstream motion
helpers and CairoSVG for rasterization. Not the full upstream rig_animate CLI.
"""
import copy
import io
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import cairosvg
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'third_party/agent-sprite-forge/native'
sys.path.insert(0, str(SOURCE))
from motion import clip_times, sample_keys, translate, rotate, apply, matrix_angle, solve_two_bone
NS = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', NS[1:-1])
RIG = ET.parse(SOURCE / 'hero.rig.svg').getroot()
ANIM = json.loads((SOURCE / 'hero.anim.json').read_text())
ANCHOR = tuple(map(float, RIG.attrib['data-anchor'].split()))
BONES, SLOTS = {}, []
STYLE = RIG.find(NS + 'style').text
# Only the source tunic/hair/belt palette changes; no geometry or clip edits.
PALETTES = [
    {'#3b5dc9':'#b87642','#29366f':'#73462d','#6b3d2e':'#493245','#73464c':'#947143'},
    {'#3b5dc9':'#4c927b','#29366f':'#305f50','#6b3d2e':'#355344','#73464c':'#a4b569'},
    {'#3b5dc9':'#8273b3','#29366f':'#4f476f','#6b3d2e':'#b7bdd0','#73464c':'#8f6d9a'},
]

def collect(element, parent=None, z=0):
    z = int(element.get('data-z', z))
    if element.tag == NS+'g':
        name = element.attrib['id']
        BONES[name] = (parent, tuple(map(float, element.attrib['data-pivot'].split())))
        for child in element:
            collect(child, name, z)
    elif element.tag != NS+'style':
        SLOTS.append((z, parent, element))
for node in RIG:
    if node.tag == NS+'g': collect(node)
SLOTS.sort(key=lambda slot: slot[0])

def sampled(keys, t, easing='linear'):
    assert easing in ('linear', 'sine'), easing
    keys = [(a, tuple(b) if isinstance(b, list) else b) for a,b in keys]
    return sample_keys(keys, t, (lambda u: (1-math.cos(math.pi*u))/2) if easing=='sine' else (lambda u: u))

def matrices(positions, angles):
    world = {None: np.eye(3)}
    for name,(parent,pivot) in BONES.items():
        world[name] = world[parent] @ translate(*positions.get(name,(0,0))) @ rotate(angles.get(name,0), *pivot)
    return world

def foot_offset(name, angle):
    # Contact geometry from the actual rounded-rectangle foot slot in the source SVG.
    foot = next(el for _,bone,el in SLOTS if bone==name)
    x,y,w,h,r = (float(foot.attrib[k]) for k in ('x','y','width','height','rx'))
    px,py=BONES[name][1]
    a=math.radians(angle); c,s=math.cos(a),math.sin(a)
    return (x+w/2-px)*s+(y+h/2-py)*c + (w/2-r)*abs(s)+(h/2-r)*abs(c)+r+.5

def pose(clip,t):
    pos,ang = {},{}
    for name,track in clip['tracks'].items():
        ease=track.get('ease',clip['ease'])
        if 'translate' in track: pos[name]=sampled(track['translate'],t,ease)
        if 'rotate' in track: ang[name]=sampled(track['rotate'],t,ease)
    for chain in clip['ik'].values():
        root,mid=chain['bones']; end=chain['end']; angle=0
        # Gait target calculation from Poser._target, using source stride/stance/roll/lift.
        ground_y=lambda a: ANCHOR[1]-foot_offset(end,a)
        if 'gait' in chain:
            gait=chain['gait']; cycle=(t+gait['phase'])%1.0; step=clip['stride_world_units']*gait['stance']
            if cycle<gait['stance']:
                x=gait['x']+step/2-step*(cycle/gait['stance']); y=ground_y(0)
            else:
                u=(cycle-gait['stance'])/(1-gait['stance'])
                x=gait['x']-step/2+step*(.5-.5*math.cos(math.pi*u))
                angle=gait['roll']*math.sin(math.pi*u)
                y=ground_y(angle)-gait['lift']*math.sin(math.pi*u)
        else:
            x,y=sampled(chain['target'],t,clip['ease']); y=min(y,ground_y(0))
        world=matrices(pos,ang); parent,p1=BONES[root]; p2=BONES[mid][1]; pe=BONES[end][1]
        hip=apply(world[parent],p1); parent_angle=matrix_angle(world[parent])
        side=(x-hip[0])*chain['pole'][1]-(y-hip[1])*chain['pole'][0]
        first,second,_,clamp=solve_two_bone(hip,(x,y),math.dist(p1,p2),math.dist(p2,pe),side)
        ang[root]=math.degrees(first-math.atan2(p2[1]-p1[1],p2[0]-p1[0]))-parent_angle
        ang[mid]=math.degrees(second-math.atan2(pe[1]-p2[1],pe[0]-p2[0]))-parent_angle-ang[root]
        ang[end]=angle-parent_angle-ang[root]-ang[mid]
    return matrices(pos,ang)

def render(world,palette):
    svg=ET.Element(NS+'svg',{'width':'64','height':'64','viewBox':'0 0 64 64'})
    style=ET.SubElement(svg,NS+'style')
    style.text=re.sub(r'#[0-9a-f]{6}',lambda m:palette.get(m.group(),m.group()),STYLE)
    for _,bone,element in SLOTS:
        matrix=world[bone]; a,b,c,d,e,f=(matrix[0,0],matrix[1,0],matrix[0,1],matrix[1,1],matrix[0,2],matrix[1,2])
        slot=copy.deepcopy(element);slot.set('transform',f'matrix({a:.9f} {b:.9f} {c:.9f} {d:.9f} {e:.9f} {f:.9f})');svg.append(slot)
    # Rasterize authored shapes and snap to source palette for crisp, opaque pixel edges.
    img=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(svg)))).convert('RGBA')
    arr=np.asarray(img).copy(); colors=np.array([tuple(bytes.fromhex(c[1:])) for c in sorted(set(re.findall(r'#[0-9a-f]{6}',style.text)))],dtype=np.int32)
    visible=arr[:,:,3]>=128; pixels=arr[visible,:3].astype(np.int32); nearest=((pixels[:,None,:]-colors[None,:,:])**2).sum(2).argmin(1)
    arr[:]=0; arr[visible,:3]=colors[nearest]; arr[visible,3]=255
    return Image.fromarray(arr)

def build(out):
    atlas=Image.new('RGBA',(12*64,3*64))
    # Clip order forms a stable game import contract: idle 0..3, walk 4..11.
    worlds=[pose(ANIM['clips'][key],t) for key in ('idle','walk') for t in clip_times(ANIM['clips'][key]['frames'],True)]
    for row,palette in enumerate(PALETTES):
        for f,w in enumerate(worlds): atlas.alpha_composite(render(w,palette),(f*64,row*64))
    atlas.save(out/'native_character.png')

if __name__=='__main__': build(ROOT/'client/assets')
