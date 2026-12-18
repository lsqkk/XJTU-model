pal.update(ivory='e7e9e6',bronze='534f48',patina='565852',cut='282e33',paint='dfad48',ridge='4e5052',flag='c41f21')
group('30 北门 / 内凹环扇与白瓷面')
Y0=428.6;R0=14.737;Z0=-5.31
def arc(u,d=0):return (-sin(u/R0)*(R0-d),Y0+R0-cos(u/R0)*(R0-d))
def arch(u,d,h):return (*arc(u,d),Z0+h)
def edge(t,back,h):
 ang=asin(12.7/R0)*(1-back)+atan2(18.12,R0-6.12)*back
 r=R0+(5.145+.18*t*t)*back
 return (-sin(ang*t)*r,Y0+R0-cos(ang*t)*r,Z0+h)
for j in range(180):
 a,b=-1+j/90,-1+(j+1)/90
 mesh([edge(t,d,h) for h in [5.975,8.82] for t,d in [(a,0),(b,0),(b,1),(a,1)]],[faces[i] for i in [0,1,2,4]+([5] if j==0 else [])+([3] if j==179 else [])],'ivory')
 mesh([edge(t,d,8.823) for t,d in [(a,0),(b,0),(b,1),(a,1)]],[(0,1,2,3)],'roof')
 strip(edge(a,1,0)[:2],edge(b,1,0)[:2],Z0+8.79,.095,.22,'ridge')
 if j%7==0:cyl(*edge(a,.43,0)[:2],Z0+5.94,.099,.036,'metal')
for s in [-1,1]:
 box(12.2*s,428,Z0-.42,1.35,5.3,6.44,'ivory',s*.04,1.06)
 box(12.23*s,429.42,Z0,1.54,3.9,1.1,'ivory')
 for j in [-1,0,1]:
  box(s*11.47,429+j*1.22,Z0+1.12,.11,1.19,2.06,'glass')
  box(s*11.41,429.6+j*1.22,Z0+1.1,.14,.08,2.17,'metal')
 box(s*11.85,431.22,Z0+1.04,1.06,.16,2.22,'metal')
 box(s*11.85,431.33,Z0+1.13,.93,.13,2.04,'glass')
 for j in range(3):box(s*11.85,431.41,Z0+1.21+j*.65,1,.04,.047,'metal')
box(0,424.6,Z0-.2,1.18,1.25,6.26,'ivory',top=1.46)
cyl(0,428,Z0+8.82,.049,4.28,'metal')
# Trace actual north-gate calligraphy. The counters are separately constrained rings.
im=cv.imread('calligraphy.png',0)
def glyph(image,x0,x1,y0,y1,center,width,height,level,threshold):
 a=cv.GaussianBlur(image[y0:y1,x0:x1],(5,5),1.35)
 mask=np.uint8(a<threshold)*255
 contours,hier=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
 for i,c in enumerate(contours):
  if hier[0][i][3]>=0 or cv.contourArea(c)<32:continue
  rings=[];q=i
  while q!=-1:
   p=cv.approxPolyDP(contours[q],1.24,True).reshape(-1,2).astype(float)
   if len(p)>2:rings.append(p)
   q=hier[0][q][2] if q==i else hier[0][q][0]
  if not rings:continue
  pts=np.vstack(rings);ends=np.cumsum([len(k) for k in rings]).astype('uint32')
  faces2=ear.triangulate_float64(pts,ends).reshape(-1,3).tolist()
  verts=[arch(center+(x/(x1-x0)-.5)*width,d,level+(.5-y/(y1-y0))*height) for d in [.028,.145] for x,y in pts]
  n=len(pts);Q=faces2+[(c+n,b+n,a+n) for a,b,c in faces2]
  first=0
  for stop in map(int,ends):
   for j in range(first,stop):
    k=j+1 if j+1<stop else first
    Q.append((j,k,k+n,j+n))
   first=stop
  mesh(verts,Q,'cut')
