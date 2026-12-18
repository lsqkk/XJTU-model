group('文治路01 · 广场南缘大阶')
for j in range(10):
 w=43-j*.82;y=-125.18-j*.36
 box(0,y,3.79,w,.368,.30+.119*(j+1),'pave')
 box(0,y+.159,4.09+.119*(j+1)-.025,w,.046,.023,'grey')
box(0,-129.8,3.8,34.95,2.42,1.48,'pave')
group('文治路02 · 红阶与中央石带')
y=-131;z=5.28
for section,n in enumerate([14,6,8]):
 for j in range(n):
  w=27-j*.22 if section==0 else 21.2 if section==1 else 16.2
  z+=.12
  for s in [-1,1]:
   box(s*(w/4+1.5),y-.181,3.79,w/2-3,.364,z-3.79,'rose')
   box(s*(w/4+1.5),y-.024,z-.032,w/2-3,.041,.036,'stone')
  if j%2==1:
   box(0,y,3.79,6,.722,z-3.79,'grey')
   box(0,y+.329,z-.065,6,.063,.068,'frame')
  y-=.36
 for s in [-1,1]:
  for x in ([3,6.87,10.73] if not section else [3,6.87]):
   for j in range(0,n,4):
    yy=y+(n-j)*.36-.06;zz=z-(n-j-1)*.12
    L=min(4,n-j)*.36-.19
    bar((x*s,yy,zz),(x*s,yy,zz+.92),.038,'silver')
    bar((x*s,yy,zz+.92),(x*s,yy-L,zz+.92+L/3),.049,'silver')
    bar((x*s,yy-L,zz+.92+L/3),(x*s,yy-L,zz+L/3),.038,'silver')
 if section!=2:
  box(0,y-.85,3.79,23.9 if not section else 20.9,1.708,z-3.79,'rose')
  box(0,y-.85,z,6,1.698,.009,'grey')
  y-=1.7
# Wenzhi road y -153, the lower roadway continues under the span.
group('文治路03 · 跨路桥面与墩柱')
box(0,-153.4,3.82,143,9.6,.193,'road')
for s in [-1,1]:
 box(0,-153.4+s*5.7,3.84,121,1.9,.31,'pave')
 box(0,-153.4+s*4.7,4.01,127,.115,.025,'white')
 for x in ([-27,29] if s==1 else []):
  for i in range(12):box(x,-157.4+i*.72,4.016,3,.36,.02,'white')
for x in range(-59,61,6):box(x,-153.4,4.018,3,.123,.017,'paint')
for s in [-1,1]:
 for yy in [-146.92,-159.83]:
  for x in [-6,0,6]:box(x,yy,3.77,1.08,1.16,4.27,'tile',top=1.12)
  box(0,yy,7.76,16,1.36,.41,'grey')
 box(s*7.9,-153.4,8.17,.33,18.09,.64,'tile')
 box(s*7.9,-153.4,8.81,.24,18.09,.73,'stone')
 for t in range(31):box(s*7.9,-144.56-t*.59,9.53,.056,.055,.47,'metal')
 box(s*7.9,-153.4,9.99,.094,18.09,.089,'metal')
 for j in range(2):
  box(s*(10.5+j*3),-140+j*2,3.8,3.4,5.5,4.54-j*.84,'tile')
  box(s*(10.5+j*3),-140+j*2,8.33-j*.84,3.22,5.31,.21,'shade')
box(0,-153.46,8.08,16.12,18,.56,'rose')
for i in range(16):box(0,-145.1-i*1.1,8.64,15.51,.026,.009,'stone')
group('文治路04 · 天窗和二层接驳')
for s in [-1,1]:
 for j in range(6):
  box(s*5.45,-162.62-j*.36,4,5.02,.37,4.64+(j+1)*.12,'rose')
 for x in [2.97,7.83]:bar((s*x,-162.48,9.51),(s*x,-164.64,10.21),.055,'metal')
