"""Original companion designs; licensed PixelFX derivatives are in pixelfx_assets.py."""
from PIL import Image, ImageDraw

PALETTES=[('#3e343e','#ebbb91','#bf8150','#e6c17d','#4e536d'),('#294b3e','#a8d28c','#468c76','#b4d89e','#3e5960'),('#676782','#d9b18d','#7064aa','#cfbdf1','#42435c')]

def build(out):
    for race,(hair,skin,cloth,trim,boots) in enumerate(PALETTES):
        atlas=Image.new('RGBA',(384,32)); ink='#252e36'
        for f in range(12):
            im=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(im)
            if f==11:
                d.polygon([(3,27),(7,23),(16,23),(22,26),(29,26),(29,31),(3,31)],fill=ink)
                d.rectangle((5,25,11,29),fill=hair);d.rectangle((12,25,16,29),fill=skin);d.rectangle((17,26,23,30),fill=cloth);d.rectangle((24,27,27,30),fill=boots)
            elif f==10:
                d.ellipse((7,23,25,31),fill=ink);d.polygon([(9,24),(23,24),(24,28),(8,28)],fill=boots)
                d.rectangle((10,18,21,26),fill=cloth,outline=ink);d.rectangle((9,8,22,19),fill=skin,outline=ink);d.polygon([(8,13),(8,7),(13,5),(18,6),(23,9),(23,14),(16,10),(12,13)],fill=hair)
                d.line((14,15,17,15),fill=ink);d.line((20,15,21,15),fill=ink);d.line((12,23,20,23),fill=trim,width=2)
            else:
                bob=(0,1,0,1,0,1,1,0,0,1)[f]; step=(0,0,-3,-1,3,1,-2,2,-2,1)[f]; lift=3 if f in (6,7) else 0
                for x,dx in [(12,step),(19,-step)]:
                    d.line((x,23+bob,x+dx,29-lift),fill=ink,width=5);d.line((x,24+bob,x+dx,29-lift),fill=boots,width=3);d.rectangle((x+dx-2,29-lift,x+dx+3,31-lift),fill=ink);d.line((x+dx-1,30-lift,x+dx+2,30-lift),fill=trim)
                d.polygon([(10,15+bob),(21,15+bob),(24,23+bob),(8,23+bob)],fill=ink);d.polygon([(11,16+bob),(20,16+bob),(22,22+bob),(10,22+bob)],fill=cloth)
                d.line((12,17+bob,18,20+bob),fill=trim,width=2);d.line((10,23+bob,22,23+bob),fill=trim,width=2)
                hand=(27,16) if f==8 else (24,19) if f==9 else (24-step//2,21+bob)
                for sx,sy,ex,ey in [(10,17+bob,7+step//2,21+bob),(21,17+bob,*hand)]:
                    d.line((sx,sy,ex,ey),fill=ink,width=5);d.line((sx,sy,ex,ey),fill=skin,width=3);d.point((ex,ey),fill=trim)
                d.rounded_rectangle((8,4+bob,23,16+bob),radius=4,fill=skin,outline=ink,width=1)
                shapes=[[(7,10),(7,4),(12,2),(14,5),(18,1),(20,4),(24,4),(25,9),(21,11),(17,8),(12,10)],[(7,9),(9,3),(13,1),(16,4),(21,2),(25,5),(25,10),(21,8),(15,9),(10,11)],[(8,9),(8,4),(14,1),(19,3),(23,1),(25,7),(23,10),(20,7),(15,9),(11,10)]]
                d.polygon([(x,y+bob) for x,y in shapes[race]],fill=ink);d.polygon([(9,5+bob),(14,3+bob),(18,5+bob),(23,5+bob),(23,8+bob),(18,7+bob),(12,8+bob),(9,9+bob)],fill=hair)
                d.line((10,8+bob,23,8+bob),fill=trim,width=1);d.point((16,8+bob),fill='#fff2c5')
                d.point((17,11+bob),fill=ink);d.point((21,11+bob),fill=ink);d.point((18,11+bob),fill='#fff3d9');d.line((19,14+bob,21,13+bob),fill=hair)
                if race==1:d.polygon([(8,10+bob),(5,8+bob),(6,13+bob),(9,13+bob)],fill=skin)
                if race==2:d.point((13,5+bob),fill='#eee5ff')
            atlas.alpha_composite(im,(f*32,0))
        atlas.save(out/f'companion{race}.png')
