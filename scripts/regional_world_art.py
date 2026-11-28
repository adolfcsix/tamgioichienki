"""ART-08C: deterministic, decorative regional profiles from existing project art.
No external assets. Geometry, entities and portal positions remain server-owned.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from frontier_world_art import grade

# Per-map midground silhouettes: source, slot, x, width, height, flip.
# Buildings in villages, wild silhouettes in fields, quiet gardens in private homes.
LAYOUTS = (
    [('decor',0,12,66,48,False),('decor',2,92,48,67,False),('decor',0,166,82,61,True),('decor',0,263,45,35,False)],
    [('field',2,12,65,28,False),('decor',2,87,64,76,True),('field',0,179,70,44,False),('field',2,265,43,26,True)],
    [('decor',2,10,62,83,False),('decor',0,82,58,46,True),('decor',2,152,87,103,True),('decor',0,255,50,40,False)],
    [('decor',2,9,84,103,False),('field',0,108,54,43,True),('decor',2,176,76,101,True),('field',2,266,44,34,False)],
    [('field',0,10,61,54,False),('decor',0,79,68,55,False),('decor',0,165,70,59,True),('field',0,253,58,62,True)],
    [('field',0,9,82,74,False),('field',1,111,67,48,True),('field',0,197,66,84,True),('field',2,275,36,27,False)],
    [('decor',2,40,53,65,False),('decor',2,126,53,65,True),('decor',2,212,53,65,False)],
    [('decor',2,12,76,92,False),('decor',2,124,59,75,True),('decor',2,226,76,92,True)],
    [('field',0,30,49,53,False),('decor',2,133,48,64,False),('field',0,235,49,53,True)],
    [('advanced_props',1,9,90,74,False),('advanced_props',0,118,55,85,True),('advanced_props',1,220,84,94,True)],
    [('decor',2,10,84,112,False),('advanced_props',1,111,69,60,True),('decor',2,211,98,116,True)],
    [('advanced_props',0,10,85,115,False),('advanced_props',0,111,61,76,True),('advanced_props',0,199,108,126,False)],
)
RACES=(0,0,1,1,2,2,0,1,2,0,1,2)
# Adapt existing home tile with distinctive roof structure, using its original facade.
def home_facades(out):
    src=Image.open(out/'homes.png').convert('RGBA'); result=Image.new('RGBA',src.size)
    for race in range(3):
        im=src.crop((race*64,0,(race+1)*64,56)); d=ImageDraw.Draw(im)
        if race==0: # tiled eaves and timber gable
            d.rectangle((5,25,58,30),fill='#713f37');d.line((5,25,58,25),fill='#e4a674',width=2)
            for x in range(8,59,7): d.line((x,27,x,30),fill='#a8654a')
            d.line((23,22,32,14,41,22),fill='#e9b477',width=2)
            d.line((32,14,32,22),fill='#8d4841',width=2)
        elif race==1: # leaf canopy and living timber uprights
            d.polygon([(2,24),(4,13),(16,8),(28,11),(33,2),(43,8),(55,10),(62,22),(58,27),(42,22),(32,12),(18,24),(6,28)],fill='#284c3f')
            d.line([(5,21),(16,12),(28,15),(33,6),(43,12),(55,14),(59,22)],fill='#80a77b',width=2)
            d.line((5,31,5,51),fill='#426b59',width=3); d.line((57,31,57,51),fill='#426b59',width=3)
        else: # stepped stone parapet and central crystal ornament
            d.rectangle((5,17,58,25),fill='#53647f');d.rectangle((13,12,50,17),fill='#647991');d.rectangle((24,7,39,12),fill='#8296ad')
            d.line((5,17,58,17),fill='#aebfd5');d.line((13,12,50,12),fill='#aebfd5')
            d.polygon([(32,2),(37,9),(32,16),(27,9)],fill='#bad7f5');d.line((32,3,32,14),fill='#e1efff')
            for x in (7,54): d.rectangle((x,31,x+3,51),fill='#82919d')
        result.alpha_composite(im,(race*64,0))
    return result

def build(out):
    for mid,layout in enumerate(LAYOUTS):
        race=RACES[mid]; im=Image.new('RGBA',(320,180))
        for prefix,slot,x,w,h,flip in layout:
            atlas=Image.open(out/f'{prefix}{race}.png').convert('RGBA')
            cellw=48 if prefix=='decor' else 64
            crop=atlas.crop((slot*cellw,0,(slot+1)*cellw,48))
            if flip:crop=ImageOps.mirror(crop)
            crop=grade(crop.resize((w,h),Image.Resampling.NEAREST),(.76,.79,.83))
            crop.putalpha(crop.getchannel('A').point(lambda a: round(a*.67)))
            im.alpha_composite(crop,(x,139-h))
        im.save(out/f'regional_mid{mid}.png')
    home_facades(out).save(out/'regional_homes.png')

if __name__=='__main__':
    build(Path(__file__).resolve().parents[1]/'client/assets')
