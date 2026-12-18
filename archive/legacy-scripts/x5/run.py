from pathlib import Path

import json

from mathutils import Matrix

def src(n):return Path('axis3/'+n+'.py').read_text(encoding='utf-8-sig')

exec(src('build').split('stone=mat(')[0].replace('X3 · ','X5 · '))

D=Path('x5').resolve()

exec('def curve('+src('detail').split('def curve(')[1].split('collection(')[0])

def smooth(o):

 o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o

def finish(n,p=(0,0,0),a=0,bv=.008):

 o=flush(n,bv);o.location=p;o.rotation_euler.z=a;return o

def texture(k):

 return b.data.materials.get('X5 · '+k) or mat(k,'888888',4,.75,.012,.002,k)

def photo(k,x,y,z,w,h,a=0):

 return mesh(k,[(x+i*w*cos(a)/2,y+i*w*sin(a)/2,z+j*h) for i,j in [(-1,0),(1,0),(1,1),(-1,1)]],[(0,1,2,3)],texture(k),[(0,0),(1,0),(1,1),(0,1)])

def aged(m,k,r=.6,v=.45):

 nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')

 def nd(n):return nt.nodes.new('ShaderNode'+n)

 L=nt.links.new;q=nd('VectorMath');q.operation='SCALE';q.inputs['Scale'].default_value=r;L(nd('TexCoord').outputs['Object'],q.inputs[0])

 im=nd('TexImage');im.image=b.data.images.load(str(D/(k+'.png')),check_existing=True);im.image.pack();im.projection='BOX';im.projection_blend=.22;L(q.outputs[0],im.inputs[0])

 mix=nd('MixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=v;L(im.outputs[0],mix.inputs[2]);L(p.inputs[0].links[0].from_socket,mix.inputs[1]);L(mix.outputs[0],p.inputs[0]);return m

def solid(n,k,w,h,m,d=.012):

 c=b.data.curves.new(n,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=d;c.bevel_depth=.001;c.materials.append(m)

 for line in lines[k]:

  if len(line)<3:continue

  a=c.splines.new('POLY');a.points.add(len(line)-1);a.use_cyclic_u=True

  for p,(x,y) in zip(a.points,line):p.co=((x-.5)*w,(.5-y)*h,0,1)

 return obj(n,c)

lines=json.loads((D/'line.json').read_text())

def place(o,p,a=0):

 o.location=p;o.rotation_euler=(pi/2,0,a);return o

def label(n,p,size,m,a=0):

 c=b.data.curves.new(n,'FONT');c.body=n;c.size=size;c.extrude=.008;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(m)

 return place(obj(n,c),p,a)

def clone(n,p,ang=0):

 o=old(n);q=obj(n,o.data);q.location=p;q.scale=o.scale;q.rotation_euler.z=ang;return q

def ped(i,x,y,z,a=0):

 o=[o for o in s.objects if o.name.startswith('X4 · 师生') and '坐姿' not in o.name][i]

 q=clone(o.name,(x,y,z),a);q.location.z+=o.location.z-min((o.matrix_world@Vector(u)).z for u in o.bound_box)

def m(n):return b.data.materials[n]

stone=aged(mat('芝麻灰','c8bfb2',1.3,.69),'cliff',.81,.36)

sand=aged(mat('砂砾','c6b99c',4),'rock',1,.4)

dark=mat('炭灰','4b4949',4,.62);black=mat('铸铜','352f2d',6,.41,.63,.002)

ivory=mat('暖白','ebe8dd',3,.68,.01,.002);steel=mat('钝铝','a9a9a1',3,.42,.66,.001)

gold=mat('旧黄铜','88683b',2,.38,.65,.001);glass=mat('暗窗','364948',.83,.22,.22,.0004)

red=aged(mat('红砾岩','b85d50',2,.75,0,.015),'cliff',1,.53)

soil=mat('枯黄','897048',5);green=mat('草芽','6c833b',2)

paves=[aged(mat('花岗岩'+str(i),col,2,.68,0,.004),'cliff',.47,.38) for i,col in enumerate(['cac7bf','c6c3bc','c3bfb6','bcb9b3','989690','777575'])]

collection('四大发明广场 · 格网与草方')

hide(old('10 四大'))

box(0,-100,3.53,139,50,.424,dark)

for i in range(-58,58):

 for j in range(-21,21):

  x=1.2*i+.6;y=-100+1.2*j+.6

  h=.155+U(-.0008,.0008);mt=random.choice(paves[:4])

  if not any(abs(abs(x)-X)<1.79 and abs(y-Y)<1.79 for X in [27,33,39,45] for Y in [-85,-91,-97,-103,-109,-115]):box(x,y,3.945,1.194,1.194,h,mt)

flush('分块石板 · 缝隙与沉降',.0016)

for i in range(-10,11):

 x=6*i

 if i:box(x,-100,4.101,.53,49.86,.003,paves[4])

 for j in range(-3,4):

  if i:box(x,-100+6*j,4.105,.57,.57,.003,paves[5])

for j in range(-3,4):box(0,-100+6*j,4.101,138,.53,.0035,paves[4])

for j in range(-2,3):

 for k in [-1,1]:

  box(0,-100+6*j+k*1.52,4.105,7.4,.46,.003,paves[5]);box(3.47*k,-100+6*j,4.105,.46,2.59,.003,paves[5])

flush('交点与五方回纹')

for a in [-1,1]:

 for i in range(4):

  for j in range(6):

   x=a*(27+i*6);y=-85-6*j

   if i>=2:x=a*(39+6*(i-2))

   box(x,y,3.943,3.602,3.602,.043,soil)

   t=U(0,1);u=U(0,1)

   mesh('斑秃草坪',[(x+l*1.76,y+r*1.76,3.988) for l,r in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],texture(('dry' if j%3 else 'grass') if a<0 else ('turf' if j%2 else 'grass')),[(.034,.06),(.925,.06),(.925,.93),(.034,.93)])

   for k in range(1000):

    X=x+U(-1.76,1.76);Y=y+U(-1.76,1.76);h=U(.054,.151)

    part([(X-.01,Y,3.989),(X+.01,Y+.008,3.989),(X+U(-.04,.04),Y+.025,3.989+h)],[(0,1,2)],random.choice([soil,green,green]))

flush('草缘与草叶')

for j in range(620):

 x=U(-53,53);y=U(-124,-76)

 if abs(x)<25 and j%4:continue

 t=U(0,tau);r=U(.022,.104)

 part([(x,y,4.111),(x+r*cos(t),y+r*sin(t),4.113),(x+r*cos(t+.56),y+r*sin(t+.56),4.124)],[(0,1,2)],random.choice([soil,dark,sand]))

flush('碎叶')

for i in range(2):

 for j in range(2):

  x=36*(-1)**i;y=-88-j*24;M=dark if i+j==1 and i==0 else stone

  box(x,y,4.08,6.96,6.96,.32,M)

  for l in range(8):

   for k in range(8):box(x+(l-3.5)*.87,y+(k-3.5)*.87,4.4,.866,.866,.105,M if M==dark or random.random()<.55 else random.choice(paves[:4]))

  for sign in [-1,1]:

   box(x+2.98*sign,y-3.1,4.51,.27,.2,.114,dark);box(x+2.98*sign,y-3.1,4.624,.23,.17,.012,steel)

flush('四方台座 · 分缝与地灯',.006)

for i,(x,y) in enumerate([(19,-91),(-29,-105),(44,-100),(11,-120),(12,-120),(-40,-96),(22,-112),(-10,-92)]):ped(i,x,y,4.109,i)

collection('印刷术 · 错落活字')

P=(36,-112,6.52);rot=Matrix.Rotation(.32,3,'Z')@Matrix.Rotation(.62,3,'Y')@Matrix.Rotation(.53,3,'X')

for i in range(-1,2):

 for j in range(-1,2):

  for k in range(-1,2):

   shift=Vector((i,j,k));v=shift*.836+shift.normalized()*U(-.03,.225);h=U(.765,.829)

   box(*[v.x,v.y,v.z-h/2],h,h,h,random.choice([sand,stone,*paves[:3]]))

   for axis in range(3):

    if not shift[axis]:continue

    normal=Vector([0,0,0]);normal[axis]=shift[axis]

    q=solid('反文铅字',random.choice('印刷術中華文明活字發明畢昇'),-.54,.54,stone,.048)

    q.location=Vector(P)+rot@(v+normal*(h*.5+.035));q.rotation_euler=(rot@normal.to_track_quat('Z','Y').to_matrix()).to_euler()

o=finish('活字方阵',P,bv=.017);o.rotation_euler=rot.to_euler()

box(36,-112,4.50,.68,.62,.148,stone);flush('支点',.025)

collection('造纸术 · 展卷')

P=(-36,-112,4.505)

part([(x,y,z) for z0 in (0,1) for x,y in [(-1,-1.96),(1,-1.96),(1,1.24),(-1,1.24)] for z in [z0*(.07+1.34*(y+1.96)/3.2)]],F,stone)

for i in range(5):

 y=-1.94+i*.68;box(0,y,.069+1.34*(y+1.96)/3.2,2,.011,.011,dark)

for i in [-1,1]:box(i*2.38,1.94,0,1.71,.29,.081,paves[5])

finish('斜石托',P,.27)

# DJI 0852, stepped curled metal leaves

for j in range(21):

 t=j/20;r=.517+.867*t

 def leaf(u,v):

  a=pi*(1.52-u*1.08)

  return (r*cos(a)+.028+1.58*max(0,u-.91)*9,-1.18*v*(.83+.17*t)+.24*sin(a),2.67+r*sin(a)+.116*v+.27*max(0,u-.91)*9)

 for k in range(58):

  a=k/58;h=a+1/58

  part([(x,y,z+d) for d in (0,.033) for x,y,z in [leaf(a,1),leaf(h,1),leaf(h,-1),leaf(a,-1)]],F,black)

finish('弧面卷纸 · 逐层错台',P,pi,.005)

collection('火药 · 放射石壁与金属芯')

P=(-36,-88,4.505)

mirror=mat('镜面钢','e5e4df',2,.12,.95,.0001)

ball(0,0,1.59,.383,.383,.383,mirror,42);smooth(finish('爆心',P,bv=0))

for side in [-1,1]:

 for j in range(38):

  a=-1.47+j*2.94/38;B=a+2.94/38

  L=2.25+.16*sin(5*a)+U(-.048,.048);r0=U(.29,.39)

  def ray(t,l,k):

   R=min(L/max(.019,cos(t)),1.57/max(.01,-sin(t)),(1.21 if side>0 else 1.99)/max(.01,sin(t))) if l else r0

   return (side*(   .034+R*cos(t)),k,1.59+R*sin(t))

  r=.84+.31*sin(j*.244+side)+U(-.16,.17)

  part([ray(t,l,k*(r if l else .20)) for k in [-1,1] for l,t in [(0,a),(1,a),(1,B),(0,B)]],F,red)

o=finish('裂面 · 红石',P,-.46,.013)

collection('指南针 · 司南与四兽')

P=(36,-88,4.505)

part([(x*w,y*w,h) for w,h in [(3.45,0),(1.66,.57)] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],F,stone)

box(0,0,.57,3.49,3.49,.12,paves[5])

for j in range(4):

 t=j*pi/2;x=2.97*cos(t);y=2.97*sin(t)

 box(x,y,0,1.02,1.02,.41,stone)

 def beast(u,v,h):return (x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t),h)

 for sg in [-1,1]:

  for z in [.49,.53,.59,.65]:

   curve([beast(u,sg*(.23+.06*cos(u*4)),z+.085*sin(u*6+z*10)) for u in np.linspace(-.46,.4,17)],paves[4],.015)

  for k in range(4):

   curve([beast(.16-.58*l,sg*(.12+.033*k+.09*sin(pi*l)),.85+.17*k/4-.29*sin(l*pi)) for l in np.linspace(0,1,21)],stone,.036)

  curve([beast(-.37,sg*.19,.66),beast(-.51,sg*.19,.98),beast(-.27,sg*.12,1.06)],stone,.054)

  ball(*beast(.435,sg*.14,.996),.05,.047,.048,paves[5],10)

  curve([beast(.44,sg*.165,1.02),beast(.328,sg*.182,1.122),beast(.137,sg*.15,1.16)],stone,.044)

  for k in range(4):ball(*beast(.385,sg*(.1+.044*k),.46),.11,.026,.047,stone,8)

 box(*beast(.42,0,.79),.31,.38,.08,stone,t);box(*beast(.42,0,.87),.29,.33,.039,dark,t);box(*beast(.42,0,.9),.31,.38,.1,stone,t)

 ball(x,y,.69,.4,.27,.245,stone)

 ball(x+.32*cos(t),y+.32*sin(t),.98,.192,.18,.18,stone)

 for k in [-1,1]:

  for l in [-1,1]:ball(x+.26*k,y+.23*l,.54,.127,.113,.154,stone)

  ball(x+.29*cos(t)+k*.149*sin(t),y+.29*sin(t)-k*.149*cos(t),1.16,.052,.054,.073,stone)

finish('方盘 · 镇兽',P,bv=.009)

v=[];f=[];n=100

for i in range(65):

 t=i*pi/64

 for j in range(n):

  a=j*tau/n;r=1.04*sin(t);x=r*cos(a);y=r*.87*sin(a)

  z=.69+.69*(1-cos(t))+.36*max(0,-x)**2-.76*max(0,-cos(t))**2

  v.append((x-.52,y,z))

for i in range(64):

 for j in range(n):

  l=i*n+j;k=i*n+(j+1)%n;f.append((l,k,k+n,l+n))

part(v,f,black)

curve([(x,0,z,r) for x,z,r in [(-.13,1.44,.451),(.275,1.674,.312),(.63,2.001,.178),(1.21,2.51,.124),(1.65,2.79,.111),(1.94,2.91,.116),(2.17,2.91,.116),(2.72,2.74,.12),(2.91,2.69,.186),(3.06,2.668,.147),(3.1,2.66,.016)]],black,n=48)

o=smooth(finish('中空勺 · 反曲柄',P,-1.29,0));q=o.modifiers.new('顺滑','SUBSURF');q.render_levels=q.levels=2



collection('文治路 · 平台与侧阶')

o=old('文治路03')

for v in o.data.vertices:

 x,y,z=v.co

 if 3.81<z<4.16 and -161<y<-146:v.co.z+=1.267

old('X4 · 文治路03').location.z+=1.267

for sg in [-1,1]:

 box(16*sg,-138.4,3.8,4.8,19.62,1.479,stone)

 for i in range(10):

  box((18.58+i*.367)*sg,-132.2,3.77,.369,7.24,1.509-(i+1)*.118,random.choice(paves[:4]))

  box((18.44+i*.367)*sg,-132.2,5.274-(i+1)*.118,.038,7.24,.007,paves[5])

 box(20.42*sg,-127.14,3.78,4.06,4.34,.32,stone)

 for i in range(10):

  box((sg*(15.8+i*.21)),-125.18-.36*i,4.207+.119*i,.014,.352,.003,dark)

 for i in range(12):

  x=sg*(72+i)

  box(x,-153.4,3.71,1.01,9.62,1.569-.114*(i+1),m('road'))

flush('双侧收阶与平台',.003)

collection('北馆 · 青年与工业')

for n in ['火炬与地球','书卷与花束']:hide(old('X4 · 北馆 · '+n))

hide(old('X4 · 石像 · 书本'));hide(old('X4 · 书册与齿轮'))

for o in list(s.objects):

 if o.name.startswith('X4 · 北馆 · 石像五官'):hide(o)

body=src('detail').split('X=10.54*sign;Y=104.83')[1].split("collection('植被")[0]

body='for sign in [-1,1]:\n X=10.54*sign;Y=104.83'+body

body=body.replace('for k in range(9):\n  curve([(X-.387','for k in range(0):\n  curve([(X-.387')

body=body[:body.index('  arms=')]+"""  arms=[[(.325,0,2.461),(.55,.074,2.742),(.75,.133,3.043),(.96,.18,3.39)],[(-.33,0,2.46),(-.485,.05,2.185),(-.602,.087,1.921),(-.706,.141,1.612)]]

  def rocket(u):return (X+.96+.54*u,Y+.18,Z+3.39+.842*u)

  rod(rocket(-.09),rocket(.52),.056,ivory,32,.074);rod(rocket(.52),rocket(.94),.087,ivory,32,.003)

  for j in range(4):

   t=tau*j/4

   v=Vector((.842*cos(t),sin(t),-.54*cos(t)))

   part([Vector(rocket(u))+v*r for u,r in [(-.1,.056),(-.125,.178),(.117,.056)]],[(0,1,2)],ivory)

  box(X-.49,Y-.1,Z,.68,.57,.45,ivory)

  for r,h in [(.274,.21),(.209,.232),(.064,.298)]:

   rod((X-.49,Y+.09,Z+.84),(X-.49,Y+h,Z+.84),r,ivory,40)

  for j in range(8):ball(X-.49+.161*cos(j*pi/4),Y+.236,Z+.84+.161*sin(j*pi/4),.023,.029,.023,ivory,8)

""" +body[body.index(' else:\n  arms='):]

body=body.replace('box(X-.245,Y+.244,Z+2.17,.256,.092,.34,ivory,.24)','rod((X-.244,Y+.275,Z+1.978),(X-.19,Y+.258,Z+2.494),.075,ivory,28)').replace('火炬与地球','火箭与机械').replace('书卷与花束','卷轴与齿轮')

body=body.replace('(.58,.13,1.547)','(.58,.13,1.467)').replace('(.33,0,2.46)','(.33,0,2.46)')

body=body.replace('sculpture([(2.226','if not (sign>0 and j>0):sculpture([(2.226').replace('(-.524,.13,2.148),(-.37,.236,2.056),(-.198,.281,2.302)','(-.532,.055,2.094),(-.46,.212,1.99),(-.276,.319,2.232)')

exec(body)

rod((10.89,104.83,3.94),(11.079,104.897,4.165),.17,ivory,36,.148)

for j in range(4):curve([(11.434,105.046,4.791+.035*j),(11.502,105.087,4.785+.035*j),(11.547,105.063,4.777+.035*j)],ivory,.019)

for j in range(4):curve([(-10.904,105.13,3.656+.033*j),(-10.78,105.185,3.662+.033*j),(-10.706,105.149,3.662+.033*j)],ivory,.016)

smooth(flush('袖口与握指'))

for sign in [-1,1]:

 X=sign*10.54

 for sg in [-1,1]:

  part([(X+sg*x,104.83+y,1.465+z) for x,y,z in [(.029,.19,2.442),(.171,.118,2.651),(.303,.147,2.511),(.169,.233,2.478),(.103,.218,2.383)]],[(0,1,2,3,4)],ivory)

  for j in range(5):

   curve([(X+sg*(.056*j+.018+.048*t),104.83+.21+.021*cos(t*pi)-.066*(j/4)**2,1.465+1.826+.25*t,.016*(1-t)+.003) for t in np.linspace(0,1,7)],ivory)

 for j in range(5):ball(X,105.052,3.44+j*.1,.012,.01,.012,ivory,7)

 box(X,105.056,3.226,.11,.03,.066,ivory)

flush('翻领 · 衣褶与皮带扣',.003)

collection('腾飞塔 · 凿石、校徽、球形喷头')

o=old('X3 · 女神 · 灰')

rock=aged(mat('粗凿白石','f3f2ef',5,.88,.01,.038),'rock',.98,.73)

for j in range(len(o.data.materials)):o.data.materials[j]=rock

q=o.modifiers.new('碴面','SUBSURF');q.subdivision_type='SIMPLE';q.levels=q.render_levels=3

q=o.modifiers.new('自然崩边','DISPLACE');q.texture=b.data.textures.new('岩石颗粒','CLOUDS');q.texture.noise_scale=.121;q.strength=.09

for o in s.objects:

 if o.name.startswith('X4 · 女神 · '):

  o.data=o.data.copy()

  for v in o.data.vertices:

   x,y,z=v.co

   if z>4.34:

    t=.31*min(1,(z-4.34)/.14);v.co.x=x*cos(t)-(y-211.47)*sin(t);v.co.y=211.47+x*sin(t)+(y-211.47)*cos(t)

   elif z<3.7:v.co.x+=.045*max(0,3.7-z)

for j in range(21):

 a=j*tau/21

 curve([(.325*sin(a),211.469+.226*cos(a),3.19),(.328*sin(a+.032),211.469+.231*cos(a),3.236)],ivory,.005)

flush('腰间细褶')

ink=mat('黑铁','242327',4,.45,.49,.002)

hide(old('X3 · 纪年'))

label('1896–1986',(0,210.087,8.862),.32,ink,pi)

for i in range(16):

 t=i*tau/16;rod((.52*cos(t),209.89,9.93+.52*sin(t)),(.58*cos(t),209.89,9.93+.58*sin(t)),.04,ink)

flush('黑铸铁徽齿',.005)

for x,y in [(-4.8,155),(1.7,162),(6.64,154)]:

 cyl(x,y,-1.79,.17,.42,steel)

 ball(x,y,-1.225,.675,.675,.675,ivory,40)

 for j in range(4):

  t=j*pi/2+.3

  rod((x+.618*cos(t),y+.618*sin(t),-1.224),(x+.675*cos(t),y+.675*sin(t),-1.224),.129,ink,32)

 cyl(x,y,-.58,.091,.036,black)

smooth(flush('三座球形喷头'))

collection('东花园 · 三孔石拱')

hide(old('X4 · 石拱'))

worn=[aged(mat('青石'+str(i),c,2,.8,.01,.014),'rock',1.2,.61) for i,c in enumerate(['aaa69d','9e9b92','c3c1b9','8f907f'])]

def bp(x,y,z):return (96+.86824*x-.49614*y,163.5+.49614*x+.86824*y,z)

def top(y):return -1.846+1.27*cos(y*pi/8.06)-.0136*y

def bottom(y):

 a=abs(y)

 return -2.22+1.346*sqrt(max(0,1-(a/2.21)**2)) if a<2.23 else -2.22+.59*sqrt(max(0,1-((a-2.95)/.657)**2))

for i in range(120):

 l=-4.03+i*8.06/120;r=l+8.06/120

 for a,h in [(1.14,0),(1.19,1)]:

  part([bp(x,y,(top(y)-.112+k*.108 if h else (bottom(y) if k==0 else top(y)-.111))) for k in [0,1] for x,y in [(-a,l),(a,l),(a,r),(-a,r)]],F,random.choice(worn) if h else worn[2])

 for sg in [-1,1]:

  for z0,z1 in [(bottom,lambda y:bottom(y)+.148),(lambda y:top(y)-.201,lambda y:top(y)-.095)]:

   part([bp(x*sg,y,z(y)) for z in (z0,z1) for x,y in [(1.135,l),(1.164,l),(1.164,r-.003),(1.135,r-.003)]],F,worn[(i//3)%4])

for sg in [-1,1]:

 for j in range(11):

  y=-4.03+.806*j;z=top(y)

  for h,d,k in [(0,.177,.17),(.157,.134,.744),(.893,.171,.073),(.965,.126,.091)]:

   box(*bp(sg*1.062,y,z+h),d,d,k,random.choice(worn),.519)

  ball(*bp(sg*1.062,y,z+1.049),.075,.075,.044,worn[2],9)

  if j==10:continue

  for h,R in [(.074,.079),(.336,.049),(.811,.064)]:

   rod(bp(sg*1.062,y,z+h),bp(sg*1.062,y+.806,top(y+.806)+h),R,worn[1],8)

  for u in [-1,1]:

   curve([bp(sg*1.07,y+.403+u*.313*t,top(y+.403+u*.313*t)+.504+.19*t*t) for t in np.linspace(0,1,12)],worn[2],.041)

  ball(*bp(sg*1.062,y+.403,top(y+.403)+.447),.071,.071,.117,worn[1],9)

flush('券石 · 栏板卷草与望柱',.003)

cyl(96,163.5,-.582,.056,2.21,steel)

loft([(96,163.5,z,r,r) for z,r in [(1.32,.059),(1.51,.11),(1.597,.225),(1.65,.55),(1.695,.584),(1.747,.123),(1.81,.076)]],ivory)

flush('桥心伞灯',.005)



for o in s.objects:

 if o.name.startswith('X4 · 师生') and 94<o.location.x<97 and 162<o.location.y<167:

  u=(o.location.y-163.5)*.868-(o.location.x-96)*.496;o.location.z+=top(u)-min((o.matrix_world@Vector(v)).z for v in o.bound_box)

def light(n,p,energy,size,color=(1,.91,.78),aim=None):

 d=b.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color

 q=obj(n,d);q.location=p

 if aim:q.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()

light('林间天光',(98,167,6),740,6,(.95,.98,1),(96,163,-1))

light('北侧天光',(0,115,9),2150,14,(1,.98,.93),(0,104,2))

collection('东南门 · 文治路东口')

E=(377,-156.54,3.919);A=pi/2

def local(p,a,x,y,z):return (p[0]+x*cos(a)-y*sin(a),p[1]+x*sin(a)+y*cos(a),p[2]+z)

def panel(k,p,a,x,y,z,w,h):return photo(k,*local(p,a,x,y,z),w,h,a)

clad=aged(mat('米黄外墙','d0bda1',.43,.71),'rock',.61,.29)

blue=mat('旧蓝棚布','3079ae',3,.81,0,.003);yellow=mat('路面黄线','d1a537',8)

box(0,0,-.154,18.6,29,.154,m('road'))

for sg in [-1,1]:

 x=sg*6.38

 box(x,0,0,4.66,1.28,.54,dark)

 for i in range(4):

  for j in range(4):box(x+1.079*(i-1.5),.03,.54+.735*j,1.073,.825,.73,clad)

 for j in range(4):

  box(x+(j-1.5)*1.01,-.568,.534,.216,.201,.14,steel)

  box(x+(j-1.5)*1.01,-.465,.612,.19,.03,.16,ivory)

 for i in range(3):

  y=.34+i*3.15

  cyl(sg*3.89,y,-.04,.073,2.97,steel)

  rod((sg*3.94,y,2.34),(sg*3.12,y,3.016),.049,steel)

 for i in range(42):

  box(3.75*sg,-1.46+.139*i,0,.047,.038,1.07,ivory)

 for h in [.09,1.045]:box(3.75*sg,1.38,h,.07,5.94,.069,steel)

 box(3.39*sg,-1.26,0,.39,.41,1.31,steel)

 box(sg*2.86,-6.08,.001,.113,11.37,.003,yellow)

 for i in range(12):box(sg*3.74,-1.2+i*.83,.002,.28,.83,.117,random.choice(paves))

 for j in range(3):

  x=sg*(.64+j*.97);box(x,1.01,0,.213,1.76,1.04,steel);box(x,1.01,1.04,.206,1.74,.042,black)

  box(x,.33,1.089,.19,.29,.05,glass)

for j in range(28):

 a=-4.08+j*8.16/28;r=a+8.16/28

 def canopy(x):return 3.003+.489*(1-(x/4.08)**2)

 part([(x,y,canopy(x)+z) for z in [0,.06] for x,y in [(a,0),(r,0),(r,6.88),(a,6.88)]],F,blue)

 for y in [0,6.82]:

  rod((a,y,canopy(a)),(r,y,canopy(r)),.034,steel)

  box((a+r)/2,y,canopy(a)-.19,.298,.024,.21,blue)

for j in range(26):box(-3.125+j*.25,-10.1,.004,.249,.37,.042,yellow if j%2 else black)

for a in [-1,1]:box(0,-5.65,.002,7.94,.102,.003,yellow,a*.754)

for y in [-8.37,-2.92]:box(0,y,.002,5.84,.104,.003,yellow)

finish('照壁与蓝篷闸机',E,A,.006)

o=solid('交通大学 · 项目毛体','mao',6.47,.939,gold,.029)

for sp in list(o.data.splines):

 if max(q.co.x for q in sp.points)<-1.03:o.data.splines.remove(sp)

place(o,local(E,A,5.195,-.422,2.584),A)

for i,k in enumerate('東南門'):place(solid('门名',k,.4,.47,gold,.022),local(E,A,5.68+i*.71,-.432,1.29),A)

label('JIAOTONG  UNIVERSITY',local(E,A,-6.38,-.429,1.204),.343,gold,A)

o=old('南门 · 校徽');d=o.data.copy()

for v in d.vertices:

 x,y,z=v.co;v.co=((x+.12)*.758,-.43+(y+580.39+(z-5.666)*.43)*.22,2.329+(z-5.666)*.76)

q=obj('校徽 · 齿轮铁砧',d);q.location=local(E,A,-6.38,-.093,0);q.rotation_euler.z=A

for i in range(4):ped(i+2,*local(E,A,[-2.53,-1.47,1.68,2.72][i],[-3.5,-5.4,-2.7,-6.1][i],.011),A+U(-.4,.49))

collection('康桥苑 · 餐厅与沿街铺面')

hide(old('17 校园建筑 / 康桥苑'))

wall=aged(mat('旧瓷面','b6ad9e',.64,.65,0,.006),'rock',.71,.32)

smoke=mat('低反玻璃','556566',1.2,.28,.26,.001)

box(189,-207.7,3.31,39.85,84.33,17.13,wall)

box(189,-207.7,20.44,40.25,84.41,.39,paves[5])

for y in [-249.65,-165.75]:

 box(189,y,20.71,40.08,.21,.68,wall)

 for j in range(3):

  for i in range(16):

   x=170.6+i*2.45;box(x,y,5.38+j*5.11,2.31,.98,2.74,smoke)

   box(x,y,6.94+j*5.11,2.34,1.01,.081,steel)

for i in range(0):

 for j in range(2):

  box(177+j*22,-180-i*11,20.84,3.7,3.25,1.62,paves[4])

  for k in range(10):box(177+j*22,-181.48-i*11+.318*k,22.46,3.55,.132,.04,steel)

flush('餐厅主体与屋顶风机',.023)

for sg in [-1,1]:

 T=(189+27.4*sg,-207.7,3.923);a=sg*pi/2

 for side in [-1,1]:

  x=side*24.57

  box(x,4.05,-.62,35,7.83,17.14,glass)

  for j in range(3):

   z=j*5.08

   for i in range(25):

    X=x+(i-12)*1.39

    for k in range(2):box(X,-.025,z+.08+1.18*k,1.383,.4,1.173,wall)

    box(X,.108,z+2.44,1.374,.169,2.625,random.choice([smoke,glass,smoke]))

    box(X-.684,-.028,z+2.44,.052,.132,2.67,steel)

    for k in range(4):box(X,-.046,z+2.57+k*.14,1.39,.1,.044,steel)

    box(X,-.053,z+4.41,1.39,.126,.059,steel)

   for i in range(6):box(x+(i-2.5)*6.4,-.17,z,.431,.55,5.111,clad)

  box(x,1.56,15.23,35,3.78,1.58,wall);box(x,3.9,16.8,35,7.96,.24,paves[4])

  box(x,-.19,-.15,35,.36,1.14,paves[5])

  if side<0 and sg>0:

   box(-12.55,-.465,0,11,.682,15.43,clad)

   for i in range(17):box(-12.55,-.814,.9*i,10.97,.017,.016,paves[4])

  for j in range(10):box(side*7.22,3.38,j*1.15,.71,8.27,1.143,clad)

  box(side*7.22,3.38,11.48,.71,8.27,5.43,clad)

  box(side*6.72,3.92,.916,.17,6.99,10.517,smoke)

 if sg<0:

  finish('西侧 · 原楼翼与框架',T,a,.006)

  continue

 for i in range(7):

  box(0,-2.83+.438*i,-.16,13.72,.441,.30+.132*i,paves[i%3])

  box(0,-3.02+.438*i,.113+.132*i,13.73,.054,.024,paves[5])

 box(0,3.88,.02,14,7.86,.91,stone)

 box(0,4.01,11.3,14.12,8.92,5.16,wall);box(0,4.01,16.46,14.16,8.92,.42,stone)

 for i in range(17):

  box(-6.48+i*.81,3.61,11.264,.015,7.92,.039,paves[5])

  if i%3==2:

   for j in range(3):cyl(-6.48+i*.81,.5+2.51*j,11.22,.142,.052,ivory)

 for i in range(10):box(0,-.25+i*.81,11.262,13.44,.015,.04,paves[5])

 box(0,7.265,4.15,13.89,.231,7.17,smoke)

 for i in range(33):box(3.44,7.013,4.2+i*.212,6.44,.28,.083,steel)

 for i in range(17):box(-6.52+.811*i,6.88,.94,.073,.26,10.34,steel)

 for j in range(2):panel('strip',T,a,3.17-6.58*j,6.717,.94,6.54,3.364)



 q=photo('shop',*local(T,a,-6.595,3.61,.935),6.371,4.47,a+pi/2)

 box(-6.52,3.61,5.392,.45,6.44,.22,steel)

 for j in range(8):box(-6.53,.86+j*.79,5.61,.26,.061,5.68,steel)

 for j in range(2):box(-6.54,3.62,5.74+j*2.5,.27,6.09,.045,steel)

 box(0,-8.52,-.168,34,11,.17,paves[5])

 for i in range(22):

  for j in range(7):box((i-10.5)*1.53,-3.81-j*1.53,0,1.352,1.352,.018,random.choice(paves[:4]))

 for j in range(2):

  for x in np.linspace(-.74,.74,29):

   h=2.043+sqrt(max(0,1-(x/.75)**2))*.754

   if x<.74:rod((-13.29+j*1.48+x,-1.067,h),(-13.29+j*1.48+x+.053,-1.067,2.043+sqrt(max(0,1-((x+.053)/.75)**2))*.754),.101,yellow)

  for x in [-.74,.74]:cyl(-13.29+j*1.48+x,-1.067,1.49,.101,.687,yellow)

 box(-12.55,-.975,1.36,3.42,.326,.31,red)

 finish('东侧凹廊与店面',T,a,.006)





 light('入口散射光',local(T,a,0,-10,10),3250,15,(1,.96,.89),local(T,a,0,1,4.14))

 light('天井反照',local(T,a,0,2.7,9),780,6,(1,.95,.87),local(T,a,-3,4,2.13))

 for i in range(4):ped(i+3,*local(T,a,[-4.42,-3.25,1.14,4.24][i],[-7.32,-7.16,-4.97,-9.32][i],.021),a+U(-1,2))

 for j in range(8):clone('X4 · 停车 · blue',local(T,a,9+j*.79,-4.2,.024),a+U(-.26,.32))



collection('西园 · 彭康校长')

T=(-138,205,-2.53)

base=aged(mat('花岗红','a8594b',3,.53,.08,.005),'cliff',.9,.53)

pat=aged(mat('斑铜','97958f',4,.57,.18,.008),'rock',1.77,.52)

box(0,0,-.275,4.67,3.41,.368,stone)

box(.164,.179,0,1.75,.81,.98,base);box(0,-.083,.44,1.746,.936,1.169,base)

box(0,0,1.609,1.22,.694,.091,pat)

finish('错位基石',T,A,.009)

panel('plaque',T,A,0,-.553,.444,1.741,1.163)

rows=[(2,228,2,2),(18,227,44,45),(42,227,61,63),(92,229,63,76),(139,231,61,76),(178,230,48,64),(205,229,41,62),(218,229,46,58),(241,229,92,84),(273,227,187,99),(293,228,198,117),(426,232,158,114),(526,234,149,106),(774,236,145,107),(786,236,142,107)]

def cast(rows):

 v=[];uv=[];a=np.array(rows);N=128

 for j in np.linspace(a[-1,0],a[0,0],226):

  cx,w,d=[np.interp(j,a[:,0],q) for q in a.T[1:]]

  for t in np.linspace(-pi,pi,N+1):

   x=cx+sin(t)*w;y=d*cos(t)

   if cos(t)>0:

    def g(u,h,r,s):return exp(-((abs(x-229)-u)/r)**2-((j-h)/s)**2)

    y+=23*g(0,130,10,24)-10*g(27,106,18,8)+9*g(27,89,26,11)+6*g(0,160,21,8)+9*g(0,188,26,16)+12*g(62,376,41,89)

   v.append(((x-230)*.00278,-y*.00278,1.7+(786-j)*.00278));uv.append((x/462,1-j/790))

 o=mesh('彭康 · 头像与翻领',v,grid(N,225),texture('pk'),uv,True);o.location=T;o.rotation_euler.z=A;o.data.materials.append(pat)

 for f in o.data.polygons:

  if f.center.y>-.04:f.material_index=1

cast(rows)

for sg in [-1,1]:

 ball(sg*.182,0,3.507,.033,.039,.059,pat)

 for j in range(3):ball(.22*sg,-.247,2.015+j*.225,.021,.024,.021,pat)

 curve([(sg*x,-y,z,r) for x,y,z,r in [(.16,.244,3.203,.014),(.296,.228,3.035,.027),(.276,.278,2.88,.014),(.306,.205,2.826,.028),(.057,.33,2.517,.012)]],pat)

curve([(-.446,0,3.013,.122),(-.622,.008,2.536,.137),(-.514,.114,2.276,.112),(-.346,.202,2.095,.093)],pat,n=24)

curve([(.451,0,3.013,.124),(.511,.011,2.497,.108),(.5,.079,1.839,.09),(.539,.142,1.749,.092)],pat,n=24)

for j in range(4):ball(.466+.042*j,-.17,1.758,.027,.062,.059,pat,9)

for sg in [-1,1]:

 rod((sg*.015,-.215,3.594),(sg*.147,-.188,3.6),.008,pat)

 curve([(sg*.079+.061*cos(t),-.203,3.582+.043*sin(t)) for t in np.linspace(0,tau,28)],pat,.005)

smooth(finish('镜框 · 衣衽与双手',T,A,0))

petals=[mat('花瓣'+str(i),c,13) for i,c in enumerate(['dc2241','d63c85','8c39aa','e46550'])]

for j in range(3):

 for i in range(20):

  x=(i-9.5)*.197;y=-1.24+j*.247

  cyl(x,y,.087,.086,.162,red,12)

  for k in range(9):

   ball(x+U(-.08,.08),y+U(-.08,.08),U(.259,.382),.054,.052,.051,green,5)

   ball(x+U(-.088,.088),y+U(-.081,.081),U(.362,.446),.041,.042,.032,random.choice(petals),5)

finish('盆花',T,A,0)

for i in range(28):

 q=clone('X4 · 常绿灌木',(-139.18+U(-.59,.14),U(201,209),-2.57),U(0,tau));q.scale=(1.77,1.48,U(2.15,3.01))

light('树隙',(-134,203,3.28),850,4,(1,.965,.91),(-138,205,-.5))

collection('北馆 · 门厅与半层楼梯')

trim('09 北馆',lambda i,x,y,z:i<8 or (24560<=i<24832 and abs(x)<11.5 and y>101.44))

wood=mat('红棕木','552322',5,.43,.03,.002)

for sg in [-1,1]:

 box(sg*32.11,94,-1.42,45.78,15,17.92,wall)

 box(sg*9.17,94,.1,.24,15.2,8.36,ivory)

box(0,94,8.46,18.53,15.02,8.04,wall)

box(0,86.64,-1.42,18.59,.27,10.08,ivory)

box(0,94.46,-1.4,18.44,16.15,1.56,wood)

for i in range(12):

 for j in range(11):box((i-5.5)*1.505,87.18+j*1.458,.159,1.391,1.35,.034,random.choice([ivory,ivory,paves[0]]))

box(0,94.26,8.341,18.48,15.61,.158,ivory)

for i in range(7):box((i-3)*3.016,94.34,7.847,.358,15.56,.51,ivory)

for i in range(6):box(0,86.86+i*3.01,7.841,18.13,.332,.51,ivory)

for i in range(6):

 for j in range(5):

  for k in [-1,1]:cyl((i-2.5)*3.016+.535*k,88.35+j*3.01,8.198,.171,.15,paves[2])

bright=mat('门窗漫射','dbedec',1,.36,.1,.001)

bs=next(n for n in bright.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

bs.inputs['Emission Color'].default_value=(.72,.86,.95,1);bs.inputs['Emission Strength'].default_value=2.1

box(0,101.937,.154,18.19,.13,8.23,ivory)

for j in range(-2,3):

 x=j*3.145

 for z,h in [(.21,3.06),(4.07,3.72)]:

  box(x,101.838,z,2.73,.11,h,bright)

  for k in [-1,0,1]:box(x+1.33*k,101.674,z,.105,.19,h,wood)

  for k in [0,.68,1]:box(x,101.664,z+h*k,2.72,.195,.104,wood)

 for sg in [-1,1]:box(x+sg*1.54,101.548,.16,.332,.552,7.75,ivory)

 box(x,101.598,1.28,2.71,.051,.064,gold)

for i in range(6):

 x=(i-2.5)*1.09

 box(x,98.717,.19,.275,1.98,.949,steel);box(x,98.717,1.139,.281,1.982,.055,glass)

 box(x,97.97,1.196,.22,.347,.027,black)

 box(x,97.981,1.225,.147,.18,.009,blue)

for j in range(13):

 y=94.65-j*.333

 box(0,y,.189,7.22,.336,.149*(j+1),paves[1])

 for i in range(3):box(0,y+.073+i*.033,.338+j*.149,7.19,.012,.004,paves[4])

box(0,88.58,.178,7.23,3.84,1.948,paves[1])

for sg in [-1,1]:

 for j in range(13):box(sg*(3.766+j*.337),88.66,2.124,.341,3.41,.153*(j+1),paves[0])

 box(sg*8.52,91.83,3.76,1.51,10.07,.35,ivory)

 box(sg*6.41,95.12,3.76,5.28,3.33,.35,ivory)

 for i in range(14):

  y=94.78-.33*i;z=.311+i*.149

  box(sg*3.602,y,z-.13,.179,.34,.28,ivory)

  rod((sg*3.602,y,z),(sg*3.602,y,z+.857),.03,steel)

 rod((sg*3.602,94.92,1.138),(sg*3.602,90.39,3.177),.076,wood)

 rod((sg*3.63,90.38,3.12),(sg*8.03,90.38,5.078),.067,wood)

 box(sg*6.44,96.55,.18,5.19,.48,3.79,ivory)

 box(sg*6.34,96.94,.187,2.21,.126,2.85,wood)

 for j in range(19):box(sg*(3.88+j*.267),96.734,4.11,.029,.052,.89,wood)

 box(sg*6.27,96.734,5.0,5.04,.115,.077,wood)

 box(sg*8.91,99.361,1.083,.224,4.338,5.87,dark)

 panel('relief',(sg*8.787,99.361,0),-sg*pi/2,0,0,1.121,4.19,5.8)

 for j in range(6):rod((sg*8.75,97.54+j*.718,7.293),(sg*8.478,97.54+j*.718,7.009),.132,black)

 for x in [4,7.66]:box(x*sg,93.53,.18,.45,.48,7.85,ivory)

for j in range(3):

 box(0,86.91,2.127+j*1.78,6.16,.13,.064,wood)

flush('方格藻井 · 格扇 · 闸机 · 折返楼梯',.006)

for x in [-5,0,5]:

 light('窗光',(x,101.29,4.16),960,4.8,(.94,.97,1),(x,94,2))

 light('顶光',(x,94,7.65),370,4.78)

for o in list(s.objects):

 if o.type!='MESH' or o.hide_render:continue

 x,y,z=o.location

 if (o.name.startswith(('树','乔木','行道','场边','列植','林下')) or '乔木' in o.name):

  if 135<x<165 and abs(y+208)<18 or 214<x<240 and abs(y+208)<18:

   o.location.y=-207.7+copysign(19+U(0,8),y+207.7)

  if 369<x<394 and abs(y+156.54)<10:o.location.y+=copysign(10,y+156.54)

light('东门反照',(384,-155,10),1840,12,(1,.94,.83),(376,-155,5))

collection('南门与南馆 · 日用细部')

for sg in [-1,1]:

 for j in range(11):

  x=sg*(10.68+j*.654)

  cyl(x,-584.18,3.905,.061,1.03,steel)

  for h in [4.06,4.864]:rod((x,-584.18,h),(x+.65*sg,-584.18,h),.026,ivory)

 for j in range(6):

  y=-40.03-.746*j

  box(sg*1.006,y,4.496,.035,.68,.013,dark)

 for j in range(4):box(sg*(.435+j*.92),-38.289,5.689,.869,.046,.049,gold)

for j in range(215):

 x=U(-4.45,4.45);z=U(12.7,14.26)

 box(x,-38.761,z,U(.003,.02),.008,U(.01,.073),paves[4])

flush('防撞栏、玻璃腰贴和门楣风化',.002)

s['X5']='四大发明广场、腾飞塔、园林、东门、康桥苑与北馆。详见 README.md'

collection('航拍复校 · 康桥苑退台与采光庭')

roof=aged(mat('旧沥青','8a8379',.32,.87),'tileair',.085,.48)

for x,y,w,d in [(189,-188.35,39.6,8.62),(189,-226.93,39.6,8.63),(173.73,-207.64,9.03,30.04),(204.23,-207.64,9.03,30.04)]:

 box(x,y,20.81,w,d,3.29,wall);box(x,y,24.1,w+.13,d+.13,.19,roof)

 for a in [-1,1]:

  if d>w:box(x+a*(w/2-.074),y,24.264,.166,d,.442,stone)

  else:box(x,y+a*(d/2-.074),24.264,w,.155,.442,stone)

 for j in range(int(max(w,d)/1.21)):

  if d>w:box(x,y-d/2+.68+j*1.21,24.29,w,.028,.008,paves[4])

  else:box(x-w/2+.68+j*1.21,y,24.29,.028,d,.008,paves[4])

box(189,-207.61,20.831,21.78,30.02,.127,steel)

for j in range(9):

 for i in range(7):

  x=179.814+3.06*i;y=-194.48-j*3.29

  part([(x+u*r,y+v*r*1.075,z) for r,z in [(1.494,20.951),(.445,21.653)] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],F,random.choice([smoke,steel,smoke]))

  for l in [-1,1]:rod((x+l*1.503,y-1.614,20.97),(x+l*.445,y-.473,21.66),.032,steel)

for sg in [-1,1]:

 box(189,-207.7+sg*32.98,20.831,39.76,18.11,.08,roof)

 box(189+sg*23.6,-207.7,20.806,7.25,84.24,.225,roof)

 for j in range(11):

  x=189+sg*23.49;y=-185.2-j*3.84

  box(x,y,21.014,1.73,2.78,1.024,stone)

  for k in [-1,1]:

   cyl(x,y+.64*k,22.03,.539,.205,dark,28)

   for l in range(6):

    t=l*tau/6;box(x+.239*cos(t),y+.64*k+.239*sin(t),22.24,.452,.113,.028,steel,t)

  for k in range(5):box(x+.863*sg,y,21.13+.19*k,.04,2.71,.089,dark)

 for j in range(3):rod((189+sg*(21.25+.395*j),-182,21.073),(189+sg*(21.25+.395*j),-228,21.073),.144,steel)

box(204.52,-199.64,24.29,7.53,8.49,2.37,wall);box(204.52,-199.64,26.66,7.92,8.96,.17,roof)

for j in range(3):

 x=194.9+j*3.01

 box(x,-171.66,20.91,2.28,5.74,1.38,stone)

 for sg in [-1,1]:cyl(x,-171.66+sg*1.31,22.29,.899,.36,steel)

flush('0848 · 回字形屋顶、玻璃天窗与两翼冷机',.012)

collection('航拍复校 · 广场铺装与园路')

for q in paves:aged(q,'tileair',.188,.38)

for q in [stone,sand,red,dark]:aged(q,'dry',.72,.28)

aged(m('X3 · 草坪深浅'),'greenair',.042,.74)

# curved leaves are brazed along the inside spine

box(-35.02,-112,7.12,.91,1.73,.23,black)

for j in range(2):

 x=-36.97+j*.31

 box(x,-114.13,4.505,.307,2.445,.044,paves[4])

mesh('0852 · 两行题刻',[(-37.121,-115.35,4.552),(-37.121,-112.91,4.552),(-36.521,-112.91,4.552),(-36.521,-115.35,4.552)],[(0,1,2,3)],texture('scripts'),[(0,1),(1,1),(1,0),(0,0)])

for i in range(2):

 loft([(-33.53,-109.7-.71*i,z,r,r*.733) for z,r in [(4.5,.411-.139*i),(4.621,.483-.139*i),(4.68,.281-.104*i)]],paves[4],10,.21)

flush('造纸石样与刻板',.006)

for sg in [-1,1]:

 for j in range(16):

  t=j*pi/15

  r=U(.91,1.53)

  part([(-36+u*cos(-.46)-v*sin(-.46),-88+v*cos(-.46)+u*sin(-.46),6.095+z) for h in [-1,1] for u,v,z in [(sg*.041,sg*.254,.133*h),(sg*.16,sg*.253,.132*h),(.241*cos(t)+sg*.831,sg*r,h*.572+.411*sin(t)),(-.173+sg*.257,sg*r,h*.543+.38*sin(t))]],F,red)

flush('火药 · 纵深裂口',.004)

for sg in [-1,1]:

 for x in [29,48]:

  x*=sg

  cyl(x,-125.86,3.8,.093,9.79,steel)

  for j in range(5):

   box(x+.344*(j-2),-125.76,13.279+.042*abs(j-2),.331,.259,.429,steel)

   box(x+.344*(j-2),-125.619,13.31+.042*abs(j-2),.281,.034,.317,ivory)

 for x in range(24,52,9):

  for j in range(4):box(sg*x,-124.62+j*.133,4.535,1.821,.109,.056,wood)

  for i in [-1,1]:box(sg*x+i*.745,-124.46,4.1,.081,.491,.461,black)

 for j in range(10):clone('X4 · 停车 · mint' if j%2 else 'X4 · 停车 · blue',(sg*(24.5+j*.678),-126.22,3.835),sg*.135)

flush('0854 · 林下长凳与高杆灯',.007)

for o in list(s.objects):

 if o.name.startswith('X4 · 停车') and abs(o.location.x)<52 and -120<o.location.y<-79 and abs(o.location.x)>24:

  o.location.x-=copysign(3.3,o.location.x)

for i in range(24):

 x=-121+12*cos(.21*i+1.16);y=205+12*sin(.21*i+1.16)

 for j in range(3):

  Y=y+U(-1.36,1.36);cyl(x+U(-.88,.88),Y,-Y/80+.105,U(.132,.326),.018,random.choice([stone,sand,ivory]),8)

for i in range(13):

 q=clone('X4 · 常绿灌木',(79+U(-.4,.4),186+3.19*i,-(186+3.19*i)/80),U(-pi,pi));q.scale=(2.51,2.56,U(4.42,6.2))

for i in range(15):

 x=95+i*1.44

 for j in range(17):

  box(x,225.18+j*.262,-2.686,1.42,.243,.08,random.choice(paves[:4]))

cyl(106,204,-2.441,.331,.051,paves[2])

flush('0862 · 草心检修盖、廊前铺地与西园圆石',.003)



collection('逸夫科学馆 · 0850 正射与晚秋斜拍')

hide(old('17 校园建筑 / 逸夫科学馆'))

trim('27 周边屋面',lambda i,x,y,z:(158<x<220 and -253<y<-163) or (74<x<145 and -129<y<-11))

YI=aged(mat('浅驼小砖','c7afa0',.83,.67,0,.004),'brickyi',.133,.38)

YP=aged(mat('风化面砖','bc9682',2,.72,0,.008),'dry',.262,.27)

YR=aged(mat('旧卷材','8a837d',.25,.92),'felt',.071,.83)

YT=aged(mat('雨棚黑皮','948679',.55,.81),'peeling',.126,.87)

YF=mat('烤漆框','293139',4,.37,.57,.001)

YB=mat('天蓝开启扇','4483b2',2,.17,.28,.0007)

YG=texture('blueglass')

next(n for n in YG.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=.258

def prism(p,z,h,mt):

 n=len(p);part([(x,y,k) for k in (z,z+h) for x,y in p],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mt)

def bar2(a,d,z,w,h,mt):

 x,y=a;X,Y=d;box((x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y),w,h,mt,atan2(Y-y,X-x))

def edge(p,z,w,h,mt):

 for a,d in zip(p,p[1:]+p[:1]):bar2(a,d,z,w,h,mt)

def tower(p,z,top,mt=YI,cap=YR):

 prism(p,z,top-z,mt);prism(p,top,.084,cap);edge(p,top+.079,.152,.371,mt);edge(p,top+.443,.183,.065,stone)

for p in [[(79,-74.7),(94.5,-90.6),(130,-90.6),(130,-74.7)],[(79,-126.6),(130,-126.6),(130,-115.1),(93.7,-115.1)],[(130,-126.6),(141.6,-126.6),(141.6,-74.7),(130,-74.7)],[(94.5,-90.6),(104,-90.6),(104,-115.1),(93.7,-115.1)]]:

 tower(p,1.07,26.21)

for j in range(20):

 for k in range(16):box(104.65+1.3*j,-91.4-k*1.52,3.81,1.288,1.51,.16,red if k in (0,15) or j in (0,19) else YP)

for i in range(3):cyl(117,-102,3.97+.23*i,1.84-i*.43,.231,stone,12)

box(117,-102,4.663,.84,.92,2.736,YP,.48)

for i in range(2):

 box(117,-113.9-i*.5,4,25.94,.35,2.41,YI)

for j in range(4):

 box(115.75,-113.52,6.82+j*4.11,23.46,2.99,.24,YI)

 for h in [.66,1.02]:box(115.75,-112.02,7.04+j*4.11+h,23.42,.065,.051,steel)

 for k in range(26):box(104.48+k*.9,-112.02,7.04+j*4.11,.04,.04,1.046,steel)

flush('内庭、回廊与四翼',.012)

for x0,x1,y,sg in [(87,140,-74.7,1),(85,140,-126.6,-1),(104.7,129.6,-90.6,-1),(104.7,129.6,-115.1,1)]:

 n=round((x1-x0)/3.91)

 for j in range(6):

  for i in range(n):

   x=x0+(i+.5)*(x1-x0)/n;z=4.95+j*3.596;w=3.57 if i%3 else 2.82

   box(x,y+sg*.037,z,w,.103,1.616,random.choice([glass,YF,YF,smoke]))

   for k in range(5):box(x+w*(k*.25-.5),y+sg*.102,z,.047,.055,1.616,dark)

   box(x,y+sg*.108,z+1.071,w,.054,.044,dark);box(x,y+sg*.086,z-.052,w+.095,.226,.075,stone)

   if j and random.random()<.61:

    box(x+.74,y+sg*.33,z-.944,.94,.477,.611,stone)

    rod((x+.585,y+sg*.562,z-.639),(x+.585,y+sg*.594,z-.639),.237,paves[5],16)

    for k in range(6):box(x+.591,y+sg*.611,z-.836+.074*k,.429,.023,.015,steel)

    curve([(x+1.2,y+sg*.37,z-.731),(x+1.39,y+sg*.311,z-.749),(x+1.5,y,z-.111)],stone,.026)

for x,sg,y,n in [(141.6,1,-76.93,13),(130,-1,-92.7,6),(104,1,-92.7,6)]:

 for j in range(6):

  for i in range(n):

   box(x+sg*.049,y-3.79*i,5.06+j*3.59,.103,3.06,1.61,glass);box(x+sg*.106,y-3.79*i,5.06+j*3.59,.04,.071,1.61,YF)

flush('六层开间、室外机与弯管',.005)

def facade(p,q,w=7):

 x,y=p;X,Y=q;L=hypot(X-x,Y-y);a=atan2(Y-y,X-x)

 def pt(t,h,d=0):return (x+(X-x)*t+d*sin(a),y+(Y-y)*t-d*cos(a),h)

 mesh('反射玻璃 · 航拍取样',[pt(t,z) for t,z in [(0,4),(1,4),(1,26.39),(0,26.39)]],[(0,1,2,3)],YG,[(0,0),(1,0),(1,1),(0,1)])

 for j in range(17):

  z=4+1.397*j;bar2(p,q,z,.098,.058,YF)

  for i in range(w):

   if j>3 and j<16 and random.random()<.088:

    u=(i+.5)/w;box(*pt(u,z+.078,.067),L/w-.076,.11,.772,YB,a)

 for i in range(w+1):rod(pt(i/w,4),pt(i/w,26.43),.042,YF,6)

facade((94.34,-90.48),(92.62,-99.1),6)

facade((92.62,-99.1),(89.88,-102.78),3)

facade((89.88,-102.78),(92.68,-106.01),3)

facade((92.68,-106.01),(93.54,-115.27),6)

for p,q in [((83.18,-79.22),(85.35,-81.46)),((85.52,-121.39),(83.12,-123.302))]:facade(p,q,2)

prism([(94.56,-90.38),(94.36,-115.3),(92.76,-106),(89.97,-102.78),(92.72,-99.1)],25.89,.435,YR)

can=[(94.28,-90.17),(86.1,-83.22),(80.6,-89.2),(80.6,-98.92),(83.05,-101.38),(80.69,-102.94),(80.69,-109.65),(85.29,-115.48),(93.94,-115.48)]

prism(can,8.151,1.886,YP);prism(can,10.036,.096,YT);edge(can,10.12,.16,.21,YP)

for sg in [-1,1]:

 y=-101.2+sg*6.49;box(87,y,4.11,7.31,1.14,4.08,YP)

 for i in range(6):

  box(86.52,-101.41+sg*(.601+i*1.24),4.5,.19,1.204,3.74,glass)

  box(86.33,-101.41+sg*(.601+i*1.24),4.53,.186,.063,3.65,steel)

 x=86.23;y=-101.1+sg*3.59

 part([(x+i*r,y+j*r,z) for z,r in [(10.132,1.337),(11.122,.052)] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],F,smoke)

 for i in [-1,1]:

  for j in [-1,1]:rod((x+i*1.337,y+j*1.337,10.132),(x,y,11.16),.051,YF)

for j in range(5):box(83.01+j*.37,-101.43,3.82,4.48,16.57,.236+j*.114,stone)

box(75.39,-101.21,3.66,11.93,40.12,.437,paves[2])

for i in range(7):box(78.91,-86.5-i*4.72,4.09,3.96,.021,.011,paves[5])

flush('折面幕墙与双天窗雨棚',.008)

for j in range(5):ped(j,76+U(-2,3),-101+U(-7,7),4.101,U(0,tau))

# elevated open frame diamond

X=98.23;Y=-102.81

anchors=[(X+7.56*cos(j*pi/2),Y+7.56*sin(j*pi/2)) for j in range(4)]

tower([(X-3.74,Y-3.74),(X+3.74,Y-3.74),(X+3.74,Y+3.74),(X-3.74,Y+3.74)],26.29,30.01,YP)

part([(X+i*r,Y+j*r,z) for z,r in [(30.32,3.72),(33.14,.075)] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],F,clad)

for j,(x,y) in enumerate(anchors):

 box(x,y,26.18,.45,.45,5.62,stone,pi/4)

 rod((x,y,31.48),(X,Y,39.13),.327,stone,4)

 rod((x,y,31.65),(X,Y,39.32),.139,steel,4)

 box(X-3.754,Y+(j-1.5)*1.82,27.39,.072,.911,1.73,glass)

edge(anchors,31.36,.496,.646,stone);edge(anchors,32.009,.532,.079,steel)

for j in range(2):

 box(135.36,-79.15-42.24*j,26.28,9.85,4.15,1.57,YP)

 box(135.36,-79.15-42.24*j,27.85,10.264,4.52,.275,YR)

for i in range(6):

 x=133.33+(i%2)*3.26;y=-93-(i//2)*4.58

 box(x,y,26.289,1.98,2.41,.968,steel)

 cyl(x,y,27.247,.35,2.051,stone);cyl(x,y,29.286,.39,.136,steel)

for i in [-1,1]:

 rod((83,-100.66+24.71*i,26.66),(140,-100.66+24.71*i,26.66),.126,steel)

for j in range(2):

 cyl(121+j*6,-121,26.17,.132,1.67,steel)

 loft([(121+j*6,-121,z,r,r) for z,r in [(27.63,.24),(27.88,1.057),(28.21,1.362),(28.246,1.327),(27.999,.988),(27.69,.16)]],stone)

flush('菱形尖顶 · 四脚与内亭',.016)

collection('逸夫科学馆 · 北侧报告厅与连桥')

annex=[(78,-14),(86,-20),(86,-49),(94,-59.3),(131,-59.3),(120,-50.4),(120,-21),(113,-14)]

tower(annex,-.413,14.68,YP,aged(mat('报告厅卷材','77736c',1.3),'tar',.046,.74))

tower([(90,-22),(96,-15.1),(105.7,-15.1),(112.1,-22),(112.1,-27.4),(104,-35.1),(96.2,-35.1),(90,-28)],14.75,15.83,YP,YR)

for j in range(5):

 for i in range(j,5):

  x=96.4+i*2.483;y=-37.76-j*2.426

  part([(x+u*r,y+v*r,z) for z,r in [(14.77,1.174),(15.91,.052)] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],F,steel)

box(96.75,-67,8.41,6.042,15.47,3.54,YI);box(96.75,-67,11.99,6.21,15.64,.21,YR)

for sg in [-1,1]:

 box(96.75+sg*3,-67,12.11,.186,15.58,1.03,YI)

 box(96.75+sg*2.24,-62.1,1.59,.47,.62,7.02,stone)

for i in range(9):box(85.967,-25.6-i*2.52,6.3,.084,1.34,1.82,glass)

box(85.916,-34.55,4.12,.121,25.22,.71,stone)

flush('北厅 · 三角天窗与连廊',.014)

# aerial comparison adjustment

hide(old('X5 · 火药 · 纵深裂口'))

aged(red,'redrock',.517,.39)

trim('X5 · 造纸石样',lambda i,x,y,z:i<8)

box(-35.071,-112,7.035,.833,1.298,.21,black)

flush('纸页内撑',.006)

for i in range(3):

 x=-36.0+(-1+i)*.33

 bar2((x,-113.95),(x,-110.78),4.53,.011,.034,dark)

flush('纸托板缝')



collection('教一楼与网信中心 · 0850 与 0898')

for n in ['教一楼','信息与网络中心']:hide(old('17 校园建筑 / '+n))

trim('27 周边屋面',lambda i,x,y,z:73<x<146 and 3<y<88)

def topmap(k,x,y,z,w,h):

 return mesh('航拍屋面 · '+k,[(x+i*w/2,y+j*h/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],texture(k),[(0,0),(1,0),(1,1),(0,1)])

JT=aged(mat('灰黄外砖','bdb39d',.42,.75),'brickyi',.18,.27);JC=aged(mat('旧白涂料','cec9bd',.97,.84),'cliff',.342,.36)

for x,y,w,h,z,c,key in [(111.75,77.25,63.5,18.33,20.56,JT,'iroof'),(138.06,45.94,10.94,44.43,20.56,JT,'ifix'),(124.28,14.425,38.25,18.65,20.56,JT,'jroof'),(89.17,22.72,26.74,27.46,14.97,JC,'iroof'),(83.24,45.19,14.87,17.48,12.82,JC,'ifix'),(101.34,40.96,21.32,8.85,8.52,wall,'itop'),(101.34,49.66,21.32,8.42,8.52,wall,'jlink'),(103.52,61.1,52.81,11.99,7.72,JC,'jlink')]:

 p=[(x+i*w/2,y+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]

 tower(p,-1.51,z,c);topmap(key,x,y,z+.091,w-.27,h-.27)

for i in range(72):box(77.88+i*.72,61.1,7.814,.038,11.69,.044,steel)

box(134.53,68.01,20.58,5.21,5.35,9.036,ivory);box(134.53,68.01,29.615,5.23,5.38,.23,dark)

for x,r in [(114.2,4.16),(98.51,1.72)]:

 y=76.1

 cyl(x,y,20.636,.137*r,.709*r,steel)

 loft([(x,y-.38*r,z,r*k,r*k) for z,k in [(20.7+.63*r,.06),(20.69+.736*r,.42),(20.69+1.04*r,.968),(20.69+1.08*r,1),(20.7+.81*r,.44),(20.7+.7*r,.05)]],ivory,56)

 for j in range(3):

  t=tau*j/3;rod((x+.86*r*cos(t),y-.38*r+.86*r*sin(t),20.7+.99*r),(x,y-.38*r,20.7+1.4*r),.027,steel)

 cyl(x,y-.38*r,20.7+1.39*r,.064*r,.11*r,glass)

flush('三面围合 · 蓝顶附楼、白色机房与抛物面天线',.014)

for x,y,a,n,h,mt in [(132.59,45.93,-pi/2,11,5,JT),(143.57,45.93,pi/2,11,5,JT),(105.23,14.39,-pi/2,4,5,JT),(143.46,14.39,pi/2,4,5,JT),(124.3,5.09,0,9,5,JT),(124.3,23.786,pi,9,5,JT),(111.76,68.06,0,16,5,JT),(111.76,86.44,pi,16,5,JT),(80,77.16,-pi/2,4,5,JT),(75.78,31.34,-pi/2,11,3,JC),(89.2,8.96,0,6,3,JC),(102.56,22.67,pi/2,6,3,JC),(103.52,55.07,0,13,2,JC),(77.09,61.12,-pi/2,3,2,JC)]:

 for j in range(n):

  u=(j-(n-1)/2)*3.94

  if h==5:box(u-1.875,-.208,-.57,.268,.447,20.61,stone)

  if j%4==0:

   cyl(u-1.669,-.223,-.21,.052,h*3.81+.76,paves[2])

   for k in range(h):cyl(u-1.669,-.223,1.19+k*3.77,.078,.072,steel)

  for k in range(h):

   z=1.08+k*(3.89 if h==5 else 4.058 if h==3 else 3.434)

   w=2.821 if h==5 else 1.746

   if h==3 and j==5:w=1.173

   box(u,-.061,z,w,.156,1.711,ivory);box(u,-.153,z+.079,w-.126,.04,1.545,random.choice([glass,smoke,paves[5]]))

   for i in range(1,4):box(u+w*(i/4-.5),-.193,z+.05,.044,.063,1.597,steel)

   box(u,-.197,z+1.248,w,.075,.052,steel);box(u,-.147,z-.046,w+.203,.306,.068,paves[2])

   if random.random()<( .55 if h==5 else .268):

    box(u+.44,-.292,z-.728,.849,.442,.574,JC)

    rod((u+.344,-.51,z-.433),(u+.344,-.548,z-.433),.206,paves[5],20)

    for l in range(5):box(u+.356,-.556,z-.604+.077*l,.421,.033,.023,steel)

 finish('网信中心窗带' if h==3 else '教一楼开间',(x,y,0),a,.005)

for x in (76.71,101.64):

 for j in range(5):

  y=17.96+j*1.229

  box(x,y,15.061,.743,.994,1.18,stone);box(x,y,16.236,.761,1.05,.081,steel)

  for k in range(6):box(x-.385,y,15.146+k*.17,.046,.836,.072,paves[4])

  rod((x+.13,y,15.093),(x+1.45,y,15.093),.05,ivory)

for i in range(9):

 x=78.14+(i%3)*1.71;y=29.29+(i//3)*1.65

 box(x,y,15.076,.092,.092,1.53,ivory)

for j in [-1,1]:

 for k in range(32):

  box(79.85+(k%16-7.5)*.212 if k<16 else 79.85+j*1.701,30.94+j*1.677 if k<16 else 30.94+(k%16-7.5)*.212,15.06,.043,.043,1.112,steel)

for i in range(5):

 box(115+i*3.37,27.7,-.349,2.824,2.09,1.977,steel)

 cyl(115+i*3.37,27.7,1.628,.778,.172,glass)

for y in [59.66,61.03,62.38]:box(76.991,y,-.46,.147,1.26,3.68,glass)

flush('检修围栏、冷凝机组与院内设备',.01)

box(110,45,-1.01,45,46,.614,paves[3]);box(122.2,44.4,-.411,19.8,39,.287,paves[4])

flush('内院铺地')

collection('楼顶 · 排水、补漏和检修痕迹')

topmap('yNorth',111.84,-82.63,26.299,35.74,15.47)

topmap('ySouth',112.32,-120.88,26.299,34.94,11.03)

topmap('yEast',135.75,-100.65,26.299,11.27,51.43)

silt=mat('天沟污渍','554b41',3,.9);tar=mat('沥青补缝','393638',4,.69)

def blot(x,y,z,w,h,mt):

 n=19;part([(x+w*cos(t)*U(.54,1.3),y+h*sin(t)*U(.56,1.22),z+U(0,.00032)) for t in np.arange(n)*tau/n],[tuple(range(n))],mt)

for x,y,z,w,h in [(112,-82.64,26.301,35,15),(112,-120.92,26.301,35,10),(135.65,-100,26.301,10,49),(89,-101,10.136,6.2,20),(89,22,15.069,24,25),(124,14.4,20.66,36,16),(112,77,20.66,61,16),(189,-239.7,20.921,38,15),(189,-175,20.921,38,15)]:

 for sg in [-1,1]:

  tx=x+.465*w*sg

  box(tx,y,z,.193,h,.009,paves[5])

  for j in range(5):

   ty=y+U(-.47,.47)*h

   blot(tx,ty,z+.012,U(.147,.362),U(.38,1.11),silt)

   cyl(tx,ty,z+.016,.136,.017,tar,12)

   for k in range(4):box(tx,ty-.082+.051*k,z+.033,.217,.019,.012,steel)

 for j in range(int(w*h*.096)):

  X=x+U(-.44,.44)*w;Y=y+U(-.44,.44)*h

  blot(X,Y,z+.002,U(.056,.47),U(.081,.343),random.choice([silt,paves[4],paves[3],paves[5]]))

 for j in range(int(w/4)):

  X=x+U(-.39,.39)*w;Y=y+U(-.39,.39)*h

  box(X,Y,z+.001,U(.44,1.31),U(.231,.66),.012,random.choice([roof,dark,paves[5]]),U(-.1,.1))

  for k in range(13):blot(X+U(-.18,.18),Y+U(-.5,.5),z+.015,U(.036,.091),U(.046,.14),silt)

 for i in range(int(w/.88)):

  box(x-w/2+i*.88,y,z,.014,h,.003,paves[5])

flush('接缝积水、排水箅、返碱与修补片')

for sg in [-1,1]:

 y=-100.7+sg*24.16

 for j in range(7):

  x=95.8+j*5.4

  box(x,y,26.301,.384,.641,.176,stone)

  for i in range(9):blot(x+U(-.24,.32),y+U(-.331,.325),26.313,.148,.259,silt)

 for i in range(2):rod((95,y+.159*i,26.515),(136,y+.159*i,26.515),.059,steel)

 for i in range(20):

  x=91.14+i*2.29

  for j in range(4):box(x+U(-.2,.2),-100.649+sg*26.047,26.169-U(.1,.931),U(.025,.096),.016,U(.147,.49),paves[4])

flush('屋面沿线供水管与外墙滴挂',.003)

# move trees away from courtyards and entrance shown clear in 0850

for o in list(s.objects):

 if o.hide_render or o.type!='MESH':continue

 x,y,z=o.location

 if '乔木' in o.name or o.name.startswith(('树','林下','行道')):

  if 66<x<98 and -123<y<-74:o.location.y=-130.1+U(-2.2,1.4)

  if 77<x<144 and 4<y<87:o.location.x=148.89+U(-1,1)

  if 82<x<124 and -60<y<-17:o.location.x=137.2+U(-3,3)

for sg in [-1,1]:

 for i in range(19):

  q=clone('X4 · 常绿灌木',(80.51+U(-1.07,2.03),-100.9+sg*U(13,18),4.032),U(0,tau));q.scale=(1.58,1.64,U(1.2,2.52))

for j in range(4):clone('X4 · 驻车 · saloon',(81.5+j*3.23,-68.67,.997),.28)

for x in [86,90]:

 box(x,-100.6,4.211,.12,13.71,3.76,glass)

 for j in range(18):box(x-.092,-107.24+j*.78,4.2,.104,.065,3.88,steel)

for i,k in enumerate('逸夫科学馆'):

 if k in lines:place(solid('馆名',k,.771,.83,black,.029),(87.05,-83.034,18.37-i*1.526),-pi*.247)

flush('门厅格栅',.009)



def tint(k,factor):

 nt=texture(k).node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')

 q=nt.nodes.new('ShaderNodeMixRGB');q.blend_type='MULTIPLY';q.inputs[0].default_value=1;q.inputs[2].default_value=(*factor,1)

 nt.links.new(bs.inputs[0].links[0].from_socket,q.inputs[1]);nt.links.new(q.outputs[0],bs.inputs[0])

for key in ['yNorth','ySouth','yEast','iroof','jroof','ifix','itop']:tint(key,(.36,.33,.296))

tint('jlink',(.29,.53,.83));tint('blueglass',(.44,.52,.56));tint('pk',(.58,.56,.52))

tint('plaque',(.67,.674,.67))

for x,y,w,d,z in [(97.4,-102.64,5,22.31,26.32),(118,-120.46,22,8,26.32),(110,-82.46,26,11,26.32),(135,-103.5,9,36,26.32)]:

 for j in range(73):blot(x+U(-.42,.42)*w,y+U(-.45,.45)*d,z,.087+U(0,.222),.063+U(0,.18),random.choice([silt,paves[3],paves[5]]))

for j in range(7):

 rod((103.5,-103+j*.27,26.4),(103.5,-99+j*.27,26.4),.041,steel)

for sg in [-1,1]:

 for j in range(6):

  x=88+j*.81

  box(x,-101.1+sg*11.08,10.127,.786,.792,.145,smoke)

  box(x,-101.1+sg*11.08,10.272,.035,.803,.044,steel)

for j in range(4):

 x,y=anchors[j];box(x,y,26.26,.811,.811,.247,dark,pi/4)

 for i in range(16):blot(x+U(-.46,.46),y+U(-.44,.44),26.338,.142,.211,silt)

for j in range(6):

 for k in range(6):

  x=132.448;y=29.1+j*6.1;z=1.4+3.79*k

  if k<5:

   box(x,y,z,1.02,.64,.63,stone)

   rod((x-.51,y,z+.31),(x-.54,y,z+.31),.235,paves[5],16)

for i in range(15):

 box(89.1+i*2.71,56.225,-.414,.034,20.15,.039,paves[4])

flush('尖顶锚点、机脚潮印与遮雨玻璃',.003)

collection('街道、入口与门厅')

for sg in [-1,1]:

 box(6.431*sg,94.09,4.146,4.74,.12,3.55,JC)

 for j in range(7):box(sg*(4.609+.58*j),93.988,4.61,.52,.13,1.69,smoke)

 for j in range(3):box(sg*6.29,93.915,4.715+j*.567,3.85,.12,.035,steel)

 for i in range(2):

  x=sg*(6.41+.48*i)

  box(x,96.992,.19,.461,.06,2.83,wood);box(x,97.045,1.37,.041,.08,.55,gold)

 box(sg*6.41,96.991,3.136,2.41,.051,.344,glass)

 box(sg*4.29,97.27,.192,.559,.48,.831,red)

 box(sg*4.29,97.51,.633,.421,.012,.24,ivory)

 for j in range(4):

  y=98.182+.677*j

  cyl(sg*7.968,y,.19,.192,.388,base);ball(sg*7.968,y,.768,.323,.298,.31,green,10)

 for i in range(17):

  y=151+i*1.5

  box(sg*13.431,y,-1.765,.15,.181,.037,dark)

flush('数学楼门牌、北馆门厅及消防箱',.005)

for sg in [-1,1]:

 x=sg*10.948

 box(x,.826,-.146,4.66,4.12,13.44,clad)

 for j in range(5):box(x,-1.296,1.51+j*2.29,4.68,.044,.057,paves[4])

 for j in range(6):box(x-2.2+.883*j,-1.296,.11,.013,.051,13.03,dark)

 for j in range(2):box(x,1.2,13.284+j*.202,4.96,5.11,.142,stone)

 if sg<0:panel('leftgate',E,A,x,-1.338,.093,4.62,13.181)

 if sg>0:panel('rightgate',E,A,x,-1.338,.093,4.62,13.181)

 for j in range(11):box(sg*(4.44+j*.765),-7.43,-.122,.763,11.42,.229,paves[2])

 if sg==1:panel('sign',E,A,7.518,-.444,.966,.593,.875)

finish('侧楼转角与人行道',E,A,.003)

for j in range(2):clone('X4 · 驻车 · saloon' if j else 'X4 · 驻车 · estate',local(E,A,5.59+2.54*j,-5.92,.107),-A+.016)

for sg in [-1,1]:

 T=(189+27.4*sg,-207.7,3.923);a=sg*pi/2

 if sg<0:continue

 panel('ad',T,a,-10.52,-.826,.944,1.41,.754)

 for i in range(7):

  box(-12.53,-.829,.063+i*.167,10.96,.019,.151,paves[4])

  for j in range(12):box(-17.89+.932*j+.26*(i%2),-.842,.063+i*.167,.009,.012,.151,paves[5])

 for j in range(14):

  for i in range(23):

   box(-17.8+j*.799,-.824,1.46+i*.593,.013,.014,.579,paves[4])

 for j in range(6):

  box(-12.38,-.828,2.233+j*1.757,10.4,.014,.014,paves[4])

 finish('底层外贴砖与风化接缝',T,a,.001)

 clone('X4 · 驻车 · estate',local(T,a,11,-9.79,.02),a+pi/2)

 for i in range(3):

  x=sg*(6.67+i*3.05)

  for k in range(9):box(x,-587.8+k*.379,3.917,.078,.075,.802,steel)

  for h in [3.995,4.722]:box(x,-586.29,h,.082,3.19,.052,steel)

 flush('南门便携护栏',.004)

# daylight and accumulated wear

for j in range(3):

 for k in range(24):

  t=U(0,tau);r=U(.29,2.507)

  x=(-36 if j!=2 else 36)+r*cos(t);y=(-112 if j!=1 else -88)+r*sin(t)

  blot(x,y,4.507,U(.013,.087),U(.012,.046),paves[4])

flush('台座小污斑')

for i in range(2):

 q=clone('X4 · 驻车 · saloon',(158.8-i*3.21,-229.7,3.805),0)



collection('中一楼 · 数学楼南门与红瓦坡顶')

hide(old('17 校园建筑 / 理学院'))

trim('27 周边屋面',lambda i,x,y,z:-44<x<48 and 287<y<309)

brick=aged(mat('灰绿水刷石','998f75',.86,.78,0,.011),'m wall',.476,.57)

mathstone=aged(mat('米白花岗岩挂板','e4d9c6',2,.63,.01,.003),'m stone',.69,.33)

mahogany=mat('旧红木门','432321',4,.53,.04,.002)

roofclay=aged(mat('橘红瓦','c56947',1,.8,.01,.012),'tileR',.38,.61)

def luminous(mt,h,col):

 p=next(n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

 p.inputs['Emission Strength'].default_value=h;p.inputs['Emission Color'].default_value=(*col,1)

 return mt

honey=luminous(mat('门廊暖窗','e2bc77',2,.4),1.32,(1,.646,.234))

for sg in [-1,1]:

 a=sg*(-42.4 if sg<0 else 46.92)

 box((a+1.12)*sg/2,298.39,-4.38,a-1.12,17.98,17.25,brick)

 box(sg*2.36,298.1,-3.19,2.56,18.29,5.196,brick)

 for j in range(6):box(sg*1.135,290.14+j*2.944,-3.159,.106,.152,2.825,mahogany)

 box(sg*1.139,298,-3.19,.048,18.53,.131,dark)

box(0,298.39,-.913,2.27,17.99,13.78,brick)

box(0,298,-3.376,2.454,19.52,.245,stone)

for i in range(8):

 y=307.73+.41*i;box(0,y,-4.33,3.15,.42,1.205-i*.092,stone)

for i in range(3):

 y=284.36+.274*i;box(0,y,-3.727,9.09,.286,.326+.125*i,stone)

box(0,287.37,-3.798,9.26,4.72,.674,stone)

for i in range(9):box(i-4,287.237,-3.121,.007,4.45,.003,paves[4])

box(0,288.989,-.774,7.43,.481,3.74,brick)

box(0,288.874,-1.243,7.41,.431,.521,mahogany)

for j in range(3):

 x=(j-1)*3.111

 for i in range(3):

  box(x,288.69,-.756+.34*i,.993,.376,.332,stone)

 for z,h,w in [(.249,1.341,1.045),(1.589,1.294,1.01)]:

  box(x,288.704,z,w,.46,h,brick)

for sg in [-1,1]:

 x=sg*1.589

 for j in range(13):

  z=-3.126+j*.475;box(x,288.77,z,.468,.579,.468,mathstone)

 box(x,288.74,2.957,.53,.653,.176,stone)

 x=sg*3.771

 box(x,288.86,-3.11,.776,.541,6.524,brick)

for x in [-1.625,0,1.625]:

 for j in range(5):box(x,288.486,.59+.458*j,1.181,.118,.432,brick)

for i in range(-1,2):

 x=i*1.621

 box(x,288.379,.417,1.139,.088,1.316,honey)

 for k in [-1,0,1]:box(x+.571*k,288.305,.389,.038,.115,1.396,mahogany)

 for k in range(4):box(x,288.302,.403+k*.44,1.17,.097,.039,mahogany)

 box(x,288.368,-1.221,1.181,.085,.403,mahogany)

 if i:

  photo('m frame' if i<0 else 'm glass',x,288.297,-3.102,1.142,1.856)

  for j in range(3):box(x+.559*(j-1),288.237,-3.12,.064,.108,1.921,mahogany)

  for j in range(5):box(x,288.238,-3.12+.458*j,1.179,.121,.057,mahogany)

  for j in [-1,1]:box(x+j*.072,288.152,-2.282,.017,.071,.304,steel)

for sg in [-1,1]:

 x=sg*.546

 box(x,288.207,-3.132,.065,.127,1.953,mahogany)

 for j in range(3):box(x,291+j*6.44,-3.126,.075,.123,1.92,mahogany)

for j in range(3):box(0,291+j*6.44,-1.24,1.127,.132,.105,mahogany)

# transcription in relief, with the reference brick joints beneath it

A1=np.loadtxt(D/'relief.dat');v=[];uv=[]

for j,r in enumerate(A1[::-1]):

 for i,h in enumerate(r):

  u=i/291;t=j/74;uv.append((u,t));v.append((.035+4.403*(u-.5),288.246-.052*h,-.739+1.082*t))

mesh('数学楼 · 依底图起伏的铜题字',v,grid(291,74),texture('m inner'),uv,True)

for sg in [-1,1]:

 x=sg*2.99

 for z,w,h in [(-3.123,1.345,.084),(-3.039,1.183,.089),(-2.95,1.065,.082),(-2.868,.977,.224),(1.845,1.002,.308),(2.153,1.135,.111),(2.264,1.212,.113)]:

  box(x,285.849,z,w,w,h,mathstone)

 for j in range(6):box(x,285.849,-2.645+.7484*j,.949,.936,.743,mathstone)

 for i in [-1,1]:

  box(x+.214*i,285.315,-2.026,.407,.125,1.986,mathstone)

 photo('m left' if sg<0 else 'm right',x,285.242,-2.01,.858,1.951)

 for j in range(4):box(x,285.358,-2.264+1.19*j,.95,.012,.007,paves[4])

box(0,286.851,2.37,7.952,4.99,.617,mathstone)

box(0,286.777,2.979,8.132,5.16,.111,stone)

box(0,286.761,3.09,8.082,5.161,.455,mathstone)

box(0,286.78,3.546,8.172,5.3,.061,paves[3])

photo('m wall',0,284.352,2.459,7.932,.46)

photo('m lintel',0,284.171,3.109,8.073,.405)

for i in range(11):

 box((i-5)*.603,286.844,2.349,.016,4.86,.022,paves[5])

for j in range(8):box(0,284.673+j*.609,2.35,6.185,.016,.024,paves[5])

for x in [-2.16,0,2.16]:

 cyl(x,285.231,2.319,.104,.037,honey)

 light('檐下暖灯',(x,285.64,2.281),71,1.08,(1,.745,.39))

light('门厅反照',(0,287.36,1.892),100,3.01,(1,.791,.461),(0,287,-1.66))

flush('石座与叠涩檐口 · 三跨透廊',.005)

# rhythm of plastered pilasters, deep reveals and timber windows

for side in [-1,1]:

 for i in range(12 if side<0 else 13):

  x=side*(4.133+i*3.566)

  box(x,289.165,-3.654,.477,.46,16.38,brick)

  box(x,289.11,12.126,.588,.573,.419,stone)

  for j in range(4):

   z=-2.409+j*3.757

   X=x+1.76*side

   box(X,289.244,z,1.762,.37,2.169,mahogany)

   photo('m crown' if (j+i)%3 else 'm crown2',X,289.046,z+.073,1.612,2.021)

   box(X,289.019,z-.118,1.899,.24,.119,stone)

   for k in range(3):box(X+.802*(k-1),289.012,z,.059,.125,2.11,mahogany)

   box(X,289.015,z+1.587,1.722,.092,.065,mahogany)

   if (i+2*j)%4==1:

    box(X+.495,288.883,z-.736,.888,.483,.581,paves[2])

    rod((X+.35,288.636,z-.458),(X+.35,288.594,z-.458),.208,dark,22)

    curve([(X+.91,288.818,z-.58),(X+1.03,288.865,z-.597),(X+1.04,289.1,z+.385)],stone,.039)

for j in range(3):

 x=(j-1)*1.591

 photo('m lower',x,289.015,4.133,1.173,.947)

 box(x,289.025,4.126,1.203,.159,.042,mahogany)

 for k in range(2):

  z=5.997+k*3.469

  photo('m crown' if j!=1 else 'm crown2',x,289.04,z,1.338,1.864)

  box(x,289.009,z-.092,1.41,.21,.096,stone)

for i in range(25):

 x=-40.61+i*3.511

 for k in range(4):

  z=-2.54+k*3.79

  box(x,307.427,z,1.568,.204,2.01,mahogany)

  panel('m crown2',(x,307.549,0),pi,0,0,z+.097,1.441,1.831)

for j in range(8):

 curve([(x,287.61+.118*j,5.264+.068*j-.139*cos(x*.438+.47*j)) for x in np.linspace(-41,46,77)],YF,.017+.002*j)

box(2.24,298.29,12.47,90.02,18.943,.625,stone)

for sg in [-1,1]:

 part([(x,298.34+sg*d,z+h) for h in [0,.169] for x,d,z in [(-42.88,9.61,13.086),(47.44,9.61,13.086),(39.46,0,16.594),(-34.87,0,16.594)]],F,roofclay)

 for j in range(396):

  x=-42.75+j*.228;d=max(0,(-34.87-x)*1.211,(x-39.46)*1.21)

  if d<9.6:rod((x,298.34+sg*d,16.774-.365*d),(x,298.34+sg*9.61,13.245),.049,roofclay,6)

 part([((47.44 if sg>0 else -42.88),298.34+9.61*j,13.23) for j in [-1,1]]+[(39.46 if sg>0 else -34.87,298.34,16.75)],[(0,1,2)],roofclay)

rod((-34.87,298.34,16.79),(39.46,298.34,16.79),.136,roofclay)

flush('灰绿立柱、木窗与陶瓦屋脊',.004)

for o in list(s.objects):

 if o.type!='MESH' or o.hide_render:continue

 x,y,z=o.location

 if abs(x)<5.08 and 258<y<290 and ('树' in o.name or '乔木' in o.name or '灌木' in o.name):o.location.x+=copysign(5.65,x)

for sg in [-1,1]:

 for j in range(4):

  q=clone('X4 · 常绿灌木',(sg*(4.97+.87*j),285.1+U(-.5,.56),-3.612),U(0,tau));q.scale=(1.228,1.131,U(1.54,2.54))

 for k in range(11):

  t=U(-1.8,1.81)

  curve([(sg*5.376,283.23,-3.59,.238),(sg*5.04,283.401,.58,.162),(sg*4.39,283.67,4.51,.133),(sg*4.5+t,283.8,8.129,.047)],paves[3],n=11)

  if k==0:break

 for j in range(3):

  q=clone('X4 · 沿岸地被',(sg*U(4.1,6.67),283.41,6.191),U(0,tau));q.scale=(3.12,3.13,3.27)

flush('梧桐树干',.004)

light('梧桐下的散射光',(0,279,6.72),1686,10,(.964,.977,1),(0,286,.045))



collection('康桥苑 · 西北角实拍复建')

T=(161.6,-207.7,3.923);a=-pi/2

W=aged(mat('西入口铝板','d5c8b8',.43,.48,.146,.001),'w ash',.34,.34)

wt=aged(mat('勒脚剁斧石','aea493',4,.77,.01,.011),'w brick',.81,.46)

def wp(k,x,y,z,w,h):return panel(k,T,a,x,y,z,w,h)

def wreck(x,y,z,w,d,h,mt):box(x,y,z,w,d,h,mt)

box(-12.594,-.507,0,11.697,.656,15.39,W)

for i in range(8):

 for j in range(13):

  x=-17.73+i*1.459;z=3.117+j*.991

  box(x,-.859,z,1.449,.104,.984,W)

  if j%4==0:

   for k in range(4):box(x+U(-.37,.37),-.916,z-U(.049,.18),.014,.011,U(.016,.114),paves[4])

for i in range(11):

 for j in range(14):

  x=-17.926+.819*j+.202*(i%2)

  if x>-7.19:continue

  box(x,-.918,.014+i*.283,.806,.123,.273,random.choice([wt,wt,stone,paves[2]]))

for z in [6.213,12.701]:

 box(-13.836,-.992,z,7.33,.207,.075,paves[4])

 for j in range(13):

  box(U(-17.43,-10.244),-.926,z-U(.138,.28),U(.011,.039),.024,U(.16,.28),paves[4])



for h in [8.884,10.971]:box(-12.932,-.951,h,4.878,.195,.079,steel)

# freestanding sign and directional plaque

cyl(-15.018,-1.434,0,.075,3.806,steel)

box(-15.02,-1.51,3.426,2.087,.266,.287,red)

for side in [-1,1]:

 curve([(-15.02+side*.435+.435*cos(t),-1.578,3.626+1.589*sin(t),.111) for t in np.linspace(0,pi,41)],yellow,n=10)

box(-14.157,-1.554,2.704,1.938,.086,.677,red)

wp('w sign',-14.157,-1.611,2.714,1.923,.651)

# west recess, stone cheeks, step returns and setback entrance

for j in range(8):

 y=-3.718+j*.453

 box(.02,y,-.141,13.491,.46,.305+.157*j,paves[2])

 box(.02,y-.198,.13+.157*j,13.49,.049,.026,paves[5])

 for i in range(12):box(-6.1+1.099*i,y,.166+j*.157,.009,.434,.002,paves[4])

box(.006,3.719,-.038,13.77,7.884,1.313,stone)

box(0,3.59,11.12,14.812,8.83,5.414,W)

for i in range(9):

 for j in range(4):box((i-4)*1.57,-.861,11.153+1.344*j,1.562,.075,1.337,W)

for j in range(10):

 for i in range(15):

  box(-6.48+i*.922,-.353+j*.84,11.058,.916,.835,.06,stone)

  if i%3==1 and j%3==1:cyl(-6.48+i*.922,-.353+j*.84,11.017,.086,.041,ivory)

box(6.775,-.96,0,1.26,1.079,16.53,W)

for i in range(10):box(6.78,-1.537,1.64*i,1.31,.1,1.632,W)

for i in range(8):

 for j in range(2):box(6.436+.653*j,-1.62,.322*i,.644,.116,.311,wt)

box(.1,7.121,1.256,13.68,.762,9.9,glass)

wp('w slit',-.095,6.695,4.446,7.391,6.573)

for i in range(29):box(0,6.63,4.481+i*.224,7.451,.106,.053,steel)

for i in range(5):box(-3.712+i*1.856,6.504,4.463,.075,.263,6.532,steel)

for i in range(8):

 x=-5.084+i*1.29

 wp('w door',x,6.611,1.288,1.242,3.21)

 box(x-.621,6.432,1.26,.087,.189,3.214,steel)

 box(x,6.396,2.912,1.246,.04,.06,red)

 for j in range(6):box(x-.503+.19*j,6.346+U(-.04,.04),1.346,.017,.03,3.05,paves[4])

box(-5.412,3.933,1.265,2.858,5.713,9.872,smoke)

for i in range(3):

 wp('w upper',-6.06+.805*i,1.057,7.244,.804,3.81)

 wp('w glass',-6.06+.805*i,1.043,4.476,.804,1.028)

 wp('w door',-6.06+.805*i,1.053,1.301,.804,3.143)

 box(-6.464+.805*i,1.016,1.277,.043,.095,9.86,steel)

for z in [5.529,6.448]:box(-5.398,.944,z,2.872,.253,.789,ivory)

for k in range(8):box(-6.762+.39*k,.786,5.56,.013,.08,1.615,steel)

for j in range(3):

 z=2.619+j*4.401

 box(11.64,-.565,z,8.82,.831,1.711,W)

 wp('w booth',11.64,-.595,z+1.788,8.79,1.918)

 for i in range(6):box(11.64,-.83,z+3.592+.134*i,8.719,.069,.047,steel)

 for i in range(8):box(7.432+i*1.195,-.73,z+1.713,.041,.062,1.994,steel)

box(8.564,-2.051,0,2.792,1.101,2.539,dark)

box(8.564,-2.051,2.543,3.201,1.526,.236,YF)

for x in [-3.873,4.48]:

 cyl(x,4.86,1.27,.308,.619,ivory)

 for i in range(32):

  t=U(0,tau);w=U(.24,.52);h=U(.537,1.23)

  curve([(x,4.86,1.846,.018),(x+w*.59*cos(t),4.86+w*.59*sin(t),1.784+.856*h,.046),(x+w*cos(t),4.86+w*sin(t),1.84+h,.008)],green)

wp('w stand',5.536,3.611,1.284,1.147,2.487)

box(5.536,3.653,1.266,1.171,.057,2.539,black)

box(0,-10.266,-.169,41,13.11,.177,dark)

for i in range(24):

 for j in range(9):

  x=-19.181+1.664*i;y=-4.565-j*1.429

  box(x,y,.009,1.477,1.255,.027,paves[3])

  for k in range(8):box(x-.654+.184*k,y,.035,.009,1.245,.003,paves[5])

  for k in range(7):box(x,y-.533+.177*k,.035,1.474,.009,.003,paves[5])

for j in range(9):cyl(-17.15+j*1.201,-2.951,.035,.041,1.162,steel)

for z in [.342,1.152]:box(-12.345,-2.951,z,9.683,.071,.074,steel)

finish('西面石墙、双层玻璃转角、门帘与侧向标识',T,a,.005)

for i in range(8):clone('X4 · 停车 · '+('mint' if i%2==1 else 'blue'),local(T,a,-16.872+i*.925,-3.718,.045),a+U(-.412,.131))

for i,(x,y) in enumerate([(-8.21,-6.85),(-10.49,-4.612),(-11.493,-4.666),(-2.186,-.726),(1.032,-2.78),(2.146,-2.407),(8,-5.14)]):

 ped(i+2,*local(T,a,x,y,.044 if y<-4 else 1.259+.35*y),a+U(-1.15,1.29))

clone('X4 · 驻车 · estate',local(T,a,11.253,-4.214,.04),.08)

light('西北角散射',local(T,a,-4,-14,10),4100,17,(.99,.97,.938),local(T,a,0,0,5))

light('凹廊散射',local(T,a,-1,2,9),820,6,(1,.958,.82),local(T,a,-3,2,2))



collection('入口 · 使用痕迹与灯具')

for o in list(s.objects):

 if o.hide_render or o.type!='MESH':continue

 x,y,z=o.location

 if '乔木' in o.name or '树' in o.name or '灌木' in o.name or '林下' in o.name:

  if 130<x<163 and -226<y<-177:

   o.location.y=-175.3+U(-.41,3.31) if y>-208 else -232+U(-2.1,1.8)

for j in range(5):

 y=289.7+j*3.79

 light('南北穿堂',(0,y,-1.31),56,1.21,(1,.907,.677))

 box(0,y,-1.248,.42,.68,.072,honey)

 for sg in [-1,1]:

  box(sg*1.084,y-.17,-3.112,.065,2.46,.12,paves[5])

  box(sg*1.106,y,-2.992,.09,2.761,1.944,mathstone)

light('北口天光',(0,308.34,1.677),530,4,(1,.954,.858),(0,305.71,-3.21))

for sg in [-1,1]:

 for j in range(10):

  x=sg*U(2.573,3.36)

  box(x,285.37,1.844-U(.14,.36),.009,.01,U(.081,.284),paves[4])

 for k in range(4):

  x=sg*4.56;z=-2.66+k*3.83

  photo('m side',x,288.828,z,1.309,1.727)

 for j in range(22):

  x=sg*U(1.61,4.6);y=U(282.18,284)

  blot(x,y,-y/80+.048,.051,.032,soil)

 x=sg*4.88

 curve([(x,282.28,-3.567,.227),(x*.941,282.572,-1.028,.193),(x*.853,282.704,1.37,.144),(x*.761,283.006,4.18,.114),(x*.672,283.331,7.64,.086)],paves[2],n=14)

 for j in range(8):

  curve([(x*.792,283.09,3.98,.063),(x*.77+U(-.714,.16),283.11,5.93,.042),(x*.7+U(-1.23,1.31),283.341,8.661,.022)],paves[2])

for j in range(13):

 q=clone('X4 · 沿岸地被',(-5.92+.98*j,282.997,6.28+U(-.27,.41)),U(0,tau));q.scale=(2.85,1.77,1.6)

flush('排水痕与走廊顶灯',.002)

for i in range(4):

 x=5.137+i*.401

 box(x,6.568,4.991,.396,.157,2.476,W)

 for j in range(6):box(x,6.55,4.19+j*.133,.402,.161,.061,steel)

for j in range(11):

 x=-3.79+.874*j

 box(x,6.377,4.461,.033,.088,6.511,steel)

 box(x,6.358,4.38,.875,.321,.077,paves[5])

for i in range(59):

 x=U(-17.91,14.512);y=U(-13,-5);blot(x,y,.04,.043,.024,soil if i%3 else paves[5])

for i in range(8):

 box(.065,-3.912+.451*i,.132+i*.157,13.417,.044,.014,paves[5])

finish('西厅右侧设备封板与排水细节',T,a,.002)



collection('中一楼 · 北口接入与前坪')

box(0,308.67,-4.074,10.884,3.13,.474,paves[3])

for sg in [-1,1]:

 box(sg*.537,309.756,-3.589,1.041,.064,2.453,mahogany)

 photo('m glass',sg*.537,309.708,-3.435,.847,2.184)

 box(sg*.131,309.642,-2.71,.055,.071,.351,steel)

 box(sg*1.23,309.736,-3.605,.271,.196,2.86,stone)

box(0,309.656,-1.05,2.83,.646,.283,stone)

box(0,283.395,-3.78,11.142,2.057,.196,paves[5])

for i in range(47):

 x=U(-5.4,5.4);y=U(282.44,284.25)

 blot(x,y,-3.575,.073,.021,random.choice([dark,soil]))

for sg in [-1,1]:

 for j in range(6):

  x=sg*U(4.42,6.55)

  q=clone('X4 · 沿岸地被',(x,284.247,-3.517),U(0,tau));q.scale=(1.526,1.18,2.39)

 flush('门后横道与对面入口',.005)

for j in range(42):

 t=U(0,tau);x=U(-5.75,5.75);z=6.529+U(-.38,.33)

 for k in range(10):

  u=x+.27*k*cos(t)

  part([(u,282,z),(u+.147,282.04,z-.113),(u+.236,282.11,z+.079),(u+.067,282.06,z+.126)],[(0,1,2,3)],green)

flush('檐前树影')

tint('w door',(.33,.35,.36))

tint('w ash',(.49,.492,.549))

tint('m crown2',(.55,.56,.49));tint('m crown',(.624,.596,.58))

for j in range(0):

 box(1.526,96.252+j*.443,.196,.348,.342,.751,steel)

flush('检票侧栏',.01)

for j in range(8):

 box(-12.939,-.977,8.782+j*.011,4.79,.028,.011,paves[4])

for j in range(0):

 x=U(-16.7,-7.06)

 box(x,-.971,2.77,.024,.025,U(.38,1.155),paves[4])

for i in range(19):

 box(-6.739+i*.731,-.54,11.138,.011,.118,3.612,paves[4])

for j in range(3):

 x=3.57+j*1.121;box(x,6.361,1.318,1.066,.192,3.069,smoke)

 for i in range(5):box(x,6.225,1.39+.64*i,1.084,.065,.049,steel)

box(5.667,5.678,1.31,1.583,2.249,9.71,W)

for i in range(8):

 box(5.643,4.53,2.326+i*1.131,1.618,.033,.025,paves[4])

finish('西侧勒脚雨线和回折隔墙',T,a,.002)



collection('逸夫工程馆 · 东北圆厅与翼楼')

lines.update(json.loads((D/'signs.json').read_text()))

hide(old('17 校园建筑 / 逸夫工程馆'))

trim('27 周边屋面',lambda i,x,y,z:-140<x<-73 and -53<y<-6)

for o in list(s.objects):

 x,y,z=o.location

 if ('乔木' in o.name or '绿篱' in o.name) and -91<x<-67 and -53<y<3:o.location.y=-57+U(-1.12,2.01)

ec=aged(mat('工程馆面砖','d2ab96',.822,.86,.01,.004),'eWall',.806,.55)

eb=mat('工程馆腰线','956f5d',1.2)

em=mat('不锈钢包板','c2bdb3',2,.45,.34,.002)

el=mat('避雷构架','57544d',5,.51,.51,.001)

eg=mat('弧幕墙','99b4bb',.223,.26,.215,.00061)

for x,y,w,d,H in [(-112.01,-16.32,50.88,15.3,20.87),(-84.135,-33.57,14.671,32.53,20.87),(-129.54,-35.56,14.17,23.6,20.81),(-102.18,-37.51,15.46,22.18,12.87)]:

 tower([(x+i*w/2,y+j*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],-.41,H,ec,YR)

 topmap('ifix',x,y,H+.092,w-.27,d-.27)

box(-86.44,-18.77,.028,9.78,11.71,20.84,ec)

box(-79.118,-52.08,1.108,5.452,4.581,10.977,ec)

flush('教研翼与中庭 · 航拍屋面',.015)

for p,a,L in [((-76.79,-17.322,.88),pi/2,32.54),((-86.57,-8.657,.88),pi,50.87)]:

 # local x extends along each facade

 sign=-1 if a<2 else 1

 for z in [4.12,8.23,12.34,16.45]:

  box(sign*L/2,-.051,z,L,.186,.306,eb)

 for j in range(5):

  z=.754+4.041*j

  for k in range(int((L-4)/4.14)):

   x=sign*(6.04+4.18*k)

   box(x,-.122,z,3.997,.296,2.077,mahogany)

   panel('eWin',p,a,x,-.285,z+.042,3.881,1.98)

   for i in range(6):box(x+(i-2.5)*.77,-.337,z,.042,.097,2.068,em)

   box(x,-.384,z+1.5,3.97,.081,.046,em);box(x,-.304,z-.097,4.068,.395,.123,stone)

   if k%2 or j%2:

    box(x+1.177,-.508,z-.861,.977,.562,.665,paves[1])

    rod((x+1,-.788,z-.519),(x+1,-.82,z-.519),.247,paves[5],24)

    for u in range(9):box(x+1,-.826,z-.711+.048*u,.428,.016,.011,steel)

    curve([(x+1.662,-.585,z-.572),(x+1.795,-.253,z-.795),(x+1.842,-.09,z+.233)],dark,.026)

  box(sign*1.998,-.049,z,2.73,.234,2.422,glass)

  if j>0:

   for k in range(12):

    x=sign*1.998+1.498*cos(pi*(k+.5)/12);y=-.154-.525*sin(pi*(k+.5)/12)

    box(x,y,z+1.562,.442,.211,.56,ec)

   box(sign*1.998,-.272,z+1.543,2.88,.512,.067,eb)

  else:box(sign*1.998,-.05,z+2.411,2.73,.248,2.194,glass)

  box(sign*1.998,-.239,z,.042,.172,2.21,em)

 for j in range(3):

  curve([(sign*u,-.424,3.156+.027*j+.423*cos(u*.801+j*.39)) for u in np.linspace(1,L-.317,86)],el,.019)

 finish('浅砖、灰窗、弧形雨眉与挂墙机',p,a,.008)

cx=-83.875;cy=-15.814

def ep(t,r,z):return (cx+r*cos(t),cy+r*sin(t),z)

def arc(a1,a2,r,R,z,h,mt):

 part([ep(t,k,H) for H in [z,z+h] for t,k in [(a1,r),(a1,R),(a2,R),(a2,r)]],F,mt)

cyl(cx,cy,1.18,7.154,21.081,eg,96)

cyl(cx,cy,22.26,7.188,.153,YR,96)

for j in range(64):

 t=j*tau/64;t1=t+tau/64

 rod(ep(t,7.174,1.314),ep(t,7.174,22.464),.043,em)

 if j<19 or j>61:

  for l in range(15):

   z=6.747+l*1.019

   arc(t+.001,t1-.001,7.155,7.183,z,.994,random.choice([eg,eg,eg,eg,smoke]) if l in (5,11) else eg)

   arc(t,t1,7.181,7.218,z,.043,el)

 for z in [22.42,22.727,23.28]:

  rod(ep(t,7.153,z),ep(t1,7.153,z),.055,steel)

 rod(ep(t,9.741,24.231),ep(t1,9.741,24.231),.089,el)

 if not j%2:

  rod(ep(t,7.117,22.354),ep(t,7.117,23.33),.058,el)

  rod(ep(t,7.117,23.31),ep(t,9.756,24.238),.083,el)

  rod(ep(t,7.117,22.48),ep(t,9.756,24.238),.041,steel)

for j in range(3):

 t=j*tau/3;cyl(*ep(t,.837,22.36),.085,5.27,el)

 for k in range(7):

  rod(ep(t,.837,22.38+.72*k),ep(t+tau/3,.837,23.1+.72*k),.038,el)

  rod(ep(t,.837,22.38+.72*k),ep(t+tau/3,.837,22.38+.72*k),.036,el)

cyl(cx,cy,26.96,.079,3.114,steel)

flush('圆塔、外挑钢环与天线桁架',.006)

for j in range(28):

 t=-.085+j*.0624

 arc(t,t+.0624,6.865,9.41,5.469,1.534,dark)

 arc(t,t+.0608,9.407,9.433,5.469,1.534,em)

 arc(t,t+.06235,6.864,9.434,5.408,.061,el)

 if not j%2:cyl(*ep(t,8.806,5.364),.113,.062,ivory)

 arc(t,t+.0623,7.121,7.227,1.603,3.806,glass)

 rod(ep(t,7.246,1.65),ep(t,7.246,5.371),.048,steel)

 for k in range(6):

  arc(t,t+.0624,6.91,10.517-k*.36,.836+k*.136,.136,stone)

  arc(t,t+.0623,10.512-k*.36,10.528-k*.36,.838+k*.136,.071,paves[5])

for j,k in enumerate('逸夫工程馆'):

 t=pi/4+(j-2)*.168

 place(solid('逸夫工程馆铜字', 'cut'+k,.895,.866,gold,.037),ep(t,9.49,6.225),t+pi/2)

flush("工程馆环形雨篷与踏步",.007)

T1=ep(pi/4,7.296,1.644)

panel('refDoor',T1,3*pi/4,0,-.082,0,5.986,2.696)

for j in range(7):box(j*.992-2.976,-.176,0,.073,.168,3.054,em)

for z in [.016,1.43,2.655,3.053]:box(0,-.139,z,6.08,.212,.076,em)

finish('弧面包板、门头与六级圆阶',T1,3*pi/4,.007)

panel('ename',(-76.366,-17.981,1.831),pi/2,0,0,0,1.094,2.54)

box(-74.32,-28.765,.067,7.432,52.617,.762,paves[4])

box(-83.76,-6.272,-.268,27.95,11.027,1.093,paves[3])

for i in range(16):

 box(-70.41,-13.04-i*2.31,.122,.708,2.27,.776,stone)

for i in range(9):clone('X4 · 停车 · '+random.choice(['red','blue','mint','city']),(-72.266+U(-.38,.39),-19.11-1.143*i+U(-.18,.18),.84),pi/2+U(-.58,.54))

for i in range(5):clone('X4 · 停车 · '+random.choice(['blue','red','mint']),(-86.87-i*.91,-4.001+U(-.35,.35),.837),U(-.38,.29))

ped(4,-77.63,-3.46,.833,-.7);ped(7,-72.98,-14.2,.84,1.6)

flush('工程馆前小广场与立缘',.005)

bark=mat('棕榈叶鞘','584332',5,.82,.012,.024)

for i in range(4):

 x=-94.11-6.085*i;y=-5.54;z=.867;h=U(4.45,7.1)

 cyl(x,y,z,.233,h,bark,18)

 for k in range(round(h/.166)):cyl(x,y,z+k*.163,.291,.103,bark,13)

 for k in range(39):

  t=U(0,tau);r=U(1.08,2.329);a1=U(-.44,1.376)

  def palm(u,v):return (x+r*u*cos(t)-v*sin(t),y+r*u*sin(t)+v*cos(t),z+h+u*a1+.71*sin(u*pi)-1.11*u**3)

  rod(palm(0,0),palm(.514,0),.024,green)

  for j in range(16):

   w=(j-7.5)*.051

   part([palm(.4,0),palm(.77,.68*w-.039),palm(U(.85,1.114),w),palm(.77,.68*w+.039)],[(0,1,2,3)],random.choice([green,m('X4 · 新老叶 0'),m('X4 · 新老叶 4')]))

 for j in range(7):

  q=clone('X4 · 沿岸地被',(x+U(-2.7,2.7),y+U(-1.36,.7),.811),U(0,tau));q.scale=(1.204,1.253,1.431)

flush('北侧棕榈与地被')



light('东北面天光',(-64,-1,16),9100,14,(.96,.98,1),(-83,-14,9))

light('雨棚内反射',(-77.88,-9.922,5.331),394,4,(1,.84,.67))

for j in range(15):

 x=-74.2+U(-.51,.6);y=-13.7-j*2.497

 blot(x,y,.831,U(.19,.56),U(.101,.792),paves[5])

for j in range(4):

 x=-89-j*9.28;box(x,-2.487,.46,8.972,.41,.51,ec)

 for k in range(6):box(x+(k-2.55)*1.31,-2.487,.946,1.296,.49,.086,stone)

for j in range(18):

 x=-90.8-j*2.521;box(x,-11.04,20.965,.13,5.32,.034,paves[5])

 for k in range(4):blot(x+U(-1,1),-11.4+U(-2.23,2.47),20.971,.124,.36,tar)

for i in range(2):

 x=-84.1+i*2.22;cyl(x,-15.81,22.416,.087,1.956,steel)

for j in range(44):

 t=U(-.11,1.682);r=U(7.656,9.353)

 blot(*ep(t,r,7.006),.059,.144,paves[5])

for i in range(4):

 j=i*1.82;box(-89.11-j,-8.309,.83,1.412,.125,3.54,glass)

for j in range(5):

 for i in range(15):

  y=-13.38-j*6.89;box(-137.533,y+i*.31,1.08+j*2.54,.11,.299,1.313,smoke)

flush('东北入口檐灰与北侧树池',.006)

collection('独立字 · 康桥苑')

typeface=mat('浅银字面','d3cec0',7,.431,.48,.001)

for sg in [-1,1]:

 t=(189+sg*27.4,-207.7,3.923);a=sg*pi/2

 X=-12.933 if sg<0 else -12.55;Y=-1.073 if sg<0 else -.978

 for i,k in enumerate('康桥苑'):

  place(solid('康桥苑 · '+k,'cut'+k,1.029,1.082,typeface,.043),local(t,a,X+(i-1)*1.813,Y,10.196),a)

  for z in [9.946,10.406]:

   rod(local(t,a,X+(i-1)*1.813,Y+.047,z),local(t,a,X+(i-1)*1.813,Y+.227,z),.024,dark)

 words='PARADISE OF CAMBRIDGE'

 widths=[.062 if k=='I' else .306 if k=='M' else .139 if k==' ' else .222 for k in words]

 pos=-.5*(sum(widths)+.035*(len(words)-1))

 for k,w in zip(words,widths):

  if k!=' ':place(solid('英文 · '+k,'cut'+k,w,.292,typeface,.029),local(t,a,X+pos+w*.5,Y+.022,9.279),a)

  pos+=w+.035

flush('点式安装螺钉',.002)

collection('校园表面 · 雨蚀与使用')

def weather(mt,scale,power,dir=(1,1,1)):

 nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');L=nt.links.new

 def node(n,x,y):

  v=nt.nodes.new('ShaderNode'+n);v.location=x,y;return v

 v=node('VectorMath',-1450,-768);v.operation='MULTIPLY';v.inputs[1].default_value=dir;L(node('TexCoord',-1650,-765).outputs['Object'],v.inputs[0])

 q=node('TexNoise',-1220,-746);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=8.1;q.inputs['Roughness'].default_value=.67;q.inputs['Distortion'].default_value=.31

 L(v.outputs[0],q.inputs[0])

 ramp=node('ValToRGB',-998,-714);r=ramp.color_ramp;r.elements[0].position=.283;r.elements[0].color=(.041,.035,.028,1);r.elements[1].position=.558;r.elements[1].color=(1,1,1,1)

 e=r.elements.new(.428);e.color=(.31,.264,.194,1);e=r.elements.new(.464);e.color=(.834,.78,.71,1);L(q.outputs[0],ramp.inputs[0])

 mix=node('MixRGB',-626,-756);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=power

 L(bs.inputs[0].links[0].from_socket,mix.inputs[1]);L(ramp.outputs[0],mix.inputs[2]);L(mix.outputs[0],bs.inputs[0])

 bp=node('Bump',-378,-770);bp.inputs['Strength'].default_value=.39;bp.inputs['Distance'].default_value=.008

 L(q.outputs[0],bp.inputs['Height'])

 if bs.inputs['Normal'].links:L(bs.inputs['Normal'].links[0].from_socket,bp.inputs['Normal'])

 L(bp.outputs[0],bs.inputs['Normal'])

for q in [mathstone,brick,ec,W,wt,clad,YP,YI,JC,wall]:weather(q,1.34,.592,(2.9,2.9,.67))

for q in [stone,sand,*paves,red,black,em,dark,YR]:weather(q,2.11,.665)

for q in [m('X5 · 暖白'),steel,mahogany,typeface]:weather(q,4.34,.285)

for q in [stone,red,black]:weather(q,9.467,.457,(1,1,.47))

lichen=mat('潮苔','555038',4,.884,.006,.021)

salt=mat('浅色泛碱','dbd3bc',7,.879,.006,.012)

# thin deposits that taper down from individual joints

def drip(p,a,w,h,mt):

 x,y,z=p

 v=[]

 for k in range(6):

  u=U(-.175,.175)*w;r=w*(1-k*.197)*U(.587,1.12)

  for sg in [-1,1]:

   q=(r*sg+u)*.5;v.append((x+q*cos(a),y+q*sin(a),z-h*k/5))

 part(v,[(j,j+1,j+3,j+2) for j in range(0,10,2)],mt)

for sg in [-1,1]:

 for X in [27,33,39,45]:

  for j in range(6):

   x=sg*X;y=-85-6*j

   for k in range(4):

    t=k*pi/2

    box(x+1.801*sin(t),y-1.801*cos(t),3.963,3.61,.077,.123,random.choice(paves[2:]),t)

    for l in range(11):

     u=U(-1.73,1.73);r=U(1.592,1.75)

     xx=x+r*sin(t)+u*cos(t);yy=y-r*cos(t)+u*sin(t)

     blot(xx,yy,3.992,U(.027,.118),U(.026,.139),random.choice([soil,lichen,green]))

     for p in range(5):

      xx+=U(-.021,.021);yy+=U(-.026,.026)

      part([(xx-.007,yy,3.995),(xx+.007,yy,3.995),(xx+U(-.06,.06),yy+U(-.04,.04),4+U(.061,.158))],[(0,1,2)],random.choice([soil,green,lichen]))

flush('下沉草格 · 外露石沿与边缘黄草')

for x,y in [(-36,-88),(-36,-112),(36,-88),(36,-112)]:

 for k in range(4):

  a=k*pi/2

  for j in range(8):

   u=-3.48+.87*j

   for r in [3.481,3.483]:

    z=4.5 if r<3.482 else 4.36

    drip((x+u*cos(a)+r*sin(a),y+u*sin(a)-r*cos(a),z),a,U(.027,.074),U(.111,.301),random.choice([paves[5],salt,lichen]))

   for i in range(7):

    d=U(.06,.839)

    u1=u+d;u2=U(3.11,3.469);X=x+u1*cos(a)+u2*sin(a);Y=y+u1*sin(a)-u2*cos(a)

    blot(X,Y,4.507,U(.007,.046),U(.004,.036),random.choice([paves[4],paves[5],salt]))

   for i in range(14):

    h=U(.008,.091);q=u+U(.01,.851)

    blot(x+q*cos(a)+3.539*sin(a),y+q*sin(a)-3.539*cos(a),4.104,h,h*.77,random.choice([soil,lichen,paves[4]]))

 for j in range(4):

  a=U(0,tau);X=x+U(-1.7,1.7);Y=y+U(-1.7,1.7)

  curve([(X+.061*i*cos(a)+U(-.031,.031),Y+.061*i*sin(a)+U(-.023,.023),4.5064,U(.001,.004)) for i in range(14)],dark,n=4)

for x in [-2.99,2.99]:

 for i in range(128):

  X=x+U(-.457,.457);z=-2.862+U(.03,.23)

  drip((X,285.355,z),0,U(.001,.031),U(.016,.101),random.choice([paves[3],paves[4],salt]))

 for z in [1.808,-2.029,.082]:

  for j in range(15):drip((x+U(-.431,.431),285.369,z),0,U(.006,.017),U(.06,.247),paves[4])

for i in range(96):

 x=U(-3.894,3.894);drip((x,284.167,3.49),0,U(.003,.021),U(.041,.243),random.choice([paves[2],paves[4]]))

for j in range(150):

 blot(U(-3.918,3.991),U(284.27,284.48),-3.398,U(.008,.067),U(.007,.033),random.choice([paves[4],dark,soil]))

for i in range(63):

 x=U(-17.374,-7.353)

 drip(local((161.6,-207.7,3.923),-pi/2,x,-.917,random.choice([6.196,8.87,10.937])),-pi/2,U(.002,.015),U(.034,.215),paves[4])

flush('基座水线、细裂隙与门楣挂灰')

collection('北馆 · 读者、值班台与陈设')

for i,(x,y,ang) in enumerate([(-1.917,97.112,.031),(2.313,100.63,2.88),(-4.84,99.645,1.4),(3.34,97.89,2.91),(5.37,99.65,-.49),(-.67,100.281,.71),(1.02,93.669,.711)]):

 ped(i+1,x,y,.197 if y>94.721 else .786,ang)

desk=mat('枫木','97714c',2,.52,.002,.004)

screen=luminous(mat('门禁显示','164a59',4,.35,.06,.001),.443,(.29,.74,.857))

for j in range(6):

 x=(j-2.5)*1.09

 box(x,98.671,1.167,.244,1.967,.042,steel)

 box(x,98.099,1.21,.162,.268,.029,screen)

 for y in [98.49,98.87]:

  box(x+.14,y,.23,.018,.285,.856,smoke)

  box(x+.14,y,.637,.021,.284,.039,red)

 for i in range(3):box(x,97.721,.891+.042*i,.157,.024,.014,dark)

for x in [4.49,-5.46]:

 box(x,99.92,.191,1.783,.874,.817,desk)

 box(x,99.92,1.008,1.895,.949,.073,stone)

 box(x,99.91,1.086,.08,.066,.282,black)

 box(x,99.937,1.273,.574,.057,.368,black)

 box(x,99.901,1.296,.538,.019,.31,screen)

 for j in range(6):box(x+.577,99.847,1.088+j*.017,.231,.301,.016,random.choice([red,ivory,blue]),U(-.147,.17))

 for j in range(12):box(x-.055+.034*j,99.629,1.094,.031,.142,.016,YF)

 cyl(x-.606,99.747,1.08,.046,.23,blue)

for x in [-6.49,6.53]:

 box(x,96.831,.192,2.178,.127,2.94,wood)

 for side in [-1,1]:

  box(x+side*.52,96.959,.262,.977,.127,2.704,mahogany)

  box(x+side*.139,97.053,1.22,.052,.082,.471,gold)

  box(x+side*.52,97.035,2.143,.784,.104,.563,glass)

for j in range(11):

 x=-1.042+j*.204

 box(x,95.311,.197,.166,.589,.006,yellow)

 for k in range(5):box(x,95.061+.12*k,.203,.122,.04,.005,paves[1])

for j in range(120):

 x=U(-3.6,3.6);y=U(95.58,99.667)

 blot(x,y,.197,U(.007,.035),U(.011,.082),random.choice([paves[2],paves[3]]))

for k in range(12):

 x=U(-2.77,2.77);y=94.63-k*.333

 for l in range(5):blot(x+U(-.18,.18),y+U(-.143,.143),.342+k*.149,U(.018,.087),U(.007,.042),paves[4])

for i in range(4):

 x=-3.96;y=98.244+i*.308

 cyl(x,y,.197,.137,.31,red)

 for k in range(16):

  t=U(0,tau);curve([(x,y,.457,.006),(x+.137*cos(t),y+.137*sin(t),U(.799,1.187),.043),(x+.243*cos(t),y+.243*sin(t),U(.761,1.082),.005)],green)

flush('自助闸机、导盲带、书刊、花盆和磨亮的踏步',.003)





for x,y,a,col in [(-72.1,-15.15,1.12,'red'),(-72.5,-16.17,1.83,'blue'),(-72.27,-17.21,1.61,'mint'),(-81,-4.42,-.19,'blue'),(-82.23,-4.32,.51,'red'),(-84.72,-4.06,-.39,'mint')]:

 clone('X4 · 停车 · '+col,(x,y,.833),a)

streak=mat('铝板挂灰','8a8984',5,.6,.22,.002)

for j in range(5):

 for i in range(27):

  t=pi/4+(j-2)*.168+U(-.039,.039)

  drip(ep(t,9.436,U(5.84,5.97)),t+pi/2,U(.004,.016),U(.089,.37),streak)

flush('铜字下的雨线',0)



collection('实景复核')

views={

'Engineering':((-60,-9.381,2.67),(-82.4,-18.37,11.36),21,.87),

'ENorth':((-91,5.93,2.6),(-83,-10,9.26),21,.91),

'EEntrance':((-65,-1.74,2.63),(-78,-10,5.05),30),

'ETop':((-33,24,75),(-106,-27,9),33),

'Jiao':((12,85,74),(110,38,9),32),

'Net':((41,17,34),(102,35,11),32),

'JiaoTop':((110,45,139),(110,45,0),42,1),

'Campus':((-41,97,132),(96,-55,8),31),

'Yifu':((36,-95,6.08),(95,-101,19.08),27),

'YifuAir':((37,-20,62),(105,-100,15),37),

'YifuTop':((106,-73,178),(106,-71,9),36,.8),

'YifuTip':((56,-130,49),(101,-103,30),46),

'Roof':((132,-270,96),(189,-207,16),31),

'EastPark':((88,128,85),(103,197,-2),34),

'WestPark':((-78,180,60),(-119,204,-2),38),

'Wenzhi':((38,-99,36),(0,-139,6),34),

'Spine':((4,-137,11),(0,-239,41),24,.92),

'Print':((25,-114.32,5.11),(36,-111.73,7.02),36,.82),

'Paper':((-30,-123,5.67),(-36,-112,6.31),45),

'Fire':((-33,-77.5,5.69),(-36,-88,6.14),42),

'Compass':((24,-94,6.36),(36,-88.7,5.91),45),

'Plan':((1,-139,107),(0,-100,4),36),

'Stairs':((-6,-106,5.82),(0,-136,7.3),35),

'Bridge':((89.3,158.5,-.22),(96,163.5,-.49),27),

'Pool':((-2,146,.47),(.83,189,5.96),23),

'Goddess':((-2.56,217.7,2.97),(0,211.45,2.62),39,.85),

'Rocket':((7,113,2.52),(10.94,104.9,3.64),42,.81),

'Gear':((-8.6,112.4,2.02),(-10.54,104.9,3.08),49,.8),

'Peng':((-130,204,-.82),(-138,205,-.91),45,1),

'East':((395,-157.2,5.61),(376,-156.51,5.96),27),

'WestFood':((141.6,-187.95,5.659),(161.6,-202.54,5.659),34.5,1.5),

'EastFood':((235,-196,5.67),(214,-211,9.13),25),

'Inside':((-3.36,94.03,2.61),(3.98,98.34,3.14),17),

'Math':((0,258.82,-1.85),(0,289,-1.85),76.5,.79),

'MathWing':((-17,226,32),(2,298,6.55),25),

'MathPass':((.09,282.8,-1.59),(0,290,-1.584),26),

'WestAngle':((134,-199,5.514),(161,-205,9),29),

'South':((-5,-606,6.23),(0,-580,6.2),34),

'Library':((-1.2,-52.6,6.17),(0,-40,9.17),23)}

args=sys.argv[sys.argv.index('--')+1:];tag=args[0];size=int(args[1]);cams={}

for k,(a,t,f,*aspect) in views.items():

 d=b.data.cameras.new(k);o=obj(k,d);o.location=a;o.rotation_euler=(Vector(t)-Vector(a)).to_track_quat('-Z','Y').to_euler();d.lens=f;d.clip_end=3000;o['ratio']=aspect[0] if aspect else 1.6;cams[k]=o

cams['Math'].data.shift_y=.245

cams['WestFood'].data.shift_y=.164

def setup(k,w):

 s.camera=cams[k];ratio=s.camera['ratio'];s.render.resolution_x=round(w*min(1,ratio));s.render.resolution_y=round(w/max(1,ratio))

s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'

if tag in ['done','new']:

 setup('YifuAir',1920);s.cycles.samples=64;s.render.filepath='//x5/render_';s.render.use_persistent_data=False;b.context.preferences.filepaths.save_version=0

 b.ops.wm.save_as_mainfile(filepath=str(D.parent/'xingqing-campus.blend'),compress=True)

s.render.use_persistent_data=True;s.cycles.samples=8 if size>780 else 3;s.cycles.use_denoising=True

for k in args[2:]:

 setup(k,size if k in ['Print','Fire','Paper','Compass','YifuAir','Jiao','Plan','Yifu','YifuTip','Roof','WestFood','Math','MathPass','WestAngle'] else min(size,820));s.cycles.samples=(9 if k in ["Print","Fire","Paper","Compass","YifuAir","Jiao","Plan","Yifu","YifuTip","Roof","WestFood","Math","MathPass","WestAngle"] else 6) if tag in ['done','new'] else 3;s.render.filepath=str(D/(tag+k+'.png'));b.ops.render.render(write_still=True)

