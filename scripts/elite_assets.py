"""Original elite designs. 48x32, 12 frames, shared ground anchor y=30."""
from PIL import Image, ImageDraw

PALETTES = [('#252a37','#53566c','#96929a','#d5b16b','#fff0b3'),
            ('#1e332d','#395d45','#74945a','#cfb66b','#d4f8a6'),
            ('#28263d','#555078','#9b88bc','#d6b782','#d1f5ff')]


def build(out):
    for r,(ink,shadow,mid,gold,glow) in enumerate(PALETTES):
        atlas=Image.new('RGBA',(576,32))
        for f in range(12):
            im=Image.new('RGBA',(48,32));d=ImageDraw.Draw(im)
            def poly(points,col):d.polygon(points,fill=col)
            if f>=10:
                # Fallen shell, with a visibly collapsing crest.
                k=f-10
                poly([(1,30),(4,20+k),(12,17+k),(21,23),(30,17+k),(39,21),(47,27),(47,30)],ink)
                poly([(5,29),(8,21+k),(13,19+k),(22,25),(31,20+k),(39,23),(45,29)],shadow)
                d.line((12,25+k,19,27+k),fill=gold,width=2)
                d.point((34-k*3,25+k),fill=glow)
            else:
                bob=f%2; crouch=3 if f in (4,5) else 0; reach=3 if f in (6,7) else 0
                y=5+bob+crouch; step=[0,2,-2,3,0,1,-2,2,0,-1][f]
                body=gold if f in (8,9) else mid
                # Feet are planted at the same baseline in all poses.
                for x,dx in [(13,step),(31,-step)]:
                    poly([(x-4,20),(x+4,20),(x+dx+5,29),(x+dx+4,30),(x+dx-6,30),(x+dx-5,26)],ink)
                    d.line((x,23,x+dx,27),fill=shadow,width=4)
                    d.line((x+dx-3,28,x+dx+3,28),fill=gold,width=1)
                if r==0: # plated cliff wyvern with broad stone wings and tusks
                    poly([(1,13+bob),(5,3+bob),(14,6+bob),(19,1+bob),(24,12),(16,23),(7,24)],ink)
                    poly([(4,13+bob),(7,6+bob),(14,10+bob),(19,4+bob),(21,13),(15,20),(8,21)],shadow)
                    d.line((7,6+bob,13,12+bob,9,18),fill=gold,width=2)
                    poly([(9,22),(12,y+5),(22,y),(31,y+1),(38,y+5),(45+min(1,reach),19),(37,26),(15,26)],ink)
                    poly([(13,21),(16,y+6),(23,y+3),(32,y+3),(39,y+9),(43,19),(34,24),(16,24)],body)
                    poly([(17,y+6),(16,y-3),(24,y+2),(24,y+8)],gold)
                    poly([(31,y+4),(37,y-3),(38,y+10)],gold)
                    d.line((24,y+5,29,y+9,26,21),fill=shadow,width=2)
                    poly([(38,20),(45,23),(39,25)],glow)
                elif r==1: # upright ancient guardian, branch crown and root gauntlets
                    poly([(5,25),(6,y+10),(12,y+5),(15,2+bob),(20,y+3),(23,1+bob),(28,y+4),(34,2+bob),(35,y+6),(43,y+10),(46,25),(32,27),(15,27)],ink)
                    poly([(11,24),(11,y+11),(17,y+7),(23,y+5),(30,y+7),(36,y+11),(41,24),(30,25),(16,25)],body)
                    for x,dy in [(16,0),(24,2),(33,0)]:d.line((x,y+6+dy,x-2,24),fill=shadow,width=3)
                    poly([(14,y+6),(12,3+bob),(18,5+bob),(22,1+bob),(24,8+bob),(30,4+bob),(35,3+bob),(32,y+6)],gold)
                    poly([(4,20),(10,y+10),(15,20),(12,27),(3,26)],shadow)
                    poly([(34,20),(40+reach,y+10),(46,21),(44,27),(35,26)],shadow)
                    d.line((4,24,11,25),fill=gold,width=2);d.line((37,24,44,24),fill=gold,width=2)
                    d.rectangle((21,y+10,25,y+14),fill=glow)
                else: # crystalline shell, asymmetric crown and shield facets
                    poly([(3,22),(6,11),(11,4+bob),(17,10),(22,1+bob),(29,8),(35,3+bob),(41,10),(46,22),(39,27),(10,27)],ink)
                    for x,top,w in [(7,9+bob,12),(18,4+bob,15),(31,8+bob,12)]:
                        poly([(x,23),(x+1,top+4),(x+w//2,top),(x+w-1,top+6),(x+w-1,23)],body)
                        poly([(x+2,22),(x+w//2,top+2),(x+w//2,22)],shadow)
                        d.line((x+w//2,top+2,x+w-3,top+7),fill=glow,width=1)
                    poly([(17,22),(24,13),(31,22),(24,26)],gold)
                    poly([(21,22),(24,17),(27,22),(24,24)],glow)
                    d.line((5,24,14,24),fill=gold,width=2);d.line((34,24,43,24),fill=gold,width=2)
                # Readable eye and anticipation/attack cue, without changing collision.
                d.rectangle((32+min(reach,2),y+10,35+min(reach,2),y+11),fill='#ffad70' if f in (4,5) else glow)
                if f in (6,7):d.line((39,20-bob,46,15-bob),fill=glow,width=2)
                if f in (8,9):d.line((8,14+bob,12,11+bob),fill=glow,width=1)
            atlas.alpha_composite(im,(48*f,0))
        atlas.save(out/f'elite_mob{r}.png')
