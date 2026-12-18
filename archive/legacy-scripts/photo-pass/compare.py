from pathlib import Path
import numpy as np,cv2 as cv,json
from PIL import Image,ImageDraw,ImageFont
d=Path('photo_pass')
font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',29)
small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
def metrics(im):
 rgb=np.array(im).astype('float32')
 y=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
 v=np.percentile(y,[10,50,90])
 return np.r_[rgb.mean((0,1)),v,np.std(cv.GaussianBlur(y,(0,0),12)),np.abs(y-cv.GaussianBlur(y,(0,0),1)).mean()]
W,H=1152,648
stack=Image.new('RGB',(W*3+16,3*(H+96)),(17,24,28))
out=['camera,source,R,G,B,Y10,Y50,Y90,macro_std,detail_MAE']
for j,(k,label) in enumerate([('823-1','南馆立面'),('828-0','院落与树冠'),('850-2','屋面与设备'),('walk','步行视角')]):
 before=Image.open(d/('before'+k+'.png')).convert('RGB')
 after=Image.open(d/('after'+k+'.png')).convert('RGB')
 assert before.size==after.size==(W,H)
 pics=[('优化前',before),('优化后',after)]
 if k!='walk':
  ref=Image.open(d/(k+'.jpg')).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
  ref.save(d/('ref'+k+'.png'))
  pics.insert(1,('实拍',ref))
 panel=Image.new('RGB',((W+8)*len(pics)-8,H+96),(17,24,28))
 draw=ImageDraw.Draw(panel)
 for i,(tag,im) in enumerate(pics):
  x=(W+8)*i
  panel.paste(im,(x,76))
  draw.text((x+20,16),tag,font=font,fill='#96DEC5' if i==1 and k!='walk' else 'white')
  draw.text((x+W-24,36),label+'    /    '+('DJI 0'+k[:3] if k!='walk' else '38 mm'),font=small,fill='#BCC7CC',anchor='rm')
  out.append(k+','+tag+','+','.join('%.2f'%v for v in metrics(im)))
 panel.save(d/('compare-'+k+'.png'))
 if j<3:stack.paste(panel,(0,j*(H+96)))
stack.resize((2016,1296),Image.Resampling.LANCZOS).save(d/'overview.jpg',quality=96)
(d/'metrics.csv').write_text('\n'.join(out),encoding='utf-8-sig')
print(*out,sep='\n')
