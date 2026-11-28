"""Original pixel UI frames; no game-extracted art. Reuse action_icons for content."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'client/assets/ui'
PALETTES={
 'normal':('#532613','#a34418','#ef8e28','#ffd381','#933512','#15394f','#356d85'),
 'hover':('#532613','#ba581c','#ffb53b','#ffe8a1','#aa4315','#1d5269','#5196a6'),
 'selected':('#164b33','#21864e','#50d575','#c2f7a0','#14633c','#174852','#4b9e88'),
 'locked':('#302d26','#6f5b48','#a48b64','#c6b494','#524132','#28343c','#414d51'),
 'selected_locked':('#164b33','#3a7251','#83a879','#c2d5a0','#395c41','#273a36','#42534b'),
}
def frame(name):
    dark,shadow,rim,light,inner,bottom,top=PALETTES[name]
    im=Image.new('RGBA',(44,44));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,43,43),radius=5,fill=dark)
    d.rounded_rectangle((1,1,42,42),radius=4,fill=shadow)
    d.rounded_rectangle((2,2,41,41),radius=3,fill=rim)
    d.line((5,3,38,3),fill=light,width=2);d.line((3,5,3,38),fill=light)
    d.rectangle((5,5,38,38),fill=inner)
    from PIL.ImageColor import getrgb
    a,b=getrgb(top),getrgb(bottom)
    for y in range(6,38):
        q=(y-6)/31; d.line((6,y,37,y),fill=tuple(round(x*(1-q)+z*q) for x,z in zip(a,b)))
    d.line((6,6,37,6),fill=light)
    return im
def classic_icons():
    """Compose existing hero/effect sprites into dense 32px pictograms."""
    assets=ROOT/'client/assets'
    def crop(name,rect):
        with Image.open(assets/f'{name}.png') as src:
            return src.convert('RGBA').crop(rect)
    def place(dst,src,xy,maxsize):
        bbox=src.getchannel('A').getbbox()
        if not bbox:return
        src=src.crop(bbox)
        ratio=min(maxsize[0]/src.width,maxsize[1]/src.height)
        src=src.resize((max(1,round(src.width*ratio)),max(1,round(src.height*ratio))),Image.Resampling.NEAREST)
        dst.alpha_composite(src,(xy[0]-src.width//2,xy[1]-src.height//2))
    old=crop('action_icons',(0,0,256,32))
    # Colored, inset background echoes classic illustrated skill slots, without game art.
    colors=[('#462231','#d56438'),('#133459','#168ed0'),('#622c25','#e48926'),('#164836','#59ab4a'),('#35204f','#855bc4'),('#233d59','#779eb4'),('#332453','#9468d1'),('#28542c','#6fbc42')]
    out=Image.new('RGBA',(256,32))
    from PIL.ImageColor import getrgb
    for i,(dark,bright) in enumerate(colors):
        cell=Image.new('RGBA',(32,32));d=ImageDraw.Draw(cell);a,b=getrgb(dark),getrgb(bright)
        for y in range(1,31):
            for x in range(1,31):
                t=max(0,1-((x-19)**2+(y-12)**2)**.5/24)
                d.point((x,y),fill=tuple(round(v+(w-v)*t) for v,w in zip(a,b))+(255,))
        d.line((2,2,29,2),fill=bright);d.line((2,2,2,29),fill=bright)
        if i==0:
            place(cell,crop('native_uppercut',(396,0,528,128)),(21,13),(25,25))
            place(cell,old.crop((0,0,32,32)),(12,18),(22,24))
        elif i==1:
            place(cell,crop('regional_locomotion',(0,0,64,64)),(9,19),(16,27))
            place(cell,crop('native_uppercut',(528,0,660,128)),(22,13),(21,23))
            place(cell,old.crop((32,0,64,32)),(21,17),(20,15))
        elif i in (2,3,4):
            race=i-2
            place(cell,crop('regional_locomotion',(0,race*64,64,(race+1)*64)),(10,18),(18,26))
            place(cell,crop(f'skill_signature{race}',(144,0,192,48)),(21,13),(24,24))
        else:
            place(cell,old.crop((i*32,0,(i+1)*32,32)),(16,16),(27,27))
        out.alpha_composite(cell,(i*32,0))
    return out

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    for name in PALETTES: frame(name).save(OUT/f'skill_{name}.png')
    classic_icons().save(ROOT/'client/assets/classic_action_icons.png')
