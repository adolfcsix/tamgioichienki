"""Bake actual upstream JavaScript effect; PNG packing is the only Python work."""
from pathlib import Path
import subprocess, shutil, json, importlib.util
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]

def build(out):
    node=shutil.which('node')
    if not node: raise RuntimeError('Node.js is required to regenerate native PixelFX assets (not to play).')
    w,h,n,rows=128,32,15,3
    raw=subprocess.check_output([node,str(ROOT/'scripts/render_native_pixelfx.mjs')])
    assert len(raw)==w*h*4*n*rows
    sheet=Image.new('RGBA',(w*n,h*rows))
    for i in range(n*rows):
        size=w*h*4
        sheet.paste(Image.frombytes('RGBA',(w,h),raw[i*size:(i+1)*size]),((i%n)*w,(i//n)*h))
    sheet.save(out/'native_laser_bolt.png')

    # Native source dimensions and frame counts; retain full original one-shot timeline.
    for name,w,h,n,rows in [('hit',136,80,15,3),('uppercut',132,128,26,1)]:
        raw=subprocess.check_output([node,str(ROOT/'scripts/render_native_pixelfx.mjs'),name])
        assert len(raw)==w*h*4*n*rows
        sheet=Image.new('RGBA',(w*n,h*rows))
        size=w*h*4
        for i in range(n*rows):
            sheet.paste(Image.frombytes('RGBA',(w,h),raw[i*size:(i+1)*size]),((i%n)*w,(i//n)*h))
        sheet.save(out/f'native_{name}.png')

    # Select upstream contact and landing/recovery keyframes, not hand-authored poses.
    js=ROOT/'third_party/pixelfx/native/src/fx/melee/uppercut.js'
    source_poses=json.loads(subprocess.check_output([node,'--input-type=module','-e',
        f'import {{act}} from {json.dumps(js.as_uri())}; console.log(JSON.stringify(act.poses.filter(p=>[0.076,0.6].includes(p[0]))));']))
    assert [p[0] for p in source_poses]==[0.076,0.6]
    spec=importlib.util.spec_from_file_location('native_motion',ROOT/'third_party/agent-sprite-forge/native/motion.py')
    motion=importlib.util.module_from_spec(spec);spec.loader.exec_module(motion)
    from hero_rig_assets import render
    hero=Image.new('RGBA',(128,192));gear=Image.new('RGBA',(128,960))
    for form in range(3):
        for f,(_,pose,*_) in enumerate(source_poses):
            body,layers=render(0,form,16+f,pose,motion.solve_two_bone)
            hero.paste(body,(f*64,form*64))
            for slot,layer in enumerate(layers):gear.paste(layer,(f*64,(form*5+slot)*64))
    hero.save(out/'native_uppercut_hero.png');gear.save(out/'native_uppercut_gear.png')
