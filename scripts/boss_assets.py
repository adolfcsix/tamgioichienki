"""Original 64x48 stone sentinel; 12 cells follow the existing mob pose contract."""
from PIL import Image, ImageDraw

def build(out):
    sheet=Image.new('RGBA',(768,48))
    for f in range(12):
        im=Image.new('RGBA',(64,48));d=ImageDraw.Draw(im)
        ink='#302c39'; rock='#68777e'; light='#a9b5aa'; shadow='#454a59'; gold='#d2a662'
        dead=f>=10; y=14 if dead else (f%2); arm=[0,2,4,-3,-5,-7,-2,5,3,1,0,2][f]
        # Flatten defeated silhouette; same ground anchor on every pose.
        if dead:
            d.polygon([(7,46),(7,39),(19,32),(28,34),(39,31),(55,38),(59,46)],fill=ink)
            d.polygon([(11,44),(13,39),(20,35),(31,38),(41,34),(53,40),(55,44)],fill=rock)
            d.line((17,39,25+f%2,42,38,38),fill=gold,width=2)
        else:
            d.polygon([(10,46),(12,31+y),(4,21+y+arm),(8,13+y+arm),(18,15+y),(21,8+y),(25,2+y),(31,9+y),(39,3+y),(43,11+y),(47,16+y),(55,13+y-arm),(60,21+y-arm),(51,34+y),(54,46)],fill=ink)
            d.polygon([(17,43),(18,28+y),(24,17+y),(40,17+y),(46,28+y),(48,43)],fill=rock)
            d.polygon([(22,18+y),(27,10+y),(39,10+y),(45,18+y),(40,27+y),(26,27+y)],fill=shadow)
            d.polygon([(27,12+y),(37,12+y),(40,17+y),(32,22+y),(25,17+y)],fill=light)
            d.line((27,17+y,30,17+y),fill='#ffe6a3',width=2);d.line((35,17+y,38,17+y),fill='#ffe6a3',width=2)
            d.polygon([(20,27+y),(32,23+y),(44,27+y),(32,37+y)],fill=ink)
            d.polygon([(24,28+y),(32,25+y),(40,28+y),(32,33+y)],fill='#f8d58c' if f in (4,5,6,7) else gold)
            for x,dy in [(8,arm),(46,-arm)]:
                d.polygon([(x,19+y+dy),(x+8,17+y+dy),(x+12,26+y+dy),(x+7,34+y+dy),(x,30+y+dy)],fill=rock)
                d.line((x+1,21+y+dy,x+7,19+y+dy),fill=light,width=2)
            d.rectangle((14,39,27,46),fill=shadow);d.rectangle((37,39,50,46),fill=shadow)
            d.line((15,43,26,43),fill=gold);d.line((38,43,49,43),fill=gold)
        sheet.alpha_composite(im,(64*f,0))
    sheet.save(out/'boss_sentinel.png')
