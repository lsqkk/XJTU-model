from pathlib import Path
read=lambda n:Path(n+'.py').read_text(encoding='utf8')
exec(read('model').split('H=3.72')[0])
up=read('upgrade2')
# preserve upper tower; open a through lobby on level 2
e=up[up.index('def grid('):up.index("group('E04")]
e=e.replace("box(0,Y,3.77,29,20,67.25,'tile')","""box(0,Y,13.35,29,20,57.67,'tile')
box(0,Y,3.77,29,20,5.52,'tile')
for k in [-1,1]:box(k*9.35,Y,9.36,10.3,20,3.99,'tile')""")
e=e.replace("grid(0,y+t*.21,4,18.22,12.04,12,4,t,'deepglass')","""grid(0,y+t*.21,4,18.22,5.12,12,2,t,'deepglass')
 grid(0,y+t*.21,12.05,18.22,3.99,12,2,t,'deepglass')
 for side in [-1,1]:grid(side*6.22,y+t*.21,9.12,5.78,2.93,4,1,t,'deepglass')""").replace('for i in range(-3,4):','for i in [-3,3]:')
exec(e);del data[next(k for k in data if k.startswith('E02'))]
wen=read('wen')
exec(wen[wen.index("group('文治路05"):wen.index("group('主楼E南")].replace('for j in range(-3,4):','for j in [-3,3]:'))
group('主E环廊 · 二层贯通门厅')
Z=9.36;G=3.95
box(0,-239,8.75,18.47,22.42,.598,'tile')
box(0,-239,9.347,8.41,22.44,.013,'pave')
box(0,-239,12.4,8.42,21.5,.95,'ivory')
for s in [-1,1]:
 for j in range(10):
  y=-229.92-j*2.02
  box(s*4.165,y,Z,.11,2.012,3.04,'beige' if j%3 else 'coolglass')
  box(s*4.09,y,Z,.057,.065,3.04,'silver')
  box(s*2.48,y,12.37,.12,1.67,.034,'striplight')
  box(s*2.54,y,Z,.061,2.018,.008,'stone')
 for t in [-1,1]:
  y=-239+t*10.53
  box(s*2.97,y,Z,.91,.087,2.69,'coolglass')
  for k in [2.49,3.43]:box(s*k,y,Z,.084,.18,2.72,'silver')
  box(s*2.62,y+.082,Z+.76,.041,.049,.85,'champagne')
  box(0,y,12.02,6.98,.25,.11,'frame')
# curved court buildings, keep surveyed exterior, match the deck to the inner curve
exec(up[up.index('def bay('):up.index('  wall(s*43')].replace('p[i+1]','p[(i+1)%len(p)]').replace('in [True,False]','in [False]').replace('5,.42,15','4,.42,16').replace('for i in [0,1,2,3,4,5]','for i in [0,1,2,3,4,5,6,37]').replace('for z in [8.6,12.65,16.7,20.37]','for z in [8.76,12.65,16.7,20.37]')+"""
   for j in range(30):
    a,b=p[7+j:9+j]
    strip(a,b,20.37,.74,3.22,'tile')
   for j in range(2):
    for k in range(3):box(s*(18+j*1.54),-265.1-2*k,25.57,1.37,1.83,.12,'roof')
   box(s*18.06,-267,9.36,3.7,8.1,14.15,'tile')
   box(s*19,-267,23.47,5.5,8.1,2.16,'tile')
   for j in range(4):box(s*(16.58+j*1.61),-267,25.63,.18,7.92,.28,'cap')
   for j in range(5):box(s*19,-270.96+j*1.98,25.63,5.09,.15,.28,'cap')
   for x,y,w,d,h1 in [(19,-310,6,17.7,1.8),(46.1,-284.75,13,15,3.14)]:
    wall(s*x,y,23.49,w,d,h1,'tile','stone')
    for j in range(4):
     box(s*(x-w/2+j*w/3),y,23.6+h1,.18,d,.079,'cap')
     box(s*x,y-d/2+j*d/3,23.6+h1,w,.22,.079,'cap')
   # glazed roof lantern
   x=s*34;y=-285
   for j in range(5):
    ww=7.68-j*1.462
    box(x,y,23.62+.36*j,ww,ww,.36,'coolglass',0,max(.02,(ww-1.462)/ww))
    line([(x+u*ww/2,y+v*ww/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],23.62+.36*j,.094,.074,'silver')
   for j in range(4):
    for k in range(6):
     a=j*pi/2;dx=(k/5-.5)*7.68
     bar((x+dx*cos(a)-3.84*sin(a),y+dx*sin(a)+3.84*cos(a),23.64),(x,y,25.48),.044,'silver')
""")
group('主E环廊 · 一层中庭与轴线铺装')
box(0,-284.1,3.711,57.6,71.7,.239,'pave')
box(0,-325,3.71,85,10.12,.24,'pave')
box(0,-336,3.71,32.8,12,.24,'stone')
for x in range(-27,28,3):box(x,-284,G,.018,70,.003,'grey')
for y in range(-318,-250,3):box(0,y,G,55,.02,.004,'grey')
for j in range(9):
 y=-298.6-j*4.38
 for size,c,z in [(6.7,'grey',.008),(6.12,'pave',.019),(3.81,'stone',.029),(3.13,'ivory',.039)]:
  box(0,y,G+z,size,size*.626,.011,c)
