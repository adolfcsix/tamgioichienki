"""Retarget the complete pinned PixelFX Uppercut act onto the original SVG rig.
Source stepped interpolation is unchanged. Root displacement/hit-stop are deliberately
not applied: the network simulation owns position and attack timing.
"""
import json, subprocess
from PIL import Image
from native_player_assets import ROOT, action_world, mask_image, body_layers, palette
# Exact keyframes plus samples of the post-contact recovery. Explicit source times,
# including snap boundaries, so the distinctive contact and landing are not lost.
PRE=(-.42,-.30,-.16,0,.03)
POST=(.076,.16,.244,.30,.39,.48,.56,.60,.68,.76,.84,.98)
TIMES=PRE+POST

def samples():
    base=ROOT/'third_party/pixelfx/native/src'
    js=base/'fx/melee/uppercut.js'; sampler=base/'core/act_pose.js'
    code=f'''import {{act}} from {json.dumps(js.as_uri())};
import {{poseAt}} from {json.dumps(sampler.as_uri())};
const times={json.dumps(TIMES)};
console.log(JSON.stringify(times.map(t=>poseAt(act.poses,t))));'''
    return json.loads(subprocess.check_output(['node','--input-type=module','-e',code]))

def build(out):
    worlds=[action_world(16,s) for s in samples()]
    masks=[mask_image(w) for w in worlds]
    # Human combo only; row 0 normal, 1 transformed, 2 fused.
    h=Image.new('RGBA',(len(TIMES)*64,3*64));g=Image.new('RGBA',(len(TIMES)*64,15*64))
    for row in range(3):
        for frame,w in enumerate(worlds):
            im,layers=body_layers(w,palette(0,row),masks[frame],False)
            h.paste(im,(frame*64,row*64))
            for slot,layer in enumerate(layers):g.paste(layer,(frame*64,(row*5+slot)*64))
    h.save(out/'native_animation_uppercut.png');g.save(out/'native_animation_uppercut_gear.png')

if __name__=='__main__':build(ROOT/'client/assets')