for ch,coords,center,w,h in zip('交通大学',[(175,429,182,577),(592,779,184,529),(853,1084,158,533),(1165,1386,161,554)],[-10.99,-8.66,-6.77,-4.84],[1.34,1.15,1.47,1.4],[1.77,1.59,1.96,2.04]):
 group('31 北门 / 毛体 · '+ch);glyph(im,*coords,center,w*1.08,h*1.11,7.37,83)
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',240)
group('32 北门 / 双排英文字')
for label,z in [('JIAOTONG',7.83),('UNIVERSITY',6.93)]:
 widths=[font.getlength(c)/265 for c in label]
 u=7.96-(sum(widths)+.215*(len(label)-1))/2
 for c,w in zip(label,widths):
  im=Image.new('L',(310,310),255);ImageDraw.Draw(im).text((10,0),c,fill=0,font=font)
  glyph(np.array(im),0,310,0,310,u-10/265+155/265,310/265,310/265,z-.06,126);u+=w+.215
group('33 北门 / 浮雕墙')
src=cv.imread('relief.jpg',0)
for s in [-1,1]:
 A,B,Cp=(s*12,431),(s*20,435.8),(s*33,435.8)
 p=[A,B,Cp,(33*s,425),(22*s,425),(22*s,422),(14*s,422)]
 poly(p,Z0-.3,5.61,'ridge');poly(p,Z0+5.31,.09,'roof');line(p,Z0+5.39,.28,.26,'stone')
 for i,(L,H1) in enumerate([(A,B),(B,Cp)]):
  strip(L,H1,Z0-.22,.48,1.01,'tile');strip(L,H1,Z0+5.1,.31,.12,'metal')
  # shallow relief geometry guided by the drone luminance, not an image plane
  quad=[[(421,98),(326,118),(326,160),(421,137)],[(320,118),(243,114),(243,161),(320,163)],[(755,128),(825,157),(825,194),(755,161)],[(828,158),(896,162),(896,191),(828,193)]][i+(2 if s<0 else 0)]
  W=201 if i else 141;N=72
  hmap=cv.warpPerspective(src,cv.getPerspectiveTransform(np.float32(quad)*2.5,np.float32([(0,0),(W,0),(W,N),(0,N)])),(W,N)).astype(float)
  hmap=np.clip((hmap-cv.GaussianBlur(hmap,(25,25),5))/13,-1,1)*.054+.122
  dx,dy=H1[0]-L[0],H1[1]-L[1];norm=hypot(dx,dy)
  mesh([(L[0]+dx*j/(W-1)-s*dy/norm*hmap[k,j],L[1]+dy*j/(W-1)+s*dx/norm*hmap[k,j],Z0+5.09-k*4.23/(N-1)) for k in range(N) for j in range(W)],[(k,k+1,k+W+1,k+W) for k in range((N-1)*W) if k%W!=W-1],'bronze')
 for i in range(5):
  x=s*(14+i*2.8);treeHeight=U(1.8,3)
  trees.append(('tree00',x,436.9,treeHeight,i,1.2,ground(437)))
group('34 北门 / 伸缩门与岗亭')
for j in range(9):
 x=-7+j*2.06
 for d in [-.97,.97]:box(x+d,430,Z0,.09,.13,1.67,'metal')
 for z in [.22,1.37]:box(x,430,Z0+z,2.05,.085,.09,'cap')
 for k in range(12):box(x-.88+k*.16,430,Z0+.25,.045,.055,1.13,'metal')
for x in [-9.8,-6.6,-3.4,1.3,5.1,8.7]:
 box(x,425.4,Z0,.18,3.42,.96,'metal');box(x,426.95,Z0+.9,.29,.45,.4,'ink')
