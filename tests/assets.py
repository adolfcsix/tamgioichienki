"""Validate sizes, alpha bounds, unique populated sprite cells and deterministic regeneration."""
from pathlib import Path
from PIL import Image
import hashlib, subprocess, sys
root=Path(__file__).resolve().parents[1];assets=root/'client/assets'
expected={**{f'hero{i}.png':(32,12) for i in range(3)},'hit.png':(32,8),'bolt.png':(32,6),**{f'terrain{i}.png':(32,2) for i in range(3)}}
for name,(size,count) in expected.items():
    with Image.open(assets/name) as im:
        assert im.size==(size*count,size),(name,im.size)
        assert im.mode=='RGBA'
        cells=[im.crop((i*size,0,(i+1)*size,size)) for i in range(count)]
        if not name.startswith('terrain'):
            for i,cell in enumerate(cells):
                # final hit cell intentionally transparent to finish effect
                if name=='hit.png' and i==count-1:continue
                assert cell.getbbox(),(name,i)
            assert len({c.tobytes() for c in cells})==count,(name,'duplicate frame')
for name,w,h,n in [('mentor.png',32,32,2),('gate.png',32,36,4)]:
    with Image.open(assets/name) as im:
        assert im.size==(w*n,h) and im.mode=='RGBA'
        cells=[im.crop((i*w,0,(i+1)*w,h)) for i in range(n)]
        assert all(c.getbbox() for c in cells) and len({c.tobytes() for c in cells})==n
for i in range(3):
    with Image.open(assets/f'near{i}.png') as im:
        assert im.size==(320,180) and im.mode=='RGBA'
        assert im.getchannel('A').getextrema()==(0,255)
        assert not im.crop((0,0,320,40)).getbbox()
for race in range(3):
    for prefix,w,h,n in [('mob',48,32,12),('signature',48,48,6)]:
        with Image.open(assets/f'{prefix}{race}.png') as im:
            assert im.size==(w*n,h) and im.mode=='RGBA'
            cells=[im.crop((i*w,0,(i+1)*w,h)) for i in range(n)]
            assert all(c.getbbox() for c in cells) and len({c.tobytes() for c in cells})==n
            if prefix=='mob':assert all(c.getbbox()[3]==31 for c in cells)
for i in range(3):
    with Image.open(assets/f'decor{i}.png') as im:
        assert im.size==(144,48) and im.mode=='RGBA'
        cells=[im.crop((48*f,0,48*(f+1),48)) for f in range(3)]
        assert all(c.getbbox() and c.getbbox()[3]==48 for c in cells)
        assert len({c.tobytes() for c in cells})==3
    with Image.open(assets/f'hero{i}.png') as im:
        assert all(im.crop((32*f,0,32*(f+1),32)).getbbox()[3]==32 for f in [0,1,2,3,4,5,8,9,10])
print('PASS 36 hero poses, shared standing foot anchor and nine scenery props',flush=True)
print('PASS three regional mob atlases and three signature FX atlases; common foot anchor',flush=True)
print('PASS mentor, gate animation and three transparent parallax layers',flush=True)
print('PASS atlas dimensions, nonempty frames, distinct frame pixels',flush=True)
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in assets.glob('*.png')}
subprocess.run([sys.executable,str(root/'scripts/create_assets.py')],check=True)
after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in assets.glob('*.png')}
assert before==after
print('PASS deterministic asset regeneration',flush=True)
for region in range(3):
    with Image.open(assets/f'field{region}.png') as im:
        assert im.size==(192,48) and im.mode=='RGBA'
        cells=[im.crop((64*f,0,64*(f+1),48)) for f in range(3)]
        assert all(c.getbbox() and c.getbbox()[3]==48 for c in cells)
        assert len({c.tobytes() for c in cells})==3
print('PASS nine combat-field props, common ground anchor and distinct silhouettes',flush=True)
with Image.open(assets/'items.png') as im:
    assert im.size==(168,24) and im.mode=='RGBA'
    cells=[im.crop((i*24,0,(i+1)*24,24)) for i in range(7)]
    assert all(c.getbbox() and c.getchannel('A').getextrema()==(0,255) for c in cells)
    assert len({c.tobytes() for c in cells})==7
print('PASS seven original inventory icons, distinct RGBA cells',flush=True)
for filename,w,h,count in [('homes.png',64,56,3),('recovery_trees.png',48,56,6)]:
    with Image.open(assets/filename) as im:
        assert im.size==(w*count,h) and im.mode=='RGBA'
        cells=[im.crop((w*i,0,w*(i+1),h)) for i in range(count)]
        assert all(c.getbbox()[3]==h and c.getchannel('A').getextrema()==(0,255) for c in cells)
        assert len({c.tobytes() for c in cells})==count
print('PASS original regional homes and recovery tree stages, alpha and ground anchor')
with Image.open(assets/'merchant.png') as im:
    assert im.size==(64,32) and im.mode=='RGBA'
    cells=[im.crop((i*32,0,(i+1)*32,32)) for i in range(2)]
    assert all(c.getbbox()[3]==32 and c.getchannel('A').getextrema()==(0,255) for c in cells)
    assert cells[0].tobytes()!=cells[1].tobytes()
