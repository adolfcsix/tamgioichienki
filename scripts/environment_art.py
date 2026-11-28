from pathlib import Path
from PIL import Image
import math

def build(out):
    out = Path(out)
    im = Image.new('RGBA', (64,64))
    for y in range(64):
        for x in range(64):
            r = math.hypot(x-31.5,y-31.5)/30
            alpha = round(58*max(0,1-r*r)**2) if r < 1 else 0
            im.putpixel((x,y),(255,255,255,alpha))
    im.save(out/'environment_glow.png')

if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1]/'client/assets')
