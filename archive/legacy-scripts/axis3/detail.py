from pathlib import Path
src=Path('axis3/build.py').read_text(encoding='utf-8-sig')
exec(src.split('stone=mat(')[0].replace('X3 · ','X4 · '))
def M(n):return b.data.materials['X3 · '+n]
stone=M('雨浸灰麻');clad=M('板缝积灰');dark=M('灰缝');steel=M('氧化金属');rock=M('斧凿面');white=M('汉白玉')
random.seed(4719)
def smooth(o):
 o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def subdiv(o,n=1):
 q=o.modifiers.new('柔化','SUBSURF');q.levels=q.render_levels=n;return o
def curve(pts,m,r=.008,n=8):
 # parallel transport for a continuous rounded stroke
 v=[];f=[];X=None
 for i,pt in enumerate(pts):
  T=(Vector(pts[min(len(pts)-1,i+1)][:3])-Vector(pts[max(0,i-1)][:3])).normalized()
  X=T.orthogonal().normalized() if X is None else (X-X.dot(T)*T).normalized()
  A=T.cross(X)
  R=float(pt[3] if len(pt)>3 else r)
  v.extend([Vector(pt[:3])+R*(X*cos(t)+A*sin(t)) for t in np.arange(n)*tau/n])
  if i:
   for j in range(n):
    a=(i-1)*n+j;k=(i-1)*n+(j+1)%n;f.append((a,k,k+n,a+n))
 part(v,f+[tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))],m)
collection('腾飞塔 · 石雕精修')
hide(old('X3 · 女神 · 发髻'))
Y=211.25;Z=-1.07
ivory=mat('石膏白玉','e6e0d8',1.81,.78,.03,.0019)
fold=mat('雕纹阴面','a69e94',3,.8,.02,.002)
shade=mat('雕像 · 眼睑阴影','857f77',2,.8,0,.001)
def surf(rows,n=96,func=None):
 v=[]
 for h,w,d,c in rows:
  for i in range(n):
   t=i*tau/n;x=w*sin(t);y=c+d*cos(t)
   if func:x,y,h1=func(x,y,h,t)
   else:h1=h
   v.append((x,Y+y,Z+h1))
 part(v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(rows)-1) for j in range(n)],ivory)
def interp(rows,n):
 a=np.array(rows);return [[h]+[np.interp(h,a[:,0],r) for r in a.T[1:]] for h in np.linspace(a[0,0],a[-1,0],n)]
def torso(x,y,h,t):
 u=abs(x)
 if cos(t)>0:
  y+=.051*exp(-((u-.164)/.127)**2-((h-4.813)/.135)**2)-.024*exp(-((h-4.7-.04*cos(8*x))/.03)**2)
  y+=.009*exp(-((h-5.103+.15*abs(x))/.018)**2)
  if h<4.31:y+=.013*cos(16*t+.44*sin(h*6))*(1.03-(h-3.4))
 return x,y,h
surf(interp([(3.32,.48,.29,.224),(3.57,.455,.325,.22),(3.95,.407,.26,.211),(4.19,.334,.225,.217),(4.3,.316,.218,.22),(4.51,.324,.242,.222),(4.72,.367,.245,.226),(4.88,.398,.244,.219),(5.12,.42,.197,.208),(5.19,.392,.169,.211),(5.29,.169,.132,.22),(5.344,.137,.13,.22),(5.57,.125,.126,.22)],98),96,torso)
surf([(4.189,.337,.229,.22),(4.21,.339,.232,.22),(4.29,.325,.226,.22),(4.301,.317,.223,.22)])
for sign in [-1,1]:
 loft([(sign*x,Y+y,Z+h,w,d) for h,x,y,w,d in [(3.495,.091,.582,.069,.035),(3.564,.093,.616,.077,.049),(3.68,.122,.602,.081,.063),(3.735,.144,.594,.079,.076),(3.96,.22,.531,.085,.096),(4.176,.31,.444,.108,.112),(4.383,.372,.363,.104,.108),(4.52,.394,.30,.094,.099),(4.73,.408,.247,.119,.119),(5.03,.411,.222,.119,.136),(5.146,.398,.218,.102,.119),(5.19,.36,.214,.054,.082),(5.211,.312,.207,.032,.054)]],ivory,38)
 for i in range(4):
  x=sign*(.038+i*.036)
  curve([(x+sign*.011,Y+.642,Z+3.59,.023),(x,Y+.635,Z+3.502,.021),(x-sign*.007,Y+.613,Z+3.394+.009*abs(i-1),.017),(x-sign*.009,Y+.595,Z+3.38+.012*abs(i-1),.008)],ivory,n=12)
 curve([(sign*.057,Y+.609,Z+3.702,.032),(sign*.016,Y+.645,Z+3.629,.026),(sign*.011,Y+.638,Z+3.568,.014)],ivory)
 for i in range(6):
  curve([(sign*(.018+.024*i),Y+.447,Z+4.29,.006),(sign*(.016+.025*i),Y+.451,Z+4.195,.006)],ivory)
subdiv(smooth(flush('女神 · 肩颈、双臂、手指、束腰与裙褶')))
faceRows=[(5.446,.022,.051,.322),(5.46,.061,.102,.301),(5.49,.096,.136,.277),(5.55,.146,.167,.25),(5.62,.174,.188,.236),(5.68,.185,.196,.228),(5.76,.18,.196,.226),(5.83,.185,.196,.221),(5.91,.166,.175,.201),(5.96,.11,.127,.203),(6,.01,.015,.203)]
def sculpt(x,y,h,t):
 if cos(t)>0:
  def g(a,b,w,d):return exp(-((abs(x)-a)/w)**2-((h-b)/d)**2)
  y+=.02*g(.094,5.663,.053,.048)-.023*g(.079,5.743,.052,.026)+.014*g(.073,5.782,.071,.018)+.034*g(0,5.704,.023,.065)+.047*g(0,5.644,.026,.021)+.022*g(.029,5.632,.014,.014)-.015*g(.018,5.622,.009,.008)+.013*g(0,5.586,.048,.01)+.019*g(0,5.557,.047,.014)+.013*g(0,5.49,.055,.028)
 return x,y,h
surf(interp(faceRows,144),144,sculpt)
for sign in [-1,1]:
 ball(sign*.18,Y+.214,Z+5.65,.028,.043,.06,ivory)
 ball(sign*.079,Y+.382,Z+5.736,.047,.02,.018,ivory)
 for k in (-1,1):
  curve([(sign*(.077+.046*u),Y+.403-.022*u-.008*u*u,Z+5.735+k*(1-u*u)*(.014 if k==1 else .009)+.005*u,.003+.005*(1-u*u)) for u in np.linspace(-1,1,19)],ivory)
 curve([(sign*(.08+.062*u),Y+.418-.027*u-.012*u*u,Z+5.777+.013*(1-u*u)+.004*u,.002+.004*(1-u*u)) for u in np.linspace(-1,1,17)],ivory)
 curve([(sign*(.079+.042*u),Y+.406-.021*u-.009*u*u,Z+5.734+.011*(1-u*u)+.005*u,.0025) for u in np.linspace(-1,1,14)],fold)
 ball(sign*.021,Y+.449,Z+5.624,.008,.004,.0037,shade,9)
curve([(u*.062,Y+.43-.022*u*u,Z+5.572+.007*u*u-.002*cos(6*u),.001+.003*(1-u*u)) for u in np.linspace(-1,1,26)],shade)
smooth(flush('女神 · 眉弓眼睑、鼻翼与唇线'))
# swept, undercut hair, turned back above the ears
def hair(t,u):
 front=(1+cos(t))*.5
 h0=5.395+.511*front**1.15+.047*sin(2*t)-.026*cos(4*t+.6)
 a=u*pi*.5;w=.239*(1-.17*front)*cos(a)
 return (w*sin(t)-.038*sin(a),Y+.194+.243*cos(t)*cos(a)-.044*sin(a),Z+h0+(6.037-h0)*sin(a))
