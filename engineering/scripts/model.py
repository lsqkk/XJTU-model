from geo import *
from math import *
import random as R,pickle,mapbox_earcut as ear,cv2 as cv
from collections import defaultdict
R.seed(223)
U=R.uniform
C=R.choice
data=defaultdict(lambda:[[],[],[]])
pal=dict(shadeglass='253031',tile='c6bdb6',cap='efede4',roof='817d75',metal='989898',glass='4b7076',win='344448',lit='707572',ink='19222a',soil='778934',grass='58733a',lawn='485f34',road='777878',pave='c4beb1',stone='ad9985',brick='a4523b',gold='bf8639',water='43797a',red='8d3932',bark='6e5845',white='eeeae1',beige='b6a08e',grey='a8a5a0',blue='507285',shade='47532a')
def group(s):
 global v,f,m
 v,f,m=data[s]
def mesh(p,q,col):
 n=len(v);v.extend(p);f.extend(tuple(n+i for i in b) for b in q);m.extend([col]*len(q))
faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,col,a=0,top=1):
 co,si=cos(a),sin(a)
 mesh([(x+(i*co*w-j*si*d)*k/2,y+(j*co*d+i*si*w)*k/2,Z) for Z,k in [(z,1),(z+h,top)] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],faces,col)
def strip(A,B,z,w,h,col):
 x,y=A;X,Y=B;box((x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y),w,h,col,atan2(Y-y,X-x))
def line(p,z,w,h,col,loop=True):
 for i in range(0 if loop else 1,len(p)):strip(p[i-1],p[i],z,w,h,col)
def poly(p,z,h,col):
 a=np.array(p,float)
 if np.linalg.norm(a[0]-a[-1])<.001:a=a[:-1]
 if len(a)<3:return
 if np.cross(a,np.roll(a,-1,0)).sum()<0:a=a[::-1]
 n=len(a);q=ear.triangulate_float64(a,np.array([n],np.uint32)).reshape(-1,3).astype(int).tolist()
 mesh([(x,y,Z) for Z in [z,z+h] for x,y in a],[tuple(reversed(t)) for t in q]+[tuple(i+n for i in t) for t in q]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],col)
def circ(x,y,r,n=32,ry=None):return [(x+r*cos(2*pi*i/n),y+(ry or r)*sin(2*pi*i/n)) for i in range(n)]
def cyl(x,y,z,r,h,col,n=16):poly(circ(x,y,r,n),z,h,col)
def bar(a,b,r,col,N=6,tip=1):
 x,y,z=a;i,j,k=b;u=i-x;t=j-y;s=k-z;l=hypot(u,t,s);A=atan2(t,u)
 if l<1e-5:return
 co,si=cos(A),sin(A)
 mesh([(X+Rr*(-si*cos(g)-co*s/l*sin(g)),Y+Rr*(co*cos(g)-si*s/l*sin(g)),Z+Rr*hypot(u,t)/l*sin(g)) for (X,Y,Z),Rr in [(a,r),(b,r*tip)] for g in [2*pi*e/N for e in range(N)]],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,N*2))],col)
