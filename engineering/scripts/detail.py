group('22 教三楼 / 规划效果 · 依据校方模型照片')
box(-106,-91,0,77,71,.31,'pave')
box(-108,-91,.31,60,57,20,'glass')
box(-110,-91,20,58,57,.8,'cap')
for s in [-1,1]:
 for j in range(4):
  box(-107,-91+s*28.8,5+j*4,59,.65,.41,'grey')
 for i in range(38):
  x=-137+i*1.59
  box(x,-91+s*29,5.3,.36,U(.6,1.85),15.65,'cap')
 for j in range(6):box(-106,-91+s*(17+j),.3,69-j*1.3,1,.3+j*.26,'tile')
 box(-108,-91+s*23,20.8,57,7,1.45,'tile')
 for i in range(10):box(-134+i*5.7,-91+s*23,22.25,.12,6.9,.54,'metal')
for j in range(32):box(-138.5,-119+j*1.78,5,.8,.96,16,'tile')
for i in range(30):box(-77.6,-119+1.92*i,.31,.16,.09,19.6,'cap')
for i in range(5):box(-77.5,-91,1.6+i*3.95,.26,57,.14,'cap')
def fold(y1,y2,y3,y4,x1,x2,z):
 p=[(x1,y1,z),(x2,y2,z),(x2,y4,21.5),(x1,y3,21.5)]
 mesh(p+[(x-5,y,h) for x,y,h in p],[(0,1,2,3),(7,6,5,4),(1,5,6,2),(0,3,7,4),(0,4,5,1),(3,2,6,7)],'cap')
 for j in range(1,22):
  k=j/22;x=x1+(x2-x1)*k
  bar((x+.02,y1+(y2-y1)*k,z),(x+.02,y3+(y4-y3)*k,21.5),.039,'grey',4)
for par in [(-121,-114,-122,-113,-72,-75,1),(-112,-101,-112,-94,-74,-71,.4),(-86,-80,-94,-80,-73,-71,1),(-79,-72,-79,-74,-72,-74,5),(-70,-61,-72,-60,-74,-70,5)]:fold(*par)
box(-74,-93,5,9,15,.32,'cap')
for k in range(-4,5):bar((-76,-94,21),(-76,-94+1.81*k,5),.076,'metal')
for j in range(6):box(-73+j*.67,-93,.28,.68,16,1.23-j*.2,'tile')
for i in range(5):
 box(-110+i*4.5,-91,20.8,3.98,23,2,'lit')
 box(-110+i*4.5,-91,22.8,4.5,23.7,.38,'cap')
for s in [-1,1]:
 for j in range(9):tree(-139+j*7,-91+34*s,U(5,8),0,1)
for y in [-111,-102,-84,-70]:tree(-66,y,7,0,1)
group('23 中轴景观 / 路灯与梧桐')
for s in [-1,1]:
 for y in range(-118,233,14):
  x=s*(26 if y>122 else 62)
  cyl(x,y,.2,.095,4.36,'ink',8);cyl(x,y,.2,.17,.84,'ink',8)
  box(x,y,4.55,.24,.24,.46,'white',top=3);box(x,y,5,.87,.87,.18,'ink',top=.3)
 for y in range(161,232,6):
  x=s*23
  for j in range(0):
   a=U(0,tau);rr=U(2.4,4.5)
   bar((x+rr*cos(a),y+rr*sin(a),U(8,10)),(x+rr*1.22*cos(a),y+rr*1.22*sin(a),U(1.4,5.4)),.135,C(['leaf15','leaf16','leaf17']),3,.13)
 for j in range(7):
  x=s*(19+j*4);y=147
  box(x,y,.02,1.3,1.3,3.1,'brick',.12)
  box(x,y-.7,.36,.65,.06,2.54,'gold')
 for j in range(19):
  tree(s*U(48,69),U(22,52),U(5,14))
 for j in range(26):
  X=s*U(12,31);Y=U(-49,-40)
  tree(X,Y,U(1,3),4,1)