v=[hair(t,u) for u in np.linspace(0,1,26) for t in np.linspace(-pi,pi,145)]
part(v,[tuple(reversed(f)) for f in grid(144,25)],ivory)
for j in range(7):
 curve([(*hair(t,.009+j*.021),.011 if j==0 else .0038) for t in np.linspace(-pi,pi,145)],ivory)
for j in range(18):
 curve([(*hair(j*tau/18+.29*u,u),.0018) for u in np.linspace(.029,.92,27)],ivory)
o=smooth(flush('女神 · 偏分与回卷发梢'));q=o.modifiers.new('石雕发缘','SOLIDIFY');q.thickness=.012


collection('东园 · 水岸更新')
def ground(y):return -y/80-.03
def filterParts(o,fn):
 bm=bmesh.new();bm.from_mesh(o.data)
 rem=[f for f in bm.faces if fn(f.calc_center_median(),o.data.materials[f.material_index].name,len(f.verts))]
 bmesh.ops.delete(bm,geom=rem,context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
filterParts(old('X3 · 东园'),lambda p,m,k:p.y<180.5 and 81<p.x<112 and '浅池' not in m and k<30)
filterParts(old('X3 · 林缘'),lambda p,m,k:abs(p.x)>64 and k>3)
lake=np.loadtxt(D/'lake96').tolist()
def shrub(x,y,z,h):
 o=obj('常绿灌木',old('馆前绿篱').data);o.location=(x,y,z);o.scale=(h*U(.86,1.45),h*U(.95,1.33),h);o.rotation_euler.z=U(0,tau)
def cluster(x,y,n,r):
 for k in range(n):
  t=U(0,tau);R=r*sqrt(random.random());X=x+R*cos(t);B=y+R*sin(t)
  shrub(X,B,ground(B)-.048,U(.51,1.55)*(1.26-.61*R/r))
for x,y,r in [(86,182,3.6),(103,168.3,2.9),(92,182,2.5),(109,165,2.4),(-91,186,4),(-112,184,3.6),(-92,195,5),(-105,215,3.1),(-110,218,3.9),(90,156,3.8),(86,159,2.3),(100,174,2.16),(111,157,4)]:
 cluster(x,y,15,r)
def chip(x,y,z,w,d,h,m,n=8):
 t0=U(0,tau);points=[];slope=U(-.38,.38)
 for j in range(n):
  a=j*tau/n;r=U(.75,1.22);points.append((w*cos(a)*r,d*sin(a)*r))
 v=[]
 for r,u in [(1,-.73),(1,.17),(.71,.84),(.32,1)]:
  for X,B in points:
   k=r*U(.83,1.16);v.append((x+k*(X*cos(t0)-B*sin(t0)),y+k*(B*cos(t0)+X*sin(t0)),z+h*(u+U(-.19,.16)+slope*X/w)))
 part(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)]+[tuple(range(n*3,n*4))],m)
shale=[mat('湖石'+str(i),col,6,.86,0,.036) for i,col in enumerate(['756659','796f64','594e3b','786e55','574f45','948a79','575449'])]
reeds=[mat('水草'+str(i),col,6,.8) for i,col in enumerate(['646927','8b8736','495023','947435','4a5e27'])]
for a,B in zip(lake,lake[1:]):
 dx,dy=B[0]-a[0],B[1]-a[1];L=hypot(dx,dy);n=ceil(L/.36)
 for i in range(n):
  x=a[0]+dx*i/n;y=a[1]+dy*i/n
  chip(x,y,-1.999,.58,.45,.27,random.choice(shale))
  for j in range(11):
   r=U(.052,.255);chip(x+U(-.45,.45),y+U(-.42,.42),-1.868,r,r*U(.44,.87),r*.87,random.choice(shale),6)
  if random.random()<.38:
   for j in range(54):
    X=x+U(-.28,.28);B1=y+U(-.21,.21);z=-1.88;h=U(.16,.78);b1=U(-.25,.25);c=U(-.22,.22)
    part([(X-.009,B1,z),(X+.008,B1,z),(X+.008+b1*.32,B1+c*.32,z+h*.69),(X+b1,B1+c,z+h),(X-.009+b1*.32,B1+c*.32,z+h*.69)] ,[(0,1,2,4),(2,3,4)],random.choice(reeds))
o=flush('杂色块石、砾滩与水草')
# fine abrasion without polishing the fracture faces
q=o.modifiers.new('石角风化','BEVEL');q.width=.006;q.segments=1
bridgeStone=[mat('桥石'+str(i),v,4,.74,.02,.005) for i,v in enumerate(['988f7e','aaa18d','a59e96','b6aea3','9d9892'])]
def bp(t,u,h=0):
 return (98-4*t+.86824*u,160+7*t+.49614*u,-1.79+.784*sin(t*pi)-.11*t+h)
for j in range(44):
 a=j/44;B=(j+1)/44
 def point(t,u,h):
  x,y,z=bp(t,u,h);return x,y,z
 def slab(l,r,d,h,m,sep=.00025):
  part([point(t,u,k) for k in (d,h) for t,u in [(a+sep,l),(a+sep,r),(B-sep,r),(B-sep,l)]],F,m)
 slab(-1.18,1.18,-.434,-.075,clad,0)
 for sign in [-1,1]:
  slab(sign*1.067-.137,sign*1.067+.137,-.41,.073,random.choice(bridgeStone))
  slab(sign*1.203-.033,sign*1.203+.033,-.163,-.093,dark)
  slab(sign*1.209-.045,sign*1.209+.045,-.117,.048,stone)
 slab(-.925,.925,-.075,U(.001,.011),random.choice(bridgeStone),.00062)
for sign in [-1,1]:
 for i in range(9):
  t=i/8
  for z,w,h in [(.058,.242,.096),(.153,.176,.683),(.835,.216,.06),(.895,.191,.048)]:
   x,y,k=bp(t,sign*1.062,z);box(x,y,k,w,w,h,random.choice(bridgeStone),atan2(4,7))
  x,y,k=bp(t,sign*1.062,.943);ball(x,y,k,.082,.082,.05,stone,10)
 for i in range(8):
  for j in range(1,5):
   t=(i+j/5)/8;x,y,z=bp(t,sign*1.062,.24);box(x,y,z,.074,.071,.45,stone,atan2(4,7))
  for h in [.197,.66,.752]:
   rod(bp(i/8,sign*1.062,h),bp((i+1)/8,sign*1.062,h),.068 if h!=.752 else .087,random.choice(bridgeStone),12)
flush('石拱、压边、望柱与双层栏板',.007)
for a,B in [((98,160),(106,152)),((94,167),(92,171)),((92,171),(90.6,178)),((90.6,178),(95,182))]:
 dx,dy=B[0]-a[0],B[1]-a[1];L=hypot(dx,dy);n=ceil(L/.59)
 for i in range(n):
  for j in range(4):
   x=a[0]+dx*(i+.5)/n+(j-1.5)*.624*dy/L;y=a[1]+dy*(i+.5)/n-(j-1.5)*.624*dx/L
   box(x,y,ground(y)+.011,L/n-.006,.617,.134+U(-.004,.004),random.choice(bridgeStone),atan2(dy,dx))
for x,y in [(94,167),(98,160),(92,171),(90.6,178)]:
 cyl(x,y,ground(y)+.05,1.27,.115,stone)
