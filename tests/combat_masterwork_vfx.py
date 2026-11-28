"""Offline ART-10G atlas and client wiring checks, not a runtime test."""
from pathlib import Path
import sys,tempfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from combat_masterwork_vfx import ASSETS,NAME,CELL,FRAMES,ROWS,build
atlas=Image.open(ASSETS/NAME)
assert atlas.mode=='RGBA' and atlas.size==(CELL*FRAMES,CELL*ROWS)
shapes=[]
for row in range(ROWS):
    frames=[]
    for i in range(FRAMES):
        cell=atlas.crop((i*CELL,row*CELL,(i+1)*CELL,(row+1)*CELL));alpha=cell.getchannel('A');b=alpha.getbbox()
        assert b and 0<b[0]<b[2]<CELL and 0<b[1]<b[3]<CELL,(row,i,b)
        frames.append(alpha.tobytes())
    assert len(set(frames))==FRAMES
    shapes.append(frames)
for i in range(FRAMES):assert len({row[i] for row in shapes})==ROWS
print('PASS 36 bounded cells; six distinct alpha silhouettes at each frame')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp));assert (Path(tmp)/NAME).read_bytes()==(ASSETS/NAME).read_bytes()
print('PASS deterministic atlas regeneration')
s=(ROOT/'client/main.gd').read_text();p=(ROOT/'client/project.godot').read_text()
assert 'combat_masterwork_vfx=true' in p and 'combat_masterwork_impacts = null' in s
assert '"fusion_technique":int(parts[3]) == 30' in s
assert '"skill":2 if int(parts[3]) == 30 else int(parts[3])' in s
assert 'clampi(int(fx["race"]),0,2)+(3 if bool(fx.get("fusion_technique",false)) else 0)' in s
assert 'if combat_masterwork_impacts != null:' in s and 'Rect2(frame*96,masterwork_row*96,96,96)' in s
assert 'else:\n\t\t\t\t\tdraw_texture_rect_region(skill_texture(signature_atlases' in s
assert 'effects.size() < 48' in s and 'effects[i]["age"] > 0.85' in s
assert 'elapsed < 0.42:' in s and 'var frame := mini(5,int(elapsed*14))' in s
print('PASS static skill ID discrimination, unchanged timing/cap, texture fallback')
