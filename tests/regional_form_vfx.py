"""Offline asset and wiring validation; actual state execution is Godot smoke."""
from pathlib import Path
import sys,tempfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from regional_form_vfx import ASSETS,build
old=Image.open(ASSETS/'pixelfx_transform_aura.png').convert('RGBA')
aura=Image.open(ASSETS/'regional_form_aura.png');release=Image.open(ASSETS/'regional_form_release.png')
assert aura.size==(960,480) and release.size==(768,576) and aura.mode==release.mode=='RGBA'
for r in range(6):
    frames=[]
    for i in range(12):
        box=(i*80,r*80,(i+1)*80,(r+1)*80);cell=aura.crop(box);b=cell.getbbox();assert b and 0<b[0]<b[2]<80 and 0<b[1]<b[3]<80
        frames.append(cell.tobytes())
        if r<3:
            for x,y in zip(old.crop(box).getdata(),cell.getdata()):
                if x[3]:assert x==y
        else:assert cell.tobytes()!=aura.crop((i*80,(r-3)*80,(i+1)*80,(r-2)*80)).tobytes()
    assert len(set(frames))==12
print('PASS 72 aura cells: six differentiated loops, bounded and original transform pixels retained')
for r in range(6):
    frames=[];widths=[]
    for i in range(8):
        cell=release.crop((i*96,r*96,(i+1)*96,(r+1)*96));b=cell.getbbox();frames.append(cell.tobytes())
        if i==7:assert b is None;continue
        assert b and 0<b[0]<b[2]<96 and 0<b[1]<b[3]<96
        assert cell.getchannel('A').getextrema()[1]==round(190*(1-i/7));widths.append(b[2]-b[0])
    assert len(set(frames))==8 and widths==sorted(widths)
print('PASS 48 release cells: expanding bounded geometry, decreasing alpha, terminal transparent frame')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp))
    for n in ('regional_form_aura.png','regional_form_release.png'):assert (Path(tmp)/n).read_bytes()==(ASSETS/n).read_bytes()
print('PASS deterministic regeneration of both atlases')
s=(ROOT/'client/main.gd').read_text();f=(ROOT/'client/form_vfx.gd').read_text();p=(ROOT/'client/project.godot').read_text()
assert 'regional_form_vfx=true' in p and 'form_fx.sync(state,data,Time.get_ticks_msec())' in s
assert s.index('form_fx.sync(state,data,Time.get_ticks_msec())')<s.index('state = data')
assert 'if int(p[6]) > 0 and (ascended or fused):' in s and 'form_fx.releases.clear()' in s.split('func disconnect_game()',1)[1].split('func send_line',1)[0]
assert 'if not old_players.has(id)' in f and 'if int(old[6]) <= 0:' in f and 'if form != form_of(old):' in f and 'if not seen.has(id): releases.erase(id)' in f
assert 'elapsed >= RELEASE_MS' in f and 'RELEASE_MS := 600' in f and 'previous.get("zone",-1) != next.get("zone",-1)' in f
assert 'draw_texture_rect_region(transform_aura,' in s and 'draw_texture_rect_region(open_orb_atlas,' in s
assert s.index('draw_texture_rect_region(regional_form_release,')<s.index('var hero_rect :=')
assert 'send_line' not in f
print('PASS static snapshot-only trigger, cleanup, visual priority and legacy fallback; no gameplay authority')