flush('桥头分块汀步',.007)
for j in range(300):
 t=U(0,tau);r=U(.1,3.9);x=87.3+r*.37*cos(t);y=171+r*sin(t)
 if j<110:x=105.4+1.7*cos(t)*r/4;y=157+2.4*sin(t)*r/4
 r=U(.048,.145)
 part([(x,y,-1.824)]+[(x+r*cos(a),y+r*sin(a),-1.829+U(0,.004)) for a in np.linspace(t,t+5.9,15)],[(0,k,k+1) for k in range(1,15)],random.choice(reeds))
flush('浮叶')


import json
collection('北馆 · 立面与原题')
for n in '图书馆':hide(b.data.objects[n])
redwood=mat('枣红窗框','582a30',4,.56,.29,.0012)
shell=mat('旧瓷砖','c4bdb3',.82,.74,.035,.002)
blue=mat('蓝底','112d4d',3,.54,.23,.0015)
gold=mat('金字','e5be73',5,.46,.53,.001)
def imageMat(key,rough=.5):
 m=mat('影像取样 '+key,'aaaaaa',6,rough,.09,.0007,key)
 return m
def imagePanel(x,y,z,w,h,m):
 return mesh('窗间取样',[(x+w/2,y,z),(x-w/2,y,z),(x-w/2,y,z+h),(x+w/2,y,z+h)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)])
# granite-clad piers define five entrances, two blind bays
door=imageMat('door');side=imageMat('sglass')
for j in range(-2,3):
 x=3.145*j
 imagePanel(x,102.605,4.14,2.61,11.26,imageMat('bay'+str(2-j)))
 imagePanel(x,102.602,.15,2.61,3.13,door)
 box(x,102.64,3.28,2.61,.38,.86,shell)
 for k in range(13):box(x,102.659,4.16+.926*k,2.62,.125,.064,redwood)
 for sign in [-1,1]:
  box(x+.866*sign,102.65,4.14,.067,.133,11.27,redwood)
  box(x+sign*.75,102.66,.15,.092,.147,3.13,redwood)
  box(x+sign*.754,102.84,1.27,.05,.114,.48,steel)
  box(x+sign*.44,102.848,1.54,.63,.06,.044,steel)
 box(x,102.64,.15,.096,.13,3.13,redwood)
 box(x,102.66,2.67,2.61,.1,.083,redwood)
 for k in range(3):box(x+(k-1)*.68,102.836,3.28,.014,.012,.85,clad)
for sign in [-1,1]:
 imagePanel(sign*10.66,102.603,.11,2.89,15.31,side)
 for j in range(18):box(10.66*sign,102.681,.14+j*.888,2.89,.126,.072,redwood)
 for j in range(4):box(10.66*sign+(j-1.5)*.726,102.672,.14,.064,.137,15.25,redwood)
 for x,w in [(1.57,.616),(4.718,.616),(8.485,1.581),(13.27,2.32)]:
  box(x*sign,102.68,.106,w,.873,15.41,shell)
  for k in range(15):
   box(x*sign,103.125,.15+1.04*k,w,.016,.013,clad)
   for i in [-1,1]:box(x*sign+i*w*.5,102.69,.15+1.04*k,.012,.85,.013,clad)
  if w>1:box(x*sign,103.124,.15,.016,.013,15.38,clad)
 for k in range(11):
  x=sign*(16.39+k*3.76)
  for z in [.32,4.27,8.23,12.18]:
   box(x,101.91,z,3.25,.48,.116,stone)
   for j in [-1,1]:box(x+j*.94,101.93,z,.048,.13,2.53,steel)
 for k in range(12):box(sign*(14.54+3.76*k),101.9,.1,.31,.65,15.43,shell)
for j in range(94):
 box((j-46.5)*1.16,102.18,15.45,1.153,2.72,.875,shell)
box(0,102.34,15.39,108.99,2.45,.067,clad)
for j in range(17):cyl((j-8)*1.86,103.24,15.34,.079,.056,dark,16)
flush('北馆 · 五跨门厅、窗棂、挑檐与附壁柱',.009)
for j,cont in enumerate(json.loads((D/'glyph.json').read_text())):
 x=(1-j)*3.145
 box(x,102.857,6.45,2.307,.198,2.47,blue)
 for sg in [-1,1]:box(x+sg*.976,102.75,6.38,.084,.28,2.61,redwood)
 d=b.data.curves.new('原迹'+str(j),'CURVE');d.dimensions='2D';d.fill_mode='BOTH';d.extrude=.042;d.bevel_depth=.007
 for poly in cont:
  spl=d.splines.new('POLY');spl.points.add(len(poly)-1)
  for pt,(u,v) in zip(spl.points,poly):pt.co=((u/200-.5)*2.3,(.5-v/228)*2.45,0,1)
  spl.use_cyclic_u=True
 o=obj('北馆 · '+'图书馆'[j],d);o.location=(x,103.012,7.694);o.rotation_euler=(pi/2,0,pi);d.materials.append(gold)
flush('蓝底独立牌匾',.018)
# front terrace
for sign in [-1,1]:
 x=10.54*sign
 box(x,104.83,.15,3.28,3.06,.26,dark)
 box(x,104.83,.408,2.09,1.91,.82,clad);box(x,104.83,1.219,2.19,1.98,.11,stone)
 box(x,104.83,1.33,1.62,1.57,.135,ivory)
 for i in range(13):shrub(x+U(-1.36,1.36),106.07,.341,U(.42,.66))
 for i in range(10):shrub(x+sign*1.35,103.63+i*.238,.26,.55)
 for i in range(31):shrub(sign*U(13.1,25),U(103.3,106),.03,U(.48,1.43))
 for i in range(13):shrub(sign*U(9.6,15),U(105.4,107.4),-.26,U(.41,.75))
 box(8.43*sign,104.26,.15,.47,.45,.87,black if 'black' in globals() else dark)
 box(8.43*sign,104.26,1.07,.54,.51,.081,steel)
 for j in range(12):box(8.43*sign+(j-5.5)*.037,104.5,.23,.016,.02,.66,steel)
 box(sign*12.12,106.72,-1.36,.41,8.08,1.79,stone)
 box(sign*12.12,106.72,.426,.486,8.16,.053,shell)
for j in range(10):
 for i in range(24):box(i-11.5,106.47+j*.44,.014-j*.148,.995,.436,.018,random.choice(bridgeStone))
for k in range(5):
 for j in range(27):box(j*.62-8.06,103.49+.608*k,.149,.616,.604,U(.009,.015),random.choice([shell,shell,stone]))