for s in [-1,1]:
 for i in range(4):
  x=s*(5.3+i*3.08)
  for j in [0,1]:
   y=-322.57-j*4.81
   box(x,y,G+.009,3.05,4.74,.023,'tile')
   for t in [-1,1]:box(x+t*.84,y,3.983,.32,.32,.014,'stone',pi/4)
 box(s*7,-312.8,3.96,5.28,11.8,.43,'beige');box(s*7,-312.8,4.39,4.81,11.49,.082,'lawn')
 box(s*10.65,-335.7,3.951,10.2,10.8,.21,'grass')
 box(s*2.7,-335.7,3.951,5.4,10.8,.21,'lawn')
 for j in range(6):box(s*(20.1+j*5.73),-313.1 if j==0 else -314,3.95,5.6,8,.37,'shade')
# open centre in deck, round extension sits over the cafe
def deck(p):
 poly(p,8.69,.57,'tile');poly(p,9.26,.1,'rose')
def guard(pts):
 line(pts,Z,.174,.159,'cap',False)
 for a,b in zip(pts,pts[1:]):
  for z,r in [(.28,.023),(.58,.02),(.89,.023),(1.08,.049)]:bar((*a,Z+z),(*b,Z+z),r,'silver',8)
  n=max(1,ceil(dist(a,b)/1.26))
  for i in range(n):
   x,y=np.array(a)+(np.array(b)-a)*i/n;cyl(x,y,Z,.029,1.08,'frame',8)
 cyl(*pts[-1],Z,.031,1.08,'frame')
group('主E环廊 · 玉佩形中空平台')
rx=21.8;ry=15.75;cy=-284.65;rc=6.22;yc=-269.8
# analytic intersection with circular projection
a=0;b=pi/2
for _ in range(42):
 t=(a+b)/2
 if hypot(rx*sin(t),cy+ry*cos(t)-yc)<rc:a=t
 else:b=t
arc=[(rx*sin(t),cy+ry*cos(t)) for t in np.linspace(b,tau-b,177)]
q=atan2(arc[0][1]-yc,arc[0][0])
cap=[(rc*cos(t),yc+rc*sin(t)) for t in np.linspace(q,-pi-q,53)]
half=[(8.95,-250.1),(8.95,-262.96),(19,-262.96)]
half.extend([(14+14*cos(t),-286+14*sin(t)) for t in np.linspace(1.22,-1.34,31)])
half.extend([(16,-301),(16,-305.24),(10,-305.24),(6,-305.83),(0,-306.14)])
outer=half+[(-x,y) for x,y in half[-2::-1]];inner=arc+cap[-2:0:-1]
def pierced(z,h,c):
 p=np.array(outer+inner);n=len(p)
 tr=ear.triangulate_float64(p,np.array([len(outer),n],np.uint32)).reshape(-1,3).tolist()
 sides=[]
 for first,k in [(0,len(outer)),(len(outer),len(inner))]:
  for j in range(k):
   a=j+first;b=first+(j+1)%k;sides.append((b,a,a+n,b+n))
 mesh([(x,y,Z1) for Z1 in [z,z+h] for x,y in p],[tuple(reversed(u)) for u in tr]+[(a+n,b+n,c1+n) for a,b,c1 in tr]+sides,c)
pierced(8.69,.57,'tile');pierced(9.26,.1,'rose')
guard(arc);guard(cap)
line(arc,Z,.39,.04,'stone',False);line(cap,Z,.4,.04,'stone',False)
cyl(0,yc,Z,6.05,.017,'stone',112);cyl(0,yc,Z+.017,5.75,.017,'pave',112)
for i in range(24):
 t=i*tau/24;strip((4.9*cos(t),yc+4.9*sin(t)),(5.99*cos(t),yc+5.99*sin(t)),Z+.034,.021,.004,'grey')
guard(outer[len(half)-4:len(half)+3])
for s in [-1,1]:
 guard([(x*s,y) for x,y in half[:3]])
 for x,y in [(8,-304),(14,-303),(23.3,-294.1),(24.36,-284),(22.61,-277),(14,-268),(8,-265),(8,-251.8)]:
  cyl(x*s,y,G,.42,4.74,'tile',24);cyl(x*s,y,8.39,.54,.31,'cap',24)
 for j in range(18):
  t=.41+j*.137;d=2.25 if j<3 else 4.3
  strip((s*(rx+.21)*sin(t),cy+(ry+.21)*cos(t)),(s*(rx+d)*sin(t),cy+(ry+d)*cos(t)),Z,.018,.006,'stone')
 for j in range(7 if s==1 else 0):box(0,-251.25-1.8*j,Z,17.61,.024,.007,'stone')


