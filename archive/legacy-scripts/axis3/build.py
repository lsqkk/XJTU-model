import bpy as b,bmesh,sys,random,numpy as np
from math import *
from pathlib import Path
from mathutils import Vector
D=Path('axis3').resolve()
s=b.context.scene
random.seed(129)
U=random.uniform
def collection(n):
 global C
 C=b.data.collections.new('X3 · '+n);s.collection.children.link(C);return C
def obj(n,d):
 o=b.data.objects.new('X3 · '+n,d);C.objects.link(o);return o
def old(n):return next(o for o in s.objects if o.name.startswith(n))
def hide(o):o.hide_viewport=o.hide_render=True
def trim(n,fn):
 o=old(n);bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if fn(v.index,*v.co)],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
def mat(n,color,scale=3,rough=.76,metal=0,bump=.009,tex=None):
 m=b.data.materials.new('X3 · '+n);m.use_nodes=True;t=m.node_tree
 p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 def node(k,x,y):
  q=t.nodes.new('ShaderNode'+k);q.location=(x,y);return q
 L=t.links.new
 coord=node('TexCoord',-1110,0)
 def noise(sc,y):
  q=node('TexNoise',-870,y);q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=6;L(coord.outputs['Object'],q.inputs[0]);return q.outputs[0]
 a=noise(scale,50);f=noise(scale*28,-260)
 r=node('ValToRGB',-610,50)
 for e,k,j in zip(r.color_ramp.elements,[.62,1.1],[.25,.68]):
  e.position=j;e.color=(*[(v/255)**2.2*k for v in bytes.fromhex(color)],1)
 L(a,r.inputs[0]);col=r.outputs[0]
 if tex:
  im=node('TexImage',-610,390);im.image=b.data.images.load(str(D/(tex+'.png')),check_existing=True);im.image.pack();col=im.outputs[0]
 mix=node('MixRGB',-285,240);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.23
 L(col,mix.inputs[1]);L(f,mix.inputs[2]);L(mix.outputs[0],p.inputs[0])
 bp=node('Bump',-250,-160);bp.inputs['Strength'].default_value=.38;bp.inputs['Distance'].default_value=bump
 L(f,bp.inputs['Height']);L(bp.outputs[0],p.inputs['Normal'])
 return m
def mesh(n,v,f,m,uv=None,smooth=False,bevel=0):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.materials.append(m);d.update()
 o=obj(n,d)
 if uv is not None:
  l=d.uv_layers.new()
  for loop in d.loops:l.data[loop.index].uv=uv[loop.vertex_index]
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(f))
 if bevel:
  q=o.modifiers.new('磨边','BEVEL');q.width=bevel;q.segments=2
 return o
F=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
V=[];FF=[];MM=[]
def part(v,f,m):
 i=len(V);V.extend(v);FF.extend(tuple(i+j for j in face) for face in f);MM.extend([m]*len(f))
def flush(n,bv=0):
 if not V:return
 ms=list(dict.fromkeys(MM));o=mesh(n,V,FF,ms[0],bevel=bv)
 for m in ms[1:]:o.data.materials.append(m)
 ix={m:i for i,m in enumerate(ms)};o.data.polygons.foreach_set('material_index',[ix[m] for m in MM]);V.clear();FF.clear();MM.clear();return o
def box(x,y,z,w,d,h,m,a=0):
 part([(x+i*w*cos(a)/2-j*d*sin(a)/2,y+i*w*sin(a)/2+j*d*cos(a)/2,k) for k in (z,z+h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],F,m)
def grid(n,k):
 return [(j,j+1,j+n+2,j+n+1) for i in range(k) for j in range(i*(n+1),i*(n+1)+n)]
def loft(rows,m,n=40,rag=0):
 v=[]
 for x,y,z,w,d in rows:
  for i in range(n):
   t=tau*i/n;r=1+U(-rag,rag);v.append((x+w*r*cos(t),y+d*r*sin(t),z))
 f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
 part(v,f+[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))],m)
def cyl(x,y,z,r,h,m,n=48):loft([(x,y,k,r,r) for k in (z,z+h)],m,n)
def ball(x,y,z,w,d,h,m,n=18):
 loft([(x,y,z-h*cos(t),w*sin(t),d*sin(t)) for t in np.linspace(.002,pi-.002,n)],m,n*2)
def rod(a,b1,r,m,n=10,r2=None):
 A,B=Vector(a),Vector(b1);q=(B-A).to_track_quat('Z','Y')
 part([P+q@Vector((R*cos(t*tau/n),R*sin(t*tau/n),0)) for P,R in [(A,r),(B,r2 or r)] for t in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n)),tuple(reversed(range(n)))],m)
def face(n,v,t):
 return mesh(n,v,[(0,1,2,3)],mat(n,'aaaaaa',9,.64,.09,.001,t),[(0,0),(1,0),(1,1),(0,1)])
def front(x,y,z,w,h,n,t):
 face(n,[(x+i*w/2,y,z+j*h) for i,j in [(-1,0),(1,0),(1,1),(-1,1)]],t)
stone=mat('雨浸灰麻','aba59b',1.8,.57);dark=mat('灰缝','504b46',5);black=mat('黑石','494445',6,.5)
steel=mat('氧化金属','a9a499',3,.5,.61,.002);red=mat('霞红','9e5c48',12,.56,.08,.003)
bronze=mat('古铜','68605a',8,.52,.56,.002)
collection('南馆 · 钱学森')
trim('08 环',lambda i,x,y,z:i>=7496)
Y=-43.31
box(0,Y,4.5,.74,.74,.06,black);box(0,Y,4.56,.78,.78,1.43,red);box(0,Y,5.99,.79,.79,.024,red)
box(0,Y,6.014,.61,.61,.238,black)
flush('花岗岩与黑石座',.009)
front(0,Y-.3904,4.56,.778,1.43,'红麻石正面','red')
front(0,Y-.391,5.685,.775,.299,'金字 · 国家杰出贡献科学家','gold')
for sign in [1,-1]:
 face('石座侧面',[(sign*.391,Y+i*.388,4.566+j*1.42) for i,j in [(-1,0),(1,0),(1,1),(-1,1)]],'red')
