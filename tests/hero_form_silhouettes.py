"""Check geometry, distinct forms and gear material in the active regional art."""
from pathlib import Path
from PIL import Image
from itertools import combinations
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'client/assets'
layouts=[('regional_heroes','regional_hero_equipment',18,[(r,r+3,r+6) for r in range(3)]),('regional_uppercut_hero','regional_uppercut_equipment',2,[(0,1,2)]),('regional_locomotion','regional_locomotion_gear',16,[(r,r+3,r+6) for r in range(3)]),('regional_motion','regional_motion_gear',24,[(r,r+3,r+6) for r in range(3)]),('regional_cast','regional_cast_gear',15,[(0,1,2),(3,4,5)]),('regional_finisher','regional_finisher_gear',17,[(0,1,2)])]
def cell(im,c,r):return im.crop((c*64,r*64,(c+1)*64,(r+1)*64))
for body,gear,frames,groups in layouts:
    with Image.open(A/(body+'.png')) as h, Image.open(A/(gear+'.png')) as g:
        pairs=0;smallest=4096
        for rows in groups:
            for f in range(frames):
                masks=[cell(h,f,r).getchannel('A').tobytes() for r in rows]
                for a,b in combinations(masks,2):
                    diff=sum(x!=y for x,y in zip(a,b));assert diff>0,(body,rows,f)
                    smallest=min(smallest,diff);pairs+=1
        print(f'PASS {body}: {pairs} pairwise form silhouettes, min alpha difference {smallest} pixels')
# Check every normal-race gear slot has distinct actual colors.
with Image.open(A/'regional_hero_equipment.png') as gear:
    for slot in range(5):
        raw=[cell(gear,0,r*5+slot).tobytes() for r in range(3)]
        colors=[frozenset(b[i:i+3] for i in range(0,len(b),4) if b[i+3]) for b in raw]
        assert all(colors) and len(set(colors))==3,(slot,colors)
print('PASS 5 slots with distinct material palettes across 3 races')
