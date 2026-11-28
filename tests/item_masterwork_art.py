"""Offline art contract. Runtime rendering is covered by a separate Godot gate."""
from pathlib import Path
import sys,tempfile,re
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from item_masterwork_assets import ASSETS,GEAR,build,equipment
im=Image.open(ASSETS/'item_masterwork.png');assert im.size==(416,288) and im.mode=='RGBA'
def cell(i,q=0):
    n=i-1;x=n%13*32;y=(n//13+3*q)*32
    return im.crop((x,y,x+32,y+32))
base=[cell(i) for i in range(1,40)]
assert len({c.tobytes() for c in base})==39
assert len({c.getchannel('A').tobytes() for c in base})==39
for i in range(1,40):
    for q in range(3):
        c=cell(i,q)
        if q and i not in GEAR:assert c.getbbox() is None;continue
        x,y,X,Y=c.getbbox();assert 1<=x<X<=31 and 1<=y<Y<=31,(i,q,c.getbbox())
        assert set(c.getchannel('A').tobytes())=={0,255}
print('PASS 39 unique base silhouettes, 89 populated cells, transparent margins and 28 reserved empty cells')
for i in GEAR:assert len({cell(i,q).getchannel('A').tobytes() for q in range(3)})==3,i
print('PASS 25 equipment IDs x 3 visibly distinct quality silhouettes')
# Match the catalog ranges and material IDs defined by the actual server.
srv=(ROOT/'server/src/EquipmentCatalog.java').read_text();mat=(ROOT/'server/src/DeepMaterials.java').read_text()
assert 'MAX_ID=27' in srv and 'FIRST=28, COUNT=12' in mat
assert GEAR==set(range(2,7))|set(range(8,28))
for tier,ids in enumerate([[2,3,4,5,6],[24,8,9,10,11],[25,12,13,14,15],[26,16,17,18,19],[27,20,21,22,23]]):
    assert [equipment(i) for i in ids]==[(s,tier) for s in range(2,7)]
print('PASS equipment slot, tier and race mapping; full server item ID coverage')
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp));assert (Path(tmp)/'item_masterwork.png').read_bytes()==(ASSETS/'item_masterwork.png').read_bytes()
print('PASS deterministic atlas regeneration')
s=(ROOT/'client/main.gd').read_text()
for call in ['cell.icon = item_icon(type)','cell.icon = item_icon(id)','cell.icon = item_icon(int(item[1]),int(state.get("qualities",{}).get(str(item[0]),0)))','cell.icon = item_icon(type,quality)','draw_texture_rect(item_icon(int(d[1]),quality)']:
    assert call in s,call
assert 'return masterwork_icons[grade*39+type-1]' in s and 'return item_icons[clampi(item_slot(type),1,7)-1]' in s
assert 'for quality in range(3):\n\t\tfor type in range(1,40):' in s
assert 'build_item_masterwork(out)' in (ROOT/'scripts/create_assets.py').read_text()
assert 'PASS Godot item icon mapping across 39 IDs and three qualities' in (ROOT/'client/tests/runtime_smoke.gd').read_text()
print('PASS static integration: shop, worn slots, bag/warehouse, drops, cached lookup, fallback and runtime gate')
