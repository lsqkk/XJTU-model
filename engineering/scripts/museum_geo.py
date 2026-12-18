from PIL import Image,ImageFont,ImageDraw
def word(txt,font,size):
 ft=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size)
 a=Image.new('L',(int(ft.getlength(txt))+60,size*2));ImageDraw.Draw(a).text((30,15),txt,255,font=ft)
 return np.array(a.crop(a.getbbox()))
group('西迁博物馆 · 主馆玻璃及遮阳竖梃')
box(76.5,-494,3.82,24.4,29.6,16.3,'nightglass')
for j in range(90):
 box(64.2,-479.23-j*.33,4,.37,.076,16.14,'frame')
for j in range(6):box(64.25,-494,4.18+j*2.94,.15,29.6,.075,'metal')
group('西迁博物馆 · 干挂石材')
def grid(x,y,z,w,h,n,k):
 box(x+.21,y,z,.42,w,h,'ivory')
 for i in range(n):
  for j in range(k):box(x-.039,y-w*.5+w*(i+.5)/n,z+j*h/k,.078,w/n-.014,h/k-.014,'travertine')
for yy,ww in [(-480.71,3.42),(-507.2,3.6)]:grid(63.84,yy,4,ww,16.22,3,13)
for yy,ww in [(-486.65,7.65),(-500.97,7.65)]:grid(63.85,yy,13.36,ww,6.86,6,6)
grid(63.86,-493.72,11.06,22.1,1.48,18,1)
for yy in [-486.5,-501.55]:grid(63.87,yy,4,5.45,6.22,5,5)
grid(63.85,-494,4,8.2,4.84,7,4)
for sign in [1,-1]:
 y=-494+sign*14.97
 for i in range(20):
  for j in range(13):
   if i in (3,5,8,11,14) and j>=(3 if i in (3,11,14) else 8):continue
   box(64.46+i*1.24,y,4+1.25*j,1.227,.35,1.237,'travertine')
 for i in (3,5,8,11,14):
  h=7.75 if i in (3,11,14) else 14
  for k in [-1,0,1]:box(64.46+i*1.24+.364*k,y,h,.077,.433,20.2-h,'ink')
box(88.87,-494,4,.43,30,16.24,'travertine')
group('西迁博物馆 · 金属折坡屋面')
for t in [-1,1]:
 mesh([(76.5,-509,20.94),(76.5+t*12.25,-509,20.17),(76.5+t*12.25,-479,20.17),(76.5,-479,20.94)],[(0,1,2,3)],'cap')
 for j in range(74):
  y=-479.2-j*.405
  bar((76.5,y,20.95),(76.5+t*12.25,y,20.18),.035,'grey')
 box(76.5+t*12.34,-494,20.12,.36,30.22,.64,'tile')
 box(76.5,-494+t*15,20.12,24.8,.2,.83,'tile')
box(76.5,-494,20.92,.58,30,.098,'silver')
group('西迁博物馆 · 南伸低翼')
box(70.42,-524.28,3.9,12.8,30.82,6.41,'nightglass')
box(72.35,-524.28,10.28,9.14,30.82,1.86,'cap')
box(66,-524.28,10.24,4.16,30.82,.31,'tile')
for j in range(76):
 y=-509.14-j*.404
 box(72.31,y,12.14,9.23,.04,.05,'grey')
 box(67.74,y,10.54,.14,.08,1.59,'silver')
 box(65.91,y,10.55,3.86,.04,.04,'grey')
