"""BOSS-02C: use the existing sentinel silhouette and source-derived Ground Slam waves."""
from pathlib import Path
import subprocess
from PIL import Image,ImageColor
ROOT=Path(__file__).resolve().parents[1]

def build(out):
    with Image.open(out/'boss_sentinel.png') as base:
        sheet=Image.new('RGBA',(768,96));sheet.paste(base,(0,0))
        mapping={ImageColor.getcolor(a,'RGBA'):ImageColor.getcolor(b,'RGBA') for a,b in {
            '#302c39':'#332331','#68777e':'#79535a','#a9b5aa':'#bda18e','#454a59':'#4f3544',
            '#d2a662':'#fa8850','#f8d58c':'#fff0ac','#ffe6a3':'#fff0c5'}.items()}
        hot=base.copy();hot.putdata([mapping.get(c,c) for c in (base.get_flattened_data() if hasattr(base,"get_flattened_data") else base.getdata())]);sheet.paste(hot,(0,48));sheet.save(out/'boss_phases.png')
    w,h,n=192,80,12
    for effect, filename in [('slam','boss_ground_slam.png'),('debris','boss_slam_debris.png')]:
        raw=subprocess.check_output(['node',str(ROOT/'scripts/render_native_pixelfx.mjs'),effect]);size=w*h*4
        assert len(raw)==size*n
        sheet=Image.new('RGBA',(w*6,h*2))
        for f in range(n):sheet.paste(Image.frombytes('RGBA',(w,h),raw[f*size:(f+1)*size]),(f%6*w,f//6*h))
        sheet.save(out/filename)

if __name__=='__main__':build(ROOT/'client/assets')
