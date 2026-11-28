"""Derive action icons from existing project atlases; no new external assets."""
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'client/assets'
SOURCES=[('items',(24,0,48,24)),('native_laser_bolt',(256,0,384,32)),('signature0',(144,0,192,48)),('signature1',(144,0,192,48)),('signature2',(144,0,192,48)),('companion0',(0,0,32,32)),('pixelfx_arcane_orb',(0,0,96,80)),('items',(0,0,24,24))]
def build():
    out=Image.new('RGBA',(32*len(SOURCES),32))
    for i,(name,region) in enumerate(SOURCES):
        with Image.open(ASSETS/(name+'.png')) as im:
            cell=im.convert('RGBA').crop(region)
        cell=cell.crop(cell.getchannel('A').getbbox())
        # Preserve original pixel edges; center each icon in a padded square.
        scale=min(26/cell.width,26/cell.height)
        cell=cell.resize((max(1,round(cell.width*scale)),max(1,round(cell.height*scale))),Image.Resampling.NEAREST)
        out.paste(cell,(32*i+(32-cell.width)//2,(32-cell.height)//2))
    return out
if __name__=='__main__':build().save(ASSETS/'action_icons.png')
