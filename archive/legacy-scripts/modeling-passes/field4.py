from pathlib import Path
exec(Path('model.py').read_text(encoding='utf8').split('H=3.72')[0])
def rect(x,y,w,d):return [(x+a*w/2,y+b*d/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def loop(x,y,w,d,z=4.09):line(rect(x,y,w,d),z,.102,.009,'chalk')
group('东南足球场 · 矩形人造草皮与标线')
box(135.5,-415,3.72,95.6,114.6,.34,'frame')
for j in range(38):box(89.25+j*2.5,-415,4.06,2.499,114,.03,C(['turf','turf','pile']))
X,Y=132,-415
loop(X,Y,68,104)
box(X,Y,4.09,68,.12,.009,'chalk')
line(circ(X,Y,9.15,96),4.09,.11,.009,'chalk')
cyl(X,Y,4.09,.17,.012,'chalk')
for t in [1,-1]:
 y=Y+t*52
 for w,d in [(40.32,16.5),(18.32,5.5)]:loop(X,y-t*d/2,w,d)
 cyl(X,y-11*t,4.09,.14,.008,'chalk')
 line([(X+9.15*sin(a),y-t*(11+9.15*cos(a))) for a in np.linspace(-.925,.925,44)],4.09,.11,.009,'chalk',False)
 for s in [1,-1]:line([(X+s*(34-cos(a)),y-t*sin(a)) for a in np.linspace(0,pi/2,18)],4.09,.12,.009,'chalk',False)
group('东南足球场 · 球门与挂网')
def goal(x,y,t,w,h):
 for s in [-1,1]:
  a=x+s*w/2
  cyl(a,y,4.09,.068,h,'white')
  bar((a,y,4.09+h),(a,y+t,4.09+h),.037,'white')
  bar((a,y+t,4.09+h),(a,y+1.91*t,4.09),.045,'white')
  for k in range(12):bar((a,y+t*k/12,4.09+h),(a,y+t*1.91*k/12,4.09),.007,'chalk',4)
 bar((x-w/2,y,4.09+h),(x+w/2,y,4.09+h),.066,'white',12)
 for a in np.linspace(x-w/2,x+w/2,48):
  bar((a,y,4.09+h),(a,y+t,4.09+h),.006,'chalk',4)
  bar((a,y+t,4.09+h),(a,y+1.91*t,4.09),.007,'chalk',4)
 for k in range(15):
  yy=y+(1+.91*k/14)*t;z=4.09+h*(1-k/14)
  bar((x-w/2,yy,z),(x+w/2,yy,z),.007,'chalk',4)
for t in [-1,1]:
 goal(X,Y+t*52,t,7.32,2.44);goal(153,Y+t*53,t,4.75,2)
group('东南足球场 · 深绿围网与高杆灯')
def fence(a,b,h):
 l=dist(a,b);n=ceil(l/3.3)
 def p(i):return tuple(A+(B-A)*i for A,B in zip(a,b))
 for i in range(n+1):cyl(*p(i/n),3.88,.068,h+.3,'cage',8)
 for z in [.1,h/2,h]:strip(a,b,4+z,.077,.072,'cage')
 for i in np.arange(0,l,.205):cyl(*p(i/l),4,.009,h,'cage',4)
 for i in np.arange(.2,h,.21):strip(a,b,4+i,.013,.014,'cage')
for x in [88,183]:
 fence((x,-472),(x,-358),5)
 for y in [-463,-417,-369]:
  cyl(x,y,4,.16,16,'silver')
  for j in range(4):
   for k in range(2):
    box(x,y-1+j*.66,19+k*.56,.34,.61,.5,'frame')
    box(x+(.18 if x==88 else -.18),y-1+j*.66,19.03+k*.56,.05,.54,.42,'ivory')
for y in [-472,-358]:fence((88,y),(183,y),6.3)
for i in range(8):
 x=98+i*10
 box(x,-359,4.52,3,.51,.085,'blue')
 for a in [x-1,x+1]:box(a,-359,4.09,.1,.5,.45,'metal')
group('东南足球场 · 南侧草坪与训练网架')
box(136,-507,3.72,94,69,.29,'drygrass')
for i in range(12):box(94+i*7.62,-538.1,4.01,7.42,4.82,.025,'court')
for x in [91,182]:fence((x,-540),(x,-472),4.4)
fence((91,-540),(182,-540),4.4)
for j in range(4):
 y=-482-j*6
 for x in [169,176]:
  cyl(x,y,4,.106,11,'frame')
  bar((x,y,4),(x,y-6,15),.065,'silver')
 bar((169,y,15),(176,y,15),.099,'frame')
 if j<3:
  for k in range(24):cyl(169,y-k*.25,4,.024,11,'cage',4)
  bar((169,y,15),(169,y-6,15),.11,'frame')
group('东南球场 · 西侧篮球场')
for y in [-416.6,-450]:
 box(76,y,3.76,23.5,32.92,.27,'rubber');box(76,y,4.03,15.5,28.5,.025,'court')
 loop(76,y,15,28,4.055);line(circ(76,y,1.8),4.055,.07,.012,'white');box(76,y,4.055,15,.09,.01,'white')
 for t in [-1,1]:
  loop(76,y+t*11.1,4.92,5.8,4.055)
  line([(76+6.75*sin(a),y+t*(12.4-6.75*cos(a))) for a in np.linspace(-1.75,1.75,50)],4.055,.08,.01,'white',False)
  cyl(76,y+15*t,4,.102,3.22,'white')
  bar((76,y+15*t,7),(76,y+12.81*t,7.46),.073,'white')
  box(76,y+12.81*t,6.96,1.8,.105,1.07,'cap');line(circ(76,y+t*12.5,.256,20),7.1,.047,.037,'red')
group('东南球场 · 东侧网球场')
for j in range(3):
 y=-413.8-j*36
 box(205.6,y,3.78,34.6,35.8,.24,'rubber')
 for x in [197.3,213.8]:
  box(x,y,4.02,13.44,26,.056,'court' if j else 'clay')
  loop(x,y,10.97,23.77,4.076);loop(x,y,8.23,23.77,4.076);loop(x,y,8.23,12.8,4.076)
  box(x,y,4.076,.074,12.8,.019,'white')
  box(x,y,4.08,12.2,.046,.93,'cage');box(x,y,5.01,12.3,.06,.066,'cap')
 for t in [1,-1]:fence((205.6+t*17,y-18),(205.6+t*17,y+18),3.3)
fence((188.6,-503.8),(222.6,-503.8),3.3)

def house(x,y,w,d,n,kind=0):
 h=n*3.16;z=4+h;N=round(w/3.46)
 box(x,y,3.63,w,d,h+.37,'grey' if kind==1 else 'tile')
 box(x,y,z,w,d,.08,'roof')
 line(rect(x,y,w-.15,d-.15),z,.25,.66,'cap')
 if kind in (0,2):
  box(x,y,z+.09,w-8,d-2,.12,'drygrass')
  for j in range(2):
   a=x+(w/2-4)*(-1)**j
   wall(a,y,z+.09,7.75,d-1,2.1,'grey','roof')
   box(a,y,z+2.3,2.2,3,.58,'metal')
  for t in [-1,1]:
   box(x,y+t*(d*.5-.28),z+2.42,w,.3,.26,'cap')
   for i in range(N+1):box(x-w/2+i*w/N,y+t*(d*.5-.28),z,.24,.36,2.53,'cap')
 if kind==1:
  box(x,y,z+.1,w-2,4.2,2.12,'tile')
  for t in [-1,1]:
   mesh([(a,y+t*b,c) for c0 in [0,.16] for a,b,c in [(x-w/2+.6,0,z+3.36+c0),(x+w/2-.6,0,z+3.36+c0),(x+w/2-.6,3,z+2.14+c0),(x-w/2+.6,3,z+2.14+c0)]],faces,'terracotta4')
   box(x+w*.31*t,y,z+.08,2.7,5,2.8,'cap')
 if kind==3:
  for i in range(5):
   box(x-w*.41+i*w*.2,y,z+.12,2.34,1.33,.68,'grey')
   box(x-w*.41+i*w*.2,y,z+.8,2.52,1.52,.09,'cap')
  for j in [-1,1]:box(x,y+d*.31*j,z+.08,w-2,.19,.21,'beige')
 if kind==1:
  for u in [-1,1]:
   box(x+u*(w/2-.76),y,z+.09,1.36,d-.1,1.72,'tile')
   box(x+u*(w/2-.76),y,z+1.81,1.41,d,.09,'cap')
 for k in range(n):
  Z=4+3.16*k
  for t in [-1,1]:
   B=y+t*d/2
   box(x,B,Z,w+.15,.36,.19,'cap')
   box(x+t*w/2,y,Z,.23,d,.116,'cap')
   for i in range(N):
    a=x-w/2+(i+.5)*w/N
    if k==0 and (i%7==2):
     box(a,B,Z,2.38,.25,2.76,'deepglass');box(a,B+t*.51,Z+2.79,3.22,1.23,.16,'grey');box(a,B,Z,.09,.31,2.76,'silver');continue
    W=w/N*(.85 if kind!=3 else .62)
    box(a,B,Z+.71,W,.17,1.84,C(['coolglass','skyglass','deepglass','win']))
    for j in range(5):box(a+W*(j/4-.5),B+t*.112,Z+.71,.065,.103,1.83,'white')
    box(a,B+t*.123,Z+2.084,W,.083,.068,'cap')
    box(a,B+t*.175,Z+.59,W+.15,.42,.133,'cap')
    if kind==1:
     box(a,B+t*.39,Z+.1,W+.31,.84,.164,'tile')
     for j in range(8):box(a+(j-3.5)*.38,B+t*.78,Z+.2,.04,.045,.98,'silver')
     box(a,B+t*.78,Z+1.14,W+.31,.074,.064,'frame')
    if i%2==1:
     box(a-W*.46,B+t*.27,Z+.28,.74,.42,.46,'ivory')
     bar((a-W*.46,B+t*.48,Z+.52),(a-W*.46,B+t*.49,Z+.52),.174,'grey',12)
   if kind in (1,3):
    for j in [-1,1]:box(x+t*w/2,y+j*d*.2,Z+1.31,.072,.49,.93,'win')
for i,(x,y,w) in enumerate([(119,-345.4,66),(191.45,-345.8,61.5)]):
 group('南洋书院 · 东%d舍'%(7+i));house(x,y,w,15,6)
group('青年教师公寓 · 3号楼错台住宅')
for i,(a,b,y) in enumerate([(52,77,-579),(77,110,-575),(110,146,-570),(146,163,-563.6)]):house((a+b)/2,y,b-a,13.7,7 if i in [1,2] else 6,1)
group('彭康书院 · 东18至20舍围合楼群')
house(271.7,-562,60.6,16,7,2);house(267.8,-521.5,53,15,7,2)
house(250.6,-541.5,25,18,7,2)
v[:]=[(250.6-(y+541.5),-541.5+x-250.6,z) if -551<=y<=-532 else (x,y,z) for x,y,z in v]
group('东区宿舍 · 东10东13东15舍')
for x,y,w in [(273.5,-378,55),(275,-433.5,52),(272.5,-486,49)]:house(x,y,w,13.6,6,3)
for x,y,w,d,h,name in [(205.5,-375.8,32,31,7.9,'东区水房'),(205.6,-522.7,33.2,29.2,9.7,'东南角低楼')]:
 group('东区配楼 · '+name)
 wall(x,y,3.77,w,d,h,'beige','roof')
 for t in [-1,1]:
  for j in range(9):
   a=y-d/2+(j+.5)*d/9
   box(x+t*w/2,a,5.21,.28,2.07,h-2.7,'deepglass')
   box(x+t*w/2,a,7.84,.38,2.08,.16,'silver')
   box(x+t*w/2,a-1.42,4.03,.58,.42,h-.29,'tile')
  for j in range(8):window(x-13.3+j*3.8,y+t*d/2,5.4,2.73,3.3,t)
  box(x+t*w/2,y,3.82+h,.54,d+.54,.57,'grey')
 for j in range(6):box(x-13+5*j,y,3.9+h,.052,d-.22,.022,'beige')
 wall(x+8,y+10,3.89+h,8,5,1.67,'tile','grey')
group('东南球场 · 林荫路与停车带')
for x,y,w,d in [(185.5,-450,4.78,182),(232,-453,14.4,204),(139,-548,173,8),(55,-419,16,118),(110,-354.97,122,3.45),(81,-388,13,22)]:
 box(x,y,3.73,w,d,.238,'road')
for i in range(40):box(60,-475+i*2.65,3.97,5,.074,.012,'ivory')
group('东南球场 · 路侧停放车辆')
for j in range(36):
 if j in [12,18,21,26,30,32]:continue
 y=-473.7+j*2.65;x=60
 color=C(['white','grey','silver','frame','white','ink','white','metal'])
 box(x,y,4.18,4.3,1.76,.69,color,0,.97)
 box(x-.05,y,4.86,3.26,1.65,.65,'nightglass',0,.66)
 box(x-.05,y,5.51,2.21,1.17,.067,color)
 for t in [-1,1]:
  box(x+t*2.13,y,4.35,.045,1.68,.185,'frame')
  for k in [-1,1]:
   bar((x+1.38*t,y+k*.77,4.32),(x+1.38*t,y+k*.92,4.32),.325,'ink',14)
   box(x+t*2.12,y+k*.56,4.64,.091,.39,.154,'red' if t==1 else 'white')
group('东南足球场 · 场上训练')
def ball(pt,r,col):
 x,y,z=pt
 for i in range(7):
  a=-pi*.497+i*pi*.994/7;b=a+pi*.994/7
  bar((x,y,z+r*sin(a)),(x,y,z+r*sin(b)),r*cos(a),col,12,cos(b)/cos(a))
ball((129,-423,4.21),.11,'white')
for i,(x,y) in enumerate([(129.31,-423),(127.6,-425),(131.3,-420),(116,-434),(141,-428),(126,-441),(153,-440),(121,-401),(151,-414),(130,-462),(133,-368),(115,-398),(141,-397),(158,-380),(136,-380),(151,-405),(118,-418),(105,-427)]):
 a=atan2(-423-y,129-x)-pi/2
 run=U(.08,.49)
 def P(u,v,h):return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),h+4.102)
 col='ivory' if i%2==0 else 'blue'
 bar(P(0,0,.88),P(0,.11,1.44),.168,col,10,1.17)
 bar(P(0,0,.78),P(0,0,.96),.176,'ink',10)
 cyl(*P(0,.13,1.43),.058,.15,'skin4')
 ball(P(0,.16,1.634),.122,'skin4');ball(P(0,.13,1.706),.111,'ink')
 for t in [-1,1]:
  hip=P(t*.09,0,.86);knee=P(t*.119,run*t*.68+.073,.488);foot=P(t*.13,t*run,.106+(.19*run if t<0 else 0))
  bar(hip,knee,.106,'skin4',8,.67);bar(hip,P(t*.106,run*t*.37+.041,.65),.117,'ink',9)
  bar(knee,foot,.074,col,9,.54);bar(foot,(foot[0]-.162*sin(a),foot[1]+.162*cos(a),foot[2]-.04),.063,'ink',8)
  elbow=P(.26*t,.051-t*run*.33,1.18)
  bar(P(.151*t,.116,1.394),elbow,.079,col,8,.7)
  bar(elbow,P(.225*t,.25-t*run*.48,1.13-.144*t),.049,'skin4',8,.7)
pickle.dump(dict(data),open('field4.bin','wb'))
