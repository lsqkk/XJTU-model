from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
names=dict(Bridge='文治路天桥与主楼二层平台',Under='文治路桥下净空',Steps='广场南端的分段台阶',South='主楼南侧下沉庭院',E='主楼 E 座  /  北立面',Crown='顶部挑空与悬吊圆厅',Court='前庭、双侧台阶与架空平台',Wings='主楼 A、B、C、D 座与弧形内院',SiYuan='饮水思源碑  /  北门内',Centenary='百年树人  /  图书馆南广场',Sheng='盛宣怀坐像  /  E 座东侧',Library='钱学森图书馆  /  南馆题字')
items=[]
for i,(n,label) in enumerate(names.items()):
 p=Path('gallery/review/new'+n+'.png')
 if not p.exists():continue
 out=Image.new('RGB',(1940,708),'#15262d')
 d=ImageDraw.Draw(out)
 for j,txt in enumerate(['优化前','优化后']):
  x=10+j*970
  d.text((x+8,16),txt+'    /    '+label,fill=['#b0c2ca','#efe8cf'][j],font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26))
  out.paste(Image.open('gallery/review/'+['old','new'][j]+n+'.png'),(x,68))
 out.save('gallery/review/'+n+'.jpg',quality=96)
 items.append(out.resize((930,339)))
for j in range(0,len(items),4):
 out=Image.new('RGB',(930,339*len(items[j:j+4])))
 for k,p in enumerate(items[j:j+4]):out.paste(p,(0,k*339))
 out.save('sheet_new%d.jpg'%j,quality=92)