for s in [-1,1]:
 box(s*10,423,Z0,2.1,2.4,2.76,'glass');box(s*10,423,Z0+2.76,2.56,2.84,.3,'cap')
 for j in range(4):box(s*10-1+j*.67,424.2,Z0,.09,.13,2.76,'metal')
group('35 咸宁西路 / 北门广场')
box(0,436.5,-5.72,78,25,.399,'road')
box(0,414,-5.54,19,25,.56,'road')
box(0,462,-5.56,829,28,.24,'road')
for s in [-1,1]:
 for i in range(26):box(s*15.5,448.8+1.028*i,-5.305,5.1,.48,.018,'white')
 for x in range(21,375,7):box(s*x,462,-5.3,4,.12,.02,'paint')
 for j in range(9):
  x=s*(1.24+1.3*j);cyl(x,447,-5.43,.15,.51,'grey');cyl(x,447,-4.98,.163,.042,'white')
 for j in range(2):
  strip((s*10*j,431.3),(s*10*(1-j),446.7),-5.29,.24,.02,'paint')
 for j in range(4):
  x=s*(13+j*9);cyl(x,441,-5.38,.068,5.2,'metal')
  bar((x,441,-.2),(x,442.7,.4),.072,'metal');box(x,442.65,.36,.42,.91,.13,'metal')
line([(-10,431.3),(10,431.3),(10,446.7),(-10,446.7)],-5.286,.28,.024,'paint')
trees[:]=[t for t in trees if not (360<t[2]<484 and abs(t[1])<68 and t[3]>4)]
group('36 兴庆宫 / 南门与仪门')
for y,w in [(519,18),(665,15)]:
 for s in [-1,1]:
  for x in range(-12,13,4):
   cyl(x,y+s*4,-5.52,.39,6.6,'red')
   box(x,y+s*4,.53,1.4,1.4,.64,'brick')
  for j in range(55):
   t=j/54;box(0,y+s*(1-t)*7.5,1.2+4*t*t,2*w-8*t,.21,.38,'ridge')
  for x in range(-w+1,w):
   bar((x,y+s*7.5,1.54),(x*.92,y+s*3.7,2.39),.08,'grey')
  box(0,y+4*s,.66,32,.75,.7,'red')
 box(0,y,5.38,w*2-6,.73,.65,'grey')
 if y==519:
  for s in [-1,1]:
   box(53*s,510,-5.5,70,3,3.7,'tile')
   for i in range(9):box(53*s,510,-1.8+i*.18,71,5-i*.53,.2,'ridge')
   strip((18*s,510),(14*s,519),-5.5,3,4,'tile')
cyl(0,579,-5.49,42,.14,'pave',96);cyl(0,579,-5.32,29,.36,'stone',96);cyl(0,579,-4.95,27,.06,'water',96)
for j in range(6):cyl(0,579,-4.88+j*.38,6-j*.73,.42,'stone',48)

group('37 北门 / 飘旗')
pal['staryellow']='ffe035'
def cloth(u,v,t=0):return (-u*.89,428+.15*sin(4*u+v)*u*.67+.28*u+t,Z0+13.05-v-.23*u+.064*sin(5*u+v))
for j in range(42):
 for k in range(24):
  mesh([cloth((j+u)*.05,(k+v)*1.4/24) for u,v in [(0,0),(1,0),(1,1),(0,1)]],[(0,1,2,3)],'flag')
for X,Y,radius in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
 ang=atan2(5-Y,5-X) if X!=5 else -pi/2
 for s in [-1,1]:
  mesh([cloth(.07*(X+radius*w*cos(ang+i*pi/5)),.07*(Y+radius*w*sin(ang+i*pi/5)),s*.014) for i,w in enumerate([1,.382]*5)]+[cloth(X*.07,Y*.07,s*.014)],[(i,(i+1)%10,10) for i in range(10)],'staryellow')