rows=np.loadtxt(D/'rows')
v=[];uv=[];N=288;K=238
for j in range(K+1):
 z=281-j;w,rear,fore=[np.interp(z,rows[:,0],r) for r in rows.T[1:]]
 for i in range(N+1):
  t=tau*(i/N-.5);x=w*sin(t);a=abs(x);c=cos(t);d=(fore+rear)/2+(fore-rear)/2*c
  def g(x0,y0,u,h):return exp(-((a-x0)/u)**2-((z-y0)/h)**2)
  if c>0:
   d+=(7*g(32,156,20,18)-5*g(24,129,18,11)+3*g(25,111,21,10)+3*g(25,130,11,5)+8*g(0,144,7,23)+9*g(0,162,9,9)+9*g(10,166,6,5)-6*g(6,170,4,3)+2*g(0,189,22,4)+3*g(0,198,20,5)-1.4*g(0,193,24,1.6)-5*g(0,207,19,4)-4*g(26,195,4,11)-4*g(14+(z-170)*.53,182,3,15)+5*g(0,219,19,11))*min(1,c*3)
  v.append((x*.00525,Y-d*.005,6.252+(281-z)*.005));uv.append((i/N,j/K+.013*exp(-((z-136)/52)**2)))
skin=mat('铜像 · 实拍展开','786452',12,.6,.18,.001,'skin')
nt=skin.node_tree
bs=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED')
nt.links.new(bs.inputs[0].links[0].from_socket,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.17
bs.inputs['Specular IOR Level'].default_value=.125
bs.inputs['Metallic'].default_value=.095
mesh('钱学森 · 颅面与颈部',v,grid(N,K),skin,uv,True)
for o in list(s.objects):
 if o.name.startswith('师生.') and 109<=int(o.name.split('.')[1])<=116:hide(o)
earmat=mat('铜像 · 耳甲细节','655448',10,.55,.23,.001,'ear')
for sign in [-1,1]:
 ev=[];euv=[]
 for j in range(33):
  a=j/32
  for i in range(65):
   t=tau*i/64;u=a*cos(t);v=a*sin(t)
   ev.append((sign*(.342-.039*u+.022*exp(-((a-.82)/.11)**2)-.02*exp(-((a-.4)/.26)**2)-.018*a**10+.012*v),Y+.102-.082*u+.034*v,6.834+.157*v))
   euv.append((.52+.39*u-.094*v,.5+.455*v))
 mesh('耳廓',ev,grid(64,32),earmat,euv,True)
# rough split slab
y0=Y-1.71
def top(u):return 4.66+.38*u
for j in range(2):
 for i in range(32):
  for k in range(8):
   def pt(a,h):
    u=a/32;return ((j-.5)*1.16+(U(-.022,.022) if h not in (0,8) else 0),y0+1.26*u,4.5+(top(u)-4.5)*h/8)
   part([pt(i,k),pt(i+1,k),pt(i+1,k+1),pt(i,k+1)],[(0,1,2,3)],red)
part([(x,y0+u*1.26,z) for h in [0,1] for x,u in [(-.58,0),(.58,0),(.58,1),(-.58,1)] for z in [top(u) if h else 4.5]],F[:3]+[F[4]],red)
flush('劈裂毛石')
face('钱学森图书馆记',[(x,y0+u*1.26,top(u)+.006) for x,u in [(-.408,.098),(.408,.098),(.408,.905),(-.408,.905)]],'ins')

blue=mat('靛青花纸','384474',18,.67)
petals=[mat('菊瓣'+str(i),col,13) for i,col in enumerate(['f7f0dc','f4c446','ec872b'])]
leaf=mat('叶','48562f',4)
for x0,y0a,h,r in [(0,Y-.56,5.02,.21),(-.29,Y-.51,5.02,.104)]:
 for k in range(24):
  a=k*2.4;l=r*sqrt(k/24);x=x0+l*cos(a);y=y0a+l*sin(a)*.64;z=h+.53-.105*l/r+U(-.03,.023)
  rod((x0+U(-.026,.026),y0a,h),(x,y,z),.004,leaf,5)
  ball(x,y,z,.021,.021,.023,petals[1],6)
  for j in range(12):
   t=tau*j/12;rod((x,y,z),(x+.042*cos(t),y+.042*sin(t),z+U(.008,.043)),.008,petals[k%3],5,.012)
 for i in range(12):
  a=tau*i/12
  part([(x0+w*r*cos(a+t),y0a+w*r*sin(a+t)*.65,h+z+U(-.02,.02)) for z,w in [(0,.59),(.22,.33),(.46,1.26)] for t in [-.4,0,.4]],grid(2,2),blue if x0==0 else petals[0])
flush('纪念花束')
# ramp, weathered parapets
for sign in [-1,1]:
 for i in range(12):
  x=sign*2.95;y=-57.4-i*.8
  box(x,y,4.515,.21,.797,.46,stone);box(x,y,4.968,.26,.799,.04,stone)
  rod((x,y-.401,5.52),(x,y+.401,5.52),.064,steel,16)
 for i in range(6):
  x=sign*(3.1+i*.31);box(x,-68.2,3.11,.315,2.3,1.4-.16*i,stone)
  box(x,-68.2,4.49-.16*i,.31,2.28,.025,dark)
for i in range(40):
 a=tau*i/40
 for r in (4.15,7.82):
  if r>7 and abs(cos(a+.078))<.38:continue
  def arc(t):return (r*cos(t),-50.39+r*.88*sin(t))
  A,B=arc(a),arc(a+tau/40);x,y=[(v+w)/2 for v,w in zip(A,B)]
  box(x,y,4.49,hypot(A[0]-B[0],A[1]-B[1]),.19,.51,stone,atan2(B[1]-A[1],B[0]-A[0]))
  rod((*A,5.54),(*B,5.54),.065,steel,14)
flush('环桥石栏与桥头侧阶',.006)
for o in [old('百年树人 · 四级'),old('百年树人 · 题碑')]:
 for i,m in enumerate(o.data.materials):
  if m.name in ['pave','stone','grey']:o.data.materials[i]=stone if m.name!='grey' else dark
face('西侧碑背 · 校舍浮雕与篆印',[(x-5.54,y,z) for x,y,z in [(1.48,-83.322,4.64),(-1.48,-83.322,4.64),(-1.32,-83.871,5.81),(1.32,-83.871,5.81)]],'seal')
collection('主楼 E · 北向挑空')
trim('H2 · 主E',lambda i,x,y,z:i>=1632)
# remove prior transoms, retain glazing and jambs

def cutboxes(n,check):
 o=old(n);p=o.data.vertices
 ids=set()
 for i in range(0,len(p),8):
  v=np.array([tuple(k.co) for k in p[i:i+8]])
  if check(*v.mean(0),*np.ptp(v,axis=0)):ids.update(range(i,i+8))
 trim(n,lambda i,*_:i in ids)
cutboxes('E03 ·',lambda x,y,z,w,d,h: y>-239 and w>19 and z>20)
tile=mat('暖灰面砖','c1ac92',1.3,.75);gasket=mat('嵌缝','77685d',2)
frame=mat('深色窗框','47464c',4,.58,.36)
glass=mat('烟蓝玻璃','596579',.44,.33,.42,.0003)
for i in range(23):
 box(0,-225.8-.45*i,86.006,20.37,.165,.052,tile)
for a in (-1,1):
 for i in range(4):
  x=a*(2.45+i*5.02)
  box(x,-226.05,91.9,.65,.86,2.38,tile)
  box(x,-226.04,94.25,.71,.92,.08,steel)
 for i in range(4):box(a*16.25,-227.27,88.42+i*.72,3,.58,.11,frame)
 for k in range(14):
  z=18.27+3.51*k
  box(a*5.77,-227.98,z+.2,3.84,.17,1.58,tile if k%2==0 else steel)
  for j in range(4):box(a*(3.86+j*.957),-227.88,z+.2,.033,.03,1.59,frame)
  box(a*8.84,-227.64,z,1.46,.24,3.5,glass)
  if k%3==1:box(a*9,-227.45,z,2.05,.43,1.25,tile)
 box(a*7.78,-227.42,17.68,.48,.68,49.63,tile)
 box(a*6.7,-226.3,70.55,.18,.65,1.22,frame)
 for z in [73,77,81,85]:
  box(a*9.3,-231.55,z,.75,2.8,.54,steel)
for sign in [-1,1]:
 for j in range(7):
  box(sign*16.41,-228-j*3.6,88.45,2.66,.21,5.58,frame)
 for j in range(6):box(sign*17.69,-239,92.04+j*.36,.17,26.6,.129,frame)
 box(sign*17.67,-225.86,88.4,.21,.22,5.72,frame)
for j in range(6):box(0,-225.79,92.17+j*.345,35.6,.19,.113,frame)
for i in range(4):
 box(0,-225.39+i*.135,71.59-i*.245,21.62-i*.53,.33,.13,tile)
box(0,-225.13,70.31,1.59,.75,1.98,tile)
box(0,-225.57,90.52,1.24,.44,1.44,frame)
for i in range(4):box(0,-225.38,90.58+i*.29,1.25,.4,.16,frame)
for j in range(9):
 x=(j-4)*2.1;box(x,-226.99,67.13,.23,.64,3.18,tile)
for z in [67.02,69.9]:box(0,-227.05,z,17.1,.73,.29,tile)
for z in [25.1,37.9,51.44,64.65]:
 for j in range(9):box(0,-226.81,z+.191*j,7.66,.24,.121,steel)
for z,r in [(80.98,7.67),(80.59,7.86),(80.23,7.64),(80.01,6.9)]:
 cyl(0,-239,z,r,.153,frame,120)
flush('格缝、设备层、冠梁与檐口',.013)

collection('腾飞塔 · 石材与塔冠')
hide(old('13 腾飞'))
marbles=[mat('洞石 '+str(i),col,3,.77,.02,.009) for i,col in enumerate(['c1a996','c3aa99','cdaf99','bda497','b39b8c','cdb39e'])]
clad=mat('板缝积灰','847166',4)
Y=208;Z=-1.07
def tower(t):
 w=.895+1.95*(1-t)**2.3+.24*(1-t);d=.94+1.65*(1-t)**2+.35*(1-t)
 k=.36+.56*(1-t)
 return [(-k,d),(k,d),(w,.28*d),(w,-.28*d),(k,-d),(-k,-d),(-w,-.28*d),(-w,.28*d)]
def wall(i,t,u,off=0):
 a=tower(t);x,y=[v+(w-v)*u for v,w in zip(a[i],a[(i+1)%8])]
 return (x*(1+off),Y+y*(1+off),Z+24.6*t)
for i in range(8):
 for j in range(38):
  def panel(l,r,low,hi,off,m):part([wall(i,t,u,off) for t,u in [(low,r),(low,l),(hi,l),(hi,r)]],[(0,1,2,3)],m)
  panel(0,1,j/38,(j+1)/38,-.007,clad)
  n=2 if i%2==0 else (4 if j<14 else 3)
  for k in range(n):panel((k+.004)/n,(k+.996)/n,(j+.006)/38,(j+.994)/38,U(-.001,.002),random.choice(marbles))
# arched recesses on side facets
for sign in [-1,1]:
 for i in range(30):
  def arch(j,base):
   a=pi*j/30;z=.01 if base else .01+.88*sin(a)
   return (sign*(tower(z/24.6)[2][0]+.012),Y+.78*cos(a),Z+z)
  part([arch(i,1),arch(i+1,1),arch(i+1,0),arch(i,0)],[(0,1,2,3)],clad)
  rod(arch(i,0),arch(i+1,0),.023,dark)
flush('腾飞塔 · 曲面分块石板与拱脚')
for i in [1,3,5,7]:
 face('塔冠雨蚀', [wall(i,t,u,.005) for t,u in [(.825,1),(.825,0),(1,0),(1,1)]],'leak')
# DJI 0865: two flat feet on one edge, arch with raised central arris,
# projecting return above the opposite edge, continuous loft into rectangular stalk.
inox=mat('旧不锈钢 · 锻纹','b2b0a6',1.67,.39,.78,.0014)
oxide=mat('翼板阴面','747069',2,.53,.67,.001)
H=Z+24.6
pavingTop=tower(1)
box(0,Y-.485,H-.083,1.76,.51,.104,clad)
part([(x,Y+y,H) for x,y in pavingTop],[tuple(reversed(range(8)))],clad)
# transverse section across the front; flank widths expand towards the arch spring
for sg in [-1,1]:
 def section(t):
  w=.82+.063*sin(pi*t)
  inner=.538*sqrt(max(0,1-t**5.3))
  return [(sg*x,Y+y,H+t*3.24) for x,y in [(inner,-.48),(inner+.032,-.68),(w-.052,-.687),(w,-.624),(w,-.338),(w-.036,-.288),(inner,-.288)]]
 for i in range(65):
  a=section(i/65);b1=section((i+1)/65)
  for j in range(7):part([a[j],a[(j+1)%7],b1[(j+1)%7],b1[j]],[(0,1,2,3)],inox if j!=6 else oxide)
 for h in [1.4,2.61]:
  a=section(h/3.24)
  for j in range(1,5):rod(a[j],a[j+1],.004,oxide,6)
 # folded wing from arch to outer nose, with dark recess below
 def rib(t):
  z=3.24+t*1.14;w=.823+.075*sin(pi*t)
  return [(sg*x,Y+y,H+z+dz) for x,y,dz in [(0,-.76,.0),(.26,-.679,0),(w-.062,-.68,0),(w,-.575,0),(w,-.285,0),(.52,-.15,.69*sqrt(1-t)),(.205,.31,.94*sqrt(1-t)),(.173,.72,-.17*(1-t)),(0,.78,-.17*(1-t))]]
 for i in range(32):
  a=rib(i/32);b1=rib((i+1)/32)
  for j in range(8):part([a[j],a[j+1],b1[j+1],b1[j]],[(0,1,2,3)],inox if j not in (5,6) else oxide)
 a=rib(0)
 # close the concave recess in strips along the underside
 for j in range(4,8):
  def underside(k):
   x,y,z=a[k]
   return (x,Y-.289,H+3.24)
  part([a[j],a[j+1],underside(j+1),underside(j)],[(0,1,2,3)],oxide)
 part([a[0],a[1],a[2],a[3],a[4],underside(8)],[(0,1,2,3,4,5)],oxide)
 for i in range(52):
  def fin(t):
   # shoulder sweeps inward at the foot and is nearly vertical at the tip
   w=1/(1+24*t**2.45);d=1/(1+19*t**2.8)
   v=[]
   for j,(x,y,z) in enumerate(rib(1)):
    xx=x*w+sg*.096*(1-w)*sin(j*pi/8)
    yy=(y-Y)*d+.54*(1-d)-.188*(1-d)*cos(j*pi/8)
    v.append((xx,Y+yy,H+4.38+3.38*t))
   return v
  a=fin(i/52);b1=fin((i+1)/52)
  for j in range(8):part([a[j],a[j+1],b1[j+1],b1[j]],[(0,1,2,3)],inox)
 part(fin(1),[tuple(range(9))],inox)
 # radiused underside at the tip of the folded return
 for i in range(24):
  def hook(t):
   return [(sg*x,Y+y,H+z) for x,y,z in [(0,.78-.25*t*t,3.09-.18*sin(t*pi)),(.173,.72-.26*t*t,3.09-.18*sin(t*pi)),(.205,.31,4.06)]]
  a=hook(i/24);b1=hook((i+1)/24)
  for j in range(2):part([a[j],a[j+1],b1[j+1],b1[j]],[(0,1,2,3)],inox)
flush('双支脚、拱腹、折翼与扁平长尖')

ink=mat('校徽黑铜','37332f',5,.61,.58)
rod((0,Y+1.67,Z+11),(0,Y+1.97,Z+11),.482,ink,64)
for i in range(30):
 a=tau*i/30
 box(.48*cos(a),Y+1.91,Z+10.96+.48*sin(a),.073,.088,.084,ink)
flush('齿轮校徽')
v=[(0,Y+1.976,Z+11)]+[(.48*cos(i*tau/64),Y+1.976,Z+11+.48*sin(i*tau/64)) for i in range(64)]
mesh('徽面',v,[(0,i%64+1,i) for i in range(1,65)],mat('校徽','333333',4,tex='badge'),[(.5-x/.99,.5+(z-Z-11)/.99) for x,y,z in v])
front(0,Y+2.01,Z+9.71,-1.15,.47,'纪年','year')
collection('腾飞塔 · 女神')
white=mat('汉白玉','e4e1dc',4,.74,.02,.008)
rock=mat('斧凿面','d7d4cf',7,.81,.01,.032)
Y+=3.25
box(0,Y,Z,1.72,1.35,.98,stone);box(0,Y,Z+.98,1.53,1.25,.38,stone);flush('女神 · 基石',.016)
loft([(0,Y,Z+h,w,d) for h,w,d in [(1.36,.39,.4),(1.84,.51,.42),(2.35,.74,.56),(2.73,.87,.57),(3.09,.78,.57),(3.3,.86,.53),(3.65,.68,.47),(4,.71,.42),(4.22,.38,.3)]],rock,27,.117)
o=flush('女神 · 灰石座与未经雕琢的下部',.012)
mod=o.modifiers.new('细分石面','SUBSURF');mod.subdivision_type='SIMPLE';mod.levels=mod.render_levels=3
mod=o.modifiers.new('凿痕','DISPLACE');mod.texture=b.data.textures.new('石刻 · 断口','CLOUDS');mod.texture.noise_scale=.126;mod.strength=.077
loft([(0,Y+.22,Z+h,w,d) for h,w,d in [(3.38,.51,.33),(3.92,.45,.32),(4.19,.34,.22),(4.55,.32,.235),(4.91,.411,.27),(5.14,.45,.206),(5.24,.38,.18),(5.34,.161,.147),(5.58,.135,.136)]],white)
loft([(0,Y+y,Z+h,w,d) for h,w,d,y in [(5.46,.055,.084,.35),(5.5,.123,.14,.29),(5.62,.208,.201,.239),(5.78,.225,.225,.24),(5.94,.181,.21,.225),(6,.08,.157,.209)]],white)
ball(0,Y+.126,Z+5.81,.251,.241,.255,white)
for sign in [-1,1]:
 loft([(sign*x,Y+y,Z+h,w,d) for x,y,h,w,d in [(.082,.623,3.47,.064,.043),(.13,.625,3.72,.088,.067),(.309,.48,4.18,.099,.09),(.401,.32,4.48,.096,.108),(.429,.25,4.92,.117,.132),(.392,.227,5.18,.089,.102),(.35,.23,5.21,.047,.071)]],white,22)
 for i in range(4):rod((sign*(.037+i*.033),Y+.675,Z+3.64),(sign*(.033+i*.032),Y+.678,Z+3.43+i*.017),.016,white)
 ball(sign*.085,Y+.445,Z+5.737,.063,.017,.018,white)
 rod((0,Y+.46,Z+5.94),(sign*.212,Y+.26,Z+5.74),.033,white)
 for k in range(6):rod((sign*.022*k,Y+.36,Z+4.19),(sign*(.035+k*.069),Y+.48,Z+3.39),.019,white)
rod((0,Y+.45,Z+5.76),(0,Y+.491,Z+5.645),.032,white,12,.042)
ball(0,Y+.452,Z+5.58,.061,.022,.018,white)
o=flush('女神 · 发髻、交叠双手与裙褶');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))