group('主E环廊 · 主C主D双侧下行阶梯')
for s in [-1,1]:
 x=s*12.97
 y=-305.24;z=Z
 for j in range(2):
  for i in range(18):
   z-=(Z-G)/36
   box(x,y-.176,3.76,5.98,.353,z-3.76,'pave')
   box(x,y-.328,z-.017,5.96,.04,.018,'stone')
   if i in [0,4,8,12,16]:
    for dx in [10.07,15.74]:
     cyl(dx*s,y-.03,z,.04,1.02,'metal')
   for dx in [10.07,15.74]:
    bar((dx*s,y,z+1.02),(dx*s,y-.352,z+1.02-(Z-G)/36),.053,'silver',10)
   y-=.352
  if not j:
   box(x,y-.85,3.87,5.98,1.7,z-3.87,'pave')
   for dx in [10.07,15.74]:
    cyl(dx*s,y-.8,z,.045,1.025,'metal');bar((dx*s,y,z+.8697),(dx*s,y-1.7,z+.8697),.051,'silver')
   y-=1.7
 for i in range(3):
  a=tau*i/3
  box(15.78*s,-302.96+i*1.14,Z,.11,1.11,2.89,'deepglass')
  box(15.69*s,-303.52+i*1.14,Z,.09,.07,2.96,'silver')
 box(15.38*s,-301.84,12.29,1.16,3.68,.21,'ivory')
group('主E环廊 · 瑞幸圆弧店面')
def glazing(a,b):
 strip(a,b,G,.144,3.74,'nightglass')
 cyl(*a,G,.059,4.56,'frame',10)
 for z,d,h,c in [(3.96,.24,.24,'basalt'),(6.81,.19,.069,'silver'),(7.66,.27,.81,'frame'),(8.47,.32,.22,'tile')]:strip(a,b,z,d,h,c)
for s in [-1,1]:
 for i in range(7):
  glazing((s*6,-259.6-i*1.45),(s*6,-259.6-(i+1)*1.45))
 for i in range(4):glazing((s*(1.24+i*1.19),-259.6),(s*(1.24+(i+1)*1.19),-259.6))
 for i in range(3):box(s*(1.24+i*1.7),-259.43,4.02,.09,.16,3.55,'silver')
 box(s*.61,-259.56,G,1.2,.12,3.63,'coolglass')
 cyl(s*.17,-259.37,4.89,.035,.83,'champagne')
 for j in range(2):
  box(s*(7.12+j*.73),-259.5,4.7,.47,.13,.6,'frame')
 box(s*3.15,-259.21,7.47,5.74,.53,.11,'metal')
 box(s*3.15,-258.99,7.435,5.2,.044,.035,'striplight')
box(0,-259.52,7.61,12,.31,.87,'blue')
box(0,-259.49,8.48,12,.38,.21,'ivory')
for i in range(20):
 def P(j):return (6*cos(pi*j/20),yc-6*sin(pi*j/20))
 glazing(P(i),P(i+1))
# scale shop lettering from vector contours
exec('def glyph'+read('gate').split('def glyph')[1].split('for ch,')[0])
exec(read('museum_geo').split('group(')[0])
def arch(u,d,h):return (-u,-259.345+d*.37,h)
a=np.pad(word('luckin coffee','arialbd',152),8);k=len(m)
glyph(255-a,0,a.shape[1],0,a.shape[0],0,4.42,.59,8.07,118);m[k:]=['ivory']*(len(m)-k)
group('主E环廊 · 架空通道与花池')
for s in [-1,1]:
 for j in range(3):
  x=s*(1.3+j*2.97)
  box(x,-255.01,8.648,1.52,.136,.045,'striplight')
  box(x,-255.01,8.635,1.25,.073,.014,'ivory')
 for i in [1,2,3]:
  box(s*(8+i*3),-258.54,3.95,1.46,.8,.49,'stone')
  box(s*(8+i*3),-258.54,4.44,1.33,.71,.36,'shade')
 for x in [5,7,9]:
  box(s*x,-249.84,3.95,1.9,.08,4.64,'deepglass')
 for j in range(5):box(s*(.92+j*1.92),-249.91,4,.084,.11,4.69,'silver')
 box(s*1.11,-249.85,3.95,2.17,.17,4.68,'deepglass')
 box(s*3.04,-249.85,3.95,1.66,.17,4.68,'coolglass')
 box(s*.19,-250.04,4.94,.046,.076,.81,'silver')
 for x,y,r in [(s*9,-280,4.18),(s*12,-289,3.81)]:
  cyl(x,y,G,r,.46,'grey',56);cyl(x,y,G+.46,r-.17,.074,'lawn',56)
for i in [-1,1]:box(0,-255+i*3.05,G+.01,48,.22,.01,'stone')
pickle.dump(dict(data),open('ring5.bin','wb'))
