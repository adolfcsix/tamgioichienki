"""Static inspection sheet, not a gameplay capture."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
root=Path(__file__).resolve().parents[1];assets=root/'client/assets'
h=Image.open(assets/'rig_heroes.png');g=Image.open(assets/'rig_equipment.png')
sheet=Image.new('RGB',(920,590),'#182632');d=ImageDraw.Draw(sheet)
d.text((16,12),'HERO RIG | 3 races / 3 forms | actual baked sprites',fill='#e7ddc9')
for race in range(3):
    for form in range(3):
        row=form*3+race;cell=h.crop((0,row*64,64,(row+1)*64));x=20+form*145;y=45+race*170
        scaled=cell.resize((128,128),Image.Resampling.NEAREST);sheet.paste(scaled,(x,y),scaled)
        d.text((x+12,y+135),['Normal','Ascended','Fusion'][form],fill='#d9e2de')
for j,f in enumerate([0,2,4,6,8,9,11,12,14,16]):
    cell=h.crop((f*64,0,(f+1)*64,64))
    for s in range(5):cell.alpha_composite(g.crop((f*64,s*64,(f+1)*64,(s+1)*64)))
    x=465+(j%5)*90;y=65+(j//5)*130;scaled=cell.resize((80,80),Image.Resampling.NEAREST);sheet.paste(scaled,(x,y),scaled)
    d.text((x+12,y+86),f'Pose {f}',fill='#d9e2de')
d.text((465,45),'Gear layers | shared joint anchors',fill='#e7ddc9')
sheet.save(Path(sys.argv[1]) if len(sys.argv)>1 else root/'hero_rig_preview.png')