collection('北广场 · 池岸')
# reflection and short asymmetric wind ripples
water=mat('浅池 · 水色','525431',.138,.078,.035,.006)
wt=water.node_tree;link=wt.links.new
p=next(n for n in wt.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs['IOR'].default_value=1.333
p.inputs['Transmission Weight'].default_value=.18
p.inputs['Specular IOR Level'].default_value=.57
def shader(t,typ,x,y):
 n=t.nodes.new('ShaderNode'+typ);n.location=x,y;return n
coord=shader(wt,'TexCoord',-1630,-600)
prev=None
for i,(sx,sy,sc,strength,dist) in enumerate([(1,2.6,1.31,.49,.038),(1.6,3.8,3.8,.42,.013),(1.3,1.6,17,.16,.003)]):
 y=-600-i*350
 q=shader(wt,'VectorMath',-1400,y);q.operation='MULTIPLY';q.inputs[1].default_value=(sx,sy,1)
 link(coord.outputs['Object'],q.inputs[0])
 no=shader(wt,'TexNoise',-1150,y);no.inputs['Scale'].default_value=sc;no.inputs['Detail'].default_value=3.6;no.inputs['Distortion'].default_value=.22
 link(q.outputs[0],no.inputs[0])
 bp=shader(wt,'Bump',-870+i*230,y);bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=dist
 link(no.outputs[0],bp.inputs['Height'])
 if prev:link(prev,bp.inputs['Normal'])
 prev=bp.outputs[0]
link(prev,p.inputs['Normal'])
def patina(m,pic,scale,amount):
 nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 c=shader(nt,'TexCoord',-1570,850);q=shader(nt,'VectorMath',-1330,850);q.operation='SCALE';q.inputs['Scale'].default_value=scale;nt.links.new(c.outputs['Object'],q.inputs[0])
 n=shader(nt,'TexImage',-1080,850);n.image=b.data.images.load(str(D/pic),check_existing=True)
 if not n.image.packed_file:n.image.pack()
 n.projection='BOX';n.projection_blend=.12;nt.links.new(q.outputs[0],n.inputs[0])
 mix=shader(nt,'MixRGB',-500,820);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=amount
 nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1]);nt.links.new(n.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs[0])