def wall(x,y,z,w,d,h,col='tile',roof='roof'):
 box(x,y,z,w,d,h,col);box(x,y,z+h-.01,w-.26,d-.26,.09,roof)
 line([(x+i*w/2,y+j*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],z+h,.18,.76,col)
def window(x,y,z,w,h,s=-1):
 box(x,y+.025*s,z,w,.08,h,C(['win','win','lit','win']))
 for k in [-1,1]:box(x+k*(w*.5+.035),y+s*.085,z,.083,.2,h,'tile')
 box(x,y+s*.11,z+h,w+.13,.25,.095,'tile')
 box(x,y+s*.094,z+h-.15,w,.084,.13,'shadeglass')
 box(x,y+.1*s,z-.07,w+.18,.24,.1,'cap')
 box(x,y+.08*s,z+h*.7,w,.07,.052,'metal')
 box(x,y+.08*s,z,.05,.07,h,'metal')
def curtain(x,y,z,w,h,n,k,s=-1):
 box(x,y+s*.14,z,w,.26,h,'glass')
 for i in range(n+1):box(x+w*(i/n-.5),y+s*.31,z,.065,.12,h,'metal')
 for i in range(k+1):box(x,y+s*.31,z+i*h/k,w,.12,.065,'metal')
H=3.72
group('01 钱学森图书馆 / 中央书库与幕墙')
wall(0,1,0,16,16,12*H+.08)
for s in [-1,1]:
 curtain(3.78*s,-7,9,5.25,34.8,5,18)
 for j in range(12):
  window(7.2*s,-7,j*H+1,1.3,1.86)
  if j>2:box(3.78*s,-7.29,j*H-.34,5.2,.04,.55,'blue')
for j in range(12):window(0,-7,j*H+1,2.12,1.86)
box(0,-7.25,43.6,16,.7,1.85,'tile')
for s in [-1,1]:
 for i in range(4):
  n=12-i*3;x=s*(11.75+6.4*i);y=-7-5.6*i;h=n*H;w=7.6 if i==0 else 10.7
  group('02 退台书库 / '+'东西'[s<0]+str(i+1))
  wall(x,y+7.4,0,w,14.8,h)
  if i<3:box(x-s*w*.36,y+15,0,4,7,h-.12,'tile')
  if i<3:
   X=x+s*(w/2-.15)
   wall(X-s*1.9,y+14,0,4,6,h-.12)
   for j in range(n):
    for k in range(6 if i==0 else 8):
     xx=x+(k-(2.5 if i==0 else 3.5))*1.22
     window(xx,y,j*H+1,.87,1.85)
   for k in range(1,6 if i==0 else 8):
    xx=x+(k-(3 if i==0 else 4))*1.22
    box(xx,y-.14,1,.16,.29,h-1.85,'tile')
   group('03 室外疏散楼梯')
   for j in range(n-3,n):
    z=H*j;X=x+s*(w/2+1)
    for a in [4,11]:
     box(X,y+a,z-.18,2.35,1.8,.24,'grey')
     box(X+s*1.12,y+a,z,.15,1.8,1.08,'tile')
     box(X-s*1.14,y+a,z,.1,1.12,2.18,'red')
    for k in range(22):box(X,y+4.85+k*.245,z+k*H/22-.24,2.25,.26,.28,'pave')
    for b in [-1,1]:
     xx=X+b*1.1
     mesh([(xx,y+Y,z+Z) for Y,Z in [(4.7,-.3),(10.2,H-.3),(10.2,H+1),(4.7,1)]],[(0,1,2,3)],'tile')
     bar((xx,y+4.7,z+1.16),(xx,y+10.2,z+H+1.16),.044,'metal')
  else:
   for k in range(5):box(x+s*w/2,y+4+k*.86,2,.25,.66,6,'win')
  if i>=2:
   for k in range(4):
    X=x+s*2.9;Y=y+2+k*1.3
    box(X,Y,h+.05,1.5,1.15,1.1,'cap');cyl(X,Y,h+1.16,.47,.06,'ink')
    for l in range(6):box(X,Y-.33+.13*l,h+1.22,.85,.04,.03,'metal')
 group('04 东西阅览翼 / 种植屋面')
 p=[(s*x,y) for x,y in [(0,17),(14,17),(23,7),(27,5),(58,5),(38,26),(0,26)]]
 poly(p,0,12,'tile');poly(p,12,.085,'soil');line(p,12,.19,.7,'cap')
 for j in range(3):
  for k in range(18):window(s*(27+k*1.42),5,1.4+j*H,1.04,2)
 for k in range(19):box(s*(26.35+k*1.42),4.83,.2,.19,.36,11.25,'tile')
group('05 后勤屋面与冷却机组')
poly([(-12,8),(12,8),(12,27),(4,36),(-4,36),(-12,27)],0,12.3,'grey')
for s in [-1,1]:
 for j in range(2):
  for k in range(9):
   x=s*(2+1.13*k);y=17+3*j;box(x,y,12.3,.99,2.2,1.5,'metal')
   for b in [-.55,.55]:cyl(x,y+b,13.8,.42,.1,'ink')
wall(0,28,12.3,6,8,3,'beige')
group('06 塔冠 / 四面钟')
box(0,1,44.65,17,10,4,'tile');curtain(0,-4,44.65,5,3,4,2)
box(0,1,48.65,23,13,5.8,'tile',top=.86)
box(0,1,54.46,19.6,11.1,.08,'roof')
for s in [-1,1]:
 for i in [5,6.6,8.2]:
  mesh([(s*i+a,-5.5+.15*(z-48.65)-.04,z) for a,z in [(-.44,50.6),(.44,50.6),(.44,52.2),(-.44,52.2)]],[(0,1,2,3)],'win')
box(0,-5.28,48.6,3.4,1.4,5.85,'tile',top=.5);window(0,-5.82,51,.83,1.35)
box(0,1,54.48,6.8,6.8,3.15,'cap',top=.68)
box(0,1,57.63,4.66,4.66,4.66,'white')
box(0,1,62.28,4.8,4.8,.13,'metal')
for t in range(4):
 a=t*pi/2
 def clock(u,v,d=2.35):return (u*cos(a)+d*sin(a),1+u*sin(a)-d*cos(a),59.96+v)
 for k in range(12):
  b=k*pi/6;bar(clock(1.38*sin(b),1.38*cos(b)),clock(1.99*sin(b),1.99*cos(b)),.105,'ink',8)
 for b,l in [(-.59,1.7),(-1.55,1.3)]:bar(clock(0,0,2.42),clock(l*sin(b),l*cos(b),2.42),.117,'ink')
 bar(clock(0,0),clock(0,0,2.56),.22,'ink',12)
group('07 门厅 / 入口玻璃肋与雨篷')
p=[(-13,-38),(13,-38),(13,-26),(2,-15),(2,-7),(-2,-7),(-2,-15),(-13,-26)]
poly(p,11.99,2.01,'tile');poly(p,14,.12,'soil');line(p,14,.22,.48,'cap')


for s in [-1,1]:
 p=[(s*x,y) for x,y in [(12,-40),(18,-35),(20,-35),(20,-36.5),(24,-36.5),(24,-29),(21,-26),(15,-26),(12,-23)]]
 poly(p,0,11.3,'tile');poly(p,11.3,.08,'soil');line(p,11.3,.19,.44,'cap')
 curtain(22*s,-36.5,.35,1.27,10,1,8)
 for j in range(3):window(19*s,-35,1+j*H,1.65,1.7)
 for x in []:box(x*s,-38.53,.1,.085,.58,12.6,'metal')
box(0,-40,4,16,4,.5,'pave');box(0,-44,4,5,4,.5,'pave')


group('08 环形天桥 / 栏杆')
for i in range(112):
 a=i*pi/56
 def pt(r,a=a):return (r*cos(a),-52+r*sin(a))
 mesh([(*pt(r,b),z) for z in [3.94,4.49] for r,b in [(4,a),(7.94,a),(7.94,a+pi/56),(4,a+pi/56)]],[faces[i] for i in [0,1,3,5]],'pave')
 for r in [4.15,7.82]:
  if r>7 and abs(cos(a))<.35:continue
  x,y=pt(r);box(x,y,4.5,.055,.055,1,'metal')
  for z in [4.65,5.1,5.5]:strip((x,y),pt(r,a+pi/56),z,.05,.053,'metal')
 if i%14==0:cyl(*pt(6),.1,.29,3.9,'grey')
box(0,-62,4,6,7,.52,'pave')
for z,w,h,col in [(4.5,1.4,.25,'stone'),(4.75,1,1,'red'),(5.75,.75,.88,'ink'),(6.63,.42,.48,'ink')]:box(0,-44,z,w,w,h,col)

group('09 北馆 / 回廊')
wall(0,94,0,110,15,16.5)
for s in [-1,1]:
 wall(54*s,78,0,13,43,16.57)
 wall(54*s,50,0,12,14,5)
 for j in range(4):
  for k in range(5):window(s*(50+k*1.85),56.5,1.4+j*3.9,1.18,2.3)
for j in range(4):
 for k in range(-24,25):
  x=k*1.88
  window(x,86.5,1+j*3.96,1.31,2.55)
  if abs(x)>12:window(x,101.5,1+j*3.96,1.31,2.55,1)
curtain(0,101.5,.2,22,15.8,15,8,1)
for i in range(-4,5):box(i*2.75,102,0,.44,1,16.5,'tile')
box(0,102,16,96,1.6,.45,'grey')

wall(0,47,0,33,12,10,'beige')
for i in range(-8,9):
 for j in range(3):window(i*1.8,53,1+j*3.1,.96,1.85,1)
box(0,38,0,7,7,9,'beige')
group('10 四大发明广场 / 铺装与雕塑')
box(0,-100,-.4,139,50,.57,'pave')

for i in range(-8,9):box(i*8,-100,.18,.14,49,.022,'grey')
for i in range(7):box(0,-123+8*i,.18,138,.15,.02,'grey')
for s in [-1,1]:
 for i in range(4):
  for j in range(6):
   x=s*(33+i*8);y=-77-8*j
   if i==2 and j in [1,4]:
    box(x,y,.2,6,6,.63,'grey')
    for k in range(5):box(x,y,.85+k*.58,4-k*.38,1.88,.64,C(['red','stone','ink']),k*.42)
   else:box(x,y,.2,4.85,4.85,.03,'grass')
for j in range(6):line([(-4,-79-8*j),(4,-79-8*j),(4,-84-8*j),(-4,-84-8*j)],.21,.31,.03,'stone')
group('11 车道与停车场')
for s in [-1,1]:
 line([(s*x,y) for x,y in [(3,-56),(30,-56),(42,-46),(43,-23),(59,-9),(59,18)]],.08,5,.04,'grey',False)
 strip((s*28,-64),(s*71,-21),.08,10,.05,'road')
 box(62*s,-10,.08,15,41,.055,'road')
 for j in range(15):
  x,y=(s*(31+j*2.31),-65+j*2.31) if s<0 else (64,-30+j*2.7)
  a=pi/4 if s<0 else pi/2
  box(x+1.23*cos(a),y+1.23*sin(a),.145,.075,5,.02,'white',a)
  if R.random()<.24:continue
  col=C(['white','white','ink','grey','blue'])
  box(x,y,.37,1.87,4.47,.72,col,a,.97);box(x,y,1.09,1.79,3.42,.64,'win',a,.71);box(x,y,1.73,1.31,2.39,.08,col,a)
  for b in [-1,1]:
   for d in [-1,1]:cyl(x+b*.74*cos(a)-d*1.4*sin(a),y+b*.74*sin(a)+d*1.4*cos(a),.16,.25,.38,'ink',8)
group('12 学森路 / 行人')
for i in range(0):
 x,y,z=U(-30,30),U(-121,-78),.23
 if i<12:x,y,z=C([-1,1])*U(5,6),U(-54,-50),4.5
 if 12<=i<20:x,y,z=U(-6,6),U(-41,-39),4.5
 for s in [-1,1]:bar((x+.11*s,y+s*.13,z),(x+.075*s,y,z+.85),.088,'ink')
 shirt=C(['ink','white','red','blue','beige'])
 bar((x,y,z+.76),(x,y,z+1.42),.166,shirt,8,1.2)
 for side in [-1,1]:
  bar((x+.18*side,y,z+1.36),(x+.25*side,y-side*.1,z+1.02),.067,shirt)
  bar((x+.25*side,y-side*.1,z+1.02),(x+.21*side,y+.11-side*.1,z+.81),.056,'stone')
 cyl(x,y,z+1.42,.133,.27,'bark',8);cyl(x,y,z+1.6,.14,.12,'ink',8)
group('13 腾飞塔与喷水池')
box(0,195,.04,41,71,.35,'stone');box(0,195,.39,39,69,.03,'water')
box(0,195,.43,4,75,.22,'pave')
for i in range(4):box(0,198,.65+i*.33,13-i*1.75,13-i*1.75,.34,'red',pi/4)
box(0,198,1.95,4,4,24,'stone',pi/4,.24)
for s in [-1,1]:
 bar((s*.14,198,24),(s*2.1,198,28),.52,'metal',5,.06)
box(0,198,26,.31,.32,3,'metal')
group('14 文治路 / 主楼')
wall(0,-239,0,36,33,88,'beige')
for s in [-1,1]:
 for b in [-1,1]:
  box(15*b,-239+s*16.8,0,5,2.3,91,'tile')
  box(s*18,-239+b*13.5,0,2.4,5,91,'tile')
 curtain(0,-239+s*16.5,5,23,68,12,36,s)
 box(0,-239+s*16.65,75,21,1,10,'ink')
 for j in range(21):
  box(s*18.1,-239,j*3.94+1,.32,21,2.72,'win')
  for k in range(-3,4):box(s*18.4,-239+k*3,j*3.94,.7,.45,4,'tile')
for i in range(-3,4):box(i*4,-239,88,2,29,2,'metal')
box(0,-167,.02,116,68,.12,'pave')
group('15 东南田径场与球场')
for x,y,w,d in [(220,-42,57,91),(144,-460,57,81)]:
 def stadium(r):return [(x+r*cos(a),y+s*(d-w)+r*sin(a)) for s in [1,-1] for a in [pi*k/48+(0 if s==1 else pi) for k in range(49)]]
 poly(stadium(w),0,.17,'red');poly(stadium(w-12),.17,.03,'grass')
 for i in range(9):line(stadium(w-i*1.3),.18,.1,.035,'white')
 line([(x+s*32,y+b*49) for s,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],.2,.13,.025,'white');line(circ(x,y,9),.2,.13,.025,'white')
 strip((x-32,y),(x+32,y),.2,.12,.025,'white')
for x in [-326,-305,-284]:
 for y in [-300,-337,-374,-411]:
  box(x,y,0,19,35,.2,'blue');box(x,y,.21,14,28,.02,'red');line(circ(x,y,2),.23,.1,.02,'white')
group('16 校园地面')
box(0,0,-1.2,6500,6600,1.17,'lawn')
occ=np.zeros((2100,1800),np.uint8)
def pix(a):return np.round(a+[900,800]).astype(np.int32)
def local(a):return a+[2.4,-260]
for e,(a,t) in zip(__import__('geo').r.findall('way'),ways):
 p=local(a);x,y=p.mean(0);name=t.get('name','')
 if len(p)<2 or abs(x)>890 or abs(y)>1290:continue
 if 'building'in t:
  if abs(x)<105 and 482<y<540:continue
  if abs(x)<66 and 426<y<449:continue
  if -143<x<-70 and -126<y<-57:continue
  cv.fillPoly(occ,[pix(p)],255)
  if name in ['钱学森图书馆','主楼E座'] or len(p)<4:continue
  inside=abs(x)<391 and -612<y<448
  group('17 校园建筑 / '+(name or '附楼') if inside else '18 西安 / 城市远景')
  h=float(t.get('building:levels','0').split(';')[0] or 0)*3.55 if t.get('building:levels','0').isdigit() else 0
  h=h or (C([15,18,21]) if inside else C([16,24,32,47,60]))
  if p[:,0].ptp()<10 or p[:,1].ptp()<9:h=5
  if y>458 and abs(x)<400:h=8
  if '主楼'in name:h=24
  if '中心'in name and '楼'in name:h=15
  col=C(['beige','grey','tile','stone'])
  roof='brick' if inside and (y>265 or y<-265) else 'roof'
  poly(p,0,h,col);poly(p,h,.38,roof)
  if inside:
   line(p,h,.27,.52,col)
   if roof=='brick' and len(p)==5:
    for j in range(1,8):poly(p*.0+p.mean(0)+(p-p.mean(0))*[1-j*.034,1-j*.12],h+.39*j,.42,'brick')
   if h>9:box(x,y,h+.4,6,4,1.6,'grey')
  for A,B in zip(p,p[1:]):
   L=np.linalg.norm(B-A)
   if L<3:continue
   if inside:
    n=max(1,int(L/2.85))
    for k in range(n):
     X,Y=A+(B-A)*(k+.5)/n
     for j in range(int(h/3.55)):box(X,Y,1+j*3.55,1.7,.21,1.96,C(['lit','win','win']),atan2(*(B-A)[::-1]))
   elif L>9 and hypot(x,y)<850:
    for j in range(1,int(h/4)):strip(A*.94+B*.06,B*.94+A*.06,j*4,.19,1.7,'lit')
 if 'highway'in t:
  if -144<x<70 and -122<y<100:continue
  group('19 兴庆 / 道路')
  w=dict(primary=14,secondary=11,tertiary=8,footway=2.5,path=2,steps=3).get(t['highway'],5.4)
  line(p,.001,w,.03+w*.001,'pave' if w<4 else 'road',False)
  cv.polylines(occ,[pix(p)],False,255,int(w+2))
  if w>=8:line(p,.058,.18,.025,'white',False)
 if e.get('id') in ['142432437','482218970','1256857017','1256857045','1273989307','1273989306','1273989305','1273989312']:
  group('20 兴庆宫 / 兴庆湖')
  lake=e.get('id')=='142432437'
  poly(p,0,.079 if lake else .35,'water' if lake else 'grass')
  cv.fillPoly(occ,[pix(p)],255 if lake else 0)
for i in range(190):
 group('18 西安 / 城市远景')
 x=U(-1600,1600);y=C([-1,1])*U(970,1800)
 if y>0 and abs(x)<440 and y<1320:continue
 h=U(40,115);box(x,y,0,35,27,h,C(['grey','beige','tile']))
 for j in range(int(h/4)):box(x,y,j*4,35.3,27.3,1.76,'lit')
print('buildings',len(data),sum(len(g[1]) for g in data.values()))

trees=[]
for j,c in enumerate(['354521','526129','77842e','9b9d42','3c5730','475740','81934c','a3ad61','4a342c','733b34','965537','b57838','c29341','dcaa55','f4c86b','426028','709034','acc354']):
 pal['leaf'+str(j)]=c
def crown(x,y,z,r,h,n,key):
 # lobed ellipsoids with irregular outer leaf sprays
 p=[]
 for b in range(4):
  phi=pi*(b+.5)/4
  for i in range(n):
   a=(i+b*.41)*2*pi/n;Rr=U(.78,1.24)*r*sin(phi)
   p.append((x+cos(a)*Rr,y+sin(a)*Rr,z-h*cos(phi)*U(.84,1.13)))
 q=[]
 for i in range(3*n):
  k=i-i%n+(i+1)%n;q.extend([(i,k,k+n),(i,k+n,i+n)])
 mesh(p,q+[tuple(range(n-1,-1,-1)),tuple(range(3*n,4*n))],'leaf'+str(key))
for kind,base in enumerate([0,4,8,10,15]):
 for lod in range(3):
  group('tree%d%d'%(kind,lod))
  bar((0,0,0),(.02,0,.43),.024,'bark',8,.65)
  for i in range([17,10,5][lod]):
   a=i*2.399;rr=U(.12,.32);X,Y=rr*cos(a),rr*sin(a);Z=U(.53,.74)+(.29-rr)*.9
   P=(X,Y,Z);A=(.04*cos(a),.04*sin(a),U(.29,.47))
   bar((.01,0,.31),A,.013,'bark',5,.73);bar(A,P,.012,'bark',5,.24)
   if lod==2:crown(X,Y,Z,.197,.23,5,base+R.randrange(2))
   for j in range([27,15,5][lod]):
    b=U(0,tau);g=U(-1,1);x=X+.16*cos(b)*sqrt(1-g*g);y=Y+.16*sin(b)*sqrt(1-g*g);z=Z+g*.194
    crown(x,y,z,.052+lod*.014,.061+lod*.014,4,base+R.randrange(2))
    if lod<2:
     for k in range([51,17][lod]):
      B=U(0,tau);u=x+U(-.08,.08);t=y+U(-.08,.08);w=z+U(-.095,.095);d=U(.009,.026)+lod*.009
      mesh([(u+d*cos(B+l*2.094),t+d*sin(B+l*2.094),w+U(-d,d)) for l in range(3)],[(0,1,2)],'leaf'+str(base+R.randrange(3)))
def tree(x,y,h,kind=None,lod=None):
 if lod==None:lod=0 if hypot(x,y)<85 else (1 if hypot(x,y)<255 else 2)
 if kind==None:kind=C([0,0,1,1,4])
 trees.append(('tree%d%d'%(kind,lod),float(x),float(y),float(h),U(0,tau),U(.72,1.07)))
for s in [-1,1]:
 for i in range(24):
  a=i*.068
  tree(s*(6+31*sin(a)),-40-12*cos(a)+U(-2,2),U(7,13),C([0,1,4]))
 for j in range(52):
  x,y=U(34,53),U(-32,3)
  if x<40 or y>-6:tree(s*x,y,U(6,14),C([0,1,2,4]))
 for j in range(45):tree(s*U(20,46),U(29,82),U(6,14))
 for j in range(20):tree(s*U(2,18),U(55,79),U(5,13))
 for x in range(29,50,2):tree(x*s,2.65,U(1.8,2.8),4,1)
 for j in range(19):tree(s*U(23,28),U(157,230),U(11,17),4)
 for j in range(97):
  y=-578+10.4*j
  for x in [144,157]:tree(s*x+U(-1,1),y,U(13,21),C([0,1,4]))
for y in [-136,-123,123,136,256,369,436]:
 for x in range(-382,388,9):
  if abs(x)<17:continue
  tree(x+U(-2,2),y+U(-1.4,1.4),U(14,22),C([0,1,4]))
for j in range(22200):
 x,y=U(-408,405),U(-595,1150)
 if -149<x<-69 and -128<y<-55:continue
 if occ[int(y+800),int(x+900)] or (abs(x)<75 and -150<y<140) or (abs(x)<30 and 140<y<250) or (abs(x)<71 and y<-140) or (abs(x-220)<60 and -141<y<57) or (abs(x-144)<62 and -551<y<-367):continue
 if y<450 and abs(x)>150 and R.random()<.6:continue
 if y>450 and abs(x)<15 and y<650:continue
 tree(x,y,U(5,18))
group('21 屋顶景天 / 草簇')
for j in range(13700):
 x=U(-52,52);y=U(-38,26);a=abs(x)
 if (a<12.7 and y<min(-16,-14-a) and y>-37.8):z=14.12
 elif 27<a<52 and 5.2<y<min(25,61-a*1.06):z=12.09
 else:continue
 h=U(.06,.28)
 for angle in [0,1.7]:
  dx=.13*cos(angle);dy=.13*sin(angle)
  mesh([(x-dx,y-dy,z),(x+dx,y+dy,z),(x+U(-.08,.08),y+U(-.08,.08),z+h)],[(0,1,2)],C(['leaf3','leaf7','soil','grass','leaf17']))
exec(open('detail.py',encoding='utf8').read())
exec(open('terrain.py',encoding='utf8').read())
exec(open('gate.py',encoding='utf8').read())
exec(open('library.py',encoding='utf8').read())
print('trees',len(trees))
with open('campus.bin','wb') as file:pickle.dump((dict(data),pal,trees),file,protocol=5)

