from pathlib import Path
import re
exec(Path('model.py').read_text(encoding='utf8').split('H=3.72')[0])
exec('def glyph'+Path('gate.py').read_text(encoding='utf8').split('def glyph')[1].split('for ch,')[0])
def arch(u,d,h):return (u,-38.691-d*.47,h)
# recover the blue-grey front faces rather than the dark extruded shadows
b,g,r=cv.split(cv.imread('signature.png').astype(float))
ins=255-np.uint8((b-r>6)&(r>132)&(r<201))*255
ins=cv.morphologyEx(ins,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
exec("rects="+Path('library.py').read_text(encoding='utf8').split('rects=')[1].split("group('41 门楣题字 / 落款')")[0].replace('.00493','.0052').replace('.00682','.00655').replace('13.49,155','13.50,124'))
def grid(x,y,z,w,h,n,k,sg=1,col='skyglass'):
 box(x,y,z,w,.17,h,col)
 for i in range(n+1):box(x+w*(i/n-.5),y+.099*sg,z,.052,.095,h,'frame')
 for j in range(k+1):box(x,y+.105*sg,z+h*j/k,w,.11,.068,'frame')
group('E01 · 双向门框与核心筒')
Y=-239
box(0,Y,3.77,29,20,67.25,'tile')
for s in [-1,1]:
 box(13*s,Y,3.8,5.8,24,87.6,'tile')
 box(16.5*s,Y,3.8,2.15,22,84.8,'skyglass')
 for t in [-1,1]:
  box(s*12.6,Y+12*t,3.8,4.8,2.55,88.15,'tile')
  box(16.27*s,Y+11.56*t,4,2.96,.89,84.6,'deepglass')
  for k in range(22):box(16.27*s,Y+12.1*t,5+k*3.75,3,.21,1.06,'skyglass')
  box(s*17.63,Y+t*9,3.8,.9,3.7,81,'tile')
  box(s*17.66,Y+t*4.4,3.8,.91,2.28,81,'tile')
  for j in range(20):box(s*17.67,Y+t*6.35,5+j*3.93,.46,1.96,.55,'frame')
 for j in range(8):
  z=4+j*10.37
  box(s*17.79,Y,z,.7,19,1.14,'tile')
  box(s*17.72,Y,z+1.16,.45,6.43,9.11,'deepglass')
  for k in range(14):box(s*17.98,Y,z+1.29+k*.24,.15,6.39,.119,'metal')
  for k in range(4):box(s*17.97,Y-3.12+k*2.08,z+4.6,.09,.066,5.67,'frame')
 for k in range(18):box(17.72*s,Y,84.75+k*.406,.27,22,.208,'frame')
box(0,Y,86.05,30,26.5,5.9,'tile')
group('E02 · 顶部挑空 / 悬吊圆厅')
cyl(0,Y,81,7.39,5.09,'silver',96)
for i in range(100):
 a=i*tau/100;cyl(7.41*cos(a),Y+7.41*sin(a),81,.066,5,'metal',6)
for z,r in [(80.66,7.82),(80.4,7.47),(80.24,6.53),(80.06,4.69)]:
 cyl(0,Y,z,r,.31,'frame',96)
for s in [-1,1]:
 for t in [-1,1]:
  box(s*9.83,Y+t*7,70.9,.8,4,15.19,'tile')
  box(s*9.37,Y+t*7.1,71,.18,2.76,15,'deepglass')
  for z in [74,78,82]:box(s*9.22,Y+t*7.1,z,.32,2.87,.32,'metal')
 box(0,Y+s*11.8,70.17,20.65,3,1.05,'tile')
 box(0,Y+s*12.5,71.16,22,2.36,.32,'cap')
 box(0,Y+s*10.7,91.95,30,.44,.61,'grey')
 for k in range(8):
  box(-12.7+3.63*k,Y+10.7*s,92.5,.22,.29,1.54,'metal')
 for k in range(7):box(0,Y+s*10.7,92.5+k*.235,30,.12,.078,'frame')
 for k in range(13):box(s*15,Y-11.9+2*k,91.92,.095,.111,2.26,'metal')
 for k in range(5):box(s*15,Y,92+k*.51,.11,25,.082,'frame')
for i in range(9):
 box(-13.6+i*3.4,Y,94, .106,25,.12,'metal')
for j in range(19):box(0,Y-12+j*1.33,94.08,31,.064,.07,'metal')
for s in [-1,1]:
 for k in range(4):
  box(s*11,Y-6+k*4,92,3.6,3.1,1.36,'grey');cyl(s*11,Y-6+k*4,93.36,1.1,.095,'ink',32)
group('E03 · 分层幕墙与设备带')
for t in [-1,1]:
 y=Y+10.25*t
 for k in range(14):
  z=18.27+k*3.51
  grid(0,y,z,18.96,3.5,16,2,t,'skyglass' if k%4 else 'coolglass')
  box(0,y+t*.14,z,19,.16,.35,'frame')
  for s in [-1,1]:
   box(s*5.88,y+t*.22,z+.42,3.41,.13,1.11,'silver' if k%2==0 else 'grey')
   for j in range(3):box(s*(4.37+j*1.53),y+t*.3,z+.42,.041,.06,1.1,'frame')
   box(s*8.59,y+t*.33,z,1.34,.44,3.51,'tile')
 for z in [17.44,32.22,46.3,60.21,67.36]:
  box(0,y+t*.42,z,19.25,.72,.55,'tile')
  box(0,y+t*.8,z+.52,19.51,.4,.14,'cap')
 for s in [-1,1]:
  box(s*7.64,y+t*.49,17,.65,.68,51,'tile')
  for z in [16.2,68.08]:
   for j in range(5):
    x=s*(1+j*2);grid(x,y+t*.65,z,1.75,1.88,2,1,t)
    box(x+s*.98,y+t*.72,z,.22,.37,1.89,'tile')
  box(s*9.43,y+t*.4,4,1.88,2.42,12.23,'tile')
 grid(0,y+t*.21,4,18.22,12.04,12,4,t,'deepglass')
 for i in [-8,-4,4,8]:box(i,y+t*.62,4,.89,1.25,12.06,'tile')
 box(0,y+t*.77,12.09,18.66,1.3,.59,'tile')
 box(0,y+t*2,11.92,16,3.01,.25,'metal')
 for i in range(-3,4):
  box(i*1.03,y+t*.59,8.16,.078,.16,3.68,'metal')
  box(i*1.03+.13,y+t*.72,9.03,.036,.05,.79,'champagne')
group('E04 · 场地')
box(0,-188,3.76,110,66,.11,'pave')
def bay(A,B,h,n):
 if front:
  if (A[1]==B[1] and (B[0]-A[0])*(A[1]+190)>0) or (A[0]==B[0] and (B[1]-A[1])*(A[0]-36*s)<0):A,B=B,A
 elif s>0:A,B=B,A
 dx=B[0]-A[0];dy=B[1]-A[1];a=atan2(dy,dx);l=hypot(dx,dy)
 def block(x,z,w,d,t,col,off=0):
  box(A[0]+x*cos(a)+off*sin(a),A[1]+x*sin(a)-off*cos(a),z,w,d,t,col,a)
 for i in range(n):
  w=l/n;x=w*(i+.5)
  block(x,5,w-.54,.32,h-4.52,'deepglass')
  for k in range(4):
   z=5+k*(h-4.52)/4
   block(x,z,w-.43,.46,.61,'stone',.14)
   block(x,z+3.19,w-.46,.23,.81,'coolglass',.12)
   block(x,z+1.05,w-.4,.18,.085,'metal',.23)
  for k in range(1,4):block(x+(k-2)*(w-.52)/4,5,.078,.087,h-4.52,'metal',.22)
  block(x-w/2,4,.6,.86,h-3.4,'tile',.12)
 block(l/2,h+.5,l,1,1.16,'tile')
 for k in range(n*3):block((k+.5)*l/(n*3),h+1.7,l/(n*3)-.26,.22,1.18,'win')
 block(l/2,h+3.1,l+.33,1.4,.51,'tile')
for s in [-1,1]:
 for front in [True,False]:
  letter=('A' if s>0 else 'B') if front else ('D' if s>0 else 'C')
  group('主楼'+letter+'座 · '+('北翼' if front else '弧庭'))
  x=36*s;h=20.35 if front else 19.7
  if front:
   wall(x,-190,3.8,36,48,h-.1,'tile')
   bay((18*s,-166),(54*s,-166),h,6);bay((18*s,-214),(54*s,-214),h,6)
   for X in [18,54]:bay((X*s,-214),(X*s,-166),h,8)
   box(s*21,-176,3.8,6.7,20.86,h+.99,'tile')
   box(s*27,-215.3,4,12,3,6.1,'tile')
   for k in range(15):box(s*21,-185.8+k*1.31,24.65,5.65,.17,1.13,'cap')
   y=-186
  else:
   p=[(s*19,-263),(s*54,-263),(s*54,-308),(s*32,-308),(s*32,-319),(s*16,-319),(s*16,-301)]
   p+=[(s*(14+14*cos(t)), -286+14*sin(t)) for t in np.linspace(-1.34,1.22,31)]
   poly(p,3.8,h,'tile');poly(p,h+3.8,.1,'roof');line(p,h+3.85,.22,.69,'tile')
   for i in [0,1,2,3,4,5]:bay(p[i],p[i+1],h,max(2,round(dist(p[i],p[i+1])/5.45)))
   for j in range(30):
    a,b=p[7+j:9+j];strip(a,b,5,.42,15,'skyglass');cyl(*a,4,.09 if j%4 else .32,17,'tile',10)
    for z in [8.6,12.65,16.7,20.37]:strip(a,b,z,.85,.6,'tile')
   box(s*19,-311,4,6,16,19,'tile')
   y=-279
  wall(s*43,y,3.87+h,13,12,3.15,'stone')
  for j in range(11):box(s*43,y-5+j,7.17+h,12.4,.12,.14,'metal')
  for k in range(5):
   box(s*34,y+7+k*1.29,3.98+h,1.51,1.14,.94,'silver');cyl(s*34,y+7+k*1.29,4.94+h,.45,.1,'frame')
  for k in range(6):
   for j in range(3):box(s*(24+1.6*k),y+2*j,3.94+h,1.53,1.92,.16+.12*j,'coolglass')
  box(s*20,-220 if front else -258,7.67,8,13,.61,'tile')

group('百年树人 · 三级同心圆台')
for i,r in enumerate([5.55,5.02,4.49]):
 cyl(0,-84,4.096+.136*i,r,.136,'pave',128)
 line(circ(0,-84,r-.04,128),4.198+.136*i,.068,.029,'grey')
for j in range(48):
 t=tau*j/48;strip((1.4*cos(t),-84+1.4*sin(t)),(4.46*cos(t),-84+4.46*sin(t)),4.504,.012,.003,'stone')
cyl(0,-84,4.506,1.52,.018,'stone',96)
box(0,-76.7,3.78,6,3.54,.318,'pave')


group('百年树人 · 红褐色倒三角')
# tetrahedral stone with triangular sloping tablet
verts=[(-.73,-83.5,4.52),(.73,-83.5,4.5),(0,-81.8,4.5),(-2.03,-85.12,5.93),(2.03,-85.12,5.93),(0,-83.1,7.96)]
mesh(verts,[(0,2,1),(0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5)],'jasper')
def arch(u,d,h):return (u,-85.12+h-.24*d,5.93+h*2.03/2.02+.24*d)
P=cv.resize(cv.imread('ins6.jpg',0),(668,176),interpolation=3)
glyph(P,104,612,62,158,0,2.1,.389,.41,92)
c0=arch(0,.2,1.075)
bar(arch(0,.05,1.075),c0,.398,'patina',64)
for j in range(30):
 t=tau*j/30
 bar(arch(.33*cos(t),.29,1.075+.232*sin(t)),arch(.385*cos(t),.29,1.075+.271*sin(t)),.022,'gold')
for i in range(-3,4):bar(arch(i*.069,.3,1.01),arch(i*.069,.3,1.15),.018,'gold')
for y in [1.01,1.15]:bar(arch(-.24,.3,y),arch(.24,.3,y),.035,'gold')
for s in [-1,1]:
 box(6.84*s,-84,4.09,2.73,1.2,.19,'basalt')
 box(6.84*s,-84,4.28,2.54,.98,1.14,'frame',0,.74)
 for i in range(6):
  for j in range(20):
   x=s*6.84-.79+j*.081
   if j>14 and i==0:continue
   for k in range(3):box(x+.013*k,-84.48+i*.016,4.48+i*.127,.009,.012,U(.02,.06),'gold')
group('饮水思源 · 海棠池')
y0=399;z0=-4.87
p=[]
for a in np.linspace(0,tau,193)[:-1]:
 r=5.82+.72*cos(4*a)
 p.append((r*cos(a),y0+r*sin(a)))
box(0,y0,-5.32,16.7,17,.45,'pave')
poly(p,z0,.48,'pool')
for h,w in [(.01,.68),(.2,.56),(.58,.68)]:line(p,z0+h,w,.165 if h!=.2 else .38,'porphyry')
for i in range(4):
 a=pi/4+i*pi/2;box(3.73*cos(a),y0+3.73*sin(a),z0,1.17,1.17,.749,'porphyry',a)
for j in range(4):
 a=j*pi/2;x=4.61*cos(a);y=y0+4.61*sin(a)
 cyl(x,y,z0+.48,.252,.12,'metal')
 for k in range(14):
  angle=U(0,tau);rr=U(.23,.81);H=U(1.21,3.63)
  def jet(u):return (x+rr*cos(angle)*u,y+rr*sin(angle)*u,z0+.52+4*u*(1-u)*H)
  for l in range(9):bar(jet(l/10),jet((l+1)/10),.018 if k>2 else .027,'spray',5)
  for l in range(10):bar(jet(U(.78,1)),jet(U(.8,1)),.006,'spray',4)
group('饮水思源 · 花岗岩基座与题字')
for z,w,h,t in [(.46,3.52,.27,1),(.73,3.17,.21,1),(.94,2.25,1.79,1),(2.73,2.25,.31,.49),(3.04,1.13,2.13,1),(5.17,1.15,.23,1.36)]:
 box(0,y0,z0+z,w,w,h,'porphyry',0,t)
for j in range(4):
 a=j*pi/2
 def side(u,d,h):return (u*cos(a)+d*sin(a),399+d*cos(a)-u*sin(a),z0+h)
 def arch(u,d,h):return side(-u,.596+d*.23,h)
 box(*side(0,.57,3.39),.826,.033,1.56,'ivory',-a)
 for x in [-.49,.49]:box(*side(x,.581,3.19),.14,.14,1.12,'patina',-a)
 box(*side(0,.57,3.21),1.12,.12,.19,'patina',-a)
 for k in range(9):box(*side((k-4)*.165,.773,5.36),.084,.116,.24,'gold',-a)
 glyph(cv.imread('ins7.jpg',0),51,139,16,302,0,.56,1.34,4.14,118)
group('饮水思源 · 齿轮与铁砧')
zc=z0+6.44
for i in range(84):
 def pt(t,r):return (r*cos(t),y0,zc+r*sin(t))
 a=tau*i/84
 bar(pt(a,.98),pt(a+tau/84,.98),.064,'patina',10)
 bar(pt(a,.98),pt(a,1.082),.037,'patina',5,.77)
box(0,y0,zc-.83,1.02,.61,.27,'patina',0,.6)
box(0,y0,zc-.56,.59,.54,.42,'patina',0,1.45)
box(0,y0,zc-.14,1.12,.67,.26,'patina')
bar((.54,y0,zc),(.86,y0,zc),.14,'patina',12,.42)
for j in range(6):box(.03,y0,zc+.12+.07*j,.57,.42,.062,'patina')
bar((-.48,y0+.34,zc-.68),(-.2,y0+.34,zc+.52),.047,'patina')
box(0,y0,zc+.51,.14,.32,.32,'patina')
# bronze seated figure, local X is viewer-right, local -Y faces the path
group('盛宣怀 · 黑石座与金铭')
box(0,0,0,4.22,2.62,1.21,'basalt',0,.863)
box(0,0,1.209,3.66,2.27,.066,'basalt')
box(0,0,1.275,1.91,1.66,.14,'basalt')
box(0,0,1.415,1.84,1.51,.079,'patina')
def arch(u,d,h):return (u,-1.313+.148*h-d*.075,h)
src=re.findall(r'原图\]\((.*?)\)',next(Path('videos').glob('新增*md')).read_text(encoding='utf8'))
a=cv.imdecode(np.fromfile(Path('videos')/src[13],np.uint8),1)
a=cv.resize(a,(1350,1012))[231:623,90:1250]
a=cv.warpPerspective(a,cv.getPerspectiveTransform(np.float32([(39,21),(1112,37),(1062,351),(73,325)]),np.float32([(0,0),(1400,0),(1400,520),(0,520)])),(1400,520))
b,g,r=cv.split(a.astype(float))
mask=cv.resize(np.uint8((r-b>17)&(g>99))*255,(2800,1040))
mask=255-cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
glyph(mask,0,2800,0,1040,0,2.83,.973,.65,135)
for x in [-1.45,1.45]:
 bar(arch(x,.125,.147),arch(x,.125,1.15),.01,'metal')
for z in [.146,1.15]:
 bar(arch(-1.45,.125,z),arch(1.45,.125,z),.009,'metal')
for i,key in enumerate(m):
 if key=='cut':m[i]='gold'
group('盛宣怀 · 圈椅与手卷')
for s in [-1,1]:
 for j in [-1,1]:
  bar((s*.5,j*.43,1.49),(s*.49,j*.4,2.32),.061,'blackbronze',10)
 bar((s*.48,.42,2.27),(s*.48,.45,2.98),.066,'blackbronze')
 bar((s*.53,-.49,2.62),(s*.54,.45,2.62),.072,'blackbronze',14)
 bar((s*.53,-.45,2.29),(s*.53,-.45,2.62),.058,'blackbronze')
box(0,.43,2.25,1.02,.12,.74,'blackbronze')
box(0,0,2.23,1.21,.94,.11,'blackbronze')
group('盛宣怀 · 坐像衣褶')
def lathe(profiles,key='cast',fold=0,N=36):
 pts=[];q=[]
 for j,(z,x,y,rx,ry) in enumerate(profiles):
  for i in range(N):
   a=tau*i/N;u=1+fold*(sin(9*a+2*z)+.54*sin(15*a-z))
   pts.append((x+rx*cos(a)*u,y+ry*sin(a)*u,z))
   k=j*N+i;l=j*N+(i+1)%N
   if j:q.append((k-N,l-N,l,k))
 mesh(pts,q+[tuple(range(N-1,-1,-1)),tuple(range(len(pts)-N,len(pts)))],key)
def oval(x,y,z,w,d,h,key='cast'):
 lathe([(z+h*sin(a),x,y,max(.0004,w*cos(a)),max(.0004,d*cos(a))) for a in np.linspace(-pi/2,pi/2,13)],key,0,24)
lathe([(1.74,0,-.52,.52,.25),(1.98,0,-.53,.5,.27),(2.19,0,-.47,.465,.329),(2.35,0,-.29,.441,.44),(2.43,0,-.08,.39,.315),(2.51,0,-.05,.416,.31),(2.58,0,-.04,.37,.285),(2.76,0,-.03,.384,.31),(3.01,0,-.02,.4,.296),(3.16,0,-.011,.46,.24),(3.22,0,0,.31,.212),(3.26,0,0,.168,.15)],fold=.039,N=64)
for s in [-1,1]:
 x=s*.266
 oval(x,-.615,1.56,.135,.238,.081,'blackbronze')
 lathe([(1.57,x,-.545,.121,.131),(1.8,x,-.53,.15,.177),(2.19,x,-.55,.167,.198),(2.36,x,-.5,.19,.236),(2.412,x,-.41,.181,.213)],fold=.052)
 lathe([(2.29,s*.718,-.214,.066,.13),(2.4,s*.679,-.21,.121,.201),(2.63,s*.626,-.187,.19,.245),(2.79,s*.579,-.133,.209,.236),(2.845,s*.536,-.1,.196,.25),(2.894,s*.518,-.07,.211,.246),(3.037,s*.451,-.04,.167,.211),(3.157,s*.371,-.031,.117,.169),(3.187,s*.33,-.021,.073,.069)],fold=.048)
 bar((s*.58,-.18,2.81),(s*.544,-.439,2.718),.157,'cast',16,.82)
 oval(s*.531,-.456,2.695,.106,.141,.084)
 for j in range(4):
  xx=s*(.451+j*.048)
  bar((xx,-.508,2.701),(xx,-.626+.011*abs(j-1),2.627),.024,'cast',10,.85)
 bar((s*.38,-.504,2.702),(s*.464,-.553,2.682),.035,'cast')
for j in range(4):
 z=2.555+.172*j;y=-.357 if j<3 else -.301
 bar((-.081,y,z),(.081,y,z),.014,'blackbronze');oval(0,y-.01,z,.017,.014,.016)
for j in range(6):bar((-.52,-.635,2.444+j*.007),(-.118,-.598,2.527+j*.007),.011,'cast')
box(-.32,-.55,2.466,.43,.288,.041,'cast',.13)
for s in [-1,1]:
 bar((-.31,-.586,2.533),(-.312+s*.201,-.587,2.56),.02,'cast')
 for j in range(6):
  bar((-.54,-.616,2.556+j*.004),(-.73,-.588,2.686+j*.004),.012,'cast')
 bar((-.6,-.442,2.548),(-.73,-.445,2.703),.015,'cast')
bar((0,-.319,3.12),(0,-.387,2.46),.009,'blackbronze')
for i in range(4):cyl(0,-.065,3.183+.025*i,.176,.021,'cast',28)
group('盛宣怀 · 头面')
cyl(0,0,3.186,.157,.136,'blackbronze',32)
lathe([(3.23,0,-.033,.122,.124),(3.288,0,-.087,.123,.144),(3.335,0,-.063,.155,.174),(3.414,0,-.031,.193,.186),(3.484,0,-.037,.196,.189),(3.564,0,-.02,.18,.196),(3.631,0,-.01,.169,.17),(3.683,0,0,.126,.148),(3.71,0,0,.062,.08),(3.716,0,0,.005,.008)])
for s in [-1,1]:
 oval(.19*s,-.025,3.464,.036,.048,.079)
 oval(.194*s,-.057,3.472,.023,.023,.045,'blackbronze')
 oval(.099*s,-.185,3.441,.069,.031,.059)
 oval(.077*s,-.203,3.509,.05,.018,.018,'blackbronze')
 oval(.077*s,-.214,3.51,.038,.012,.009)
 bar((s*.018,-.223,3.552),(s*.137,-.171,3.529),.019,'blackbronze',10,.5)
 bar((0,-.244,3.393),(s*.093,-.217,3.369),.017,'blackbronze',10,.42)
bar((0,-.213,3.559),(0,-.246,3.441),.018,'cast',14,1.94)
oval(0,-.24,3.434,.047,.041,.026)
oval(0,-.233,3.367,.057,.012,.012,'blackbronze')
for i in range(17):
 x=(i-8)*.0082;bar((x,-.221,3.325),(x*.63,-.195,3.21+abs(x)),.009,'blackbronze',6,.17)
for k,(V,F,M) in data.items():
 if k.startswith('sheng-xuanhuai'):
  for i,(x,y,z) in enumerate(V):V[i]=(31-y,-239+x,z+3.945)
group('盛宣怀 · 林下甬道')
box(39,-239,3.76,38,12,.174,'pave')
for s in [-1,1]:
 y=-239+4.36*s
 box(40,y,3.935,33,3.6,.04,'grass')
 for x in range(25,57):
  cyl(x,y-s*1.73,3.937,.023,.46,'shade',6)
 for z in [4.08,4.32]:box(40,y-s*1.73,z,32,.031,.041,'shade')
exec(open('wen.py',encoding='utf8').read())
print(len(data),sum(len(d[1]) for d in data.values()))
pickle.dump(dict(data),open('improvements.bin','wb'))

