from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
D=Path('axis3')
v=sorted(Path('videos').glob('*.jpg'))
# reference crops, normalized after EXIF orientation
refs={
'Head':('钱学森像 · 正面','q3',(.29,0,.704,.383),'南门 13:37:01'),
'Side':('钱学森像 · 斜切支撑','q2',(.104,.103,.52,.495),'南门 13:36:56'),
'Q':('南馆 · 铜像与图书馆记','q3',None,'南门 13:37:01'),
'Stone':('百年树人 · 西侧碑背','q8',(.245,.086,.996,.84),'南门 13:37:40'),
'Crown':('主楼 E · 北面挑空','22',(.035,.003,.991,.541),'照片 22'),
'E':('主楼 E · 北面幕墙','22',(0,0,1,.703),'照片 22'),
'Tower':('腾飞塔 · 北向正面','1',(.265,.111,.69,.642),'照片 01 · 背面参照'),
'Goddess':('塔下女神 · 石座与裙褶','3',(.412,.591,.784,.964),'照片 03'),
'Pool':('腾飞塔 · 南池','23',(.015,.099,.993,.651),'照片 23'),
'Park':('北广场 · 水池与东西花园','v24',None,'DJI 0829'),
'West':('西花园 · 星形绿篱与雕塑','v58',(.13,0,.749,.825),'DJI 0867'),
'East':('东花园 · 圆草坪与湖岸','v61',(.502,.072,.953,.675),'DJI 0870'),
'Bridge':('东花园 · 小桥','v61',(.742,.295,.906,.514),'DJI 0870 · 远景局部')}
refs['Tower']=('腾飞塔 · 北面与女神','2',None,'照片 02 · 塔尖出画')
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
bg='#151d24'
def pair(k):
 title,p,rect,label=refs[k]
 a=ImageOps.exif_transpose(Image.open(v[int(p)-1] if p.isdigit() else D/(p+'.jpg'))).convert('RGB')
 if rect:a=a.crop(tuple(round(x*y) for x,y in zip(rect,a.size*2)))
 b=Image.open(D/('final'+k+'.png')).convert('RGB')
 w,h=b.size;out=Image.new('RGB',(w*2+12,h+72),bg);d=ImageDraw.Draw(out)
 a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS);out.paste(a,((w-a.width)//2,72+(h-a.height)//2));out.paste(b,(w+12,72))
 d.text((20,15),'实拍   /   '+label,font=font(26),fill='#9ed7c5')
 d.text((w+32,15),'模型   /   '+title,font=font(26),fill='#f2eee4')
 out.save(D/(k+'.jpg'),quality=96,subsampling=0)
 return out
def sheet(name,ks,w):
 imgs=[]
 for k in ks:
  a=pair(k);imgs.append(a.resize((w,round(a.height*w/a.width)),Image.Resampling.LANCZOS))
 out=Image.new('RGB',(w,sum(a.height for a in imgs)),bg);y=0
 for a in imgs:out.paste(a,(0,y));y+=a.height
 out.save(D/(name+'.jpg'),quality=93)
for k in refs:
 if (D/('final'+k+'.png')).exists():pair(k)
for name,ks,w in [('portrait',['Head','Side'],1000),('axis',['Q','Crown','Tower'],870),('garden',['Park','East','West'],1120),('index',['Head','Side','Q','Stone','Crown','E','Tower','Goddess','Pool','Park','West','East','Bridge'],510)]:
 if all((D/('final'+k+'.png')).exists() for k in ks):sheet(name,ks,w)
