"""ART-09A: regional variants of the existing MIT-derived articulated hero.
Reuse original poses/IK, equipment masks and pinned PixelFX uppercut samples.
The optional art branch is the only new geometry; original atlases stay intact.
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image
from hero_rig_assets import render, W, N
ROOT=Path(__file__).resolve().parents[1]

def build(out):
    h=Image.new('RGBA',(N*W,9*W));g=Image.new('RGBA',(N*W,45*W))
    for row in range(9):
        for f in range(N):
            body, layers=render(row%3,row//3,f,regional=True)
            h.paste(body,(f*W,row*W))
            for slot,layer in enumerate(layers):g.paste(layer,(f*W,(row*5+slot)*W))
    h.save(out/'regional_heroes.png');g.save(out/'regional_hero_equipment.png')
    js=ROOT/'third_party/pixelfx/native/src/fx/melee/uppercut.js'
    samples=json.loads(subprocess.check_output(['node','--input-type=module','-e',
        f'import {{act}} from {json.dumps(js.as_uri())}; console.log(JSON.stringify(act.poses.filter(p=>[0.076,0.6].includes(p[0]))));']))
    assert [p[0] for p in samples]==[0.076,0.6]
    sys.path.insert(0,str(ROOT/'third_party/agent-sprite-forge/native'))
    from motion import solve_two_bone
    h=Image.new('RGBA',(2*W,3*W));g=Image.new('RGBA',(2*W,15*W))
    for form in range(3):
        for f,(_,pose,*_) in enumerate(samples):
            body,layers=render(0,form,16+f,pose,solve_two_bone,regional=True)
            h.paste(body,(f*W,form*W))
            for slot,layer in enumerate(layers):g.paste(layer,(f*W,(form*5+slot)*W))
    h.save(out/'regional_uppercut_hero.png');g.save(out/'regional_uppercut_equipment.png')

if __name__=='__main__': build(ROOT/'client/assets')