group('38 校门 / 停车带与自行车')
pal['cyan']='23a6a5'
for s in [-1,1]:
 outline=[(s*x,y) for x,y in [(12,431.7),(20,436.4),(31,436.4),(31,439.6),(17,439.6),(12,436.5)]]
 poly(outline,-5.34,.24,'lawn');line(outline,-5.09,.18,.19,'grey')
 for j in range(16):
  x=s*(16.3+j*.71);y=U(440.7,441.8);t=U(-.33,.38)
  col=C(['cyan','paint','ink','blue'])
  def bike(a,h,offset=0):return (x+a*sin(t)+offset*cos(t),y+a*cos(t)-offset*sin(t),-5.31+h)
  for b1 in [-.53,.53]:
   for b2 in range(14):
    b3=b2*pi/7;b4=b3+pi/7
    bar(bike(b1+.33*cos(b3),.35+.33*sin(b3)),bike(b1+.33*cos(b4),.35+.33*sin(b4)),.027,'ink',4)
    if b2%2==0:bar(bike(b1,.35),bike(b1+.32*cos(b3),.35+.32*sin(b3)),.006,'metal',3)
  for a,b1 in [((-.53,.35),(-.23,.85)),((-.53,.35),(0,.33)),((0,.33),(.36,.72)),((-.23,.85),(0,.33)),((.53,.35),(.35,1.05))]:bar(bike(*a),bike(*b1),.035,col)
  bar(bike(.35,1.05,-.26),bike(.35,1.05,.26),.022,'ink')
  box(*bike(-.22,.85),.21,.31,.074,'ink',-t)
  box(*bike(.6,.79),.29,.32,.18,col,-t)
 for j in range(5):
  x=s*(11.32+j*.34);box(x,436,-5.32,.18,.21,1.18,'metal');box(x,436,-4.27,.24,.27,.18,'blue')
group('39 中一中二中三 / 瓦屋面')
def pitch(x,y,w,d,h,flip=False,col='brick'):
 def P(u,v,z):return (x+(v if flip else u),y+(u if flip else v),h+z)
 for s in [-1,1]:
  mesh([P(u,v,z) for u,v,z in [(-w/2,d/2*s,0),(w/2,d/2*s,0),(w/2,0,d*.217),(-w/2,0,d*.217)]],[(0,1,2,3)],col)
  mesh([P(w/2*s,v,z) for v,z in [(-d/2,0),(d/2,0),(0,d*.217)]],[(0,1,2)],'beige')
  bar(P(-w/2,s*d/2,0),P(w/2,s*d/2,0),.14,'stone')
  for j in range(int(w/.51)):
   u=j*.51-w/2;bar(P(u,0,d*.217),P(u,d/2*s,0),.045,'red',4)
 bar(P(-w/2,0,d*.217),P(w/2,0,d*.217),.19,'brick')
pitch(2,349,131,23,11.6)
pitch(2,352,37,19,14.3,True)
for s in [-1,1]:
 pitch(s*82+2,350,81,19,11.8,True)
 for y in [319,380]:pitch(s*114+2,y,55,19,11.8)
group('40 主楼 / 石材框架与顶层设备')
for s in [-1,1]:
 for k in range(7):
  box(s*18.8,-239,6.1+k*11.3,.71,24,.91,'tile')
  box(0,-239+s*17.33,6.1+k*11.3,23,.65,.92,'tile')
 for j in [-9,-6,6,9]:
  box(s*18.89,-239+j,4,1.1,1.65,75,'tile')
  box(j,-239+s*17.6,4,1.45,1.21,75,'tile')
 for j in range(12):box(s*19,-239,79.9+j*.78,.58,26,.45,'lit')
 for j in range(8):box(s*14,-251+j*3.45,92,2.7,2.45,2.54,'grey')
for a,t in ways:
 if t.get('name')=='思源活动中心':
  height=max(z for x,y,z in data['17 校园建筑 / 思源活动中心'][0])
  pitch(0,-450,80,79,height-.45,False,'ridge')