flush('北馆 · 台阶、侧墙、灯箱与石台',.005)
# Two statuary groups. Torch to viewer left, drapery and books to viewer right
for sign in [1,-1]:
 X=10.54*sign;Y=104.83;Z=1.465
 def sculpture(rows,pleat=.0):
  v=[];n=52
  for z,x,y,w,d in rows:
   for t in np.arange(n)*tau/n:
    r=1+pleat*(sin(10*t+z*.98)+.45*sin(19*t-z*3))
    v.append((X+x+w*sin(t)*r,Y+y+d*r*cos(t),Z+z))
  part(v,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(rows)-1) for i in range(n)]+[tuple(range(n)),tuple(reversed(range(len(v)-n,len(v))))],ivory)
 for sg in [-1,1]:
  x=sg*.207
  ball(X+x,Y+.059,Z+.073,.111,.224,.089,ivory)
  sculpture([(.064,x,0,.087,.103),(.29,x,0,.079,.089),(.64,x,.021,.116,.116),(.91,x,.089,.135,.127),(1.44,x*.72,.015,.179,.172),(1.69,x*.68,.015,.195,.176)])
 if sign<0:
  sculpture([(.62,0,0,.556,.38),(.73,0,0,.546,.381),(1.19,.034,.02,.402,.28),(1.76,0,0,.283,.223),(1.88,0,0,.24,.19)],.064)
  box(X+.554,Y-.09,Z,.39,.531,.52,ivory)
  for k in range(3):box(X+.554,Y-.09,Z+.52+k*.076,.412,.56,.069,ivory,.09*k)
  # raised, faceted cogwheel on the lower plinth
  rod((X+.55,Y-.087,Z+1.064),(X+.55,Y+.14,Z+1.064),.297,ivory,36)
  rod((X+.55,Y+.14,Z+1.064),(X+.55,Y+.18,Z+1.064),.108,ivory,20)
  for k in range(12):
   t=tau*k/12
   box(X+.55+.308*cos(t),Y+.05,Z+1.02+.308*sin(t),.091,.193,.099,ivory)
  flush('书册与齿轮',.012)
 else:
  ball(X-.494,Y-.11,Z+.84,.317,.313,.317,ivory)
  sculpture([(.01,-.45,-.13,.33,.27),(.21,-.46,-.116,.245,.236),(.64,-.487,-.12,.165,.15)],.04)
  for sg in [-1,1]:
   sculpture([(.13,sg*.203,0,.136,.145),(.53,sg*.203,0,.158,.146),(1.17,sg*.166,0,.185,.193),(1.69,sg*.148,0,.167,.215)],.044)
 sculpture([(1.49,0,0,.325,.221),(1.75,0,0,.249,.18),(1.82,0,0,.269,.19),(1.93,0,0,.289,.207),(2.26,0,0,.378,.225),(2.486,0,0,.423,.196),(2.55,0,0,.336,.169),(2.65,0,0,.126,.115),(2.83,0,0,.116,.108)],.026)
 sculpture([(1.75,0,0,.276,.207),(1.82,0,0,.282,.207)])
 # diagonal pleated mantle
 for k in range(9):
  curve([(X-.387+.772*t,Y+.243-.143*(2*t-1)**2,Z+1.955+k*.043+.232*t-.06*sin(t*pi),.046+.009*sin(4*t+k)) for t in np.linspace(0,1,21)],ivory)
 sculpture([(1.718,0,0,.302,.246),(1.75,0,0,.318,.252),(1.814,0,0,.305,.248)],.023)
 if sign>0:
  for j in [-1,1]:
   sculpture([(.096,j*.196,.007,.173,.195),(.177,j*.193,0,.159,.184),(.87,j*.19,0,.213,.213),(1.424,j*.165,0,.207,.249),(1.71,j*.143,0,.169,.229),(1.793,j*.141,0,.138,.216)],.061)
 else:
  for j in range(17):
   a=tau*j/17
   curve([(X+u*sin(a+.14*z),Y+v*cos(a+.14*z),Z+z,r) for z,u,v,r in [(.63,.553,.385,.014),(.99,.47,.331,.028),(1.39,.338,.263,.021),(1.767,.268,.213,.013)]],ivory)
 for j in [-1,1]:
  sculpture([(2.226,j*.413,.042,.114,.109),(2.31,j*.39,.03,.168,.157),(2.438,j*.349,.019,.147,.164),(2.492,j*.281,.036,.103,.108)],.094)

 if sign>0:
  arms=[[(.325,0,2.461),(.446,.1,2.62),(.464,.17,2.91),(.478,.191,3.161)],[(-.33,0,2.46),(-.485,.05,2.185),(-.539,.087,1.921),(-.554,.141,1.612)]]
  rod((X+.48,Y+.19,Z+2.96),(X+.48,Y+.19,Z+3.61),.036,ivory)
  sculpture([(3.5,.48,.19,.037,.037),(3.61,.48,.19,.123,.123),(3.69,.48,.19,.081,.081),(3.81,.426,.19,.035,.034),(3.955,.51,.19,.003,.003)])
 else:
  arms=[[(.33,0,2.46),(.443,.03,2.151),(.497,.09,1.93),(.58,.13,1.547)],[(-.33,0,2.456),(-.524,.13,2.148),(-.37,.236,2.056),(-.198,.281,2.302)]]
  box(X-.245,Y+.244,Z+2.17,.256,.092,.34,ivory,.24);flush('石像 · 书本',.011)
 for arm in arms:
  curve([(X+x,Y+y,Z+z,r) for (x,y,z),r in zip(arm,[.139,.107,.087,.065])],ivory,n=20)
  x,y,z=arm[-1];ball(X+x,Y+y,Z+z,.078,.071,.107,ivory)
  if z<1.9:
   for i in range(4):curve([(X+x+.031*(i-1.5),Y+y+.033,Z+z-.056),(X+x+.031*(i-1.5),Y+y+.052,Z+z-.173+.008*i)],ivory,.017)
 # Small carved heads reuse the sculpted stone face, with separately placed hair.
 for n in ['眉弓','偏分']:
  a=old('X4 · 女神 · '+n);o=obj('北馆 · 石像五官',a.data);o.scale=(.94,.94,.94)
  o.location=(X,Y-211.47*.94,Z+2.716-(5.446-1.07)*.94)
  if sign>0 and n=='偏分':hide(o)
 if sign>0:
  ball(X,Y-.067,Z+3.066,.192,.189,.149,ivory)
  for k in range(14):ball(X+.165*cos(k*.45),Y-.051+.153*sin(k*.45),Z+3.092+U(-.026,.024),.046,.043,.068,ivory,9)
 smooth(flush('北馆 · '+('火炬与地球' if sign>0 else '书卷与花束')))

collection('植被与路面')
# leafy sprigs are instanced, clustered in tufts with mixed orientations
leafm=[mat('新老叶 '+str(j),c,7,.74,.02,.001) for j,c in enumerate(['505b2a','485326','697330','899143','384e22','94a154'])]
for j in range(930):
 a=U(0,tau);h=U(.09,.94);r=sqrt(1-h*h)*U(.52,.8)
 x=r*cos(a);y=r*sin(a);z=h*.77+U(.0,.091)
 for k in range(3):
  t=a+k*2.08;w=U(.016,.037);l=U(.04,.105);u=x+l*cos(t);v=y+l*sin(t)
  part([(x,y,z),(u-w*sin(t),v+w*cos(t),z+.024),(u+l*cos(t),v+l*sin(t),z+U(.021,.108)),(u+w*sin(t),v-w*cos(t),z+.019),(u,v,z+.039)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],random.choice(leafm))
tuft=flush('叶丛母体');hide(tuft)
def bunch(x,y,z,r,h):
 o=obj('沿岸地被',tuft.data);o.location=(x,y,z);o.scale=(r,r*U(.67,1.12),h);o.rotation_euler.z=U(0,tau)
for x,y,r in [(101.9,168.9,2.2),(91,157,3.1),(96.6,175.5,2.1),(99,171.8,1.6),(90.8,165.9,1.24),(108,164,1.4),(87,180,3.3),(-105,215,2.6),(-109,185,3.8)]:
 for j in range(22):
  t=U(0,tau);a=r*sqrt(random.random());X=x+a*cos(t);B=y+a*sin(t)
  bunch(X,B,ground(B),U(.49,1.23),U(.76,1.57)*(1.47-.79*a/r))
for i in range(174):
 t=tau*i/174;r=9.25-2.31*abs(sin(3*t))**.73
 x=-121+r*cos(t);y=-205+r*sin(t);y+=410
 for l in [-.42,.42]:bunch(x+l*cos(t),y+l*sin(t),ground(y)+.49,U(.52,.87),U(.48,.79))
