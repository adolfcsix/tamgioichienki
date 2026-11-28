"""Build the first frontier scenery variants from existing project PNGs only.
No external download, no collision or gameplay geometry.
"""
from pathlib import Path
from PIL import Image, ImageOps

# (source atlas, cell, width, height, x, baseline, flip)
# Depth layer: different silhouettes and composition for each frontier.
COMPOSITIONS = (
    [('advanced_props0',0,64,66,18,139,False),('advanced_props0',1,48,45,112,139,True),('advanced_props0',0,82,79,218,139,True)],
    [('decor1',2,74,96,8,139,False),('advanced_props1',1,64,55,110,139,False),('decor1',2,80,106,223,139,True)],
    [('advanced_props2',0,91,88,12,139,False),('advanced_props2',0,45,54,123,139,True),('advanced_props2',0,84,103,213,139,True)],
)
GRADES = ((0.93,1.01,1.06),(0.82,0.96,0.86),(0.74,0.80,1.0))

def grade(im, rgb):
    r,g,b,a=im.convert('RGBA').split()
    return Image.merge('RGBA',(*(ch.point(lambda v, k=k: min(255,round(v*k))) for ch,k in zip((r,g,b),rgb)),a))

def build(out):
    for race, composition in enumerate(COMPOSITIONS):
        base=Image.open(out/f'advanced_bg{race}.png').convert('RGBA')
        # Blend edge strips in place: equal edge columns without discarding the sky art.
        far=base.copy()
        for x in range(12):
            left=base.crop((x,0,x+1,180));right=base.crop((319-x,0,320-x,180))
            strength=(12-x)/24
            far.paste(Image.blend(left,right,strength),(x,0))
            far.paste(Image.blend(right,left,strength),(319-x,0))
        grade(far,GRADES[race]).save(out/f'frontier_far{race}.png')
        mid=Image.new('RGBA',(320,180))
        for source,slot,w,h,x,baseline,flip in composition:
            cellw=48 if source.startswith('decor') else 64
            src=Image.open(out/f'{source}.png').convert('RGBA').crop((slot*cellw,0,(slot+1)*cellw,48))
            if flip: src=ImageOps.mirror(src)
            src=src.resize((w,h),Image.Resampling.NEAREST)
            # Recede visually; do not compete with actors or foreground telegraphs.
            src=grade(src,tuple(k*.66 for k in GRADES[race]))
            src.putalpha(src.getchannel('A').point(lambda v: round(v*.76)))
            mid.alpha_composite(src,(x,baseline-h))
        mid.save(out/f'frontier_mid{race}.png')

if __name__=='__main__':
    build(Path(__file__).resolve().parents[1]/'client/assets')
