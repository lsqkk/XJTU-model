from pathlib import Path
exec(Path('model.py').read_text(encoding='utf8').split('H=3.72')[0])
exec('def glyph'+Path('gate.py').read_text(encoding='utf8').split('def glyph')[1].split('for ch,')[0].replace('1.24','0.83').replace('<32','<12'))
def stamp(mask,w,h,mat,x=0,z=0):
 k=len(m);H,W=mask.shape
 glyph(255-mask,0,W,0,H,x,w,h,z,128)
 m[k:]=[mat]*(len(m)-k)
def up(a,n=5):return cv.resize(a,None,fx=n,fy=n,interpolation=cv.INTER_CUBIC)
seal=up(cv.imread('seal3.png')[14:454,13:453,0],3)
seal=np.uint8(seal<151)*255
yy,xx=np.indices(seal.shape);rr=np.hypot(xx-660,yy-660)/3
core=(seal*(rr<144))[228:-228,228:-228]
front=cv.imread('front3.png');front=cv.warpPerspective(front,cv.getPerspectiveTransform(np.float32([[194,806],[1297,806],[1354,948],[137,948]]),np.float32([[166,806],[1326,806],[1326,948],[166,948]])),(1440,1080))
b,g,r=cv.split(up(front[822:910],4).astype(float))
letters=np.uint8((g>98)&(r>129)&(g-b>24))*255
cn=letters[:,220*4:655*4];en=letters[:,826*4:1255*4]
center=up(cv.imread('center3.png',0)[987:1028,606:918],7)
center[:,120*7:128*7]=180
title=np.uint8(center<95)*255
a=cv.imread('videos/photos/centenary-tree/06-centenary-tree-plaza.jpg')
pl=cv.warpPerspective(a,cv.getPerspectiveTransform(np.float32([[814,919],[1053,922],[1092,1035],[810,1028]]),np.float32([[0,0],[1080,0],[1080,480],[0,480]])),(1080,480),flags=cv.INTER_CUBIC)
b,g,r=cv.split(pl.astype(float));zhou=np.uint8((g>128)&(r-b>-6))*255;zhou[:32]=0;zhou[-59:]=0;zhou[:,:50]=0;zhou[:,-50:]=0
for n,img in enumerate([cn,en,title,zhou]):cv.imwrite('trace%d.png'%n,cv.resize(img,(624,round(624*img.shape[0]/img.shape[1]))))


group('百年树人 · 题碑平台')
for j in range(3):box(0,-82.1+j*.2,4.08+.14*j,19.4-j*.8,14-j*.4,.14,'pave')
for j in range(-8,9):box(j,-82,4.5,.009,13,.002,'grey')
for j in range(12):box(0,-76.1-j,4.5,17.98,.011,.002,'grey')
group('百年树人 · 四级同心石阶')
for i in range(4):
 r0=4.42-i*.38;z=4.5+.134*i
 cyl(0,-84,z,r0-.045,.105,'grey',160);cyl(0,-84,z+.104,r0,.03,'pave',160)
 for t in np.arange(48)*tau/48:strip(((r0-.38)*cos(t),-84+(r0-.38)*sin(t)),(r0*cos(t),-84+r0*sin(t)),z+.134,.008,.001,'stone')
cyl(0,-84,5.036,2.84,.012,'stone',128)
for t in np.arange(60)*tau/60:
 for r0 in (1.55,1.92,2.31,2.68):box(r0*cos(t),-84+r0*sin(t),5.048,.27,.112,.005,C(['pave','grey','beige']),t)
group('百年树人 · 暗红石体')
mesh([(-.55,-83.65,5.05),(.55,-83.65,5.05),(0,-82.4,5.05),(-1.48,-84.82,6.11),(1.48,-84.82,6.11),(0,-83.34,7.59)],[(0,2,1),(0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5)],'garnet')
def arch(u,d,h):return (u,-84.82+(h-d*.23)/sqrt(2),6.11+(h+d*.23)/sqrt(2))
P=up(cv.imread('ins6.jpg',0),5)
glyph(P,130,765,77,198,0,1.54,.395,.45,95)
group('百年树人 · 浮雕校徽')
bar(arch(0,0,1.13),arch(0,.23,1.13),.322,'blackbronze',96)
bar(arch(0,.23,1.13),arch(0,.32,1.13),.316,'cast',96)
def arch(u,d,h):return (u,-84.82+(h-.073-d*.115)/sqrt(2),6.11+(h+.073+d*.115)/sqrt(2))
stamp(seal,.626,.626,'patina',0,1.13)
group('百年树人 · 周总理题字')
for sign in [1,-1]:
 x=sign*5.54
 box(x,-84,4.5,3,1.38,.14,'basalt')
 mesh([(x+i*w,-84+j*d,z) for w,d,z in [(1.48,.67,4.64),(1.32,.12,5.81)] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],faces,'frame')
 def arch(u,d,h):return (x+u,-84.67+h*.55/1.17-d*.09,4.64+h)
 if sign>0:stamp(zhou,2.72,1.17,'leafgold',0,.59)
