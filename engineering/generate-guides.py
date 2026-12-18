from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
base=Path(__file__).resolve().parents[1]
rev=base/'gallery'/'review'
ref=base/'videos'/'photos'/'sheng-xuanhuai'
f='C:/Windows/Fonts/msyh.ttc'
def canvas(w,h):return Image.new('RGB',(w,h),'#11262e')
def write(im,xy,txt,size,col='#ede4d1'):
 ImageDraw.Draw(im).text(xy,txt,font=ImageFont.truetype(f,size),fill=col)
def add(im,p,xy,size):
 a=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
 im.paste(ImageOps.fit(a,size,method=Image.Resampling.LANCZOS),xy)
a=canvas(1860,1470)
write(a,(34,20),'盛宣怀坐像    /    实拍与本轮模型',40)
for i,(num,tag,title) in enumerate([(9,'Front','正面'),(13,'Side','斜前方')]):
 y=96+i*686
 p=ref/('09-sheng-xuanhuai-front.jpg' if i==0 else '13-sheng-xuanhuai-oblique.jpg')
 im=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
 im=im.crop((165,533,1045,1570) if i==0 else (190,490,1200,1680))
 a.paste(im.resize((528,622),Image.Resampling.LANCZOS),(34,y))
 write(a,(34,y+626),f'实拍 {num:02d}    /    {title}',23)
 im=Image.open(rev/'sheng-xuanhuai'/('afterSheng'+tag+'.png')).convert('RGB')
 a.paste(im.resize((947,622),Image.Resampling.LANCZOS),(578,y))
 write(a,(578,y+626),'Blender    /    '+title+'近似视角',23)
 p=(ref/'14-sheng-xuanhuai-plaque.jpg') if i else (ref/'09-sheng-xuanhuai-front.jpg')
 im=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
 if not i:im=im.crop((445,728,745,1328))
 else:im=im.crop((445,240,995,765))
 im.thumbnail((292,620))
 a.paste(im,(1546,y+int((622-im.height)/2)))
 write(a,(1546,y+626),'实拍细节    /    '+('衣褶' if i==0 else '铭牌 14'),23)
a.save(rev/'sheng-xuanhuai-photo-check.jpg',quality=95)
a=canvas(1860,1535)
write(a,(30,16),'兴庆校区    /    分区看图',44)
write(a,(1360,36),'2026.12.18    ·    阶段渲染选图',26,'#a8c9c9')
for i,(n,txt) in enumerate([('North','饮水思源碑'),('Tree','钱学森图书馆南广场'),('Ring','主楼 E 南庭与环廊'),('Gate','南门校名墙'),('Hall','思源学生活动中心'),('Museum','交大西迁博物馆'),('Field','东南足球场'),('Home','青年教师公寓'),('ShengFront','盛宣怀坐像')]):
 x=30+i%3*604;y=105+i//3*473
 add(a,rev/('sheng-xuanhuai' if i==8 else 'zone-renders')/('after'+n+'.png'),(x,y),(591,388))
 write(a,(x+3,y+400),f'{i+1:02d}     {txt}',25)
a.save(rev/'zone-guide.jpg',quality=94)