box(0,-163.55,8.31,5.87,2.33,1.24,'grey')
box(0,-163.55,9.54,5.6,2.1,.13,'coolglass')
for k in range(8):box(-2.8+k*.8,-163.55,9.67,.047,2.1,.044,'silver')
box(0,-167.3,8.79,18,5.46,.57,'rose')
group('文治路05 · 主A主B主E二层连通平台')
box(0,-192.05,8.74,36.12,44.2,.62,'rose')
box(0,-220.94,8.74,24,13.84,.62,'rose')
for s in [-1,1]:
 box(13.5*s,-215.52,8.74,4.4,3.14,.62,'rose')
 for y in range(-212,-168,7):
  for x in [7,15]:
   box(x*s,y,3.81,.94,.94,4.97,'tile')
  box(s*5.35,y,9.36,1.28,1.49,.114,'grey')
  box(s*5.35,y,9.48,1.11,1.32,.17,'coolglass')
  box(s*5.35,y,9.64,.08,1.34,.034,'silver')
 for yy in [-181,-196,-208]:
  box(s*17.34,yy,9.36,.59,6.9,3.77,'deepglass')
  for j in range(7):box(s*17.01,yy-3+j,9.36,.15,.084,3.74,'champagne')
  box(s*16.55,yy,13.13,2.03,7.25,.24,'tile')
 for y in [-171,-214]:
  box(s*13.6,y,9.37,8,.36,.82,'tile')
  box(s*13.6,y,10.22,8,.43,.12,'stone')
 for j in range(5):box(s*(6+j*2),-192,9.36,.042,43,.019,'stone')
for y in range(-211,-170,2):box(0,y,9.36,34,.034,.016,'stone')
for i in range(30):
 for j in range(7):box((j-3)*.89,-207.1+i*1.03,9.365,.874,1.01,.018,C(['pave','grey','stone','rose']))
for x in [-7,7]:box(x,-221.7,3.81,1.15,1.14,4.98,'tile')
for j in range(-3,4):
 box(j*1.15,-227.84,9.36,1.1,.16,2.64,'skyglass')
 box(j*1.15-.55,-227.69,9.36,.06,.105,2.64,'champagne')
box(0,-226.7,9.366,6,2,.026,'red')
group('主楼E南侧 · 下沉庭院与长阶')
box(0,-287,3.78,40,74,.161,'pave')
box(0,-259.8,7.42,43,17.21,.77,'tile')
for t in [-1,1]:
 for j in [6,13,18]:box(t*j,-266.86,3.87,1,1,3.66,'tile')
 for j in range(28):box(12*t,-268.6-j*.38,3.933,6,.39,4.255-j*.152,'rose')
 for x in [9.05,14.98]:
  bar((t*x,-268.5,9.16),(t*x,-279.16,4.96),.06,'metal')
  for i in range(8):cyl(t*x,-268.56-i*1.43,8.13-i*.567,.047,1.04,'metal')
 for i in range(10):box(i*t,-268.34,8.19,.076,.09,.97,'frame')
 box(t*4.5,-268.34,9.18,9.1,.12,.083,'metal')
 for i in range(5):
  box(t*12,-286-i*6.32,3.95,5.5,5.3,.12,'lawn')
for r,col,z in [(11,'stone',3.956),(10.35,'pave',4.01),(8.9,'lawn',4.04),(3.25,'pave',4.07)]:cyl(0,-301,z,r,.045,col,96)
for a in range(8):strip((3.16*cos(a*pi/4),-301+3.16*sin(a*pi/4)),(10*cos(a*pi/4),-301+10*sin(a*pi/4)),4.085,.65,.024,'pave')


group('文治路06 · 门廊收边与花台')
for s in [-1,1]:
 for i in range(6):
  x=s*(9.36+i*1.44)
  box(x,-167.4,9.36,1.47,.43,.84,'tile')
  box(x,-167.4,10.2,1.47,.55,.14,'cap')
 for i in range(4):
  box(s*8.973,-165.95+i*.43,9.36,.4,.46,.85,'tile')
 for j in range(9):
  y=-136.1-j*1.15
  box(s*15,y,3.87,4.4,1.17,.51,'shade')
 for yy in [-181,-196,-208]:
  for i in [-2,-1,1,2]:
   box(16.95*s,yy+i,10.42,.09,.055,.59,'metal')
  box(15.82*s,yy,9.398,2.12,4,.037,'rose')
 for j in [-1,1]:
  x=s*5+j*1.1
  box(x,-227.56,9.36,.24,.42,2.95,'metal')
 if s:
  box(s*6,-226.75,9.36,1.1,.9,.61,'stone')
  cyl(s*6,-226.75,9.98,.42,.56,'shade')
 for x in range(22,69,8):
  box(s*x,-143,3.9,7.5,2.6,.55,'shade')
for j in range(2):box(0,-226.86+j,12.31,15.9,1.04,.073,'cap')
