from shots import *
from PIL import Image,ImageDraw,ImageOps
import re
src=re.findall(r'原图\]\((.*?)\)',next(Path('videos').glob('新增*md')).read_text(encoding='utf8'))
def grid(name,inds,w,h,n):
 b=Image.new('RGB',(n*w,((len(inds)+n-1)//n)*h))
 for j,i in enumerate(inds):
  im=Image.open(Path('videos')/src[i-1]) if i>0 else Image.fromarray(shot(-i,0)[:,:,::-1])
  im=ImageOps.contain(im,(w,h))
  x,y=j%n*w,j//n*h;b.paste(im,(x,y));ImageDraw.Draw(b).text((x+2,y+1),str(i),fill='yellow',font_size=20,stroke_width=2,stroke_fill='black')
 b.save(name+'.jpg',quality=91)
grid('newE',[19,20,21,22,11,15,12,16,17,10,18,5],356,393,4)
grid('newM',[6,7,8,24,9,13,14,4,25,26,1,2,3,23],304,320,5)
grid('newA',[-32,-33,-35,-41,-44,-47],580,326,2)