for sg in [-1,1]:
 for j in range(36):
  x=sg*U(9.09,12.5);y=U(105.69,106.58);bunch(x,y,.25,U(.33,.57),U(.69,.92))
 for j in range(70):
  x=sg*U(12.62,24.3);y=U(104.27,106.59);bunch(x,y,.01,U(.57,1.08),U(.86,1.49))
 for j in range(49):
  x=sg*U(17.92,19.63);y=148+j*1.44;bunch(x,y,ground(y)+.23,U(.73,1.4),U(.9,1.64))
# fill clipped path corners with sediment and plantings
for x,y in [(100.3,168.8),(98.4,170.3),(101,158.1),(88.5,162.1),(94.8,169.7)]:
 for j in range(6):
  u=x+U(-.5,.5);v=y+U(-.5,.5);bunch(u,v,ground(v),U(.31,.73),U(.49,.92))
for i in range(19):
 for j in range(64):
  x=(j-31.5)*.61;y=110.93+i*.681
  box(x,y,ground(y)-.071,.604,.675,.109+U(.001,.006),random.choice([stone,shell,stone,stone,stone,*bridgeStone]))
flush('北馆 · 前坪异色地砖')
# breakup through localized albedo, narrow runoff and dirt accumulating in contact zones
def node(t,k,x,y):
 n=t.nodes.new('ShaderNode'+k);n.location=(x,y);return n
def weather(m,flat=False):
 if not m or not m.use_nodes:return
 t=m.node_tree;p=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not p:return
 L=t.links.new;base=p.inputs[0];left=base.links[0].from_socket if base.links else None
 def modulate(v,amt):
  nonlocal left
  q=node(t,'MixRGB',x0+770,y);q.blend_type='MULTIPLY';q.inputs[0].default_value=amt
  if left:L(left,q.inputs[1])
  else:q.inputs[1].default_value=base.default_value
  L(v,q.inputs[2]);left=q.outputs[0]
 x0=p.location.x-1370;y=p.location.y-1700
 geo=node(t,'NewGeometry',x0-236,y)
 for j,(sc,lo,hi,fac) in enumerate([((2.7,2.7,.31) if not flat else (.39,.39,.48),.28,.54,.34),((18,18,1.06) if not flat else (7,7,7),.35,.53,.26)]):
  v=node(t,'VectorMath',x0,y);v.operation='MULTIPLY';v.inputs[1].default_value=sc;L(geo.outputs[0],v.inputs[0])
  a=node(t,'TexNoise',x0+223,y);a.inputs['Scale'].default_value=1.33;a.inputs['Detail'].default_value=6;a.inputs['Roughness'].default_value=.68;L(v.outputs[0],a.inputs[0])
  r=node(t,'ValToRGB',x0+461,y);r.color_ramp.elements[0].position=lo;r.color_ramp.elements[0].color=(.19,.145,.089,1);r.color_ramp.elements[1].position=hi
  L(a.outputs[0],r.inputs[0]);modulate(r.outputs[0],fac);y-=400
 ao=node(t,'AmbientOcclusion',x0+479,y);ao.samples=3;ao.only_local=False;ao.inputs['Distance'].default_value=.21 if flat else .39
 modulate(ao.outputs['AO'],.43);L(left,base)
 if not p.inputs['Roughness'].links:p.inputs['Roughness'].default_value=max(.58,p.inputs['Roughness'].default_value)
 if not p.inputs['Normal'].links:
  n=node(t,'Bump',x0+1040,y);n.inputs['Distance'].default_value=.008;n.inputs['Strength'].default_value=.26;L(a.outputs[0],n.inputs['Height']);L(n.outputs[0],p.inputs['Normal'])
 m['X4']='分尺度雨渍与接缝积灰'
for m in list(b.data.materials):
 n=m.name
 if n in ['tile','grey','stone','cap','beige','ivory','entrytile','travertine','basalt','sandred','jasper','rose','brick','roof','ridge','slate','X4 · 旧瓷砖','X3 · 暖灰面砖','X3 · 旧不锈钢 · 锻纹','X4 · 石膏白玉'] or n.startswith(('X3 · 洞石','X4 · 桥石')):weather(m)
 if n in ['road','pave','PR · 院前停车坪','X3 · 雨浸灰麻','X3 · 旧红铺地','X3 · 砂砾','X3 · 草坪深浅','lawn'] or n.startswith('X3 · 红石 '):weather(m,True)
# North elevation, observed curtain glass and actual spandrel colours from photo 22
collection('主楼 E · 幕墙细部')
mids=[imageMat('ef'+str(i),.42 if i<3 else .61) for i in range(4)]
for j in range(2):
 z=18.31+j*24.195
 imagePanel(0,-226.978,z,7.57,24.18,mids[0])
 for sg in [-1,1]:
  imagePanel(sg*5.697,-227.881,z,sg*3.78,24.18,mids[1])
  imagePanel(sg*16.34,-226.838,z,sg*2.82,24.18,mids[2])
for sg in [-1,1]:
 imagePanel(sg*16.34,-226.838,66.71,sg*2.82,21.54,mids[2])
 for k in range(4):
  z=24.58+k*16.69
  box(sg*16.42,-226.43,z,3.01,.38,.98,M('暖灰面砖'))
 for k in range(7):
  z=19.73+k*6.94
  for j in range(6):box(sg*9.44,-226.98,z+.162*j,1.96,.277,.079,steel)
for v in old('E02 ·').data.vertices:
 x,y,z=v.co
 if 79.99<z<86.11 and hypot(x,y+239)<8.03:
  v.co=(x*.896,-239+(y+239)*.896,z)
old('E02 ·').data.update()
for n in ['X3 · 格缝','X3 · 中部凸窗']:
 o=old(n)
 for v in o.data.vertices:
  x,y,z=v.co
  if 79.9<z<81.3 and hypot(x,y+239)<8.03:v.co=(x*.896,-239+(y+239)*.896,z)
 o.data.update()
for j in range(5):
 box(0,-225.024-.115*j,71.62-.172*j,22.9-j*.58,.249,.094,shell)
flush('北面 · 外侧梁带及檐口',.012)

collection('日常 · 步行与小憩')
people=list({o.data.name:o.data for o in s.objects if o.name.startswith('师生')}.values())
walkers=[d for d in people if 'walking' in d.name]
def human(x,y,z,t,d=None,k=None):
 d=d or random.choice(people);o=obj('师生 · '+d.name,d);o.location=(x,y,z);o.rotation_euler.z=t;o.scale=(k or U(.92,1.06),)*3;return o
def group(x,y,z,t=0,count=2):
 for j,d in enumerate(random.sample(people,count)):
  r=j-(count-1)/2;human(x+r*cos(t)*.88,y+r*sin(t)*.88+U(-.16,.16),z,t+U(-.5,.5),d)
for o in list(s.objects):
 if o.name.startswith('师生'):
  x,y,z=o.location
  if 103<y<123 and abs(x)<23:hide(o)
  if y>432 and abs(x)<16 and random.random()<.32:hide(o)