rose=mat('旧红铺地','a9695a',.86,.68)
moss=mat('潮线','514331',2)
patina(rose,'grain.png',.61,.57)
patina(stone,'grain.png',.71,.49)
patina(clad,'chip.png',.38,.52)
for m in marbles:patina(m,'chip.png',.29,.28)
patina(rock,'grain.png',1.17,.39)
patina(white,'grain.png',1.45,.15)
def paving(poly,z,h,m):
 n=len(poly);part([(x,y,k) for k in [z,z+h] for x,y in poly],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def strip(a,b,z,w,h,m):
 x,y=a;X,Y=b;box((x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y)+.01,w,h,m,atan2(Y-y,X-x))
def border(p,z,w,h,m):
 for a,b in zip(p,p[1:]):strip(a,b,z,w,h,m)
box(0,182,-2.87,35,72,.9,moss)
box(0,182,-1.971,28,71,.205,water)
for sign in [-1,1]:
 path=[(sign*x,y) for x,y in [(14,146),(14,166),(8.3,170),(8.3,176),(14,180),(14,218)]]
 border(path,-1.94,.64,.392,stone);border(path,-1.789,.66,.09,moss);border(path,-1.55,.73,.08,stone)
 paving([(x*sign,y) for x,y in [(8.36,170),(14.1,166),(14.1,180),(8.36,176)]],-1.84,.345,stone)
 for j in range(3):box(sign*12.11,173,-1.49+j*.22,4.28-.52*j,5.03-.56*j,.22,clad)
 cyl(sign*12.11,173,-.83,.91,.38,black)
 cyl(sign*12.11,173,-.46,.83,.12,bronze)
 for a in range(10):
  t=tau*a/10;rod((sign*12.11,173,-.34),(sign*12.11+.83*cos(t),173+.83*sin(t),.34),.064,bronze)
 box(sign*15.86,182,-1.98,3.18,71,.47,stone)
 for j in range(70):box(sign*15.9,147+j,-1.506,3.15,.015,.008,dark)
 for j in range(6):
  box(sign*18.57,151+12*j,-2.63,2.1,9,.99,leaf)
for y in [146.58,217.45]:box(0,y,-1.92,28.4,.62,.42,stone)
box(0,181,-1.83,24,.62,.09,black)
for i in range(156):cyl(-11.76+i*.152,181,-1.75,.035,.14,steel,8)
for j in range(3):
 for i in range(-1,2):cyl(i*5,151+5*j,-1.83,.264,.162,black,22)
poly=[(-9.5,198),(-2.5,198),(-2.1,200),(2.1,200),(2.5,198),(9.5,198),(7.5,204),(5.8,204),(7.91,217.6),(-7.91,217.6),(-5.8,204),(-7.5,204)]
paving(poly,-1.849,.779,rose);border(poly+[poly[0]],-1.77,.07,.27,moss)
border(poly+[poly[0]],-1.19,.136,.123,rose)
for j in range(4):box(0,217.89+j*.37,-1.84,16.15+j*.27,.4,.632-j*.131,rose)
box(0,231.1,-3.35,36,26,1.648,stone)
for j in range(25):box(0,219+j,-1.7,35.9,.022,.009,clad)
for i in range(35):box(i-17,231.6,-1.699,.018,24,.009,clad)
for j in range(7):box(0,244.25+.38*j,-3.12,36,.389,1.26-.175*j,stone)
for i in []:
 for j in range(11):
  x=i*1.21;y=204.3+j*1.2
  box(x,y,-1.069,1.2,.012,.003,clad);box(x-.6,y+.6,-1.069,.011,1.2,.004,clad)
flush('折岸、喷头阵列、红石平台及北广场')

collection('东西花园 · 林下')
def ground(y):return -y/80-.03
lawn=mat('草坪深浅','789345',.27,.87,0,.022)
hedge=mat('黄杨','51672a',1.3,.87,0,.06)
trail=mat('砂砾','b3a697',2)
bench=mat('木条','874e34',4)
def walk(a,b,w=2.4,m=trail,h=.035):
 x,y=a;X,Y=b;t=atan2(Y-y,X-x)
 x-=.09*cos(t);y-=.09*sin(t);X+=.09*cos(t);Y+=.09*sin(t)
 part([(xx+i*w*sin(t)/2,yy-i*w*cos(t)/2,ground(yy)+.09+z) for z in (0,h) for xx,yy,i in [(x,y,-1),(x,y,1),(X,Y,1),(X,Y,-1)]],F,m)
def circle(x,y,r,w,m,h=.034,n=80):
 for i in range(n):
  def p(t):return (x+r*cos(t),y+r*sin(t))
  walk(p(tau*i/n),p(tau*(i+1)/n),w,m,h)
def disk(x,y,r,m,h=.08):
 part([(x+r*cos(t),y+r*sin(t),ground(y+r*sin(t))+h) for t in np.arange(96)*tau/96],[tuple(range(96))],m)
for o in list(s.objects):
 if not o.name.startswith('乔木'):continue
 x,y,z=o.matrix_world.translation
 if hypot(x-106,y-204)<29 or hypot(x-96,y-167)<15 or hypot(x+120,y-203)<21 or hypot(x+105,y-181)<12 or hypot(x+108,y-202)<10 or (abs(x)<19 and 139<y<244):hide(o)
templates=[old('乔木.30'+str(i)) for i in (1,2,4)]
def plant(x,y,h):
 a=random.choice(templates);o=obj('垂柳',a.data);o.location=(x,y,ground(y));o.rotation_euler.z=U(0,tau);o.scale=tuple(v*h/max(1,a.dimensions.z) for v in a.scale)
for sign in [-1,1]:
 for j in range(11):plant(sign*U(20.9,22.6),148+j*8.6,U(9.1,14.6))
 x=sign*46.7
 circle(x,181.2,7.8,1.7,trail)
 for t in [0,pi,.93,pi-.93,pi+.86,-.84]:
  a=(x+8*cos(t),181+8*sin(t));B=(x+20.6*cos(t)/abs(cos(t)),181+20.6*sin(t)/abs(cos(t)))
  walk(a,B,1.75)
  for j in [-1,1]:
   walk(*[(xx+j*1.24*sin(t),yy-j*1.24*cos(t)) for xx,yy in (a,B)],.6,hedge,.52)
for j in range(20):
 x=106+28*cos(j*.314);y=204+29*sin(j*.314)
 if y>185 and j%3:plant(x,y,U(8,13))
disk(106,204,24.25,lawn,.147)
circle(106,204,24.8,2.7,trail,.088)
for j in range(7):
 x=96+j*3.2;y=228.2;z=ground(y)+.16
 for a in [-1,1]:box(x,y+a*1.48,z,.24,.25,3.23,stone)
 box(x,y,z+3.21,.22,4.1,.27,stone)
for j in range(10):box(105.6,226.4+j*.39,z+3.44,20,.159,.177,bench)
lake=np.loadtxt(D/'lake96').tolist()
paving(lake[:-1],-2.43,.595,water)
border(lake,-2.34,.47,.63,clad)
for a,b1 in zip(lake,lake[1:]):
 for i in range(4):
  t=i/4;x,y=[u+(v-u)*t for u,v in zip(a,b1)]
  ball(x,y,-1.77,U(.19,.58),U(.19,.53),U(.11,.29),random.choice([clad,dark,stone]),6)
for i in range(24):
 def bridge(t):return (98-4*t,160+7*t,-1.85+.79*sin(pi*t))
 a=bridge(i/24);B=bridge((i+1)/24)
 strip(a[:2],B[:2],a[2]-.37,2.3,.43,stone)
 for sign in [-1,1]:
  def rail(pt,h):return (pt[0]+sign*.97,pt[1]+sign*.554,pt[2]+h)
  if i%3==0:rod(rail(a,0),rail(a,.99),.081,stone)
  if i==23:rod(rail(B,-.13),rail(B,.99),.086,stone)
  for h in [.43,.91]:rod(rail(a,h),rail(B,h),.075,stone)
for a,B in [((98,160),(106,152)),((94,167),(92,171)),((92,171),(90.6,178)),((90.6,178),(95,182))]:walk(a,B,2.55,trail,.17)
flush('东园 · 草坪、湖石、拱桥和花架')
collection('西园 · 绿篱与雕塑')
x,y=-121,205;z=ground(y)+.17
disk(x,y,11,lawn,.147);circle(x,y,12.2,4.4,trail,.112)
for i in range(135):
 t=U(0,tau);r=U(10.7,14);xx=x+r*cos(t);yy=y+r*sin(t)
 cyl(xx,yy,ground(yy)+.202,U(.13,.38),.013,white,10)
for j in range(6):
 def star(t):
  a=(j+t)*tau/6;r=9.25-2.31*sin(pi*t)**.73
  return x+r*cos(a),y+r*sin(a)
 for i in range(13):
  a=star(i/13);B=star((i+1)/13);walk(a,B,1.58,hedge,.76)
  for k in range(3):ball(a[0]+U(-.56,.56),a[1]+U(-.54,.54),ground(a[1])+.79,.44,.41,U(.091,.22),hedge,5)
cyl(x,y,z-.08,2.06,.17,rose,3)
for j in range(3):
 for i in range(42):
  def loop(t):
   a=j*tau/3+t*1.71;r=1.13-.78*t**3
   return (x+r*cos(a),y+r*sin(a),z+.27+1.54*t)
  rod(loop(i/42),loop((i+1)/42),.261+.128*sin(pi*i/42),white,14)
for i in range(54):
 def rim(a):return (x+.56*cos(a),y+.56*sin(a),z+1.85+.18*cos(a))
 rod(rim(i*tau/54),rim((i+1)*tau/54),.197,white)
x,y=-107.76,201.75;z=ground(y)+.2
cyl(x,y,z-.16,3.35,.32,stone,80);cyl(x,y,z+.16,2.98,.027,water,80)
for r,h in [(1.25,.29),(.45,.74),(.96,.17),(.29,.45),(.59,.11)]:
 cyl(x,y,z,r,h,stone);z+=h
disk(-104,181,9,trail,.155);disk(-104,181,4.4,hedge,.172)
for j in range(170):
 t=U(0,tau);r=U(.3,4.25);ball(-104+r*cos(t),181+r*sin(t),-2.07,.31,.28,U(.16,.49),random.choice([hedge,rose]),5)
for x,y in [(-127,220),(-124,220),(-119,220),(-103,194),(-98,181),(96,226),(102,226),(109,226)]:
 z=ground(y)+.14
 for i in range(5):box(x,y+i*.108,z+.38,1.96,.094,.065,bench)
 for k in range(3):box(x,y+.49,z+.54+k*.126,1.96,.071,.11,bench)
 for a in [-1,1]:box(x+.73*a,y+.21,z,.089,.46,.39,frame);box(x+.73*a,y+.53,z,.081,.068,.83,frame)
flush('西园 · 星篱、白石镂雕、圆池与座椅')


# widen the north reveals, leaving the south courtyard untouched
for v in old('E01 ·').data.vertices:
 x,y,z=v.co
 if y>-239 and 10.19<abs(x)<10.45:v.co.x=copysign(11.36,x)
old('E01 ·').data.update()
collection('细部 · 场地风化与收口')
for sign in [-1,1]:
 box(sign*10.45,-228.55,17.44,1.94,.16,52.81,glass)
 for i in range(15):box(sign*10.43,-228.39,17.51+3.5*i,1.91,.22,.42,frame)
 for i in range(5):
  box(sign*10.62,-231.16,71.32+3.2*i,1.31,2,.48,tile)
 for i in range(4):
  box(sign*16.33,-226.67,18+i*17.2,3.08,.37,.76,tile)
for j in range(22):
 box(0,-225.96-.464*j,85.925,22.76,.114,.091,clad)
for j in range(3):box(0,-225.44+j*.152,71.52-j*.24,22.94-j*.39,.31,.09,tile)
flush('北立面 · 挑空侧窗与吊顶格带')
# paving joints and patina on the ramp
for y in np.arange(-46.45,-42.2,.69):
 for x in [-1.8,-1.2,-.6,0,.6,1.2,1.8]:
  if abs(x)<.55 and -45.17<y<-42.85:continue
  box(x,y,4.5,.598,.685,.006+U(0,.002),stone)
for sign in [1,-1]:
 for j in range(32):
  x=sign*2.835;y=U(-66,-57.5)
  box(x,y,4.55,.008,U(.012,.046),U(.23,.45),clad)
for j in range(3):
 for i in range(17):
  box(i-8,-88.91+.4*j,4.215+j*.14,.993,.38,.009,stone)
flush('灰麻分缝、踏步压顶和栏墙水迹',.002)
for sign in [-1,1]:
 for j in range(14):
  x=sign*19.3;y=149+6.3*j
  box(x,y,ground(y),2.45,5.72,.7,hedge)
  for k in range(12):ball(x+U(-.83,.83),y+U(-2.65,2.65),ground(y)+.55,U(.5,.77),.63,U(.23,.52),hedge,6)
walk((0,118),(0,146),34,stone,.066)
for x,y in [(86,183),(102,168),(92,181),(109,165),(-91,186),(-112,185),(-92,195),(-105,214),(-104,216),(-110,218)]:
 for i in range(22):
  xx=x+U(-2.3,2.3);yy=y+U(-2.3,2.3);r=U(.49,1.42);ball(xx,yy,ground(yy)+.35,r,r*.92,r*U(.64,1.6),random.choice([leaf,hedge,lawn]),7)
for i in range(6000):
 t=U(0,tau);r=24.1*sqrt(random.random());x=106+r*cos(t);y=204+r*sin(t);z=ground(y)+.147
 for j in range(3):
  a=U(0,tau);part([(x,y,z),(x+.043*cos(a),y+.043*sin(a),z),(x+U(-.09,.09),y+U(-.09,.09),z+U(.04,.155))],[(0,1,2)],random.choice([hedge,lawn,leaf]))
flush('林缘灌丛、草地和柳下绿篱')
s['X3']='钱学森像与南广场 / 主楼 E / 腾飞塔与东西花园。复核见 axis3/notes.md。'
b.data.texts.new('X3 · 复核说明').write(s['X3']+' 2026-12-18。静态近似复原，非实测。相机比例见 aspect；原时间轴保留。')
collection('主楼 E · 中部幕墙')
# slightly projecting centre bay, darker spandrels
bluegrey=mat('低反射铝玻璃','5c6c80',.44,.41,.41,.0003)
shadow=mat('楼板影带','465263',.67,.52,.31,.0005)
for k in range(14):
 z=18.26+k*3.485
 box(0,-227.48,z,7.51,.97,3.483,bluegrey)
 box(0,-226.986,z,7.51,.034,1.21,shadow)
 for j in range(9):box((j-4)*.937,-226.947,z,.036,.078,3.484,frame)
 for h in [1.19,2.17,3.43]:box(0,-226.951,z+h,7.52,.074,.041,frame)
for a in [-1,1]:
 for k in range(19):
  z=17.3+k*3.72
  box(a*16.41,-226.58,z,.044,.17,3.68,frame)
  box(a*16.41,-226.58,z+1.86,2.92,.17,.047,frame)
 for k in range(15):
  z=17.31+k*3.49
  for j in range(4):box(a*9.18,-227.18,z+.17*j,1.56,.31,.093,frame)
 for i in range(9):
  box(a*(9.15+.03*sin(i)),-231.8,71+i*1.68,.27,2.72,.089,steel)
for j in range(5):
 for i in range(9):
  a=tau*i/9+.18*j;r=1.6+j*1.07
  cyl(r*cos(a),-239+r*sin(a),79.966,.054,.05,steel,10)
flush('中部凸窗、横梃与圆厅底灯',.008)

collection('腾飞广场 · 铺装与季节痕迹')
# Break the stone field at the actual edge of each terrace.
reds=[mat('红石 '+str(i),c,1.6,.74,.018,.008) for i,c in enumerate(['a16b60','946256','a96f60','9b685f','ac766c'])]
for m in reds:patina(m,'grain.png',.83,.51)
def edge(y):
 if y<=204:return 9.5-(y-198)/3
 return 5.8+2.11*(y-204)/13.6
for i in range(25):
 y=198+i*.8;end=min(217.59,y+.8)
 for sign in [-1,1]:
  for j in range(12):
   x=j*.84
   def inner(y):return 2.5-(y-198)*.2 if y<200 else 0
   a=max(inner(y),x);b1=min(x+.84,edge(y))
   A=max(inner(end-.001),x);B=min(x+.84,edge(end-.001))
   if min(b1-a,B-A)<.02:continue
   z=Z+.009+U(-.002,.002)
   part([(sign*u,k,z) for u,k in [(a+.011,y+.009),(b1-.011,y+.009),(B-.011,end-.009),(A+.011,end-.009)]],[(0,1,2,3)],random.choice(reds))
# broad expansion joints, drainage slots and threshold
for x in [-14,-8.25,8.25,14]:
 box(x,230.9,-1.692,.117,23.36,.012,clad)
for y in [221.2,240.55]:
 box(0,y,-1.688,28.13,.112,.012,clad)
for sign in [-1,1]:
 for y in [150,166,183,198,213,224,237]:
  x=15.44*sign
  box(x,y,-1.493 if y<219 else -1.681,.54,1.02,.015,black)
  for j in range(13):box(x,y+j*.075-.45,-1.477 if y<219 else -1.665,.55,.041,.016,steel)
 for j in range(6):
  y=150+j*12
  box(sign*17.39,y,-1.72,.31,11.75,.24,clad)
 for j in range(13):
  y=146.8+j*1.48
  box(sign*13.98,y,-1.469,.73,.019,.008,dark)
 for j in range(25):
  box(sign*13.98,181+j*1.47,-1.469,.73,.018,.008,dark)
flush('石板色差、伸缩缝与排水篦')
# leave a shallow, intermittent tide mark around the terrace
for a,b1 in zip(poly,poly[1:]+poly[:1]):
 n=ceil(hypot(b1[0]-a[0],b1[1]-a[1])*8)
 for i in range(n):
  def interp(t):return tuple(x+(y-x)*t for x,y in zip(a,b1))
  strip(interp(i/n),interp((i+1)/n),-1.79,.066,U(.13,.38),random.choice([clad,moss,dark]))
autumn=[mat('落叶 '+str(i),c,14) for i,c in enumerate(['b5894c','866338','8a8137','776044'])]
for j in range(124):
 sign=random.choice([-1,1]);x=sign*U(12.41,17.42);y=U(147,217)
 if 164<y<182:continue
 for k in range(21):
  u=x+U(-.73,.73);v=y+U(-1.5,1.5)
  z=-1.761 if abs(u)<13.66 else (-1.465 if abs(u)<14.39 else -1.49)
  a=U(0,tau);w=U(.032,.106)
  part([(u+r*w*cos(a+t),v+r*w*sin(a+t),z+U(.001,.012)) for r,t in [(1,0),(.36,1.24),(.76,pi),(.32,4.91)]],[(0,1,2,3)],random.choice(autumn))
for j in range(75):
 x=random.choice([-1,1])*U(8.2,12.9);y=U(148,216)
 if 164<y<181:continue
 for i in range(12):
  u=x+U(-.9,.9);v=y+U(-1,1);r=U(.1,.51)
  cyl(u,v,-1.954,r,U(.02,.071),random.choice([leaf,moss,clad]),9)
flush('水线泛碱、池底斑块与落叶')
# hand-carved face and folds: project only onto the existing marble surfaces
o=old('X3 · 女神 · 发髻')
me=o.data;uv=me.uv_layers.new()
pig=mat('女神 · 石面细部','dfdfdc',8,.77,0,.002,'t2')
me.materials.append(pig)
for f in me.polygons:
 x,y,z=f.center
 h=z-Z
 if h<3.395 or y<211.52:continue
 f.material_index=1
 for i in f.loop_indices:
  x,y,z=me.vertices[me.loops[i].vertex_index].co;h=z-Z
  yy=np.interp(h,[3.4,4.2,5.13,5.46,5.72,6.07],[1161,1120,1073,1058,1044,1026])
  width=np.interp(h,[3.4,4.2,5.13,5.4,5.5,5.75,6.07],[15,18,19,5,5,10,4])
  uv.data[i].uv=((319-np.clip(x*45,-width,width))/633,1-yy/1400)

