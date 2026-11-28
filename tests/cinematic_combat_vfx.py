"""Offline image and wiring regression; Godot lifecycle is separately tested."""
from pathlib import Path
import sys,tempfile
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from cinematic_combat_vfx import ASSETS,FINISH,RELEASE,PHASE,build,crop
images=[Image.open(ASSETS/n) for n in (FINISH,RELEASE,PHASE)]
assert [im.size for im in images]==[(1980,128),(768,576),(768,960)]
assert all(im.mode=='RGBA' for im in images)
for im,old,w,h,rows,cols,offset in [(images[0],'skill_native_uppercut.png',132,128,1,15,3),(images[1],'regional_form_release.png',96,96,6,8,0)]:
    src=Image.open(ASSETS/old).convert('RGBA')
    for r in range(rows):
        frames=[]
        for i in range(cols):
            c=crop(im,i,r,w,h);base=crop(src,i+offset,r,w,h);frames.append(c.tobytes())
            assert not ImageChops.subtract(base.getchannel('A'),c.getchannel('A')).getbbox()
            assert all(a==b for a,b in zip(base.getdata(),c.getdata()) if a[3]==255)
        assert len(set(frames))==cols
        assert crop(im,cols-1,r,w,h).getchannel('A').tobytes()==crop(src,cols-1+offset,r,w,h).getchannel('A').tobytes()
print('PASS 15 finisher and 48 release cells; original opaque pixels, alpha and final frame preserved')
for r in range(10):
    frames=[]
    for i in range(8):
        a=crop(images[2],i,r,96,96).getchannel('A');b=a.getbbox();assert b and 0<b[0]<b[2]<96 and 0<b[1]<b[3]<96;frames.append(a.tobytes())
    assert len(set(frames))==8
for i in range(8):assert len({crop(images[2],i,r,96,96).getchannel('A').tobytes() for r in range(10)})==10
print('PASS 80 bounded boss phase cells; ten distinct alpha silhouettes each frame')
with tempfile.TemporaryDirectory() as tmp:
    build(tmp)
    for n in (FINISH,RELEASE,PHASE):assert (Path(tmp)/n).read_bytes()==(ASSETS/n).read_bytes()
print('PASS deterministic three atlas regeneration')
s=(ROOT/'client/main.gd').read_text();tracker=(ROOT/'client/boss_phase_vfx.gd').read_text();form=(ROOT/'client/form_vfx.gd').read_text()
assert 'cinematic_combat_vfx=true' in (ROOT/'client/project.godot').read_text()
assert all(n+' = null' in s for n in ('cinematic_finisher','cinematic_form_release','cinematic_boss_phase'))
assert 'impact_combo == 3 and elapsed < 0.5' in s and 'var frame := mini(25,3+int(elapsed*30))' in s and 'Rect2((frame-3)*132,0,132,128)' in s
assert 'area_stage == 0 and mode != 2 and RenderVisibility.actor_visible(x,72.0)' in s
assert s.index('draw_texture_rect_region(cinematic_boss_phase,')<s.index('draw_circle(Vector2(sx,sy),radius')
assert 'if phase > int(old[8]):' in tracker and 'int(old[2]) <= 0' in tracker
assert 'previous.get("dungeon",{}).get("id",0)' in tracker and 'previous.get("dungeon",{}).get("id",0)' in form
assert 'boss_phase_fx.reset()' in s and 'boss_phase_fx.sync(state,data,Time.get_ticks_msec())' in s
assert 'RenderVisibility.overlaps(minf(origin.x,destination.x)-96.0,maxf(origin.x,destination.x)+96.0,0.0)' in s
assert 'effects.size() < 48' in s and 'effects[i]["age"] > 0.85' in s
print('PASS static scope reset, authoritative phase, warning priority, existing lifetime and effect culling')
