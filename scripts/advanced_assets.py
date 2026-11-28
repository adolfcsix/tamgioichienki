"""Original procedural pixel art for three advanced regions. No external assets."""
from PIL import Image, ImageDraw, ImageColor
import random, math

PALETTES=[('#687c9c','#efce9e','#64758b','#414e64','#bca175','#756752','#f1d59b'),('#244b51','#8cbb83','#376d59','#264c43','#8da96a','#48634d','#d3e8a1'),('#322e58','#b19cc6','#685d91','#423f67','#ab98cf','#635b82','#bceaf4')]

def build(out):
 for r,(sky,horizon,far,near,light,soil,glow) in enumerate(PALETTES):
  rng=random.Random(760+r);im=Image.new('RGB',(320,180));d=ImageDraw.Draw(im)
  a,b=map(ImageColor.getrgb,(sky,horizon))
  for y in range(180): d.line((0,y,319,y),fill=tuple(round(x+(z-x)*y/179) for x,z in zip(a,b)))
  d.ellipse((238,18,270,50),fill=glow)
  for layer,col in enumerate((far,near)):
   pts=[(x,96+layer*19-round(18*math.sin(x/320*math.tau*(3+layer)+r)+10*math.cos(x/320*math.tau*5))) for x in range(0,321,8)]
   d.polygon([(0,180),*pts,(320,180)],fill=col)
   for i in range(0,len(pts)-1,2):d.line([pts[i],(pts[i][0]+4,pts[i][1]+11),pts[i+1]],fill=light,width=1)
  im.save(out/f'advanced_bg{r}.png')
  foreground=Image.new('RGBA',(320,180));d=ImageDraw.Draw(foreground)
  for x in range(8,320,32):
   h=rng.randint(19,39);y=140-h
   if r==1:
    d.rectangle((x+11,y+9,x+16,140),fill=soil);d.polygon([(x,y+15),(x+10,y),(x+22,y+3),(x+30,y+16),(x+19,y+23),(x+5,y+22)],fill=near);d.line((x+9,y+5,x+20,y+5),fill=light,width=2)
   else:
    d.polygon([(x,140),(x+5,y+8),(x+15,y),(x+23,y+13),(x+27,140)],fill=near);d.polygon([(x+15,y),(x+23,y+13),(x+20,140),(x+12,140)],fill=far);d.line((x+5,y+8,x+15,y,x+12,140),fill=light,width=1)
  foreground.save(out/f'advanced_near{r}.png')
  tiles=Image.new('RGBA',(64,32));d=ImageDraw.Draw(tiles);d.rectangle((0,0,63,31),fill=soil);d.rectangle((0,0,31,5),fill=near);d.line((0,0,31,0),fill=light,width=2)
  for tx in (0,32):
   for y in range(8,32,8):
    d.line((tx,y,tx+31,y),fill=near)
    for x in range(tx+(4 if y%16 else 12),tx+32,16): d.line((x,y-7,x,y),fill=near)
   for _ in range(18):
    x=rng.randrange(tx,tx+32);y=rng.randrange(7,32);d.point((x,y),fill=light)
  tiles.save(out/f'advanced_terrain{r}.png')
  props=Image.new('RGBA',(192,48))
  for f in range(3):
   c=Image.new('RGBA',(64,48));d=ImageDraw.Draw(c);ink='#263039'
   if f==0:
    for x,y,w in [(3,24,22),(22,5,25),(44,27,17)]:
     d.polygon([(x,47),(x+2,y+7),(x+w//2,y),(x+w-1,y+10),(x+w-1,47)],fill=ink);d.polygon([(x+3,46),(x+5,y+8),(x+w//2,y+2),(x+w-3,y+11),(x+w-3,46)],fill=far);d.line((x+5,y+8,x+w//2,y+2,x+w//2,44),fill=glow,width=2)
   elif f==1:
    d.rectangle((6,15,19,47),fill=ink);d.rectangle((9,16,16,46),fill=soil);d.rectangle((45,15,58,47),fill=ink);d.rectangle((48,16,55,46),fill=soil)
    d.polygon([(3,17),(12,5),(52,5),(61,17),(47,21),(39,13),(25,13),(17,21)],fill=ink);d.polygon([(8,16),(15,7),(49,7),(56,16),(48,18),(40,11),(24,11),(16,18)],fill=light)
    d.rectangle((29,6,34,12),fill=glow)
   else:
    for x in range(5,60,10):
     h=rng.randrange(10,31);d.line((x,47,x+3,47-h),fill=near,width=4);d.line((x+3,47-h,x+7,50-h),fill=light,width=2);d.point((x+3,47-h),fill=glow)
   props.alpha_composite(c,(64*f,0))
  props.save(out/f'advanced_props{r}.png')
  atlas=Image.new('RGBA',(576,32))
  for f in range(12):
   c=Image.new('RGBA',(48,32));d=ImageDraw.Draw(c);ink='#202936';bob=f%2
   if f>=10:
    d.polygon([(4,30),(9,24-bob),(20,23),(29,25-bob),(42,23),(45,30)],fill=ink);d.polygon([(8,29),(14,25),(25,26),(38,25),(42,29)],fill=far);d.point((15+bob*3,26),fill=glow)
   else:
    stretch=2 if f in (6,7) else 0;top=6+bob+(2 if f in (4,5) else 0);body=light if f in (8,9) else far
    for x,dx in [(13,(-1)**f*3),(32,(-1)**(f+1)*3)]:
     d.polygon([(x-4,20),(x+4,20),(x+dx+5,30),(x+dx-5,30)],fill=ink);d.line((x,23,x+dx,28),fill=near,width=4)
    if r==0: # horned cliff beast
     d.polygon([(5,20),(10,top+5),(21,top),(29,top+2),(39,top+6),(43+stretch,19),(35,26),(12,26)],fill=ink)
     d.polygon([(9,20),(13,top+6),(21,top+2),(29,top+4),(38,top+8),(41+stretch,19),(33,24),(13,24)],fill=body)
     d.polygon([(11,top+7),(5,top-4),(16,top+3)],fill=light);d.polygon([(27,top+3),(34,top-4),(35,top+8)],fill=light)
    elif r==1: # bark guardian with leaf crown
     d.polygon([(9,24),(10,top+2),(16,top-4),(23,top),(31,top-5),(36,top+3),(40+stretch,23),(30,26),(15,26)],fill=ink)
     d.polygon([(13,23),(14,top+3),(24,top+3),(33,top+3),(37+stretch,23),(28,25),(17,25)],fill=body)
     d.line((18,top+4,16,23),fill=soil,width=3);d.line((29,top+3,31,23),fill=soil,width=3);d.polygon([(14,top),(21,top-5),(25,top+1),(33,top-5),(36,top+2)],fill=light)
    else: # segmented crystal carapace
     for x,y,w in [(6,top+5,18),(19,top,17),(32,top+7,13+stretch)]:
      d.polygon([(x,y+13),(x+2,y+3),(x+w//2,y),(x+w-1,y+5),(x+w-1,y+14)],fill=ink);d.polygon([(x+2,y+12),(x+4,y+4),(x+w//2,y+2),(x+w-3,y+6),(x+w-3,y+12)],fill=body);d.line((x+w//2,y+2,x+w//2,y+11),fill=glow)
    d.rectangle((31+stretch,top+9,34+stretch,top+11),fill=glow if f not in (4,5) else '#ffb16f');d.point((33+stretch,top+9),fill='#fff4d4')
    if f in (6,7):d.line((39,21-bob,46,17-bob),fill=glow,width=2)
   # Deliberate frame signature via visible moving dust, also separates recovery frames.
   d.point((2+f*3%42,30),fill=light)
   atlas.alpha_composite(c,(f*48,0))
  atlas.save(out/f'advanced_mob{r}.png')
