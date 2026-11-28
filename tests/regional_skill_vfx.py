"""Offline asset integrity and presentation wiring, not a Godot runtime test."""
from pathlib import Path
import sys,tempfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from regional_skill_vfx import SPECS,ASSETS,build
cells=0;changed=0;new_pixels=0
for n,w,h,_,_ in SPECS:
    original=Image.open(ASSETS/(n+'.png')); new=Image.open(ASSETS/('skill_'+n+'.png'))
    assert original.size==new.size and new.mode=='RGBA'
    for y in range(0,original.height,h):
        for x in range(0,original.width,w):
            old=original.crop((x,y,x+w,y+h)); out=new.crop((x,y,x+w,y+h));cells+=1
            diff=0
            for i,(a,b) in enumerate(zip(old.getdata(),out.getdata())):
                if a[3]: assert a==b
                elif b[3]:
                    assert b[3]<=72 and 0<i%w<w-1 and 0<i//w<h-1
                    diff+=1
            changed+=bool(diff);new_pixels+=diff
assert changed>0 and cells==184,(cells,changed)
print(f'PASS {cells} cells: original nontransparent pixels unchanged; {changed} cells with bounded halos ({new_pixels} new translucent pixels)')
with tempfile.TemporaryDirectory() as td:
    build(Path(td))
    for n,*_ in SPECS:assert (Path(td)/('skill_'+n+'.png')).read_bytes()==(ASSETS/('skill_'+n+'.png')).read_bytes()
print('PASS deterministic regeneration of nine atlases')
s=(ROOT/'client/main.gd').read_text();project=(ROOT/'client/project.godot').read_text()
assert 'regional_skill_vfx=true' in project and 'return skill_vfx.get(original.resource_path,original) as Texture2D' in s
assert 'ResourceLoader.exists(path)' in s
before,fx=s.split('\tfor fx in effects:',1);fx=fx.split('\n\tif logged:',1)[0]
assert before.count('draw_texture_rect_region(native_hit_atlas,')==2 and 'draw_texture_rect_region(open_orb_atlas,' in before
assert fx.count('draw_texture_rect_region(skill_texture(')==8
for n,*_ in SPECS:assert '"'+n+'"' in s.split('func load_skill_vfx()',1)[1].split('func skill_texture',1)[0]
assert 'var delay := 0.16' in fx and 'if age < delay:' in fx and 'elif impact_combo == 0 and int(fx["skill"]) != 2' in fx
assert 'effects.size() < 48' in before and 'effects[i]["age"] > 0.85' in before
print('PASS static player-only selection, legacy fallback, unchanged Boss textures and bounded effect lifetime')