for x,y,z,t,n in [
 (4.3,104.7,.163,.25,2),(-6.1,105,.162,-.2,1),(-.59,103.68,.16,2.82,1),
 (1.73,112.72,-1.409,2.75,2),(-6.3,114,-1.41,.19,2),(-13.9,115,-1.43,2.23,1),(12.74,117,-1.47,1.2,2),
 (1.96,-41.2,4.51,3.42,2),(-2.32,-40.6,4.51,.91,1),(-1.2,-39.42,4.51,2.84,1),
 (-14.47,-585.63,3.95,2.85,2),(10.6,-586,3.95,-2,3),(-6.1,-589.03,3.95,1.4,2),
 (14.1,-582,3.93,.78,1),(-11.7,-578.7,3.93,2.96,1),
 (-21.4,438.4,-5.32,.81,2),(17.4,436.1,-5.32,2.3,2),
 (-3.23,223.2,-1.685,3,2),(5.58,226.4,-1.69,1.51,1),(-9.15,229.1,-1.69,.06,2),
 (-3.2,233.4,-1.69,-1.62,1),(7.71,239.1,-1.69,2.3,2),(-3.2,213.42,-1.058,1.82,1),
 (-8.62,218.26,-1.69,1.67,1),(5.54,215.8,-1.06,-2.86,2),
 (15.26,194.8,-1.51,.43,2),(15.1,182.35,-1.51,2.96,1),(-15.74,172.4,-1.51,.34,2),
 (-14.94,201.6,-1.51,3.07,1),(16,155,-1.51,2.66,2),
 (7.8,142.6,ground(142.6)+.151,2.91,2),(-11.9,140.5,ground(140.5)+.151,2.7,1),
 (7.5,-510,7.24,3.29,2),(-7.6,-501,7.244,.29,2),(-3.5,-490.5,7.23,.17,2),
 (58.94,-513.4,4.2,1.27,2),(51,-516,3.99,1.56,1),
 (-120.8,192.8,ground(192.8)+.21,2.97,2),(-109,208,ground(208)+.21,2.1,1),
 (121.8,223,ground(223)+.17,.9,2),(86,189.6,ground(189.6)+.17,2.2,1),
 (-11.75,-91.3,4.09,.2,3),(4.6,-98,4,.66,2),(-5.7,-113,3.96,2.99,2)]:
 group(x,y,z,t,n)
human(*bp(.45,-.18,.014),-2.65,walkers[1],.99)
human(*bp(.83,.47,.017),.51,walkers[0],1.01)
for j in range(6):
 sg=random.choice([-1,1]);x=sg*U(3,16);y=U(436,443);human(x,y,-5.322,U(-pi,pi))
# articulated seated variants, reuse source UVs and materials
seated=[]
for n in ['woman-in-jeans','man-in-varsity-jacket','young-man-in-white-t-shirt','chinese-woman-in-casual-clothes']:
 d=b.data.meshes[n].copy();d.name='X4 · 坐姿 '+n
 for v in d.vertices:
  x,y,z=v.co;k=.447 if 'woman' in n else .478;h=k+.406
  if z<=k:v.co=(x,y-.403,z)
  elif z<h and abs(x)<.212:
   t=(z-k)/(h-k);a=sin(pi*t)
   v.co=(x,(t-1)*.403+y*(1-a),k+.083*t-y*a)
  else:v.co=(x,y+.062*(z-h),z-h+k+.083)
 d.update();seated.append(d)
for j,(x,y) in enumerate([(-127,220),(-124,220),(-119,220),(-103,194),(-98,181),(96,226),(102,226),(109,226)]):
 if j in [1,4,6]:continue
 human(x+.263,y+.246,ground(y)+.144,U(-.16,.16),seated[j%4],1)
 if j in [0,5]:human(x-.434,y+.209,ground(y)+.144,.17,seated[(j+1)%4],1)
collection('沿路 · 使用与风化')
# scattered leaves and grit, concentrated against edges
leaves=[M('落叶 '+str(k)) for k in range(4)]
def litter(x,y,z,w,h,n,slope=0):
 for i in range(n):
  u=U(-w,w);v=U(-h,h);a=U(0,tau);r=U(.016,.115)
  if i%8==0:r*=1.41
  pts=[]
  for l,t in [(1,0),(.41,.97),(.67,1.38),(.45,2.34),(.84,3.15),(.31,4.1),(.66,5.19)]:
   X=u+r*l*cos(t+a);B=v+r*l*sin(t+a);pts.append((x+X,y+B,z+slope*B+U(.002,.012)))
  part(pts,[tuple(range(7))],random.choice(leaves))
for sg in [-1,1]:
 for x,y,z,w,h,n in [(12,114,-1.416,4,1.85,108),(7.83,105.13,.166,.35,.96,38),(9,-582.1,3.961,3,.32,85),(15.15,-585.42,3.947,2.77,.29,36),(9.55,431.5,-5.307,2.2,1.1,92),(19,439,-5.306,4,.9,171),(7.23,410,-5.04,1.6,.35,26),(15.37,197,-1.496,1.18,18,168),(11.07,227,-1.681,3.3,7,81),(5.71,210,-1.044,.44,5,43),(2.12,-45.01,4.516,.3,.79,26),(3,-515.5,7.248,2,1,17),(27,-519.61,7.25,3,.91,30),(3.22,-81.5,4.516,.31,.54,21)]:
  litter(x*sg,y,z,w,h,n)
 for j in range(25):
  t=U(0,1);u=sg*U(.74,.88);xx,yy,zz=bp(t,u,.028);litter(xx,yy,zz,.06,.062,2)
for x,y in [(97,158),(99,159),(93,169),(-124,217),(-109,207),(-118,193),(92,183),(112,228)]:
 litter(x,y,ground(y)+.171,1.71,.79,68,-.0125)
flush('散落枯叶与碎屑')
# on-site repairs and hairline cracks
for x,y,z,w,h in [(0,-591,3.946,26,6),(0,437,-5.313,16,3),(0,228.4,-1.69,15,8),(0,-510,7.244,12,6)]:
 for j in range(13):
  a=U(0,tau);xx=x+U(-w,w);yy=y+U(-h,h)
  pts=[]
  for k in range(12):
   pts.append((xx,yy,z+.003,U(.002,.009)));xx+=.13*cos(a);yy+=.13*sin(a);a+=U(-.62,.62)
  curve(pts,dark,n=4)
for sg in [-1,1]:
 for i in range(22):
  x=sg*U(.3,9.79);h=U(.04,.62)
  for j in range(4):
   u=x+U(-.035,.036);l=h*U(.26,1)
   part([(u+dx,-580.966+.45*z,4.44+z) for dx,z in [(0,.005),(U(.006,.027),.005),(.008,l)]],[(0,1,2)],clad)
for j in range(20):
 x=j-9.99
 for k in range(3):chip(x+U(-.036,.036),-581.061,4.397,.046,.026,.032,random.choice(shale))
flush('墙脚返碱、细裂缝与磕角')

def blocked(x,y):
 for a,B in [((98,160),(106,152)),((94,167),(92,171)),((92,171),(90.6,178)),((90.6,178),(95,182))]:
  u,v=B[0]-a[0],B[1]-a[1];t=max(0,min(1,((x-a[0])*u+(y-a[1])*v)/(u*u+v*v)))
  if hypot(x-a[0]-u*t,y-a[1]-v*t)<1.44:return True
 return sum(1 for a,B in zip(lake,lake[1:]) if (a[1]>y)!=(B[1]>y) and x<a[0]+(B[0]-a[0])*(y-a[1])/(B[1]-a[1]))%2
from mathutils.bvhtree import BVHTree
ro=old('19 兴庆');roads=BVHTree.FromPolygons([v.co[:] for v in ro.data.vertices],[p.vertices[:] for p in ro.data.polygons])
for o in list(s.objects):
 if o.name.startswith(('X4 · 沿岸地被','X4 · 常绿灌木')):
  x,y,z=o.location
  if 80<x<115 and 145<y<185 and (blocked(x,y) or roads.ray_cast((x,y,4),(0,0,-1))[0]):hide(o)
  if abs(x)<11.9 and 106.4<y<110:hide(o)
 if o.name.startswith('H2 · 停放车辆') or o.name.startswith('H2 · 通勤车'):
  from mathutils import Matrix
  c=sum((Vector(x) for x in o.bound_box),Vector())/8
  o.matrix_world=Matrix.Translation(c+Vector((U(-.095,.095),U(-.17,.17),0)))@Matrix.Rotation(U(-.044,.044),4,'Z')@Matrix.Translation(-c)@o.matrix_world
