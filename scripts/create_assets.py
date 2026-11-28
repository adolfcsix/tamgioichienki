from PIL import Image, ImageDraw
from pathlib import Path
import random
out=Path(__file__).resolve().parents[1]/'client'/'assets';out.mkdir(exist_ok=True)
# Six dedicated Liên kích poses after the base 12: contact/recover per hit.
POSE_BOB=[0,1,0,1,0,1,0,1,1,0,1,0,1,2,0,1,0,1]
POSE_LEAN=[0,0,0,0,0,0,0,0,1,2,1,0,1,0,1,0,1,0]
POSE_STRIDE=[(0,0),(0,0),(-3,2),(-1,1),(3,-2),(1,-1),(-2,2),(-3,1),(-2,1),(1,3),(0,-2),(0,0),(-4,4),(-2,2),(3,-4),(1,-2),(-4,5),(-1,2)]
POSE_ARM=[(8,21,24,21),(8,22,24,20),(7,21,24,23),(9,22,23,20),(8,23,25,19),(9,20,23,22),(7,18,24,18),(6,19,25,17),(7,22,22,16),(8,21,28,16),(8,22,24,19),(0,0,0,0),(8,23,29,18),(10,20,23,15),(26,12,24,23),(12,14,24,19),(26,8,28,12),(9,19,25,16)]
# Twelve original 32px poses per hero: idle 0-1, walk 2-5, air 6-7,
# strike/recovery 8-10, defeated 11. Standing/walk feet anchored at y=31.
for i,(hair,skin,shirt,pants) in enumerate([('#302e42','#efbe96','#be7845','#414c71'),('#254f49','#9cce87','#754d83','#31584d'),('#b8c6d8','#d3a482','#5374a1','#3e405d')]):
 count=18 if i==0 else 12
 im=Image.new('RGBA',(32*count,32)); ink='#202a35'
 from PIL import ImageColor
 def tone(c,k):return tuple(max(0,min(255,round(v*k))) for v in ImageColor.getrgb(c))
 for f in range(count):
  cell=Image.new('RGBA',(32,32));d=ImageDraw.Draw(cell)
  bob=POSE_BOB[f]
  if f==11:
   # Defeated pose, body horizontal and still foot/ground aligned.
   d.polygon([(3,26),(8,22),(16,22),(23,25),(29,24),(30,30),(3,30)],fill=ink)
   d.rectangle((5,24,12,29),fill=hair);d.rectangle((12,24,16,28),fill=skin)
   d.rectangle((17,25,23,29),fill=shirt);d.rectangle((24,26,28,29),fill=pants)
   d.line((13,26,15,26),fill=ink);d.point((18,25),fill=tone(shirt,1.4))
  else:
   lean=POSE_LEAN[f]
   def poly(pts,c):d.polygon([(x+lean,y+bob) for x,y in pts],fill=c)
   def line(pts,c,w=1):d.line([(x+lean,y+bob) for x,y in pts],fill=c,width=w)
   # Trousers: two separate moving legs and articulated boots.
   stride=POSE_STRIDE[f]
   for base,dx in [(13,stride[0]),(20,stride[1])]:
    foot=31 if f<6 or f>=8 else 28-(f%2)
    d.polygon([(base-3,22),(base+2,22),(base+dx+2,foot),(base+dx-4,foot)],fill=ink)
    d.line((base-1,24,base+dx-1,foot-3),fill=pants,width=3)
    d.line((base,24,base+dx,foot-3),fill=tone(pants,1.4))
    d.rectangle((base+dx-3,foot-2,base+dx+2,foot-1),fill='#414552')
   # Tunic, wrap, neck and arms; highlights maintain coherent palette.
   poly([(10,15),(20,14),(23,18),(22,24),(10,24),(8,19)],ink)
   poly([(11,16),(19,15),(21,18),(20,22),(11,22),(10,19)],shirt)
   poly([(11,16),(16,16),(13,21),(11,20)],tone(shirt,1.35))
   line([(12,23),(20,23)],'#e0be77',2);line([(16,17),(18,18),(17,22)],tone(shirt,.7))
   arm=POSE_ARM[f]
   for sx,sy,ex,ey in [(10,17,arm[0],arm[1]),(21,17,arm[2],arm[3])]:
    line([(sx,sy),(ex,ey)],ink,5);line([(sx,sy),(ex,ey)],skin,3);line([(ex-1,ey),(ex+1,ey)],tone(skin,.82),1)
   poly([(9,6),(12,2),(20,2),(24,6),(23,13),(20,16),(12,15),(9,12)],ink)
   poly([(11,6),(14,4),(20,4),(22,7),(22,12),(19,14),(13,14),(11,11)],skin)
   poly([(12,8),(13,12),(17,14),(19,14),(20,12),(14,12)],tone(skin,.87))
   if i==0: hairshape=[(8,9),(8,4),(11,1),(14,3),(18,0),(21,3),(24,2),(25,7),(22,9),(19,6),(16,9),(12,7),(11,10)]
   elif i==1: hairshape=[(8,8),(8,4),(12,2),(14,0),(17,4),(20,1),(24,4),(25,8),(22,9),(21,6),(17,7),(13,6),(11,10)]
   else: hairshape=[(8,8),(9,3),(13,1),(18,2),(22,0),(24,4),(25,7),(23,9),(20,6),(16,7),(13,6),(11,10)]
   poly(hairshape,ink);poly([(10,6),(12,3),(15,4),(18,2),(22,4),(23,6),(20,5),(16,6),(13,5),(11,8)],hair)
   line([(11,5),(14,3),(16,4)],tone(hair,1.35));line([(18,3),(21,4)],tone(hair,1.25))
   line([(17,9),(18,9)],ink);line([(21,9),(22,9)],ink)
   line([(17,10),(17,11)],'#fff5db');line([(18,10),(18,11)],ink)
   line([(19,13),(21,12)],tone(skin,.6))
   if i==1:poly([(9,9),(6,8),(7,12),(11,12)],tone(skin,.9))
   if i==2:line([(13,7),(14,5)],'#e1d7ff')
  im.alpha_composite(cell,(32*f,0))
 if i==0: im.crop((384,0,576,32)).save(out/'combo_hero.png')
 im.crop((0,0,384,32)).save(out/f'hero{i}.png')
 im=Image.new('RGB',(320,180));d=ImageDraw.Draw(im)
 skies=[('#91c9e0','#d3e8cb','#7da7a2','#638a80'),('#7ec2bf','#cce8b8','#5d9280','#42786b'),('#c7a9aa','#f1d4ab','#a28188','#876a71')];top,bottom,mountain,near=skies[i]
 from PIL import ImageColor
 c1=ImageColor.getrgb(top);c2=ImageColor.getrgb(bottom)
 for y in range(180):d.line((0,y,320,y),fill=tuple(int(a+(b-a)*y/180) for a,b in zip(c1,c2)))
 # Multi-layer ridge silhouettes with stepped contour highlights and cloud bands.
 rng=random.Random(18+i)
 sun=(246,30);d.ellipse((sun[0]-14,sun[1]-14,sun[0]+14,sun[1]+14),fill='#fff0c3')
 for cx,cy in [(16,26),(111,44),(181,21),(303,38)]:
  d.ellipse((cx-14,cy-3,cx+16,cy+5),fill=tuple(int(v*.96+10) for v in c2))
  d.ellipse((cx-5,cy-8,cx+9,cy+4),fill=tuple(int(v*.96+10) for v in c2))
 for level,(base,col,amplitude) in enumerate([(102,mountain,38),(118,near,26)]):
  points=[]
  for x in range(0,321,8):
   phase=x/320*6.2831853
   yy=round(base-amplitude*(.5+.28*__import__('math').sin(phase*3+level+i)+.18*__import__('math').sin(phase*7+i)))
   if x==320:yy=points[0][1]
   points.append((x,yy))
  d.polygon([(0,149),*points,(320,149)],fill=col)
  tint=tuple(min(255,round(v*1.11)) for v in ImageColor.getrgb(col))
  for k in range(len(points)-1):
   x,y=points[k];nx,ny=points[k+1]
   if ny<y:d.line((x,y+1,nx,ny+1),fill=tint,width=2)
   if k%3==0:d.line((x+1,y+5,min(319,x+13),y+8),fill=tint)
 for k in range(13):
  x=k*27+2;y=rng.randint(107,128);d.rectangle((x,y,x+2,142),fill='#6a5848')
  for ox,oy,rr in [(-5,1,8),(4,0,8),(0,-7,9)]:
   d.polygon([(x+ox-rr,y+oy),(x+ox-rr//2,y+oy-rr),(x+ox+rr//2,y+oy-rr),(x+ox+rr,y+oy),(x+ox,y+oy+rr//2)],fill=near)
   d.line((x+ox-rr//2,y+oy-rr+1,x+ox+rr//2,y+oy-rr+1),fill=mountain)
 im.save(out/f'bg{i}.png')


# Original deterministic 32 px FX atlas. No upstream code/assets included.
import math
for kind,n in [('hit',8),('bolt',6)]:
 atlas=Image.new('RGBA',(32*n,32));
 for f in range(n):
  d=ImageDraw.Draw(atlas);cx=f*32+16;cy=16
  if kind=='hit':
   radius=3+f*1.45
   for k in range(8):
    a=k*math.pi/4+0.13
    x=cx+math.cos(a)*radius;y=cy+math.sin(a)*radius
    if f<7:d.line((round(x),round(y),round(x+math.cos(a)*max(1,6-f)),round(y+math.sin(a)*max(1,6-f))),fill=('#fff4ac' if f<3 else '#db7846'),width=1 if f>3 else 2)
   if f<4:
    r=5-f;d.polygon([(cx,cy-r-2),(cx+r,cy),(cx,cy+r+2),(cx-r,cy)],fill='#ffdf73');d.ellipse((cx-2,cy-2,cx+2,cy+2),fill='#fff8dd')
  else:
   r=6+f%3;d.ellipse((cx-r-3,cy-r-3,cx+r+3,cy+r+3),fill='#285d9d');d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#5ccce6');d.ellipse((cx-4,cy-4,cx+4,cy+4),fill='#f3ffff');d.point((cx+f-3,cy-12),fill='#91eafa')
 atlas.save(out/f'{kind}.png')
# Seamless 32 px terrain tiles with a top cap and soil strata; original art.
for i,(base,shade,grass,light) in enumerate([('#805c40','#62452f','#578c3e','#a6c66a'),('#435e51','#314b41','#479b83','#84d5b1'),('#906b58','#705348','#c39050','#e8c181')]):
 tile=Image.new('RGBA',(64,32));d=ImageDraw.Draw(tile);rng=random.Random(812+i)
 for col in range(2):
  off=32*col;d.rectangle((off,0,off+31,31),fill=base)
  for k in range(21):
   x=off+rng.randint(1,28);y=rng.randint(5 if col==0 else 1,30);d.line((x,y,min(off+31,x+rng.randint(1,3)),y),fill=shade)
  if col==0:
   d.rectangle((0,0,31,3),fill=grass);d.line((0,0,31,0),fill=light)
   for x in range(32):
    if rng.random()<.4:d.line((x,3,x,3+rng.randint(1,4)),fill=grass)
 tile.save(out/f'terrain{i}.png')

# Original foreground canopy tiles, separate from the distant landscape. Transparent top,
# integer pixel detail; deterministic and repeating at the boundary.
for i,(trunk,bark,leaf,lit,shadow) in enumerate([
 ('#68533c','#92704a','#426e43','#83a75b','#305743'),
 ('#42594e','#607a61','#356b60','#7bb59a','#294f4f'),
 ('#70534a','#ad7b5e','#896747','#c29b64','#654c42')]):
 layer=Image.new('RGBA',(320,180));d=ImageDraw.Draw(layer);rng=random.Random(392+i)
 for x in (35,112,194,271):
  base=140; top=rng.randint(86,105);h=base-top
  d.polygon([(x-4,base),(x-3,top),(x+4,top),(x+6,base)],fill=trunk)
  d.line((x+1,top+3,x+1,base-3),fill=bark,width=2)
  for direction in (-1,1):
   d.line((x,top+18,x+direction*11,top+7),fill=trunk,width=3)
  for dx,dy,r in [(-13,5,12),(9,4,13),(-5,-7,14),(5,-15,10),(18,12,9),(-20,15,8)]:
   cx=x+dx;cy=top+dy
   d.polygon([(cx-r,cy),(cx-r+3,cy-r//2),(cx-5,cy-r),(cx+4,cy-r+1),(cx+r,cy-4),(cx+r-2,cy+5),(cx+4,cy+r//2),(cx-8,cy+r//2)],fill=shadow)
   d.polygon([(cx-r+3,cy-2),(cx-4,cy-r+2),(cx+5,cy-r+2),(cx+r-2,cy-4),(cx+r-4,cy+1),(cx-4,cy+3)],fill=leaf)
   for k in range(10):
    px=cx+rng.randint(-r//2,r//2);py=cy+rng.randint(-r//2,0)
    if layer.getpixel((px,py))[3]: d.line((px,py,px+1,py),fill=lit)
 for x in range(6,314,8):
  y=139;r=rng.randint(3,7)
  d.line((x,y,x-3,y-r),fill=shadow);d.line((x,y,x+2,y-r+2),fill=leaf);d.point((x+2,y-r+2),fill=lit)
 layer.save(out/f'near{i}.png')

# Mentor: a distinct original NPC with two idle frames (robe, silver hair, staff).
mentor=Image.new('RGBA',(64,32));d=ImageDraw.Draw(mentor)
for f in range(2):
 o=f*32; shift=f
 def poly(points,c): d.polygon([(o+x,y) for x,y in points],fill=c)
 def line(points,c,w=1): d.line([(o+x,y) for x,y in points],fill=c,width=w)
 poly([(7,29),(9,18),(12,14),(20,14),(23,18),(25,29)],'#263845')
 poly([(9,28),(11,19),(14,15),(19,15),(21,19),(23,28)],'#47766c')
 poly([(15,16),(17,18),(19,28),(13,28)],'#9bb398')
 line([(11,23),(21,23)],'#d3b46b',2)
 poly([(10,12),(9,7),(12,3),(18,2),(22,5),(23,12),(20,15),(13,15)],'#35404a')
 poly([(11,11),(11,7),(14,5),(20,5),(21,10),(19,14),(13,14)],'#d6a580')
 poly([(9,9),(9,5),(14,2),(20,2),(23,6),(20,7),(17,5),(15,8),(12,6),(11,9)],'#dce2d4')
 line([(14,10),(15,10)],'#27323b');line([(19,10),(20,10)],'#27323b')
 poly([(13,12),(16,13),(20,12),(19,15),(16,17),(13,15)],'#c9d1c8')
 line([(25,8+shift),(25,29)],'#725133',2);line([(26,8+shift),(26,27)],'#c9a369');poly([(23,8+shift),(25,4+shift),(28,7+shift),(26,10+shift)],'#d9c077')
 line([(21,19),(25,18)],'#d6a580',3)
mentor.save(out/'mentor.png')

# Merchant: original two-frame sprite, ochre vest, green turban and trading satchel.
merchant=Image.new('RGBA',(64,32));d=ImageDraw.Draw(merchant)
for f in range(2):
 o=f*32
 def poly(points,c): d.polygon([(o+x,y) for x,y in points],fill=c)
 def line(points,c,w=1): d.line([(o+x,y) for x,y in points],fill=c,width=w)
 poly([(8,31),(8,23),(5,21),(8,15),(13,13),(20,13),(25,16),(27,22),(24,24),(24,31)],'#2f3030')
 poly([(10,30),(10,22),(9,17),(14,14),(19,14),(23,17),(23,30)],'#a66d3e')
 poly([(13,15),(17,19),(20,15),(20,24),(12,24)],'#e0b36e')
 line([(12,25),(22,25)],'#533d35',2)
 poly([(10,13),(9,6),(14,3),(20,3),(24,8),(23,12),(20,15),(13,15)],'#382d2a')
 poly([(11,9),(13,7),(21,7),(22,11),(19,14),(13,13)],'#dba680')
 poly([(8,8),(10,3),(16,1),(23,3),(25,7),(21,9),(12,8)],'#39766b')
 line([(11,5),(22,5)],'#9dc3a0',2);line([(14,10),(15,10)],'#322e2c');line([(19,10),(20,10)],'#322e2c')
 line([(9,18),(7,23-f)],'#dba680',3)
 poly([(23,18),(28,19),(30,26),(28,30),(22,29),(21,24)],'#4d3830')
 poly([(24,20),(27,21),(28,27),(26,28),(23,27)],'#c79354')
 line([(23,22),(28,22)],'#f0c87c')
merchant.save(out/'merchant.png')


# Four gate animation frames. Stone arch and shifting luminous runes; no geometric placeholder in client.
gate=Image.new('RGBA',(128,36));d=ImageDraw.Draw(gate)
for f in range(4):
 o=f*32
 for y in range(36):
  for x in range(32):
   radius=((x-15.5)/11)**2+((y-19)/15)**2
   if radius<1 and y>=5:
    wave=(x*3+y+f*4)%13
    gate.putpixel((o+x,y),(36+wave*3,83+wave*5,113+wave*6,180))
 for x in (5,23):
  d.polygon([(o+x,34),(o+x,13),(o+x+3,8),(o+x+5,10),(o+x+5,34)],fill='#3b4957')
  for y in (14,20,26,32):d.rectangle((o+x+1,y,o+x+4,y+3),fill='#82918a');d.point((o+x+1,y),fill='#b2c5b1')
 d.polygon([(o+5,13),(o+7,7),(o+12,3),(o+19,3),(o+24,7),(o+27,13),(o+23,14),(o+21,9),(o+17,7),(o+13,7),(o+9,10),(o+9,14)],fill='#586c75')
 d.line((o+8,9,o+13,4,o+19,4,o+24,9),fill='#b0b8a3')
 for k in range(6):
  x=o+11+(k*5+f)%10;y=12+(k*7+f*3)%19;d.point((x,y),fill='#d3f6db')
 d.rectangle((o+3,34,o+29,35),fill='#495b62')
gate.save(out/'gate.png')

# Three original wild creatures: consistent ground anchor, palette and four idle poses.
# Each cell is authored separately to avoid atlas bleeding.
for race,(outline,body,shade,light,accent) in enumerate([
 ('#43384a','#bb8260','#85514b','#e8b580','#f4e7b3'),
 ('#304840','#779b65','#476e55','#b3d48b','#e7efad'),
 ('#42435d','#7d829c','#535877','#b9bbdb','#efca82')]):
 atlas=Image.new('RGBA',(192,32))
 for f in range(4):
  cell=Image.new('RGBA',(48,32));d=ImageDraw.Draw(cell);b=[0,1,0,-1][f]
  def poly(pts,c):d.polygon([(x,y+b) for x,y in pts],fill=c)
  # curled tail, silhouette and underbelly, feet anchored at y=30
  poly([(12,23),(5,21),(2,15),(3,10),(8,12),(8,17),(15,18)],outline)
  poly([(11,20),(6,18),(5,13),(7,14),(8,19),(13,21)],shade)
  poly([(10,23),(10,15),(15,10),(24,8),(31,12),(38,11),(43,15),(44,23),(39,27),(17,28)],outline)
  poly([(12,22),(13,16),(17,12),(24,10),(31,14),(38,13),(41,16),(42,22),(38,25),(17,26)],body)
  poly([(14,22),(19,23),(30,23),(39,21),(37,25),(19,25)],shade)
  poly([(14,15),(20,11),(25,12),(27,15),(21,14),(16,17)],light)
  # region-specific dorsal silhouette
  if race==0:
   poly([(19,11),(16,3),(21,5),(25,10),(27,2),(32,6),(33,13)],outline)
   poly([(19,9),(18,5),(23,9),(28,5),(30,7),(30,11)],light)
  elif race==1:
   poly([(16,11),(13,4),(18,5),(22,9),(23,2),(27,0),(29,7),(34,7),(31,14)],outline)
   poly([(18,9),(16,6),(22,11),(25,4),(27,3),(27,9),(31,9),(29,12)],light)
  else:
   poly([(16,12),(16,6),(20,2),(24,6),(25,11),(27,7),(30,3),(34,7),(35,13)],outline)
   poly([(18,9),(20,4),(22,7),(23,11),(28,9),(30,5),(32,8),(32,12)],accent)
  # snout, eye blink, highlights and small feet
  poly([(35,19),(41,18),(43,20),(41,23),(35,23)],light)
  if f==2: d.line((34,17+b,37,17+b),fill=outline,width=1)
  else:
   d.rectangle((34,15+b,37,18+b),fill=outline);d.point((35,15+b),fill='#fff3d6')
  d.point((41,20+b),fill=outline);d.line((39,23+b,42,22+b),fill=outline)
  for x in (16,32):
   d.polygon([(x,25),(x+5,25),(x+6,29),(x+2,30),(x-1,29)],fill=outline)
   d.line((x+1,27,x+4,27),fill=shade)
  for x,y in [(20,17),(25,19),(29,16)]: d.point((x,y+b),fill=light)
  atlas.alpha_composite(cell,(48*f,0))
 # Extend the same atlas: walk 0..3, anticipation 4..5, strike 6..7,
 # recoil 8..9, defeat 10..11. Every pose retains the same foot anchor.
 expanded=Image.new('RGBA',(48*12,32));expanded.alpha_composite(atlas)
 for j,(src,w,h,dx,flash) in enumerate([(0,43,24,-2,False),(1,40,22,-3,False),(0,46,27,1,False),(3,45,29,2,False),(1,39,29,-3,True),(2,41,27,-2,False),(0,43,15,0,False),(2,42,12,0,False)],4):
  base=atlas.crop((src*48,0,(src+1)*48,32));base=base.crop(base.getbbox())
  base=base.resize((w,h),Image.Resampling.NEAREST)
  if flash:
   tinted=Image.blend(base,Image.new('RGBA',base.size,'#ffd4bd'),0.46);tinted.putalpha(base.getchannel('A'));base=tinted
  cell=Image.new('RGBA',(48,32));cell.alpha_composite(base,(max(0,min(48-w,(48-w)//2+dx)),31-h))
  expanded.alpha_composite(cell,(j*48,0))
 expanded.save(out/f'mob{race}.png')

# Signature hit effects: original, six alpha frames at 48x48, centered on target.
for race,palette in enumerate([('#a4493c','#ef9353','#fff0a3'),('#3b7960','#7ad6a0','#f0ffd1'),('#5653ac','#b9a1ff','#f9f1ff')]):
 atlas=Image.new('RGBA',(288,48))
 for f in range(6):
  cell=Image.new('RGBA',(48,48));d=ImageDraw.Draw(cell);r=5+f*3
  dark,mid,bright=palette
  if race==0:
   for k in range(3):
    off=(k-1)*7; x=24+off; y=24-off
    d.polygon([(x-r,y+r//2),(x-4,y-3),(x+r,y-r//2),(x+2,y+4)],fill=dark)
    d.line((x-r+2,y+r//2-1,x+r-2,y-r//2),fill=mid,width=3)
    if f<4:d.line((x-r+5,y+r//2-2,x+r-4,y-r//2+1),fill=bright,width=1)
  elif race==1:
   d.ellipse((24-r,24-r,24+r,24+r),outline=dark,width=3)
   d.ellipse((25-r,25-r,23+r,23+r),outline=mid,width=1)
   for k in range(6):
    a=k*math.pi/3+f*.17;x=round(24+math.cos(a)*r);y=round(24+math.sin(a)*r)
    d.polygon([(x,y-3),(x+2,y),(x,y+3),(x-2,y)],fill=bright if f<4 else mid)
  else:
   d.ellipse((24-r,24-r,24+r,24+r),outline=dark,width=3)
   for k in range(8):
    a=k*math.pi/4; x=round(24+math.cos(a)*r);y=round(24+math.sin(a)*r)
    d.line((x,y,round(24+math.cos(a)*max(1,r-6)),round(24+math.sin(a)*max(1,r-6))),fill=mid,width=2)
   if f<4:d.polygon([(24,24-r//2),(24+r//2,24),(24,24+r//2),(24-r//2,24)],fill=bright)
  atlas.alpha_composite(cell,(48*f,0))
 atlas.save(out/f'signature{race}.png')

# Regional scenic props: three 48px cells, grounded at bottom. Hand-shaped silhouettes,
# material ramps and restrained pixel detail. Pure decoration, never interactable.
for i,(wood,stone,shade,light,leaf) in enumerate([
 ('#805b3c','#8eaaa0','#4c625e','#c6d6a6','#65894c'),
 ('#435a48','#77948b','#344e49','#b7c8a5','#539374'),
 ('#875f4d','#b18c73','#6c5554','#e3c69a','#ad8c54')]):
 atlas=Image.new('RGBA',(144,48));rng=random.Random(991+i)
 for f in range(3):
  cell=Image.new('RGBA',(48,48));d=ImageDraw.Draw(cell);ink='#2e3e3c'
  if f==0:
   # Wayside shrine, tiled roof, recessed opening and steps.
   d.polygon([(5,47),(5,43),(9,41),(9,22),(5,22),(5,18),(24,4),(43,18),(43,22),(39,22),(39,41),(43,43),(43,47)],fill=ink)
   d.rectangle((11,22,36,41),fill=stone);d.rectangle((12,23,16,40),fill=light);d.rectangle((31,23,35,40),fill=shade)
   d.polygon([(8,20),(24,7),(40,20)],fill=wood);d.polygon([(11,17),(24,7),(29,11),(19,17)],fill=light)
   for y in (14,17,20):d.line((max(9,24-(y-7)),y,min(39,24+(y-7)),y),fill=shade)
   d.rectangle((19,25,28,41),fill=ink);d.rectangle((21,27,26,32),fill='#e7c376')
   d.rectangle((8,43,40,45),fill=stone);d.line((9,43,39,43),fill=light)
  elif f==1:
   # Weathered standing stones and undergrowth.
   for x,y,w,h in [(4,33,12,14),(14,13,17,34),(28,27,15,20)]:
    d.polygon([(x,y+h),(x+1,y+5),(x+5,y),(x+w-4,y+1),(x+w,y+7),(x+w,y+h)],fill=ink)
    d.polygon([(x+2,y+h-1),(x+3,y+6),(x+6,y+2),(x+w-4,y+3),(x+w-2,y+8),(x+w-2,y+h-1)],fill=stone)
    d.line((x+3,y+7,x+6,y+3,x+w-5,y+3),fill=light);d.line((x+w-5,y+9,x+w-7,y+16,x+w-3,y+20),fill=shade)
   for x in range(1,48,5):d.line((x,47,x-2,41,x+3,44),fill=leaf,width=2)
  else:
   # Flowering/fruit tree with angular clusters and a forked trunk.
   d.polygon([(19,47),(21,28),(16,18),(20,17),(25,26),(30,14),(33,17),(28,31),(29,47)],fill=ink)
   d.line((24,46,24,30,19,19),fill=wood,width=4);d.line((25,29,31,18),fill=wood,width=3)
   for cx,cy,r in [(10,24,8),(19,13,10),(30,12,9),(39,23,8),(26,25,11)]:
    d.polygon([(cx-r,cy),(cx-r+3,cy-r//2),(cx,cy-r),(cx+r-3,cy-r//2),(cx+r,cy+2),(cx+3,cy+r//2),(cx-5,cy+r//2)],fill=shade)
    d.polygon([(cx-r+2,cy-1),(cx-3,cy-r+3),(cx+3,cy-r+2),(cx+r-3,cy-1),(cx+1,cy+3)],fill=leaf)
    for _ in range(7):
     px=cx+rng.randint(-r//2,r//2);py=cy+rng.randint(-r//2,0)
     if 0<=px<48 and 0<=py<48 and cell.getpixel((px,py))[3]:d.point((px,py),fill=light)
   d.line((22,46,25,39),fill=light)
  atlas.alpha_composite(cell,(48*f,0))
 atlas.save(out/f'decor{i}.png')

# Combat-map scenery: three region-specific silhouettes per 64x48 atlas.
# Original pixel art, ground anchor y=47, no gameplay collision.
for region,pal in enumerate([
 ('#304943','#628f57','#a9c36d','#b69b64','#635d4b','#f3db87'),
 ('#294a45','#4e8277','#93c5a0','#778b79','#3e625b','#b1e5a6'),
 ('#413f4d','#8a8071','#d0b394','#ab8267','#665769','#eac0a3')]):
 ink,mid,light,rock,shadow,glow=pal
 atlas=Image.new('RGBA',(192,48)); rng=random.Random(2173+region)
 for f in range(3):
  cell=Image.new('RGBA',(64,48));d=ImageDraw.Draw(cell)
  def stone(x,y,w,h):
   d.polygon([(x,y+h),(x+1,y+5),(x+w//3,y),(x+w-4,y+2),(x+w,y+7),(x+w-1,y+h)],fill=ink)
   d.polygon([(x+2,y+h-1),(x+3,y+7),(x+w//3,y+2),(x+w-5,y+4),(x+w-2,y+8),(x+w-3,y+h-1)],fill=rock)
   d.polygon([(x+w//2,y+5),(x+w-5,y+4),(x+w-2,y+8),(x+w-3,y+h-1),(x+w//2,y+h-1)],fill=shadow)
   d.line((x+3,y+7,x+w//3,y+2,x+w-6,y+4),fill=light)
  def grass(x,y,h):
   d.line((x,y,x-4,y-h+3),fill=ink,width=2);d.line((x,y,x+3,y-h),fill=mid,width=2);d.point((x+3,y-h),fill=light)
  if f==0:
   if region==0: # broken waystone and meadow flowers
    stone(7,27,18,20);stone(25,9,19,38);stone(43,34,15,13)
    d.line((31,17,38,17,38,25,33,25,33,31),fill=glow,width=2)
   elif region==1: # fallen trunk, bracket fungi, moss
    d.polygon([(5,45),(12,35),(44,21),(59,27),(58,39),(29,47)],fill=ink)
    d.polygon([(10,43),(15,36),(44,23),(56,28),(54,38),(27,45)],fill=shadow)
    d.line((15,38,45,26,53,30),fill=mid,width=5);d.ellipse((43,24,58,39),fill=rock,outline=ink,width=2);d.ellipse((47,28,54,35),outline=light)
    for x,y in [(12,39),(23,36),(33,31)]:d.ellipse((x,y-4,x+9,y+1),fill=glow,outline=ink)
   else: # mineral cluster
    for x,y,w,h in [(7,29,18,18),(20,8,20,39),(37,21,20,26)]:
     d.polygon([(x,y+h),(x+2,y+6),(x+w//2,y),(x+w-2,y+8),(x+w,y+h)],fill=ink)
     d.polygon([(x+2,y+h-1),(x+4,y+7),(x+w//2,y+2),(x+w-3,y+9),(x+w-2,y+h-1)],fill=mid)
     d.polygon([(x+w//2,y+2),(x+w//2+2,y+h-1),(x+w-2,y+h-1),(x+w-3,y+9)],fill=shadow)
     d.line((x+4,y+8,x+w//2,y+2,x+w//2+2,y+h-3),fill=glow)
  elif f==1:
   # Arch is background art, deliberately not a usable portal.
   stone(8,17,15,30);stone(42,17,15,30)
   d.polygon([(7,20),(12,9),(22,3),(42,3),(52,9),(58,20),(43,23),(40,15),(24,15),(20,23)],fill=ink)
   d.polygon([(10,19),(14,10),(23,5),(41,5),(50,10),(55,19),(44,20),(41,13),(23,13),(19,20)],fill=rock)
   d.line((14,10,23,5,41,5,50,10),fill=light,width=2)
   for x in (22,32,42):d.line((x,6,x,12),fill=shadow)
   if region==1:
    for x in (14,18,46,50):d.line((x,14,x-2,25,x+1,32),fill=mid,width=2)
  else:
   # Ground vegetation / reeds / dry grass with layered foliage clusters.
   for x in range(5,62,7):
    h=rng.randrange(9,27); grass(x,47,h)
    if region==0:d.ellipse((x-3,46-h,x+2,50-h),fill=glow,outline=ink)
    elif region==1:d.ellipse((x-5,42-h,x+4,48-h),fill=light,outline=ink)
    else:d.line((x,47-h,x-3,44-h),fill=rock,width=2)
   stone(22,37,19,10)
  for x in range(3,63,8):grass(x,47,rng.randrange(4,10))
  atlas.alpha_composite(cell,(64*f,0))
 atlas.save(out/f'field{region}.png')

# Item atlas: seven 24x24 original pixel icons, centered on transparent cells.
item_atlas=Image.new('RGBA',(168,24))
d=ImageDraw.Draw(item_atlas)
d.polygon([(5,12),(7,7),(12,5),(18,6),(21,10),(19,16),(14,19),(8,19),(4,16)],fill='#233e31')
d.polygon([(6,12),(8,8),(13,7),(18,8),(19,11),(17,15),(13,17),(8,17),(6,15)],fill='#78b34e')
d.line([(8,11),(12,9),(16,10),(13,14),(10,15)],fill='#cde78a',width=2)
d.line([(12,7),(13,4),(17,2)],fill='#446c3e',width=2)
# Training glove, leather with knuckle highlights and cloth cuff.
d.polygon([(28,13),(28,8),(31,5),(34,5),(36,3),(40,4),(43,7),(44,12),(41,17),(41,21),(31,21),(31,17)],fill='#302731')
d.polygon([(30,12),(30,8),(33,7),(36,6),(39,5),(42,8),(42,12),(39,16),(33,16)],fill='#af7546')
d.polygon([(32,9),(35,7),(39,7),(40,10),(37,12),(33,12)],fill='#e8bd74')
d.rectangle((32,17,40,19),fill='#77604d');d.line((32,17,40,17),fill='#e2c79c')
# Additional wearable gear. Draw separately to keep stable atlas indices.
for i in range(4):
 c=Image.new('RGBA',(24,24));a=ImageDraw.Draw(c);ink='#293039'
 if i==0:
  a.polygon([(8,3),(16,3),(22,7),(19,13),(16,11),(17,21),(7,21),(8,11),(5,13),(2,7)],fill=ink)
  a.polygon([(8,5),(16,5),(20,8),(18,11),(15,9),(15,19),(9,19),(9,9),(6,11),(4,8)],fill='#63948b');a.line((10,5,12,8,14,5),fill='#e0cc9a',width=2);a.line((10,11,10,17),fill='#a8c5a0',width=2)
 elif i==1:
  a.polygon([(5,3),(19,3),(20,21),(13,21),(12,12),(11,21),(4,21)],fill=ink);a.polygon([(7,5),(17,5),(18,19),(15,19),(13,10),(11,10),(9,19),(6,19)],fill='#637697');a.line((7,6,17,6),fill='#d2b17b',width=2);a.line((8,9,8,17),fill='#9babbe',width=2)
 elif i==2:
  a.polygon([(4,3),(13,3),(13,13),(21,15),(22,21),(2,21),(2,15),(5,11)],fill=ink);a.polygon([(6,5),(11,5),(11,14),(19,16),(20,19),(4,19),(4,16),(7,12)],fill='#ac8159');a.line((7,6,10,6),fill='#e7c88f',width=2);a.line((5,18,19,18),fill='#735344',width=2)
 else:
  a.rounded_rectangle((3,4,20,19),radius=4,fill=ink);a.rounded_rectangle((5,6,18,17),radius=3,fill='#748b89');a.rectangle((7,8,16,15),fill='#234e49');a.line((8,14,11,10,13,12,15,9),fill='#a9e8ab',width=1);a.rectangle((10,2,13,5),fill='#d1b373')
 item_atlas.alpha_composite(c,((i+2)*24,0))
# Forge stone: original faceted amber ore, stable ID 7.
c=Image.new('RGBA',(24,24));a=ImageDraw.Draw(c)
a.polygon([(3,13),(7,5),(15,2),(21,9),(20,17),(13,22),(5,20)],fill='#303038')
a.polygon([(5,13),(9,7),(15,4),(19,10),(18,16),(13,20),(7,18)],fill='#b67948')
a.polygon([(9,7),(15,4),(19,10),(12,13)],fill='#f7d68a')
a.polygon([(12,13),(19,10),(18,16),(13,20)],fill='#da9d52')
a.line((9,7,12,13,7,18),fill='#f2b968',width=1)
a.point((15,6),fill='#fff2c1')
item_atlas.alpha_composite(c,(144,0))
item_atlas.save(out/'items.png')

# Regional home facades: original 64x56 tiles, bottom anchored; decorative only.
homes=Image.new('RGBA',(192,56))
for r,(wall,shade,roof,rooflight) in enumerate([('#e7c49a','#a6815c','#8d4841','#cf8060'),('#c9d3a5','#85996d','#426b59','#80a77b'),('#c5cbd3','#82919d','#53647f','#91a6c4')]):
 c=Image.new('RGBA',(64,56));d=ImageDraw.Draw(c);ink='#30363b'
 d.polygon([(2,55),(2,24),(31,5),(61,24),(61,55)],fill=ink)
 d.rectangle((5,24,58,54),fill=wall);d.rectangle((48,24,58,54),fill=shade)
 d.polygon([(0,26),(30,3),(34,3),(63,26),(59,31),(32,11),(5,31)],fill=ink)
 d.polygon([(3,25),(32,5),(60,25),(57,27),(32,10),(7,28)],fill=roof)
 for i in range(3):d.line((13+i*6,19-i*4,30,7+i*2),fill=rooflight,width=1)
 d.rectangle((25,34,39,55),fill=ink);d.rectangle((27,36,37,54),fill=shade);d.line((29,37,29,53),fill=wall);d.point((35,46),fill='#f6d287')
 for x in (9,43):
  d.rectangle((x,33,x+11,44),fill=ink);d.rectangle((x+2,35,x+9,42),fill='#e4c67e');d.line((x+5,35,x+5,42),fill=shade);d.line((x+2,39,x+9,39),fill=shade)
 d.rectangle((5,52,23,55),fill=shade);d.rectangle((40,52,58,55),fill=shade)
 homes.alpha_composite(c,(64*r,0))
homes.save(out/'homes.png')
# Tree atlas: three levels x empty/fruiting, 48x56, identical ground anchor.
trees=Image.new('RGBA',(288,56))
for level in range(1,4):
 for fruit in range(2):
  c=Image.new('RGBA',(48,56));d=ImageDraw.Draw(c);ink='#253b34';top=20-5*level
  d.polygon([(17,55),(20,48),(21,30),(16,22),(20,20),(25,29),(30,20),(34,24),(27,34),(28,48),(34,55)],fill=ink)
  d.polygon([(20,54),(23,47),(23,32),(26,31),(26,48),(30,54)],fill='#805a3c');d.line((24,35,24,51),fill='#bf8d55',width=2)
  for x,y,w,h in [(6,top+9,23,24),(17,top,24,30),(25,top+10,21,24),(11,top+21,26,16)]:
   d.ellipse((x,y,x+w,y+h),fill=ink);d.ellipse((x+2,y+2,x+w-2,y+h-2),fill='#477b43');d.ellipse((x+3,y+3,x+w-7,y+h-8),fill='#79aa51');d.line((x+5,y+8,x+9,y+5),fill='#b0cf69',width=2)
  if fruit:
   for x,y in [(13,top+19),(26,top+11),(34,top+23),(21,top+29)][:level+1]:
    d.line((x,y-3,x+2,y-5),fill='#315739');d.ellipse((x-3,y-2,x+4,y+5),fill=ink);d.ellipse((x-2,y-1,x+3,y+4),fill='#c3e578');d.point((x-1,y),fill='#f0f9b3')
  trees.alpha_composite(c,((level-1)*96+fruit*48,0))
trees.save(out/'recovery_trees.png')

from advanced_assets import build as build_advanced_regions
build_advanced_regions(out)

# Original smith and anvil; fixed 48x32 frame, feet and anvil grounded.
forge=Image.new('RGBA',(96,32))
for frame in range(2):
 c=Image.new('RGBA',(48,32));d=ImageDraw.Draw(c);ink='#293137'
 d.polygon([(5,31),(5,24),(3,20),(5,14),(11,12),(21,13),(25,19),(23,31)],fill=ink)
 d.polygon([(7,28),(7,18),(12,14),(20,15),(23,21),(21,28)],fill='#b77c48')
 d.rectangle((11,19,20,27),fill='#5d7181');d.rectangle((13,20,18,22),fill='#9daeb1')
 d.rectangle((7,28,12,31),fill='#4b3c36');d.rectangle((17,28,22,31),fill='#4b3c36')
 d.polygon([(7,5),(10,2),(20,2),(24,6),(24,11),(20,15),(10,14),(7,11)],fill=ink)
 d.polygon([(9,7),(22,7),(22,11),(19,14),(11,13),(9,10)],fill='#d9ad83')
 d.polygon([(7,7),(9,3),(20,3),(24,7),(18,8),(10,8)],fill='#586773');d.line((10,4,19,4),fill='#a7b8be')
 d.point((12,10),fill=ink);d.point((19,10),fill=ink);d.line((13,13,18,13),fill='#765543',width=2)
 # Anvil / block, hammer has two distinct poses.
 d.polygon([(26,21),(47,21),(42,25),(37,25),(37,28),(41,28),(41,31),(27,31),(27,28),(31,28),(31,25),(26,24)],fill=ink)
 d.polygon([(28,22),(45,22),(40,24),(33,24),(29,23)],fill='#b6c3c8');d.rectangle((33,25,35,28),fill='#697f8a');d.rectangle((29,29,39,30),fill='#84979f')
 hx,hy=((30,11) if frame==0 else (34,18));d.line((20,18,hx,hy),fill='#d9ad83',width=3);d.line((hx,hy,hx+1,hy-6),fill='#8f603d',width=2)
 d.rectangle((hx-2,hy-8,hx+5,hy-5),fill=ink);d.line((hx-1,hy-7,hx+4,hy-7),fill='#a7b4bb',width=2)
 if frame==1:
  for pos in [(37,16),(42,18),(44,14)]:d.point(pos,fill='#ffd889')
 forge.alpha_composite(c,(frame*48,0))
forge.save(out/'forge.png')

# Dedicated trainer and keeper: 2 poses each, 32px, shared ground anchor.
specialists=Image.new('RGBA',(128,32))
for kind in range(2):
 for frame in range(2):
  c=Image.new('RGBA',(32,32));d=ImageDraw.Draw(c);ink='#26313a'
  tunic,light=('#455b8a','#a4c4d4') if kind==0 else ('#7e6846','#ddc18b')
  d.polygon([(6,31),(7,22),(5,17),(10,12),(22,12),(27,17),(24,23),(26,31)],fill=ink)
  d.polygon([(8,23),(8,17),(12,14),(20,14),(24,17),(23,23),(20,26),(11,26)],fill=tunic)
  d.line((11,16,14,21,19,16),fill=light,width=2);d.rectangle((10,24,22,25),fill=light)
  d.rectangle((9,27,14,31),fill=ink);d.rectangle((18,27,23,31),fill=ink)
  d.rectangle((10,27,13,29),fill=tunic);d.rectangle((19,27,22,29),fill=tunic)
  d.polygon([(8,5),(12,1),(21,1),(25,6),(24,12),(20,15),(12,14),(8,11)],fill=ink)
  d.polygon([(10,6),(22,6),(23,10),(19,13),(12,12),(10,10)],fill='#e0b388')
  d.point((13,9),fill=ink);d.point((20,9),fill=ink);d.line((15,12,19,12),fill='#805c4a')
  if kind==0:
   d.polygon([(9,6),(11,2),(21,2),(24,6),(21,7),(12,6)],fill='#aeb5b6');d.line((9,7,24,7),fill='#b54d42',width=2)
   d.line((9,17,14,20+frame),fill='#e0b388',width=3);d.line((23,17,17,20+frame),fill='#e0b388',width=3)
  else:
   d.polygon([(7,6),(9,3),(22,3),(25,7),(20,7),(12,6)],fill='#d2ad66');d.line((10,3,21,3),fill='#f3d88f')
   d.rectangle((19,17-frame,29,25-frame),fill=ink);d.rectangle((20,18-frame,28,24-frame),fill='#94663c');d.line((20,20-frame,28,20-frame),fill='#d9b06c');d.point((24,22-frame),fill='#e9ce83')
  specialists.alpha_composite(c,((kind*2+frame)*32,0))
specialists.save(out/'specialists.png')

# Five transparent equipment layers per hero, derived from the original pose pixels.
# Rows: glove, shirt, trousers, boots, rada. No opaque rectangular overlays.
from PIL import ImageColor
for race,(hair,skin,shirt,pants) in enumerate([('#302e42','#efbe96','#be7845','#414c71'),('#254f49','#9cce87','#754d83','#31584d'),('#b8c6d8','#d3a482','#5374a1','#3e405d')]):
 count=18 if race==0 else 12
 hero=Image.new('RGBA',(count*32,32)); hero.alpha_composite(Image.open(out/f'hero{race}.png').convert('RGBA'))
 if race==0: hero.alpha_composite(Image.open(out/'combo_hero.png').convert('RGBA'),(384,0))
 atlas=Image.new('RGBA',(count*32,160))
 def tone(c,k):return tuple(max(0,min(255,round(v*k))) for v in ImageColor.getrgb(c))
 for f in range(count):
  base=hero.crop((f*32,0,f*32+32,32)); layers=[Image.new('RGBA',(32,32)) for _ in range(5)]
  bob=POSE_BOB[f];lean=POSE_LEAN[f]
  arm=POSE_ARM[f]
  skin_colors={tone(skin,1),tone(skin,.82)}
  shirt_colors={tone(shirt,1):'#718e99',tone(shirt,1.35):'#acc1c4',tone(shirt,.7):'#435c6b'}
  pants_colors={tone(pants,1):'#6a5145',tone(pants,1.4):'#ac8a60'}
  for y in range(32):
   for x in range(32):
    px=base.getpixel((x,y)); rgb=px[:3]
    if not px[3]:continue
    if f!=11 and rgb in skin_colors and any(abs(x-(ax+lean))<=2 and abs(y-(ay+bob))<=2 for ax,ay in [(arm[0],arm[1]),(arm[2],arm[3])]):layers[0].putpixel((x,y),(*ImageColor.getrgb('#d2a65e' if y%2 else '#966334'),255))
    if rgb in shirt_colors:layers[1].putpixel((x,y),(*ImageColor.getrgb(shirt_colors[rgb]),255))
    if rgb in pants_colors:layers[2].putpixel((x,y),(*ImageColor.getrgb(pants_colors[rgb]),255))
    if rgb==ImageColor.getrgb('#414552') and y>=24:layers[3].putpixel((x,y),(*ImageColor.getrgb('#b39262'),255))
  if f!=11:
   for dx,dy,col in [(0,0,'#224b49'),(1,0,'#bce9ad'),(0,1,'#86c49a'),(1,1,'#224b49')]:
    x,y=15+lean+dx,20+bob+dy
    if base.getpixel((x,y))[3]:layers[4].putpixel((x,y),(*ImageColor.getrgb(col),255))
  for slot,layer in enumerate(layers):atlas.alpha_composite(layer,(f*32,slot*32))
 if race==0: atlas.crop((384,0,576,160)).save(out/'combo_equipment.png')
 atlas.crop((0,0,384,160)).save(out/f'equipment{race}.png')

from elite_assets import build as build_elite_mobs
build_elite_mobs(out)

from combat_art_assets import build as build_combat_art
build_combat_art(out)

from boss_assets import build as build_boss
build_boss(out)

from companion_art_assets import build as build_companions
build_companions(out)
from pixelfx_assets import build as build_pixelfx
build_pixelfx(out)
from open_model_assets import build as build_open_models
build_open_models(out)
from transform_assets import build as build_transform
build_transform(out)
from fusion_assets import build as build_fusion
build_fusion(out)
from companion_gear_assets import build as build_companion_gear
build_companion_gear(out)
from companion_growth_assets import build as build_companion_growth
build_companion_growth(out)

from licensed_combat_mobs import build as build_licensed_combat_mobs
build_licensed_combat_mobs(out)
from deep_monster_art import build as build_deep_monsters
from boss_masterwork_assets import build as build_boss_masterwork
build_deep_monsters(out)
build_boss_masterwork(out)

from hero_rig_assets import build as build_hero_rig
build_hero_rig(out)

from native_pixelfx_assets import build as build_native_pixelfx
build_native_pixelfx(out)

from native_character_assets import build as build_native_character
build_native_character(out)

from native_player_assets import build as build_native_player
build_native_player(out)

from native_animation_assets import build as build_native_animation
build_native_animation(out)

from native_cast_assets import build as build_native_cast
build_native_cast(out)

from native_motion_assets import build as build_native_motion
build_native_motion(out)

from boss_native_assets import build as build_boss_native
build_boss_native(out)

from frontier_world_art import build as build_frontier_world
build_frontier_world(out)

from frontier_terrain_art import build as build_frontier_terrain
build_frontier_terrain(out)

from regional_world_art import build as build_regional_world
build_regional_world(out)

from neutral_hub_art import build as build_neutral_hub
build_neutral_hub(out)

from environment_art import build as build_environment
build_environment(out)

from item_masterwork_assets import build as build_item_masterwork
build_item_masterwork(out)

from wearable_masterwork import build as build_wearable_masterwork
build_wearable_masterwork(out)

from cosmetic_masterwork import build as build_cosmetic_masterwork
build_cosmetic_masterwork(out)

from deep_world_masterwork import build as build_deep_world
build_deep_world(out)

from world_masterwork import build as build_world_masterwork
build_world_masterwork(out)

# ART-10G: refresh derived skill sources before building the impact atlas.
from regional_skill_vfx import build as build_regional_skills
build_regional_skills(out)
from combat_masterwork_vfx import build as build_combat_masterwork
build_combat_masterwork(out)

from advanced_combat_vfx import build as build_advanced_combat
build_advanced_combat(out)

from cinematic_combat_vfx import build as build_cinematic_combat
build_cinematic_combat(out)

# Original deterministic audio, independent of graphics.
from combat_audio_assets import generate as build_combat_audio
from world_audio_assets import generate as build_world_audio
build_combat_audio()
build_world_audio()