group('24 入口柱廊 / 阴影缝与连廊')
for s in [-1,1]:
 for x in [4,7]:
  cyl(s*x,-41,0,.24,4,'grey')
 for y in [-63,-48]:cyl(2*s,y,.04,.27,4,'grey')
 for i in range(3):
  x=s*(11.75+6.4*i);y=-7-5.6*i;n=12-i*3
  for j in range(n-3,n):
   box(x+s*(3.8 if i==0 else 5.35),y+8,j*H+.2,.13,7.9,2.46,'win')
  for k in range(2):
   box(x-s*2.2,y+2+k*4,n*H+.1,.17,4,.11,'metal')
 for j in range(12):box(s*3.78,-7.285,j*H+1.44,5.25,.025,.09,'lit')
 for i in range(3):
  for j in range(12):
   box(s*(2.42+i*1.28),-7.27,9.16+j*2.84,1.16,.029,2.72,C(['glass','glass','blue','lit']))
 for i in range(9):
  x=s*(19+i*3.4);y=7.4
  box(x,y,12.1,1.21,.42,.16,'grass')
group('25 绿化带和铺地收边')
for s in [-1,1]:
 line([(s*x,y) for x,y in [(3,-59),(31,-59),(45,-47),(46,-22),(61,-9)]],.13,.22,.18,'pave',False)
 for j in range(11):
  box(s*(9+j*2),-60,.15,2,1.2,1,'shade')
 for j in range(36):
  tree(s*U(8,32),U(-53,-48),U(2,4.6),C([0,1,4]),1)
 for j in range(18):
  x=s*(32+j*2.2);y=-61+j*2.2
  tree(x,y,U(2,5),4,1)
# lift the crossing pavements to avoid coincident faces
for name,(V,F,M) in data.items():
 if name.startswith(('11 ','19 ')):
  for i,(x,y,z) in enumerate(V):V[i]=(x,y,z+(i//8%71)*.00029)
 if name.startswith(('07 ','08 ')):
  for i,(x,y,z) in enumerate(V):V[i]=(x,y+(max(0,-y-38)*.115),z)

group('26 书库连廊与入口细部')
for s in [-1,1]:
 box(7*s,-14,0,10,15,11.12,'tile')
 box(13*s,-20,0,8,11,10.9,'tile')
 box(21*s,-20,0,9,7,10.5,'grey')
 for j in range(3):
  for k in range(6):window(s*(7+k*1.4),-21.5,1.1+j*3.6,.96,1.96)
 for i in range(3):
  x=s*(11.75+6.4*i);y=-7-5.6*i;n=12-i*3
  for j in range(n-3,n):
   for k in range(8):box(x+s*(3.91 if i==0 else 5.46),y+4.5+k,j*H+.2,.11,.066,2.5,'metal')
   box(x+s*(3.91 if i==0 else 5.46),y+8,j*H+1.98,.11,7.8,.08,'metal')
   for k in [4,11]:
    box(x+s*(3.94 if i==0 else 5.49),y+k,j*H+.2,.12,1.12,2.26,'red')
 for j in range(3):
  for i in []:
   box(s*(6.1+1.38*i),-38.279,j*3.87+.1,1.34,.031,3.76,C(['win','glass','lit']))
 for j in []:box(s*(1.1+j*.55),-39.02,4.51,.07,.07,2.72,'metal')
 for i in range(5):
  x=s*(1.3+i*1.11)
  box(x,4,54.58,.52,1.45,.33,'metal')
 for i in range(13):box(0,-5.55,54.52+i*.083,.044,.044,.08,'metal')
for i in range(4):
 for s in [-1,1]:
  for k in range(3):
   x=s*(9+i*6);y=-5.2-i*5.6+k*1.17;z=(12-i*3)*H+.09
   box(x,y,z,1.14,1.01,.045,'grey')
group('27 周边屋面 / 天沟与风机')
for a,t in ways:
 if 'building' not in t or len(a)<4:continue
 name='17 校园建筑 / '+t.get('name','')
 if name not in data or not t.get('name'):continue
 x,y=local(a).mean(0)
 if abs(x)>300 or abs(y)>310:continue
 V,F,M=data[name];h=max((V[f[0]][2] for f,c in zip(F,M) if c=='roof'),default=0)
 if h<6:continue
 for A,B in zip(local(a),local(a)[1:]):
  if np.linalg.norm(B-A)<14:continue
  strip(A,B,h+.03,.39,.56,'stone')
  for i in range(2):
   p=A+(B-A)*(.31+.125*i)
   box(*p,h+.02,1.24,1.19,.91,'grey')
   cyl(*p,h+.94,.46,.06,'ink')
# reduce crown height at the approach
trees[:]=[(n,x,y,h*.64 if -57<y<-34 and abs(x)<32 else h,a,k) for n,x,y,h,a,k in trees if not (-70<x<0 and abs(y+x+34)<3 and y<-60)]