print('PASS original two-frame merchant atlas, alpha and anchor')
for i in range(3):
    for prefix,size,mode in [('bg',(320,180),'RGB'),('near',(320,180),'RGBA'),('terrain',(64,32),'RGBA'),('props',(192,48),'RGBA'),('mob',(576,32),'RGBA')]:
        with Image.open(assets/f'advanced_{prefix}{i}.png') as im:
            assert im.size==size and im.mode==mode
            if prefix in ('props','mob'):
                w,h,n=(64,48,3) if prefix=='props' else (48,32,12)
                cells=[im.crop((f*w,0,(f+1)*w,h)) for f in range(n)]
                assert all(c.getbbox() and c.getchannel('A').getextrema()==(0,255) for c in cells)
                assert len({c.tobytes() for c in cells})==n
                assert all(c.getbbox()[3]==(48 if prefix=='props' else 31) for c in cells)
print('PASS three advanced region sets (15 textures), distinct mob poses and alpha anchors')

with Image.open(assets/'forge.png') as im:
    assert im.size==(96,32) and im.mode=='RGBA'
    frames=[im.crop((i*48,0,(i+1)*48,32)) for i in range(2)]
    assert all(f.getbbox()[3]==32 for f in frames) and frames[0].tobytes()!=frames[1].tobytes()
print('PASS original smith/anvil atlas, foot anchors and distinct hammer poses')

with Image.open(assets/'specialists.png') as im:
    assert im.size==(128,32) and im.mode=='RGBA'
    cells=[im.crop((i*32,0,(i+1)*32,32)) for i in range(4)]
    assert all(c.getbbox()[3]==32 and c.getchannel('A').getextrema()==(0,255) for c in cells)
    assert len({c.tobytes() for c in cells})==4
for race in range(3):
    with Image.open(assets/f'equipment{race}.png') as im, Image.open(assets/f'hero{race}.png') as hero:
        assert im.size==(384,160) and im.mode=='RGBA'
        for slot in range(5):
            for frame in range(12):
                layer=im.crop((frame*32,slot*32,frame*32+32,slot*32+32))
                base=hero.crop((frame*32,0,frame*32+32,32))
                assert all(not a or b for a,b in zip(layer.getchannel('A').getdata(),base.getchannel('A').getdata()))
                if frame<11:assert layer.getbbox(),(race,slot,frame)
print('PASS specialist NPCs and all 165 live-pose equipment overlay cells; no pixels outside hero alpha')
for region in range(3):
    with Image.open(assets/f'elite_mob{region}.png') as im, Image.open(assets/f'advanced_mob{region}.png') as regular:
        assert im.size==(576,32) and im.mode=='RGBA'
        cells=[im.crop((48*f,0,48*(f+1),32)) for f in range(12)]
        assert all(c.getbbox()[3]==31 and c.getchannel('A').getextrema()==(0,255) for c in cells)
        assert len({c.tobytes() for c in cells})==12
        for f,c in enumerate(cells):
            normal=regular.crop((48*f,0,48*(f+1),32))
            a,b=c.getchannel('A'),normal.getchannel('A')
            assert sum(x!=y for x,y in zip(a.getdata(),b.getdata()))>40,(region,f,'silhouette too similar')
print('PASS 36 independent elite pose cells, alpha, foot anchors and distinct silhouettes')
# Combat art: same base foot anchor, no overlay outside the corresponding pose,
# all FX cells independent, alpha bounds inside the texture frame.
with Image.open(assets/'combo_hero.png') as hero, Image.open(assets/'combo_equipment.png') as gear:
    assert hero.size==(192,32) and gear.size==(192,160)
    cells=[hero.crop((i*32,0,(i+1)*32,32)) for i in range(6)]
    assert len({c.tobytes() for c in cells})==6
    for f,cell in enumerate(cells):
        assert cell.getbbox()[3]==32 and cell.getchannel('A').getextrema()==(0,255)
        for slot in range(5):
            layer=gear.crop((f*32,slot*32,(f+1)*32,(slot+1)*32))
            assert layer.getbbox(),(f,slot)
            assert all(not a or b for a,b in zip(layer.getchannel('A').getdata(),cell.getchannel('A').getdata())),(f,slot)
print('PASS six unique combo hero frames and thirty aligned equipment cells')
for name,w,h,cols,rows in [('combo_impacts.png',48,48,5,3),('combat_projectiles.png',40,32,6,3)]:
    with Image.open(assets/name) as im:
        assert im.mode=='RGBA' and im.size==(w*cols,h*rows)
        cells=[im.crop((x*w,y*h,(x+1)*w,(y+1)*h)) for y in range(rows) for x in range(cols)]
        assert len({c.tobytes() for c in cells})==cols*rows
        for cell in cells:
            x1,y1,x2,y2=cell.getbbox()
            assert 0<x1<x2<w and 0<y1<y2<h,(name,cell.getbbox())
            assert cell.getchannel('A').getextrema()==(0,255)
