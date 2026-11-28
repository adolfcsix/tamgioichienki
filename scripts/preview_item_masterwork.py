"""Contact sheet of actual atlas cells; not an in-game screenshot."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
from item_masterwork_assets import ASSETS
atlas=Image.open(ASSETS/'item_masterwork.png')
im=Image.new('RGB',(1040,766),'#182525');d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(size):
    try:return ImageFont.truetype(font,size)
    except OSError:return ImageFont.load_default()
def text(x,y,s,size=14,fill='#d5dcd4'):d.text((x,y),s,font=f(size),fill=fill)
def tile(x,y,id,q=0,scale=2):
    n=id-1; left=n%13*32; top=(n//13+3*q)*32
    cell=atlas.crop((left,top,left+32,top+32)).resize((32*scale,32*scale),Image.Resampling.NEAREST)
    d.rounded_rectangle((x,y,x+102,y+75),radius=8,fill='#263c3b',outline='#42605a');im.paste(cell,(x+(103-cell.width)//2,y+(76-cell.height)//2),cell)
text(24,17,'ART-10E   /   TRANG BỊ VÀ VẬT PHẨM',24,'#eed9aa')
text(24,49,'Atlas thực tế · Pixel art 32 × 32 · 39 ID vật phẩm',15)
for j,slot in enumerate(['Găng','Áo','Quần','Giày','Rada']):text(176+j*118,83,slot,14,'#eed9aa')
for row,(label,ids) in enumerate([('Tập luyện',[2,3,4,5,6]),('Võ giả',[24,8,9,10,11]),('Nhân giới',[25,12,13,14,15]),('Lục giới',[26,16,17,18,19]),('Tinh giới',[27,20,21,22,23])]):
    y=105+row*83;text(24,y+28,label,16)
    for j,i in enumerate(ids):tile(160+j*118,y,i)
text(775,83,'PHẨM CHẤT',16,'#eed9aa')
for j,q in enumerate(['Thường','Hiếm','Tinh phẩm']):
    y=105+j*83;tile(775,y,25,j);text(889,y+28,q,13)
text(775,365,'TIÊU HAO',16,'#eed9aa');tile(775,390,1);tile(900,390,7);text(797,470,'Đậu',13);text(900,470,'Đá rèn',13)
text(24,532,'NGUYÊN LIỆU THEO VÙNG',19,'#eed9aa')
for r,name in enumerate(['Hẻm Bão','Đầm Linh Mộc','Mỏ Tinh Uyên']):
    x=24+r*337;text(x,566,name,15)
    for j in range(4):
        n=28+r*4+j-1;left=n%13*32;top=n//13*32
        cell=atlas.crop((left,top,left+32,top+32)).resize((64,64),Image.Resampling.NEAREST)
        xx=x+j*78;d.rounded_rectangle((xx,595,xx+70,670),radius=7,fill='#263c3b',outline='#42605a');im.paste(cell,(xx+3,600),cell)
        text(xx+20,676,str(n+1),12)
text(24,728,'Chỉ nâng cấp tài nguyên biểu tượng; chỉ số và quy tắc trang bị giữ nguyên.',14)
im.save(sys.argv[1] if len(sys.argv)>1 else 'item-masterwork-preview.png')
