"""Offline mathematical/reference checks; not executed GDScript or a GPU benchmark."""
import math, re, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
main=(root/'client/main.gd').read_text()
helper=(root/'client/render_visibility.gd').read_text()
W=640; TILE=32

def reference(left,right,camera):
    return [i for i,x in enumerate(range(left,right,TILE)) if min(x+TILE,right)>camera and x<camera+W]

def optimized(left,right,camera):
    if right<=left or right<=camera or left>=camera+W:return []
    count=math.ceil((right-left)/TILE)
    first=min(count,max(0,math.floor((camera-left)/TILE)))
    end=min(count,max(first,math.ceil((camera+W-left)/TILE)))
    return list(range(first,end))

assert 'floori((camera-left)/TILE_WIDTH)' in helper and 'ceili((camera+VIEW_WIDTH-left)/TILE_WIDTH)' in helper
assert 'right > camera and left < camera + VIEW_WIDTH' in helper
terrain=(root/'server/src/WorldTerrain.java').read_text()
def groups(kind):
    result=[]
    for line in terrain.splitlines():
        if 'List.of(new '+kind+'(' in line:
            result.append([tuple(map(int,match.split(','))) for match in re.findall(r'new '+kind+r'\(([\d,]+)\)',line)])
    assert len(result)==12
    deep=(root/'server/src/DeepRegions.java').read_text()
    deep_rows=[]
    for line in deep.splitlines():
        matches=re.findall(r'new WorldTerrain\.'+kind+r'\(([\d,]+)\)',line)
        if matches:deep_rows.append([tuple(map(int,m.split(','))) for m in matches])
    assert len(deep_rows)==3
    return result[:6]+[[] for _ in range(3)]+result[6:]+[[]]+deep_rows
platforms=groups('Platform'); solids=groups('Solid')
intervals={(0,1440),(11,12),(17,49),(17,50),(0,0),(100,99),(101,777),(400,1090)}
intervals.update((p[0],p[1]) for rows in platforms+solids for p in rows)
cameras=[n/2 for n in range(1601)]
for l,r in intervals:
    for c in cameras:
        assert optimized(l,r,c)==reference(l,r,c),(l,r,c)
print(f'PASS {len(intervals)*len(cameras):,} interval/camera cases match brute-force visible columns, including partial tiles')
# Count just terrain texture submissions, excluding outlines, actors, other layers.
old=new=0; total=0; reductions=[]
assert len(platforms)==len(solids)==19
for m in range(19):
    for c in cameras:
        before=66+sum(math.ceil((p[1]-p[0])/32) for p in platforms[m])+sum(math.ceil((p[1]-p[0])/32)*math.ceil((p[3]-p[2])/32) for p in solids[m])
        after=3*len(optimized(0,1440,c))+sum(len(optimized(p[0],p[1],c)) for p in platforms[m])+sum(len(optimized(p[0],p[1],c))*math.ceil((p[3]-p[2])/32) for p in solids[m])
        assert after<=before
        old+=before;new+=after;total+=1;reductions.append(before-after)
print(f'PASS {total:,} map/camera samples: terrain texture commands {old:,} -> {new:,} (mean {old/total:.2f} -> {new/total:.2f}, reduction {(old-new)/old*100:.2f}%)')
assert 'var wx := int(left)+column*32' in main and 'var wx := left+column*32' in main
assert 'posmod(int(wx/32),2)*64' in main and 'minf(32.0,right-wx)' in main
print('PASS static tile phase and last tile dimensions preserved')
draw=main.split('func _draw() -> void:',1)[1]; process=main.split('func _process(delta: float) -> void:',1)[1].split('func update_hud()',1)[0]
assert 'RenderVisibility' not in process
assert 'if not boss and not RenderVisibility.actor_visible(x,72.0): continue' in draw
assert 'if id != int(state.get("id",0)) and not RenderVisibility.actor_visible(pos.x,224.0): continue' in draw
# ART-10G3 intentionally culls the complete travel/impact envelope, not only its endpoints.
fx_draw=draw.split('for fx in effects:',1)[1].split('if logged:',1)[0]
assert 'if not RenderVisibility.overlaps(minf(origin.x,destination.x)-96.0,maxf(origin.x,destination.x)+96.0,0.0): continue' in fx_draw
assert fx_draw.count('RenderVisibility.')==1
assert 'effects[i]["age"] += delta' in process and 'if effects[i]["age"] > 0.85: effects.remove_at(i)' in process
for a,b,want in [(-200,-97,False),(-200,-95,True),(735,900,True),(736,900,False),(-200,900,True),(900,-200,True),(0,0,True)]:
    assert (max(a,b)+96>0 and min(a,b)-96<640)==want
print('PASS VFX travel envelope, reverse direction, viewport edges and offscreen expiry contract')
for expected in ('actor_visible(pet_pos.x,64.0)','actor_visible(portal_x,72.0)','actor_visible(x,48.0)'):
    assert expected in draw
assert "if offset > 0.0:" in main
print('PASS static culling is presentation-only; local actor and Boss warnings exempt; bounded VFX envelope')
