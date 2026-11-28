"""Static contact sheet; not a runtime screenshot."""
from PIL import Image,ImageDraw
from pathlib import Path
import sys
from licensed_combat_mobs import ROOT

def preview(path):
    im=Image.new('RGB',(1152,252),'#202c30');d=ImageDraw.Draw(im)
    for j,(name,label) in enumerate([('combat_forest_frog','MOC THIEM / FOREST FROG'),('combat_crystal_slime','TINH NHAM / CRYSTAL SLIME')]):
        a=Image.open(ROOT/'client/assets'/f'{name}.png').resize((1152,64),Image.Resampling.NEAREST)
        im.paste(a,(0,30+j*120),a);d.text((8,j*120+6),label,fill='#eedab7')
        for f in range(12):d.text((f*96+6,98+j*120),['move','move','move','move','windup','windup','strike','strike','hurt','hurt','down','down'][f],fill='#b0c8c4')
    im.save(path)
if __name__=='__main__':preview(Path(sys.argv[1]))
