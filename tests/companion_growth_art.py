"""Asset regeneration, anchors, gear clipping and stage silhouette checks."""
from pathlib import Path
from PIL import Image, ImageChops
import tempfile, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from companion_growth_assets import build
A=ROOT/'client/assets'
def cell(im,f,row):return im.crop((48*f,48*row,48*(f+1),48*(row+1)))
with tempfile.TemporaryDirectory() as tmp:
    build(Path(tmp))
    for name in Path(tmp).glob('*.png'):
        assert name.read_bytes()==(A/name.name).read_bytes(),name
print('PASS 6 reproducible PNG atlases')
for r in range(3):
    a=Image.open(A/f'companion_growth{r}.png');g=Image.open(A/f'companion_growth_gear{r}.png')
    assert a.size==(576,144) and g.size==(576,288)
    for s in range(3):
        poses=[cell(a,f,s) for f in range(12)]
        assert len({p.tobytes() for p in poses})==12
        for f,p in enumerate(poses):
            alpha=p.getchannel('A');x,y,x2,y2=alpha.getbbox()
            assert 0<x<x2<48 and y>0 and y2==(43 if f in (6,7) else 48),(r,s,f)
            for slot in range(2):
                layer=cell(g,f,s*2+slot).getchannel('A')
                assert layer.getbbox() and not ImageChops.subtract(layer,alpha).getbbox(),(r,s,f,slot)
        if s:
            for f in range(11):
                assert ImageChops.difference(cell(a,f,s).getchannel('A'),cell(a,f,s-1).getchannel('A')).getbbox(),(r,s,f)
print('PASS 108 distinct-in-row poses, fixed foot anchors and 216 clipped gear cells')
print('PASS 66 adjacent-stage silhouette comparisons (non-prone poses)')
# Legacy assets are still provided, old protocol selects stage zero, new row uses optional field.
client=(ROOT/'client/main.gd').read_text()
assert 'if pet.size() >= 9 else 0' in client and 'pet_stage*2+slot' in client and 'pet_gear_mask & (1 << slot)' in client
print('PASS static client optional stage and independent gear slots')
