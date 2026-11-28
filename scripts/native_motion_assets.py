"""Source charge release and landing acts retargeted to the pinned hero SVG.
Source positions and hit-stop are not applied to authoritative world movement.
Preparation frames are review-only; gameplay begins at confirmed release/contact.
"""
import json, subprocess
from PIL import Image
from native_player_assets import ROOT, action_world, mask_image, body_layers, palette

TIMES={0:(-.36,0,.8,1.59,1.6,1.7,1.82,1.95,2.1,2.3,2.5,2.7),
       1:(-.26,-.01,0,.13,.26,.39,.55,.7,.82,.95,1.1,1.3)}
PRE=(4,2)
FRAMES=24

def samples(kind):
    base=ROOT/'third_party/pixelfx/native/src'
    js=base/'acts'/('charge-up.js' if kind==0 else 'heavy-landing.js')
    code=f'''import {{act}} from {json.dumps(js.as_uri())};
import {{poseAt}} from {json.dumps((base/'core/act_pose.js').as_uri())};
const stand={{lean:0,crouch:0,yaw:0,fx:-3,fy:-15,bx:5,by:-15,ffx:-2,ffy:-4,fbx:3,fby:-4}};
console.log(JSON.stringify({json.dumps(TIMES[kind])}.map(t=>({{...stand,...poseAt(act.poses,t)}}))));'''
    return json.loads(subprocess.check_output(['node','--input-type=module','-e',code]))

def build(out):
    worlds=[action_world(8,p) for kind in (0,1) for p in samples(kind)]
    masks=[mask_image(w) for w in worlds]
    h=Image.new('RGBA',(FRAMES*64,9*64));g=Image.new('RGBA',(FRAMES*64,45*64))
    for row in range(9):
        for f,w in enumerate(worlds):
            im,layers=body_layers(w,palette(row%3,row//3),masks[f],False)
            h.paste(im,(f*64,row*64))
            for slot,layer in enumerate(layers):g.paste(layer,(f*64,(row*5+slot)*64))
    h.save(out/'native_motion.png');g.save(out/'native_motion_gear.png')

if __name__=='__main__':build(ROOT/'client/assets')