group('饮水思源 · 齿轮铁砧与书卷')
def arch(u,d,h):return (-u,399+(d-.0865)*2.1,1.57+h)
stamp(core,2.19,2.19,'cast')
for i in range(84):
 t=tau*i/84
 bar((.95*cos(t),399,1.57+.95*sin(t)),(1.012*cos(t),399,1.57+1.012*sin(t)),.038,'blackbronze',6)
for j in range(5):box(.171,398.82,1.795+j*.061,.286,.35,.055,'blackbronze')
box(0,399,.626,.72,.33,.11,'patina')
# south 
group('南门 · 花岗石校名墙')
Y=-580
box(0,-592,3.79,53,16,.155,"road")
box(0,Y,3.73,21.8,3.18,.5,'basalt')
box(0,Y,4.23,20,1.95,.21,'jasper')
def wallpt(x,z,d=0):return (x,Y-.96+.45*z-d,4.44+z)
for i in range(20):
 for j in range(2):
  mesh([wallpt(i-10+u,z+j*1.13,d) for z in [0,1.122] for u,d in [(0,0),(.992,0),(.992,-.21),(0,-.21)]],faces,'sandred')
mesh([(i*10,y,z) for y0,z in [(Y-.93,4.44),(Y+.08,6.7)] for i,y in [(-1,y0),(1,y0),(1,Y+.97),(-1,Y+.97)]],faces,'jasper')
group('南门 · 西安交通大学原迹及英文')
def arch(u,d,h):return wallpt(u,h,d*.8)
stamp(np.pad(up(cv.imread("mao3.png",-1)[:,:,3],4),12),7.34,1.36,'leafgold',-5.34,1.24)
from PIL import Image,ImageDraw,ImageFont
exec(Path("museum_geo.py").read_text(encoding="utf8").split("group(")[0])
stamp(word("XI’AN JIAOTONG UNIVERSITY","arialbd",200),7.32,.61,'leafgold',5.09,1.24)
group('南门 · 校徽')
stamp(core,1.52,1.38,'leafgold',-.12,1.22)
group('南门 · 投光灯与道闸')
for x in np.linspace(-9.5,9.5,7):
 box(x,Y-1.29,4.23,.41,.34,.08,'frame');box(x,Y-1.31,4.31,.36,.16,.39,'metal');box(x,Y-1.214,4.34,.32,.04,.35,'ivory')
 for j in range(9):box(x-.16+.04*j,Y-1.4,4.34,.016,.04,.33,'frame')
for sign in [-1,1]:
 for x in [11,16.4]:
  for z in [4.1,4.97]:box(sign*x,Y, z,.08,9,.07,'white')
  for j in range(46): box(sign*x,Y-4.5+j*.2,3.96,.045,.052,1.01,'white')
 box(sign*11.45,Y,3.99,.38,.48,1.08,'blue')
 for j in range(12):box(sign*(11.57+j*.37),Y,4.88,.37,.065,.084,'white' if j%2 else 'red')
 box(sign*18.6,Y,3.92,4.1,5.7,.25,'grey');box(sign*18.6,Y,4.17,3.8,5.3,3.04,'deepglass')
 box(sign*18.6,Y,7.2,5,6.9,.44,'cap')
 for i in range(5):box(sign*18.6-1.9+i*.95,Y-2.66,4.17,.1,.14,3.1,'silver')
 for j in range(16):box(sign*16.42,Y-4.5+j*.55,3.92,.47,.55,.19,'gold' if j%2 else 'ink')

group('思源学生活动中心 · 玻璃大厅')
box(0,-450,3.71,72,69.8,18.15,'nightglass')
for j in range(39):
 x=(j-19)*1.8
 box(x,-484.98,7.21,.055,.17,13.82,'frame')
 for t in [-1,1]:box(36*t,-450+x,4,.12,.073,17,'frame')
for h in range(9):
 z=7.21+h*1.64
 box(0,-484.98,z,69,.082,.043,'frame')
 for t in [-1,1]:box(36*t,-450,z,.083,69,.047,'frame')
