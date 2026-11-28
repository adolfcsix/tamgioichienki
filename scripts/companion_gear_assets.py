"""Original two-slot overlays: match companion_art_assets.py pose anchors exactly."""
from PIL import Image, ImageDraw

def build(out):
    atlas=Image.new('RGBA',(384,64))
    for f in range(12):
        br=Image.new('RGBA',(32,32)); gd=br.copy(); b=ImageDraw.Draw(br); g=ImageDraw.Draw(gd)
        if f==11: # knocked-out pose: gear remains visible on prone body
            b.rectangle((17,27,19,29),fill='#81532f');b.line((17,27,19,27),fill='#f9db8b')
            g.rectangle((18,26,22,28),fill='#456b83');g.line((18,26,22,26),fill='#b5d9df')
        elif f==10:
            b.rectangle((10,21,12,24),fill='#81532f');b.line((10,21,12,21),fill='#f9db8b')
            g.polygon([(12,19),(19,19),(20,23),(15,25),(11,23)],fill='#456b83',outline='#253b4a');g.line((13,20,18,20),fill='#b5d9df')
        else:
            bob=(0,1,0,1,0,1,1,0,0,1)[f]; step=(0,0,-3,-1,3,1,-2,2,-2,1)[f]
            hand=(27,16) if f==8 else (24,19) if f==9 else (24-step//2,21+bob)
            for x,y in [(7+step//2,21+bob),hand]:
                b.rectangle((x-1,y-2,x+1,y),fill='#81532f');b.line((x-1,y-2,x+1,y-2),fill='#f9db8b');b.point((x,y-1),fill='#c79450')
            g.polygon([(12,17+bob),(19,17+bob),(21,20+bob),(16,23+bob),(11,20+bob)],fill='#456b83',outline='#253b4a');g.line((13,18+bob,19,18+bob),fill='#b5d9df');g.point((16,20+bob),fill='#f5d88a')
        atlas.alpha_composite(br,(f*32,0));atlas.alpha_composite(gd,(f*32,32))
    atlas.save(out/'companion_gear.png')