# accurately ground extras on paths and stairs
surfaces=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('16 校园','19 兴庆','29 步道','28 南广场','10 四大发明','35 咸宁','思源广场 · 抬高','南门 · 花岗石','西迁博物馆 · 前庭','X4 · 北馆 · 前坪','X3 · 折岸','X3 · 西园','X3 · 东园','X4 · 北馆 · 台阶'))]
from mathutils.bvhtree import BVHTree
surfaces=[BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in surfaces]
def pavement(x,y,z):
 top=[]
 for o in surfaces:
  p,n,i,dist=o.ray_cast((x,y,z+.53),(0,0,-1),1.05);ok=p is not None
  if ok and abs(n.z)>.79:top.append(p.z)
 return max(top) if top else z
b.context.view_layer.update()
for o in s.objects:
 if o.name.startswith(('X4 · 师生','师生')) and not o.hide_render and '坐姿' not in o.name:
  x,y,z=o.location
  if 90<x<101 and 159<y<168:continue
  if (abs(x)<22 and 129<y<250) or y>425 or y< -480 or 103<y<122 or o.name.startswith('X4 ·'):o.location.z=pavement(x,y,z)
# grey-white mineral runs, anchor stains and edge pitting on north/south elevations
collection('檐下与地坪 · 局部痕迹')
dust=[mat('水痕'+str(i),c,4,.91,0,.002) for i,c in enumerate(['8e8478','9b8d7a','a19b8f','71685e'])]
def streak(x,y,z,dl,M=0):
 for k in range(random.randint(2,7)):
  X=x+U(-.046,.046);d=dl*U(.12,1);w=U(.004,.027)
  part([(X-w,y,z),(X+w,y,z),(X+w*.23,y+d*M,z-d),(X-w*.22,y+d*M,z-d*.93)],[(0,1,2,3)],random.choice(dust))
for i in range(62):
 if random.random()<.62:streak(U(-24,24),103.545,16.313,U(.11,.76))
for i in range(36):
 if random.random()<.52:streak(U(-12.6,12.6),-38.684,14.415,U(.1,.64))
for i in range(34):
 if random.random()<.6:streak(U(-14.9,14.9),-225.718,91.94,U(.18,1.55))
for j in range(38):streak(U(-9.83,9.83),-579.951,6.688,U(.08,.35),-.45)

flush('女儿墙挂灰 · 天沟雨线')
# suppress coplanar sparkle above southern entry
transom=mat('门厅上亮','404954',1.5,.43,.24,.001)
for sign in [-1,1]:
 box(sign*.77,-38.222,7.165,1.489,.021,.731,transom)
flush('南馆入口上亮',.002)
for j in range(136):
 x=U(-16,16);y=U(-592,-582);z=pavement(x,y,3.947)
 litter(x,y,z,.61,.18,random.randrange(1,5))
for j in range(42):
 x=U(-13,13);y=U(432,443);z=pavement(x,y,-5.31)
 litter(x,y,z,.67,.38,random.randrange(1,8))
flush('门前浮尘与碎叶')

def loadFleet(n):
 ns={'__file__':str(D/(n+'.py')),'__name__':'fleet'}
 exec((D/(n+'.py')).read_text(encoding='utf-8-sig'),ns)
 return ns['make_'+n]()
collection('校园 · 两轮车停车带')
cycles=loadFleet('bikes');scoot=loadFleet('scooters')
random.seed(77021)
def row(x,y,a,num,spacing,z=None,chaos=.17):
 for i in range(num):
  if random.random()<.134:continue
  u=i*spacing+U(-.061,.061);v=U(-chaos*1.65,chaos*1.65)
  X=x+u*cos(a)-v*sin(a);Y=y+u*sin(a)+v*cos(a)
  if abs(Y-113)<2 and abs(X)<7:continue
  n=random.choices(['blue','yellow','city','red','mint','quilt'],weights=[27,24,11,14,15,9])[0]
  d=cycles[n] if n in cycles else scoot[n]
  o=obj('停车 · '+n,d)
  Z=z if z!=None else ground(Y)+.12
  o.location=(X,Y,pavement(X,Y,Z)+.005);o.rotation_euler.z=a+U(-chaos,chaos)+(pi if random.random()<.31 else 0)
  o.scale=(U(.95,1.01),)*3
for sg in [-1,1]:
 row(7.15*sg,112.07,0 if sg>0 else pi,18,.961,None,.233)
 row(14.57*sg,114.2,0 if sg>0 else pi,11,.991,None,.295)
 row(12.14*sg,-586.77,0 if sg>0 else pi,12,.97,3.946,.207)
 row(14.31*sg,432.13,0 if sg>0 else pi,14,.939,-5.31,.181)
 
 row(26.5*sg,-78.9,sg*-pi/2,11,1.035,4.04,.19)
 row(12.21*sg,242,0 if sg>0 else pi,6,.919,-1.69,.15)
 row(25.91*sg,-490.19,0 if sg>0 else pi,8,.952,7.24,.16)
 row(22.1*sg,385,0 if sg>0 else pi,12,.935,None,.18)

row(54.91,-475,pi/2,17,1.04,3.97)
row(49.41,-523.31,-pi/2,9,.992,3.97)
row(65.11,187.04,pi/2,12,1.04,None)
row(-66,205.13,-pi/2,8,1.08,None)
row(-59.1,27.7,0,12,1.06,None)
row(46.86,27.7,0,11,1.08,None)
row(15.86,161.61,pi/2,3,.92,-1.51)
row(-14.79,213.85,pi/2,3,.91,-1.51)
row(-14.02,207.04,pi/2,2,1.02,-1.51)
row(8,-303.01,0,6,1,4.125)
row(-13.37,-300.56,0,4,1,4.125)