for t in [-1,1]:
 cyl(13*t,-487.4,7.23,.68,10.92,'rose',48)
 cyl(13*t,-487.4,7.23,.735,.21,'champagne',48)
 cyl(31*t,-481.8,7.2,5,14.5,'nightglass',64)
 for a in np.arange(32)*tau/32:cyl(31*t+5*cos(a),-481.8+5*sin(a),7.2,.032,14.5,'frame',6)
 for h in range(7):line(circ(31*t,-481.8,5.012,64),8+2*h,.045,.045,'silver')
for x,n in [(-9,4),(0,8),(9,4)]:
 for j in range(n+1):
  X=x+(j-n/2)*1.09
  box(X,-485.22,7.23,.11,.24,3.06,'white')
  if j<n:
   box(X+.546,-485.15,7.24,1.02,.09,2.84,'coolglass')
   bar((X+.19,-485.25,8.25),(X+.19,-485.25,9.02),.037,'silver')
 box(x,-485.24,10.22,n*1.09,.21,.15,'white')
group('思源学生活动中心 · 阶形门楣')
box(0,-486.6,17.84,55,3.7,3.8,'ivory')
for t in [-1,1]:
 box(20*t,-486.6,16,15,3.7,1.84,'ivory');box(23.85*t,-486.6,14.22,7.3,3.7,1.78,'ivory')
for j in range(58):
 z=14.27+j*.125
 for t in [-1,1]:
  a=20.2 if z<16 else 12.5 if z<17.84 else 0
  box(t*(27.5+a)/2,-488.455,z,27.5-a,.014,.009,'grey')
group('思源学生活动中心 · 题字与江泽民落款')
def arch(u,d,h):return (u,-488.47-d*.57,h)
stamp(title,17.4,2.22,'cut',1.11,19.47)
group('思源学生活动中心 · 弧形腰线与交叉桁架')
def rounded(w,r):
 return [(i*(w-r)+r*cos(a),-450+j*(w-r)+r*sin(a)) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for a in np.linspace(k*pi/2,(k+1)*pi/2,15)]
poly(rounded(37.1,5.6),21.41,3.07,'cap')
box(0,-450,21.4,62,77.8,3.05,'cap')
for t in [-1,1]:cyl(30.98*t,-482.81,21.4,6.09,3.05,'cap',64)
box(0,-450,24.45,67,68.3,2.25,'frame')
for i in range(34):
 x=-34+i*2
 for flip in [0,1]:
  for t in [-1,1]:
   def tr(u,z):return (u,-450+t*37.16,z) if not flip else (t*35.86,-450+u,z)
   bar(tr(x,24.43),tr(x+2,26.73),.112,'grey')
   bar(tr(x+2,24.43),tr(x,26.73),.112,'grey')
   bar(tr(x,24.43),tr(x,26.73),.14,'metal')
   for z in [24.72,26.48]:bar(tr(x+1,z),tr(x+1,z+.18),.19,'silver')