print('PASS fifteen combo impact and eighteen directional projectile cells, bounded alpha and uniqueness')
with Image.open(assets/'boss_sentinel.png') as im:
    assert im.size==(768,48) and im.mode=='RGBA'
    cells=[im.crop((64*f,0,64*(f+1),48)) for f in range(12)]
    assert len({c.tobytes() for c in cells})==12
    assert all(c.getbbox()[3]==47 and c.getchannel('A').getextrema()==(0,255) for c in cells)
print('PASS boss 12 distinct pose cells with consistent ground anchor')

for race in range(3):
    with Image.open(assets/f'companion{race}.png') as im, Image.open(assets/f'hero{race}.png') as hero:
        assert im.size==(384,32) and im.mode=='RGBA'
        cells=[im.crop((i*32,0,(i+1)*32,32)) for i in range(12)]
        assert len({c.tobytes() for c in cells})==12
        for i,c in enumerate(cells):
            assert c.getchannel('A').getextrema()==(0,255)
            assert c.getbbox()[3]==(29 if i in (6,7) else 32)
            assert c.tobytes()!=hero.crop((i*32,0,(i+1)*32,32)).tobytes()
print('PASS 36 independent companion frames, distinct from heroes, foot anchors, rest and defeat')
for name,w,h,cols,rows in [('pixelfx_butterfly.png',128,88,8,3),('pixelfx_heal.png',64,64,8,1)]:
    with Image.open(assets/name) as im:
        assert im.mode=='RGBA' and im.size==(w*cols,h*rows)
        cells=[im.crop((x*w,y*h,(x+1)*w,(y+1)*h)) for y in range(rows) for x in range(cols)]
        assert len({c.tobytes() for c in cells})==cols*rows
        assert all(c.getbbox() and c.getchannel('A').getextrema()==(0,255) and 0<c.getbbox()[0]<c.getbbox()[2]<w and 0<c.getbbox()[1]<c.getbbox()[3]<h for c in cells)
notice=(root/'third_party/pixelfx/NOTICE.md').read_text()
assert 'ebb916c077997a34d948548b7680676e69a38530' in notice and 'b6640aeffdc0d855bb6afe9ac2724f67646e3349' in notice
assert 'Copyright (c) 2026 Patch' in (root/'third_party/pixelfx/LICENSE').read_text()
print('PASS MIT-derived butterfly model and healing FX, 32 distinct bounded frames, license and provenance')
# MIT-derived models and effect, with deliberate duplicate stand frames for cadence.
for name in ('forge_slime.png','forge_walker.png'):
    with Image.open(assets/name) as im:
        assert im.mode=='RGBA' and im.size==(128,96)
        for variant in range(3):
            cells=[im.crop((f*32,variant*32,(f+1)*32,(variant+1)*32)) for f in range(4)]
            assert all(c.getbbox() and c.getbbox()[3]==31 and c.getbbox()[0]>0 and c.getbbox()[2]<32 and c.getchannel('A').getextrema()==(0,255) for c in cells)
            assert cells[0].tobytes()==cells[2].tobytes() and len({c.tobytes() for c in cells})==3
        assert im.crop((0,0,32,32)).tobytes()!=im.crop((0,32,32,64)).tobytes()
