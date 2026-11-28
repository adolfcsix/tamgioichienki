"""Retarget source Heal/Arcane Beam acts with original PixelFX pose sampler.
Only existing server-confirmed signature casts select the playable samples.
No upstream target hits or displacement are applied to the network simulation.
"""
import json, subprocess
from PIL import Image
from native_player_assets import ROOT, action_world, mask_image, body_layers, palette

# Each row is 3 review/preparation samples + 12 post-confirmation samples.
TIMES={1:(-.30,-.15,-.04,0,.16,.32,.5,.64,.78,.95,1.2,1.4,1.55,1.7,1.9),
       2:(-.62,-.3,-.04,0,.1,.2,.3,.4,.5,.6,.75,.9,1.0,1.1,1.2)}
PRE=3
FRAMES=15

def samples(race):
    base=ROOT/'third_party/pixelfx/native/src'
    js=base/'acts'/('heal.js' if race==1 else 'arcane-beam.js')
    sampler=base/'core/act_pose.js'
    code=f'''import {{act}} from {json.dumps(js.as_uri())};
import {{poseAt}} from {json.dumps(sampler.as_uri())};
const times={json.dumps(TIMES[race])};
const stand={{lean:0,crouch:0,yaw:0,fx:-3,fy:-15,bx:5,by:-15,ffx:-2,ffy:-4,fbx:3,fby:-4}};
console.log(JSON.stringify(times.map(t=>({{...stand,...poseAt(act.poses,t)}}))));'''
    return json.loads(subprocess.check_output(['node','--input-type=module','-e',code]))

def build(out):
    h=Image.new('RGBA',(FRAMES*64,6*64));g=Image.new('RGBA',(FRAMES*64,30*64))
    for race in (1,2):
        worlds=[action_world(8,s) for s in samples(race)]
        masks=[mask_image(w) for w in worlds]
        for form in range(3):
            row=(race-1)*3+form
            for f,w in enumerate(worlds):
                im,layers=body_layers(w,palette(race,form),masks[f],False)
                h.paste(im,(f*64,row*64))
                for slot,layer in enumerate(layers):g.paste(layer,(f*64,(row*5+slot)*64))
    h.save(out/'native_cast.png');g.save(out/'native_cast_gear.png')

if __name__=='__main__':build(ROOT/'client/assets')