group('思源学生活动中心 · 四坡瓦顶与出檐')
box(0,-450,26.62,80,80,1.29,'beige')
box(0,-450,27.91,80,80,3.94,'tile',0,.941)
for i in range(29):line([(x*(40-i*.041),-450+y*(40-i*.041)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],27.94+i*.135,.045,.022,'grey')
for i in range(4):
 def roofpoint(u,d,z):
  x,y=[(u,d),(-d,u),(-u,-d),(d,-u)][i];return (x,-450+y,z)
 mesh([roofpoint(-37.7,-37.7,31.85),roofpoint(37.7,-37.7,31.85),roofpoint(0,0,39.3)],[(0,1,2)],'slate')
 bar(roofpoint(-37.7,-37.7,31.85),roofpoint(0,0,39.3),.155,'frame')
 for j in range(-150,151):
  x=j*.25
  bar(roofpoint(x,-37.68,31.85),roofpoint(x,-abs(x),39.3-abs(x)*7.45/37.7),.044,'roof')
group('思源广场 · 抬高车场及弧形看台')
box(0,-490,3.73,78,65,3.5,'pave')
box(0,-487.7,7.23,47,5.5,.27,'tile')
for i in range(7):box(0,-491.8+i*.34,7.23,32,.34,.038*(i+1),'grey')
for i in range(31):box(i*2.5-37.5,-504,7.23,.012,36,.007,'stone')
for i in range(14):box(0,-521+i*2.5,7.23,78,.01,.007,'stone')
for t in [-1,1]:
 for j in range(13):box(t*(16.4+j*1.78),-519,7.235,.07,5,.008,'cap')
 for j in range(10):box(t*(5+j*3.4),-497,7.235,.106,8.5,.008,'white')
 for j in range(2):box(t*28.5,-488-j*2.7,7.23,14,2.62,.49,'shade')
for i in range(40):
 def bow(j):return (j*.7-14,-527+.023*(j*.7-14)**2)
 A,B=bow(i),bow(i+1)
 strip(A,B,3.89,.38,3.28,'deepglass')
 for z,h in [(4,.54),(6.62,.74),(7.35,.17)]:strip(A,B,z,.88,h,'ivory')
 cyl(*A,4,.13 if i%5==0 else .039,2.76,'grey')
 poly([A,B,(B[0],-522.27),(A[0],-522.27)],3.9,3.33,'pave')
for t in [-1,1]:
 for j in range(22):box(t*16.7,-530.24+j*.36,3.9,5.4,.36,(j+1)*3.33/22,'pave')
 for j in range(5):
  box(t*20.83,-530+j*1.5,3.9,2.82,1.5,(j+1)*.67,'grey')
  box(t*20.83,-530+j*1.5,3.9+(j+1)*.67,2.71,1.43,.52,'lawn')
cyl(0,-525,7.23,.68,.44,'stone')
bar((0,-525,7.66),(0,-525,23.09),.105,'silver',18,.53)
for j in range(14):
 def flagpt(i,k):return (-.025-i*.061-.27*k,-525+.155*sin(i*.65+k),22.94-2.91*k-i*.066)
 mesh([flagpt(j,0),flagpt(j+1,0),flagpt(j+1,1),flagpt(j,1)],[(0,1,2,3)],'flag')

group('思源广场 · 环池与绿带')
Y=-540
box(0,-555,3.76,94,65,.194,'road')
cyl(0,Y,3.954,27,.045,'pave',192)
cyl(0,Y,3.999,23.4,.147,'grass',192)
cyl(0,Y,4.146,18.8,.04,'pave',192)
cyl(0,Y,4.186,14.6,.22,'basalt',192)
cyl(0,Y,4.406,14.32,.022,'lotus',192)
for i in range(144):
 a=i*tau/144;d=tau/144
 def pt(t,r):return (r*cos(t),Y+r*sin(t))
 strip(pt(a,14.56),pt(a+d*.989,14.56),4.18,.52,.52,'tile')
 if sin(a)<-.47:
  strip(pt(a,35),pt(a+d,35),3.95,1.3,.13,'brick')
  if abs(cos(a))>.056 and abs(cos(a))<.77:
   strip(pt(a,30.67),pt(a+d,30.67),3.95,7.26,.25,'grass')
   for r in (27.4,34):strip(pt(a,r),pt(a+d,r),4.195,.62,.58,'lawn')
 if abs(cos(a))<.78 and sin(a)<0:strip(pt(a,23),pt(a+d,23),4.141,.7,.46,'lawn')
box(0,-568,3.95,4,12,.246,'pave')
group('思源广场 · 喷泉管环与喷头')
for r,n in [(1.23,8),(7.72,24),(9.66,36),(11.52,48)]:
 line(circ(0,Y,r,128),4.431,.058,.048,'silver')
 for j in range(n):
  t=j*tau/n;x,y=pt(t,r);cyl(x,y,4.43,.053,.33,'metal');cyl(x,y,4.74,.086,.068,'champagne')
group('思源广场 · 喷泉水柱')
for r,n,h in [(1.23,8,2.25),(7.72,16,6.06),(11.52,24,1.32)]:
 for j in range(n):
  t=j*tau/n;H=h*U(.89,1.16)
  for k in range(7):
   ang=t+U(-.02,.02);dist=U(.25,.85);dH=H*U(.85,1)
   def jet(i):
    q=i/14;return (*pt(ang,r-q*dist),4.79+4*dH*q*(1-q)-.37*q)
   for i in range(14):bar(jet(i),jet(i+1),U(.005,.018),'mistjet',5)
   x,y,z=jet(14);cyl(x,y,4.43,U(.08,.19),.012,'mistjet')

group('思源广场 · 两侧行车坡道')
for t in [-1,1]:
 mesh([(t*x,y,z) for h in (0,1) for x,y,z in [(22,-550,3.7+.26*h),(39,-550,3.7+.26*h),(39,-522.5,3.7+3.53*h),(22,-522.5,3.7+3.53*h)]],faces,'road')
 for x in [22,38.9]:bar((t*x,-550,4.01),(t*x,-522.5,7.3),.14,'grey')
 for j in range(7):
  x=t*(17.22+j*3.3)
  box(x,-517,7.23,.068,5,.009,'white')
exec(Path('museum_geo.py').read_text(encoding='utf8'))
pickle.dump(dict(data),open('south.bin','wb'))