assert 'Copyright (c) 2026 0x0funky' in (root/'third_party/agent-sprite-forge/LICENSE').read_text()
print('PASS Agent Sprite Forge model geometry, 24 palette/pose cells, anchor and license')
with Image.open(assets/'pixelfx_arcane_orb.png') as im:
    assert im.size==(768,240) and im.mode=='RGBA'
    cells=[im.crop((f%8*96,f//8*80,f%8*96+96,f//8*80+80)) for f in range(24)]
    assert len({c.tobytes() for c in cells})==24
    assert all(c.getbbox() and 0<c.getbbox()[0]<c.getbbox()[2]<96 and 0<c.getbbox()[1]<c.getbbox()[3]<80 and c.getchannel('A').getextrema()==(0,255) for c in cells)
assert 'ed84392d5cda7e6eb8bdabf24c8b63b98a721570' in (root/'third_party/pixelfx/NOTICE.md').read_text()
print('PASS PixelFX orb port, 24 unique bounded frames and provenance')
for race in range(3):
    with Image.open(assets/f'transform_hero{race}.png') as a, Image.open(assets/f'hero{race}.png') as b:
        assert a.size==b.size==(384,32) and a.getchannel('A').tobytes()==b.getchannel('A').tobytes() and a.tobytes()!=b.tobytes()
with Image.open(assets/'transform_combo.png') as a, Image.open(assets/'combo_hero.png') as b:
    assert a.size==b.size==(192,32) and a.getchannel('A').tobytes()==b.getchannel('A').tobytes() and a.tobytes()!=b.tobytes()
print('PASS transformed hero palettes preserve every pose and equipment anchor')
with Image.open(assets/'pixelfx_transform_aura.png') as a:
    assert a.size==(960,240) and a.mode=='RGBA'
    for race in range(3):
        cells=[a.crop((f*80,race*80,(f+1)*80,(race+1)*80)) for f in range(12)]
        assert len({c.tobytes() for c in cells})==12
        assert all(c.getbbox() and 0<c.getbbox()[0]<c.getbbox()[2]<80 and 0<c.getbbox()[1]<c.getbbox()[3]<80 for c in cells)
assert 'ef7c5201698fa75c0bc0ebd9abd4aad5cf238513' in (root/'third_party/pixelfx/NOTICE.md').read_text()
print('PASS PixelFX charge aura, 36 distinct bounded cells and provenance')
for name,base in [(f'fusion_hero{r}.png',f'transform_hero{r}.png') for r in range(3)]+[('fusion_combo.png','transform_combo.png')]:
    with Image.open(assets/name) as a,Image.open(assets/base) as b:
        assert a.size==b.size and a.getchannel('A').tobytes()==b.getchannel('A').tobytes() and a.tobytes()!=b.tobytes()
print('PASS four fusion atlases distinct palettes and identical alpha anchors')
with Image.open(assets/'companion_gear.png') as im:
    assert im.size==(384,64) and im.mode=='RGBA'
    for slot in range(2):
        cells=[im.crop((f*32,slot*32,(f+1)*32,(slot+1)*32)) for f in range(12)]
        assert len({c.tobytes() for c in cells})>=(7 if slot==0 else 4)
        assert all(c.getbbox() and c.getchannel('A').getextrema()==(0,255) for c in cells)
print('PASS companion equipment overlays, 24 populated pose cells')
# Combat model imports use existing server pose slots and the same foot anchor.
for name in ('combat_forest_frog.png','combat_crystal_slime.png'):
    with Image.open(assets/name) as im:
        assert im.mode=='RGBA' and im.size==(576,32)
        cells=[im.crop((f*48,0,(f+1)*48,32)) for f in range(12)]
        assert len({c.tobytes() for c in cells})==12,(name,'duplicate pose')
        assert all(c.getbbox()[3]==31 and 0<c.getbbox()[0]<c.getbbox()[2]<48 and c.getchannel('A').getextrema()==(0,255) for c in cells),name
        assert all(c.getbbox()[1]<20 for c in cells[:10]),name
        assert all(c.getbbox()[1]>=20 for c in cells[10:]),name
assert '5c116ce43223212e7dc4f6f5ccff3313435106c9' in (root/'third_party/pixelfx/NOTICE.md').read_text()
assert '9897e7b0be11ded1358f3d8ae1402009694cb8fa' in (root/'third_party/agent-sprite-forge/NOTICE.md').read_text()
client=(root/'client/main.gd').read_text()
assert '"res://assets/advanced_mob0.png", "res://assets/combat_forest_frog.png", "res://assets/combat_crystal_slime.png"' in client
assert 'mob_sprites.append(load(ADVANCED_MOB_ASSETS[i]))' in client
assert 'elite_sprites[region_race] if elite and advanced else mob_sprites[theme_id]' in client
print('PASS 24 licensed combat mob pose cells, fixed foot anchors, source credits and static client mapping')
# ART-07A: all forms and equipment share exact pose-specific visibility, ground anchor and bounds.
from PIL import ImageChops
import json
ref=json.loads((root/'third_party/agent-sprite-forge/hero_rig_reference.json').read_text())
assert ref['rig_blob']=='6799f738593a26220a5881fd674004d8e08b9666'
assert ref['animation_blob']=='f48a1b4ef677cd3fca6706db1e4b0e3f711e3a51'
with Image.open(assets/'rig_heroes.png') as h,Image.open(assets/'rig_equipment.png') as g:
    assert h.size==(1152,576) and g.size==(1152,2880) and h.mode==g.mode=='RGBA'
    for row in range(9):
        cells=[h.crop((f*64,row*64,(f+1)*64,(row+1)*64)) for f in range(18)]
        assert len({c.tobytes() for c in cells})==18
        for f,c in enumerate(cells):
            bbox=c.getbbox();assert 0<bbox[0]<bbox[2]<64 and 0<bbox[1]<bbox[3]==60 and c.getchannel('A').getextrema()==(0,255),(row,f,bbox)
            for slot in range(5):
                y=(row*5+slot)*64;o=g.crop((f*64,y,(f+1)*64,y+64))
                assert not ImageChops.subtract(o.getchannel('A'),c.getchannel('A')).getbbox(),(row,f,slot)
                if slot<4:assert o.getbbox(),(row,f,slot)
    assert all(h.crop((0,r*64,64,(r+1)*64)).tobytes()!=h.crop((0,(r+3)*64,64,(r+4)*64)).tobytes() for r in range(6))
print('PASS articulated hero: 162 distinct-within-row frames, 810 gear cells, 9 forms and common foot anchor')
assert '12+combo_frame if combo_frame >= 0 else frame' in client
assert 'int(p[2]) + (6 if fused else (3 if ascended else 0))' in client
assert 'Rect2(pose_frame*64,(hero_row*5+slot)*64,64,64)' in client
assert 'Rect2(0,race_field.selected*64,64,64)' in client
assert 'Rect2(0,local_hero_row*64,64,64)' in client and 'local_hero_row = int(p[2]) + motion_form(p) * 3' in client
print('PASS static Godot hero/form/gear/portrait and combo selection contract')
# ART-07B native source is exact Git blob, not a handwritten effect port.
source=(root/'third_party/pixelfx/native/src/fx/projectiles/laser-bolt.js').read_bytes()
assert hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()=='a503d9efc797355af967151e4edf957b3d00f280'
with Image.open(assets/'native_laser_bolt.png') as im:
    assert im.mode=='RGBA' and im.size==(1920,96)
    for row in range(3):
        cells=[im.crop((f*128,row*32,(f+1)*128,(row+1)*32)) for f in range(15)]
        assert all(c.getbbox() and c.getchannel('A').getextrema()==(0,255) for c in cells)
        assert len({c.tobytes() for c in cells})==15
        assert all(c.getpixel((108,16))[3]==255 for c in cells)
    assert len({im.crop((0,row*32,128,(row+1)*32)).tobytes() for row in range(3)})==3
assert 'Rect2(bolt_frame*128,bolt_row*32,128,32)' in client
assert 'native_laser_atlas = load("res://assets/native_laser_bolt.png")' in client
print('PASS exact upstream laser-bolt JS Git blob, 45 distinct-within-row frames, anchor and static client mapping')
# ART-07B.2: exact original model + complete source idle/walk clips, original IK.
for name,sha in [('hero.rig.svg','6799f738593a26220a5881fd674004d8e08b9666'),('hero.anim.json','f48a1b4ef677cd3fca6706db1e4b0e3f711e3a51')]:
    data=(root/'third_party/agent-sprite-forge/native'/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==sha
anim=json.loads((root/'third_party/agent-sprite-forge/native/hero.anim.json').read_text())
assert anim['clips']['idle']['duration_ms']==[220,180,220,180] and anim['clips']['walk']['duration_ms']==100
with Image.open(assets/'native_character.png') as im:
    assert im.size==(768,192) and im.mode=='RGBA'
    for row in range(3):
        cells=[im.crop((f*64,row*64,(f+1)*64,(row+1)*64)) for f in range(12)]
        assert len({c.tobytes() for c in cells[:4]})==3 and len({c.tobytes() for c in cells[4:]})==8
        assert all(0<c.getbbox()[0]<c.getbbox()[2]<64 and 0<c.getbbox()[1]<c.getbbox()[3]==59 and c.getchannel('A').getextrema()==(0,255) and set(c.getchannel('A').getdata())=={0,255} for c in cells)
    assert len({im.crop((0,row*64,64,(row+1)*64)).tobytes() for row in range(3)})==3
assert 'native_character_atlas = load("res://assets/native_character.png")' in client
assert 'Rect2((4+int(walk_t/100)%8)*64,(theme_id%3)*64,64,64)' in client
assert 'Rect2(idle_frame*64,0,64,64)' in client
print('PASS byte-identical native rig/animation blobs, 36 bounded cells, source clip timing and static NPC mapping')
# ART-07B.3: exact effect modules, source contact keyframes, and all form gear masks.
for name,sha in [('impacts/hit-spark.js','970f6a183cf1f0c4c46415b634f283ffe71469db'),('melee/uppercut.js','70c719906577a24a1aeb37278a85cc818d1057af')]:
    source=(root/'third_party/pixelfx/native/src/fx'/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()==sha
with Image.open(assets/'native_hit.png') as im:
    assert im.mode=='RGBA' and im.size==(2040,240)
    for row in range(3):
        cells=[im.crop((f*136,row*80,(f+1)*136,(row+1)*80)) for f in range(15)]
        assert all(c.getbbox() for c in cells[:14]) and not cells[14].getbbox()
        assert len({c.tobytes() for c in cells})==15
        assert cells[0].getpixel((44,44))[3]==255
        assert all(c.getchannel('A').getextrema()==(0,255) for c in cells[:14])
    assert len({im.crop((0,row*80,136,(row+1)*80)).tobytes() for row in range(3)})==3
with Image.open(assets/'native_uppercut.png') as im:
    assert im.mode=='RGBA' and im.size==(3432,128)
    cells=[im.crop((f*132,0,(f+1)*132,128)) for f in range(26)]
    assert not cells[0].getbbox() and all(c.getbbox() for c in cells[1:19]) and all(not c.getbbox() for c in cells[19:])
    assert len({c.tobytes() for c in cells[1:19]})==18
    assert cells[3].getchannel('A').crop((55,50,70,64)).getbbox()
print('PASS exact PixelFX combat modules, 45 impact and 26 uppercut source timeline cells')
with Image.open(assets/'native_uppercut_hero.png') as h,Image.open(assets/'native_uppercut_gear.png') as g:
    assert h.size==(128,192) and g.size==(128,960)
    for row in range(3):
        cells=[h.crop((f*64,row*64,(f+1)*64,(row+1)*64)) for f in range(2)]
        assert cells[0].tobytes()!=cells[1].tobytes()
        for f,c in enumerate(cells):
            bbox=c.getbbox();assert 0<bbox[0]<bbox[2]<64 and 0<bbox[1]<bbox[3]==60
            for slot in range(5):
                y=(row*5+slot)*64;o=g.crop((f*64,y,(f+1)*64,y+64))
                assert not ImageChops.subtract(o.getchannel('A'),c.getchannel('A')).getbbox()
                if slot<4:assert o.getbbox()
assert 'if combo_frame >= 4:' in client and 'Rect2(finish_frame*64,(form_row*5+slot)*64,64,64)' in client
assert 'if impact_combo == 3 and elapsed < 0.5:' in client and 'mini(25,3+int(elapsed*30))' in client
assert 'elif impact_combo > 0 and impact_combo < 3 and elapsed < 0.20:' in client
assert 'Rect2(frame*136,hit_row*80,136,80)' in client
print('PASS upstream uppercut contact/recovery poses, 6 hero + 30 gear cells and server-confirmed client mapping')
# ART-07C.1: source geometry for all forms, exact source locomotion, shared masks.
sys.path.insert(0,str(root/'scripts'))
from native_character_assets import ANIM, pose, clip_times, render as render_native
from native_player_assets import palette
with Image.open(assets/'native_player.png') as h,Image.open(assets/'native_player_gear.png') as g:
    assert h.size==(1536,576) and g.size==(1536,2880) and h.mode==g.mode=='RGBA'
    worlds=[pose(ANIM['clips'][k],t) for k in ('idle','walk') for t in clip_times(ANIM['clips'][k]['frames'],True)]
    for row in range(9):
        cells=[h.crop((f*64,row*64,(f+1)*64,(row+1)*64)) for f in range(24)]
        assert len({c.tobytes() for c in cells[:4]})==3 and len({c.tobytes() for c in cells[4:12]})==8
        for f,c in enumerate(cells):
            b=c.getbbox();assert 0<b[0]<b[2]<64 and 0<b[1]<b[3]==59 and set(c.getchannel('A').getdata())=={0,255},(row,f,b)
            if f<12:
                source=render_native(worlds[f],palette(row%3,row//3));assert source.tobytes()==c.tobytes(),(row,f,'source locomotion changed')
            occupied=Image.new('L',(64,64))
            for slot in range(5):
                y=(row*5+slot)*64;o=g.crop((f*64,y,(f+1)*64,y+64));alpha=o.getchannel('A')
                assert o.getbbox() and not ImageChops.subtract(alpha,c.getchannel('A')).getbbox(),(row,f,slot)
                if slot<4:
                    assert not ImageChops.multiply(alpha,occupied).getbbox(),(row,f,slot,'overlap')
                    occupied=ImageChops.lighter(occupied,alpha)
    assert len({h.crop((0,r*64,64,(r+1)*64)).tobytes() for r in range(9)})==9
print('PASS native player 216 cells, exact source locomotion across nine palettes, 1080 occlusion-safe gear cells')
assert 'native_player=false' in (root/'client/project.godot').read_text()
assert 'native_player_enabled = bool(ProjectSettings.get_setting("game/native_player", false))' in client
assert 'var native_frame := native_player_frame(frame,combo_frame,ms)' in client
assert 'Rect2(native_frame*64,(hero_row*5+slot)*64,64,64)' in client
assert 'tex.atlas = native_player_atlas if native_player_enabled else hero_rig_atlas' in client
assert 'elif combo_frame >= 4:' in client
print('PASS native player opt-in and retained legacy fallback, portrait and form mapping (static)')
# ART-07C.2: source full-act sample contract and same rig/gear occlusion.
from native_animation_assets import TIMES, PRE, POST, samples
from native_player_assets import action_world, mask_image, body_layers
poses=samples()
assert len(TIMES)==17 and len(poses)==17 and PRE[-1]==.03 and POST[0]==.076 and POST[-1]==.98
assert poses[0]['fy']==-25 and poses[3]['crouch']==8 and poses[5]['fy']==-42 and poses[12]['crouch']==7 and poses[-1]['fy']==-25
with Image.open(assets/'native_animation_uppercut.png') as h,Image.open(assets/'native_animation_uppercut_gear.png') as g:
    assert h.size==(1088,192) and g.size==(1088,960) and h.mode==g.mode=='RGBA'
    for row in range(3):
        cells=[h.crop((f*64,row*64,(f+1)*64,row*64+64)) for f in range(17)]
        assert len({c.tobytes() for c in cells})>=10
        for f,c in enumerate(cells):
            b=c.getbbox(); assert 0<b[0]<b[2]<64 and 0<b[1]<b[3]==59,(row,f,b)
            w=action_world(16,poses[f]); im,layers=body_layers(w,palette(0,row),mask_image(w),False)
            assert c.tobytes()==im.tobytes()
            occupied=Image.new('L',(64,64))
            for slot in range(5):
                y=(row*5+slot)*64;o=g.crop((f*64,y,(f+1)*64,y+64));alpha=o.getchannel('A')
                assert o.tobytes()==layers[slot].tobytes() and o.getbbox() and not ImageChops.subtract(alpha,c.getchannel('A')).getbbox()
                if slot<4:
                    assert not ImageChops.multiply(alpha,occupied).getbbox()
                    occupied=ImageChops.lighter(occupied,alpha)
print('PASS original Uppercut act sampling: 51 body and 255 gear cells, source contact/landing boundaries, shared masks')
assert '(native_player_enabled or regional_animation_enabled) and combo_index == 3' in client
assert 'if (native_player_enabled or regional_animation_enabled) and finish_remaining > 0.0:' in client
assert 'return 16' in client and 'var frame := 5' in client
assert 'finish_remaining = -1.0' in client and 'elif native_player_enabled:' in client
print('PASS post-confirmation native finisher selection and legacy fallback (static)')
# ART-07C.2B: retained source act data and palette/gear agreement for both casts.
from native_cast_assets import TIMES as CAST_TIMES, samples as cast_samples
with Image.open(assets/'native_cast.png') as h, Image.open(assets/'native_cast_gear.png') as g:
    assert h.size==(960,384) and g.size==(960,1920) and h.mode==g.mode=='RGBA'
    for race in (1,2):
        poses=cast_samples(race)
        assert len(poses)==15 and CAST_TIMES[race][3]==0
        if race==1: assert poses[8]['fy']==-36 and poses[-1]['fy']==-21
        else: assert poses[3]['fx']==18 and poses[9]['crouch']==5
        worlds=[action_world(8,p) for p in poses]
        masks=[mask_image(w) for w in worlds]
        for form in range(3):
            row=(race-1)*3+form
            cells=[h.crop((f*64,row*64,(f+1)*64,row*64+64)) for f in range(15)]
            assert len({c.tobytes() for c in cells})>=10
            for f,c in enumerate(cells):
                b=c.getbbox(); assert 0<b[0]<b[2]<64 and 0<b[1]<b[3]==59
                im,layers=body_layers(worlds[f],palette(race,form),masks[f],False)
                assert c.tobytes()==im.tobytes()
                occupied=Image.new('L',(64,64))
                for slot in range(5):
                    y=(row*5+slot)*64;o=g.crop((f*64,y,(f+1)*64,y+64));alpha=o.getchannel('A')
                    assert o.tobytes()==layers[slot].tobytes() and o.getbbox() and not ImageChops.subtract(alpha,c.getchannel('A')).getbbox()
                    if slot<4:
                        assert not ImageChops.multiply(alpha,occupied).getbbox()
                        occupied=ImageChops.lighter(occupied,alpha)
print('PASS native casting source act samples, 90 body and 450 aligned gear cells')
assert 'int(parts[3]) in [2,30] and combo_index == 0' in client
assert '(native_player_enabled or regional_animation_enabled) and cast_race in [1,2]' in client
assert 'elif (native_player_enabled or regional_animation_enabled) and cast_remaining > 0.0:' in client
assert 'Rect2(cast_frame*64,(cast_row*5+slot)*64,64,64)' in client
assert 'cast_remaining = -1.0' in client and 'return 14' in client
print('PASS native cast post-confirmation selection, death guard and legacy fallback (static)')
# ART-07C.2C: source release/contact samples, same rig, all forms and visible gear.
from native_motion_assets import TIMES as MOTION_TIMES, samples as motion_samples
with Image.open(assets/'native_motion.png') as h,Image.open(assets/'native_motion_gear.png') as g:
    assert h.size==(1536,576) and g.size==(1536,2880) and h.mode==g.mode=='RGBA'
    source=[motion_samples(k) for k in (0,1)]
    assert all(len(seq)==12 for seq in source)
    assert MOTION_TIMES[0][4]==1.6 and source[0][4]['fy']==-37 and source[0][7]['fy']==-30
    assert MOTION_TIMES[1][2]==0 and source[1][2]['crouch']==8 and source[1][-1]['crouch']==3
    worlds=[action_world(8,p) for seq in source for p in seq]
    masks=[mask_image(w) for w in worlds]
    for row in range(9):
        cells=[h.crop((f*64,row*64,(f+1)*64,row*64+64)) for f in range(24)]
        assert len({c.tobytes() for c in cells[:12]})>=7 and len({c.tobytes() for c in cells[12:]})>=6
        for f,c in enumerate(cells):
            b=c.getbbox(); assert 0<b[0]<b[2]<64 and 0<b[1]<b[3]==59,(row,f,b)
            im,layers=body_layers(worlds[f],palette(row%3,row//3),masks[f],False)
            assert c.tobytes()==im.tobytes()
            occupied=Image.new('L',(64,64))
            for slot in range(5):
                y=(row*5+slot)*64;o=g.crop((f*64,y,(f+1)*64,y+64));alpha=o.getchannel('A')
                assert o.tobytes()==layers[slot].tobytes() and o.getbbox() and not ImageChops.subtract(alpha,c.getchannel('A')).getbbox(),(row,f,slot)
                if slot<4:
                    assert not ImageChops.multiply(alpha,occupied).getbbox()
                    occupied=ImageChops.lighter(occupied,alpha)
print('PASS source charge and landing samples, 216 body and 1080 aligned gear cells')
assert 'func sync_native_motion(data: Dictionary)' in client
packet=client.split('elif line.begins_with("S|"):',1)[1].split('elif line.begins_with("E|"):',1)[0]
assert packet.index('sync_native_motion(data)') < packet.index('sync_boss_sweeps(data,Time.get_ticks_msec())') < packet.index('state = data')
assert 'not previous.has(id)' in client and 'form != old_form and form > 0' in client
assert 'not on_surface(float(old[3]),float(old[4]))' in client and 'float(p[4])-float(old[4]) > 1.0' in client
assert client.count('native_motion_poses.clear()')==2 and 'native_motion_poses.erase(actor)' in client
assert 'Rect2(motion_frame*64,(hero_row*5+slot)*64,64,64)' in client
assert 'var offset := 4 if kind == 0 else 14' in client and 'native_player=false' in (root/'client/project.godot').read_text()
print('PASS snapshot-gated motion branch, frame offsets, room/FX cancellation and opt-in fallback (static)')
# BOSS-02C: two palette rows retain all existing silhouettes and anchors;
# the source-derived wave is fully transparent at the outer border.
with Image.open(assets/'boss_phases.png') as im, Image.open(assets/'boss_sentinel.png') as old:
    assert im.size==(768,96) and im.mode=='RGBA'
    assert im.crop((0,0,768,48)).tobytes()==old.tobytes()
    hot=im.crop((0,48,768,96))
    assert hot.getchannel('A').tobytes()==old.getchannel('A').tobytes()
    assert all(hot.crop((i*64,0,(i+1)*64,48)).tobytes()!=old.crop((i*64,0,(i+1)*64,48)).tobytes() for i in range(12))
with Image.open(assets/'boss_ground_slam.png') as im:
    assert im.size==(1152,160) and im.mode=='RGBA'
    cells=[im.crop((i%6*192,i//6*80,i%6*192+192,i//6*80+80)) for i in range(12)]
    assert len({c.tobytes() for c in cells})==12
    boxes=[c.getbbox() for c in cells]
    assert all(0<b[0]<96<b[2]<192 and 0<b[1]<56<b[3]<80 for b in boxes)
    assert boxes[0][2]-boxes[0][0]<boxes[5][2]-boxes[5][0] and boxes[-1][3]-boxes[-1][1]<boxes[0][3]-boxes[0][1]
print('PASS two boss phase palettes and twelve source-derived ground slam frames, fixed anchors')
assert 'Rect2(mob_frame*64,48 if phase >= 2 else 0,64,48)' in client
assert 'elif area_stage == 2 and area_ms > 0.0:' in client and 'var wave_frame := clampi(int(age/0.25*12.0),0,11)' in client
assert 'Rect2(sx-96,sy-56,192,80)' in client and 'draw_circle(Vector2(sx,sy),radius' in client
print('PASS boss stage-gated ground slam mapping and server radius warning (static)')

with Image.open(assets/'boss_slam_debris.png') as im:
    assert im.size==(1152,160) and im.mode=='RGBA'
    cells=[im.crop((i%6*192,i//6*80,i%6*192+192,i//6*80+80)) for i in range(12)]
    assert len({c.tobytes() for c in cells[:10]})==10 and all(c.getbbox() for c in cells[:10])
    assert all(not c.getbbox() for c in cells[10:])
    assert all(0<c.getbbox()[0]<c.getbbox()[2]<192 and 0<c.getbbox()[1]<c.getbbox()[3]<80 for c in cells[:10])
print('PASS PixelFX GRIT/DUST overlay 10 distinct bounded cells and 2 fade-out cells')
assert 'sync_boss_sweeps(data,Time.get_ticks_msec())' in client
assert 'origin = prior["origin"]' in client and 'deadline = mini(deadline,int(prior["deadline"]))' in client
assert client.count('boss_sweeps.clear()')==2 and 'boss_sweeps = active' in client
assert 'if boss_debris: draw_texture_rect_region(boss_debris,destination,cell)' in client
print('PASS committed origin, room reset and continuous recovery clock wiring (static)')

assert 'm.size() >= 23' in client and 'm[15]),float(m[16])' in client
assert 'same_cast and int(prior.get("stage",0)) == stage' in client
assert 'cast_kind == 1 and area_stage == 2' in client and 'sweep["impact"]' in client
assert 'mob_frame = 4 if area_ms' in client and 'mob_frame = 6 if area_ms' in client
print('PASS cast identity, confirmed single strike spark and monotonic pose frames (static)')