collection('道路 · 薄层标线')
faded=mat('磨耗黄漆','c59e51',19,.9,0,.00045);chalk=mat('磨耗白漆','d6d1bd',18,.87,0,.00045)
for m in [faded,chalk]:
 nt=m.node_tree;p=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED')
 q=node(nt,'TexNoise',-550,-790);q.inputs['Scale'].default_value=31;q.inputs['Detail'].default_value=6
 nt.links.new(next(q for q in nt.nodes if q.type=='TEX_COORD').outputs['Object'],q.inputs[0])
 r=node(nt,'ValToRGB',-280,-785);r.color_ramp.elements[0].position=.363;r.color_ramp.elements[1].position=.461
 nt.links.new(q.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Alpha'])
for name in ['35 咸宁','19 兴庆','文治路03','东南球场 · 林荫','11 车道']:
 o=old(name);bm=bmesh.new();bm.from_mesh(o.data)
 rd=[f for f in bm.faces if f.normal.z>.88 and (o.data.materials[f.material_index].name in ['road','PR · 院前停车坪'])]
 def isLine(f):
  n=o.data.materials[f.material_index].name;z=f.calc_center_median().z
  if name=='35 咸宁':return n=='paint' or (n=='white' and -5.31<z<-5.28)
  if name=='19 兴庆':return n=='white'
  if name=='文治路03':return n in ['paint','white'] and 4.014<z<4.04
  if name.startswith('东南'):return n=='ivory'
  return n=='white' and .35<f.calc_area()<.41
 marked=set();refs=[(f.calc_center_median(),f.normal.copy()) for f in rd]
 for f in bm.faces:
  if f.normal.z<.88 or not isLine(f):continue
  n=o.data.materials[f.material_index].name;c=f.calc_center_median()
  if not refs:continue
  point,norm=min(refs,key=lambda pair:(pair[0].x-c.x)**2+(pair[0].y-c.y)**2)
  vs=[]
  for v in f.verts:
   x,y,z=v.co
   if name=='35 咸宁':z=-5.321 if y<448 else -5.32
   elif name=='11 车道':z-=.03 if x>0 else .035
   elif name.startswith('东南'):z=3.968
   else:z=point.z-((x-point.x)*norm.x+(y-point.y)*norm.y)/norm.z
   z+=.0014+(f.index%7)*.000052
   vs.append((x,y,z))
  part(vs,[tuple(range(len(vs)))],faded if n=='paint' else chalk)
  marked.update(f.verts)
 for k in range(2):marked.update({e.other_vert(v) for v in list(marked) for e in v.link_edges})
 bmesh.ops.delete(bm,geom=list(marked),context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
 l=flush(name+' · 贴地标线')
 if l:l.visible_shadow=False
# no mirror-finished letters, handrails or opaque coatings
def satin(m,metal,rough,spec):
 if not m.use_nodes:return
 t=m.node_tree
 for p in t.nodes:
  if p.type!='BSDF_PRINCIPLED':continue
  for name,v in [('Metallic',metal),('Specular IOR Level',spec),('Coat Weight',0),('Roughness',rough)]:
   a=p.inputs[name]
   if a.links:
    if name!='Roughness':continue
    q=node(t,'Math',p.location.x-200,p.location.y-430);q.operation='MAXIMUM';q.inputs[1].default_value=v
    t.links.new(a.links[0].from_socket,q.inputs[0]);t.links.new(q.outputs[0],a)
   else:a.default_value=max(v,a.default_value) if name=='Roughness' else min(v,a.default_value)
for m in list(b.data.materials):
 if not m.users or not m.use_nodes:continue
 n=m.name;p=next((v for v in m.node_tree.nodes if v.type=='BSDF_PRINCIPLED'),None)
 if not p:continue
 k=p.inputs['Metallic'].default_value
 if any(u in n for u in ['池水','浅水','浅池','雾滴']) or n in ['lotus','pool','water','mistjet']:continue
 if n in ['gold','leafgold','newgold','inscription','cut','X4 · 金字']:satin(m,.19,.736,.21)
 elif 'glass' in n or any(u in n for u in ['玻璃','倒影','反射']) or n in ['win','lit']:satin(m,.27,.257,.36)
 elif n.startswith(('S4','B4','C4','H2 · 车漆')) or n in ['blue','red','white','ink']:satin(m,.28,.449,.32)
 elif k>.35 or p.inputs['Coat Weight'].default_value>.39:satin(m,.48,.524,.34)
 elif n in ['basalt','garnet','jasper']:satin(m,.13,.54,.32)
oldgold=mat('南门 · 风化鎏金','bd965b',5,.747,.166,.0014)
satin(oldgold,.16,.75,.195)
for n in ['南门 · 西安交通大学','南门 · 校徽']:
 o=old(n)
 for i,m in enumerate(o.data.materials):
  if 'gold' in m.name:o.data.materials[i]=oldgold

collection('校园 · 汽车')
autos=loadFleet('cars')
for d in autos.values():
 for m in d.materials:satin(m,.286,.446,.326)
def vehicle(x,y,z,t):
 n=random.choice(list(autos));o=obj('驻车 · '+n,autos[n]);o.location=(x,y,z+.004);o.rotation_euler.z=t+U(-.053,.053)
 return o
for o in list(s.objects):
 if o.name.startswith('H2 · 停放车辆'):
  x,y,z=sum((Vector(v) for v in o.bound_box),Vector())/8;hide(o)
  vehicle(x,y,7.244,random.choice([0,pi]))
hide(old('东南球场 · 路侧停放车辆'))
for j in range(36):
 if j not in [4,8,12,18,21,26,30,32]:vehicle(60+U(-.19,.15),-473.7+j*2.65+U(-.115,.115),3.97,random.choice([-pi/2,pi/2]))
parking=old('11 车道')
orig=[tuple(p.center) for p in parking.data.polygons if p.normal.z>.92 and 2.95<p.area<3.3 and p.center.z>1.4]
if orig:
 for n in ['11 车道','PR · 驻车细部']:
  trim(n,lambda i,x,y,z:z+y/80>.154 and (x>57 or x< -26))
 for x,y,z in orig:
  t=pi/4 if x<0 else pi/2
  vehicle(x+U(-.11,.11),y+U(-.11,.11),.14-y/80,t+random.choice([0,pi]))
for i in range(-5,6):
 if i in [-4,1]:continue
 x=i*2.79+U(-.14,.14);y=142.29+U(-.27,.26)
 vehicle(x,y,ground(y)+.152,random.choice([pi,0,pi]))
for i in [-2,-1,0,4]:
 y=136.97+U(-.2,.2);vehicle(i*2.81+.14,y,ground(y)+.152,random.choice([pi,0]))
for x in [-13.56,-10.76,-7.96,-5.16,-2.36,2.84,5.64,8.44,11.24,14.04]:
 box(x,142.38,-1.654,.081,4.86,.0015,chalk)
flush('前场车位分隔')
# patch individually sloped parking lines with a single surface
o=old('X4 · 前场车位分隔')
for v in o.data.vertices:v.co.z=ground(v.co.y)+.158
o.visible_shadow=False
for j in range(6):
 x=U(-6.8,6.8);y=U(124,130);human(x,y,pavement(x,y,ground(y)+.061),U(0,tau))
s['X4']='2026-12-18 | 北馆、室外雕刻、园林、街景车辆与自然风化。详见 axis3/notes.md'
b.data.texts.new('X4 · 阅读').write(s['X4']+'。X4 复核相机与 X3 复核相机均可使用。按 aspect 设置画幅。')



# Gate lettering on the sloped backing: retain a small daylight joint.
for n in ['南门 · 西安交通大学','南门 · 校徽']:
 o=old(n);depths=[-580.96+.45*(v.co.z-4.44)-v.co.y for v in o.data.vertices]
 lo,hi=min(depths),max(depths)
 for v,d in zip(o.data.vertices,depths):v.co.y=-580.96+.45*(v.co.z-4.44)-.004-.04*(d-lo)/max(.0001,hi-lo)
 o.data.update()
# Make the two car-park grades follow the existing small crossfall.
for o in list(s.objects):
 if o.name.startswith('X4 · 驻车'):
  x,y,z=o.location
  if 133<y<146:
   o.rotation_euler.x=-cos(o.rotation_euler.z)*.0125;o.location.z-=.002
  elif -66<y<10:o.rotation_euler.x=-cos(o.rotation_euler.z)*.0125
 if o.name.startswith('X4 · 停车'):
  x,y,z=o.location
  if abs(x)>18 and abs(x)<26 and 110<y<116:o.location.z=ground(y)+.113
for n in ['saloon','estate','crossover','SUV','fastback','compact']:
 m=b.data.materials.get('C4 '+n)
 if m:weather(m,True)
# Core gaps should remain continuous; avoid cross-flowing walkers in the racks.
for o in list(s.objects):
 if o.name.startswith('X4 · 师生'):
  x,y,z=o.location
  if abs(x)>10.8 and 112.7<y<115:o.location.y=116.21
  if abs(x)>11.5 and -587.85<y<-585.62:o.location.y=-588.51

