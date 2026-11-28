"""Original fusion palette on existing geometry; existing MIT orb/aura are reused at runtime."""
from PIL import Image
from transform_assets import ASC,tone
FUSION=[('#ffe2a1','#3b7887'),('#d4f4da','#325a94'),('#f4d7ac','#8b4679')]
def recolor(im,race):
    im=im.convert('RGBA');mapping={}
    for old,new,levels in zip(ASC[race],FUSION[race],[(1,1.35,1.25),(1,1.35,.7,1.4)]):
        for k in levels: mapping[tone(old,k)]=tone(new,k)
    im.putdata([(*mapping.get(p[:3],p[:3]),p[3]) for p in im.getdata()]);return im

def build(out):
    for r in range(3):recolor(Image.open(out/f'transform_hero{r}.png'),r).save(out/f'fusion_hero{r}.png')
    recolor(Image.open(out/'transform_combo.png'),0).save(out/'fusion_combo.png')
