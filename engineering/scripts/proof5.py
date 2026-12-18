from PIL import Image,ImageDraw,ImageFont
out=Image.new('RGB',(2100,1160),'#142632')
d=ImageDraw.Draw(out)
for file,title,x,y,w,h in [('ringref1.jpg','DJI_0846  /  主 E 至主 C、D 南阶',22,0,765,824),('gallery/review/afterRing.png','Blender  /  二层环廊与圆凸',811,0,1266,824),('ringref0.jpg','DJI_0840  /  西南斜视',22,836,638,300),('ringref2.jpg','DJI_0846  /  圆凸轮廓',685,836,666,300),('gallery/review/afterOver.png','Blender  /  中庭开口',1373,836,705,300)]:
 a=Image.open(file).convert('RGB')
 if y and file=='ringref0.jpg':a=a.crop((185,77,620,331))
 if y and file=='ringref2.jpg':a=a.crop((202,154,599,407))
 if y and file.endswith('Over.png'):a=a.crop((190,42,1010,660))
 a.thumbnail((w,h-42))
 out.paste(a,(x+(w-a.width)//2,y+54))
 d.text((x,y+8),title,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24),fill='#e2d8be')
out.save('gallery/review/ring-aerial-check.jpg',quality=96)
