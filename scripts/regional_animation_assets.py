"""ART-09B: retarget bundled MIT source poses, preserve regional rig/gear.
Only baked presentation; no displacement or hit timing imported.
"""
from pathlib import Path
from PIL import Image
from hero_rig_assets import render, POSES, REF, W
from native_motion_assets import samples as motion_samples
from native_cast_assets import samples as cast_samples
from native_animation_assets import samples as finish_samples
from native_character_assets import solve_two_bone
ROOT=Path(__file__).resolve().parents[1]

def cycle(start,count):
    # Midpoints of existing poses, plus original eight-sample source hip cycle.
    result=[]
    for i in range(count*2):
        a=POSES[start+i//2]; b=POSES[start+(i//2+1)%count]
        p=list(a if i%2==0 else [(x+y)/2 for x,y in zip(a,b)])
        if start==2: p[1]=REF['walk']['hips_y'][i]/2
        result.append(tuple(p))
    return result

def build(out):
    def atlas(name,rows):
        n=len(rows[0]);h=Image.new('RGBA',(n*W,len(rows)*W));g=Image.new('RGBA',(n*W,len(rows)*5*W))
        for row,cells in enumerate(rows):
            for f,(race,form,pose,override) in enumerate(cells):
                body,layers=render(race,form,8,pose,solve_two_bone,regional=True,pose_override=override)
                h.paste(body,(f*W,row*W))
                for slot,layer in enumerate(layers):g.paste(layer,(f*W,(row*5+slot)*W))
        h.save(out/(name+'.png'));g.save(out/(name+'_gear.png'))
    locomotion=cycle(0,2)+cycle(2,4)+cycle(6,2)
    atlas('regional_locomotion', [[(row%3,row//3,None,p) for p in locomotion] for row in range(9)])
    motion=motion_samples(0)+motion_samples(1)
    atlas('regional_motion', [[(row%3,row//3,p,None) for p in motion] for row in range(9)])
    atlas('regional_cast', [[(race,form,p,None) for p in cast_samples(race)] for race in (1,2) for form in range(3)])
    finish=finish_samples()
    atlas('regional_finisher', [[(0,form,p,None) for p in finish] for form in range(3)])
if __name__=='__main__':build(ROOT/'client/assets')
