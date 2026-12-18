from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
d=Path('heritage')
refs=json.loads((d/'refs.json').read_text())
ft=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',23)
sm=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
rows=[]
for k,ref,title in [('Stone','7','饮水思源碑 · 题字与铜件'),('Pool','8','海棠池 · 水线与石缝'),('Gate','gate','北门 · 晚秋'),('Hall','center3','思源学生活动中心'),('Air','1174','活动中心 · 航拍'),('Museum','mus3','西迁博物馆'),('E','22','主楼 E · 北立面')]:
 a=Image.open(d/('before'+k+'.png')).convert('RGB');c=Image.open(d/('after'+k+'.png')).convert('RGB')
 assert a.size==c.size
 im=Image.open(d/'hall/images/001174.jpg' if ref=='1174' else refs[ref]).convert('RGB')
 w,h=a.size
 panel=Image.new('RGB',(3*w+16,h+78),'#141d24')
 draw=ImageDraw.Draw(panel)
 for i,(name,pic) in enumerate([('优化前',a),('实拍',im),('优化后',c)]):
  x=i*(w+8)
  panel.paste(ImageOps.pad(pic,(w,h),method=Image.Resampling.LANCZOS,color='#141d24'),(x,62))
  draw.text((x+14,14),name,font=ft,fill='#8adaba' if i==1 else 'white')
  draw.text((x+w-14,31),title,font=sm,anchor='rm',fill='#ccd8de')
 panel.save(d/(k+'.png'))
 rows.append(panel.resize((1320,round(1320*panel.height/panel.width)),Image.Resampling.LANCZOS))
out=Image.new('RGB',(1320,sum(im.height for im in rows)),'#141d24');y=0
for im in rows:out.paste(im,(0,y));y+=im.height
out.save(d/'overview.jpg',quality=96);out.thumbnail((870,2300));out.save(d/'preview.jpg',quality=93)
P=np.array(json.loads((d/'poses.json').read_text())['1020'][3]);a=np.array([[-37.7,-412.3,31.85,1],[37.7,-412.3,31.85,1],[37.7,-487.7,31.85,1],[-37.7,-487.7,31.85,1]])
p=a@P.T; xy=p[:,:2]/p[:,2:];print(xy,np.linalg.norm(xy-np.array([[316,186],[594,123],[724,282],[390,380]]),axis=1))