for j in range(20):box(64.01,-518-j*1.1,4,.14,.056,6.4,'frame')
for yy in [-519.4,-524.4,-539]:grid(63.94,yy,4,4.36 if yy>-530 else 1.45,6.62,4 if yy>-530 else 1,5)
box(70.42,-539.65,4,12.92,.25,6.53,'travertine')
box(76.81,-524.25,4,.25,30.92,8.2,'travertine')
group('西迁博物馆 · 新门头与玻璃入口')
grid(62.55,-509.65,7.92,14,3.38,13,3)
box(63.5,-509.65,7.92,1.4,13.88,3.28,'tile')
box(63.66,-507.28,4.81,.16,8.68,3.19,'nightglass')
for j in range(6):box(63.54,-503.03-j*1.728,4.81,.11,.04,3.14,'frame')
box(63.48,-511.61,4.81,.62,.22,3.19,'blackbronze')
for j in range(4):
 y=-511.8-j*1.196
 box(63.82,y,4.81,.125,.08,2.59,'silver')
 if j<3:box(63.91,y-.6,4.81,.08,1.18,2.53,'deepglass')
box(63.79,-513.6,7.34,.16,3.72,.083,'silver')
for y in [-513.49,-513.72]:cyl(63.644,y,5.69,.026,.97,'bronze')
for j in range(6):
 box(58.67+j*.36,-509.99,4.03,.371,15.26-j*.4,(j+1)*.13,'pave')
box(62.34,-509.99,4.03,3.39,13.32,.78,'pave')
mesh([(x,y,z) for z0 in [0,1] for x,y,z in [(54,-505,4+.052*z0),(61,-505,4+.81*z0),(61,-503.3,4+.81*z0),(54,-503.3,4+.052*z0)]],faces,'grey')
for j in range(6):cyl(54+j*1.4,-505,4.05+.15*j,.025,.9,'silver')
bar((54,-505,4.95),(61,-505,5.7),.048,'blackbronze')
group('西迁博物馆 · 华文行楷与英文馆名')
def arch(u,d,h):return (62.47-d*.48,-509.65-u,h)
fontimg=Image.new('RGB',(900,155),'#d3c5ae')
for i,ch in enumerate('交大西迁博物馆'):
 chmask=word(ch,'STXINGKA',420)
 x=[384,455,525,594,665,734,802][i];w=[37,36,37,44,41,43,46][i];h=[47,42,39,43,51,43,46][i]
 stamp(chmask,w*14/900,h*3.38/220,'newgold',(x-450)*14/900,9.73)
 fontimg.paste('#713c29',(x-w//2,65-h//2,x-w//2+w,65-h//2+h),Image.fromarray(chmask).resize((w,h)))
stamp(word('Jiaotong University Westward Relocation Museum','arialbd',128),5.14,.235,'newgold',3.18,9.023)
proof=Image.new('RGB',(900,340),'#d3c5ae');proof.paste(Image.open('musrect.png').crop((0,35,900,205)));proof.paste(fontimg,(0,170));proof.save('gallery/review/museum-name-lettering.png')
group('西迁博物馆 · 前庭与侧梯')
box(54,-509.25,3.72,21,62,.31,'road')
box(59.52,-509.25,4.03,9,62,.021,'grey')
for j in range(25):box(59.5,-480-2.43*j,4.049,9,.018,.004,'stone')
for j in range(7):box(52,-522-j*2.57,4.03,5,.09,.007,'white')
for x in [82.6,87]:
 for y in [-509.4,-513.8]:cyl(x,y,4,.12,7.9,'silver')
box(84.8,-511.6,11.83,4.73,4.8,.21,'tile')
for j in range(22):box(84.8,-521+j*.37,4,3.9,.37,.21*(j+1),'grey')
box(84.8,-511,8.36,4.1,4.66,.25,'tile')

group('西迁博物馆 · 门侧石墙与展牌')
grid(63.22,-516.32,4.04,1.73,3.89,2,3)
grid(63.23,-502.7,4.04,.74,3.89,1,3)
box(63.09,-515.63,5.84,.21,.34,.76,'blackbronze')
box(62.97,-515.63,5.89,.042,.27,.66,'rose')
cyl(63.06,-515,4.8,.046,.84,'frame')
box(63.02,-515,5.6,.071,.28,.365,'champagne')
for i in range(4):
 x=63.5-i*.023
 box(x,-507.28,7.72+.046*i,.28,8.72,.041,'frame')
for j in range(8):
 box(62.95,-512.04-j*.422,7.777,.42,.023,.043,'blackbronze')

