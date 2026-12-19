"""Run on a copy of X5 before December. All dimensions in metres."""
import bpy as b, random, math, json
from math import sin,cos,pi,tau
from mathutils import Vector as V
from pathlib import Path
s=b.context.scene
random.seed(1912)
root=b.data.collections.new('December · 地面复核')
s.collection.children.link(root)
assert not any(o.name.startswith('Dec · ') for o in s.objects)
M={m.name[5:]:m for m in b.data.materials if m.name.startswith('X5 · ')}
def paint(name,color,rough=.45,lit=0):
 m=b.data.materials.new('Dec · '+name);m.use_nodes=True
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(*color,1)
 bs.inputs['Roughness'].default_value=rough
 if lit:
  bs.inputs['Emission Color'].default_value=(*color,1)
  bs.inputs['Emission Strength'].default_value=lit
 M[name]=m
paint('乳光',(.94,.967,1),.3,3)
paint('窗光',(.76,.87,.92),.23,1.1)
paint('橙',(.78,.23,.036))
paint('靛',(.016,.095,.38))
paint('丁香',(.49,.36,.51))
paint('茶',(.11,.065,.04))
paint('白漆',(.69,.71,.68))
paint('绿玻',(.056,.119,.12),.17)
paint('金',(.8,.56,.22),.24)
W='旧瓷面';I='暖白';D='炭灰';G='暗窗';S='钝铝';P='花岗岩2';B='烤漆框';T='旧红木门';A='灰绿水刷石'
verts=[];faces=[];ids=[];slots=[]
def frame(x=0,y=0,z=0,a=0):
 global O,U,L
 O=V((x,y,z));U=V((cos(a),sin(a),0));L=V((-sin(a),cos(a),0))
frame()
Z=V((0,0,1))
def pos(x,y,z):return O+float(x)*U+float(y)*L+float(z)*Z
def mesh(v,f,m):
 n=len(verts);verts.extend(v)
 if m not in slots:slots.append(m)
 ids.extend([slots.index(m)]*len(f));faces.extend(tuple(n+i for i in p) for p in f)
def box(x,y,z,w,d,h,m,a=0):
 # bottom reference
 c=pos(x,y,z);u=(cos(a)*U+sin(a)*L)*(w/2);l=(cos(a)*L-sin(a)*U)*(d/2)
 mesh([c+i*u+j*l+k*Z for k in (0,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def rod(a,b1,r,m,n=10,r2=None):
 p=pos(*a);q=pos(*b1);v=(q-p).normalized();u=v.orthogonal().normalized();l=v.cross(u)
 mesh([c+(u*cos(i*tau/n)+l*sin(i*tau/n))*t for c,t in ((p,r),(q,r if r2 is None else r2)) for i in range(n)],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def flush(name,bev=.008):
 o=b.data.objects.new('Dec · '+name,b.data.meshes.new(name));root.objects.link(o)
 o.data.from_pydata(verts,[],faces)
 for k in slots:o.data.materials.append(M[k])
 o.data.polygons.foreach_set('material_index',ids);o.data.update()
 if bev:
  mod=o.modifiers.new('倒角','BEVEL');mod.width=bev;mod.segments=2;mod.use_clamp_overlap=False;mod.limit_method='ANGLE'
 for arr in (verts,faces,ids,slots):arr.clear()
 return o
def light(x,y,z,size,power):
 d=b.data.lights.new('漫射','AREA');d.energy=power;d.size=size
 o=b.data.objects.new('Dec · 漫射',d);root.objects.link(o);o.location=pos(x,y,z)
def retire(key):
 o=next(o for o in s.objects if key in o.name and not o.hide_render)
 o.hide_render=o.hide_viewport=True
def panes(x,y,z,w,h,n,mat=G,bar=B):
 for i in range(n):
  a=x+(i+.5-n/2)*w/n
  box(a,y,z,w/n,.08,h,mat)
  box(a-w/n/2,y-.065,z,.065,.105,h,bar)
 for dz in (0,h*.77,h):box(x,y-.07,z+dz,w,.09,.066,bar)
 box(x+w/2,y-.065,z,.065,.105,h,bar)
def steps(x,y,z,w,n):
 for i in range(n):box(x,y+i*.33,z,w,.335,.15*(i+1),P)
def ac(x,y,z):
 box(x,y,z,.92,.44,.62,'白漆')
 rod((x-.1,y-.219,z+.31),(x-.1,y-.237,z+.31),.247,D,20)
 for i in range(9):box(x-.1,y-.244,z+.11+.05*i,.46,.014,.012,S)
 for i in (-.31,.31):box(x+i,y,z-.06,.045,.55,.06,S)
# Per-surface material samples. UV rectangles follow actual bay and panel dimensions.
def sample(name,glow=0,rough=.55):
 if name in M:return
 paint(name,(.4,.4,.4),rough,glow)
 tree=M[name].node_tree
 bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 tex=tree.nodes.new('ShaderNodeTexImage')
 tex.image=b.data.images.load(str(Path('archive/december-maps',name+'.jpg').resolve()))
 tex.image.pack()
 tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
 if glow:tree.links.new(tex.outputs[0],bs.inputs['Emission Color'])
 if name in ('masonry','screen','rib','brick'):
  bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.016
  tree.links.new(tex.outputs[0],bump.inputs['Height']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
def panel(x,y,z,w,h,name,u=1,v=1,glow=0,flat=False):
 sample(name,glow,.28 if glow else .63)
 d=b.data.meshes.new(name)
 d.from_pydata([pos(x+w*a,y+h*c if flat else y,z if flat else z+h*c) for a,c in ((-.5,0),(.5,0),(.5,1),(-.5,1))],[],[(0,1,2,3)])
 uv=d.uv_layers.new()
 for loop,p in zip(uv.data,[(0,0),(u,0),(u,v),(0,v)]):loop.uv=p
 d.materials.append(M[name]);o=b.data.objects.new('Dec · '+name,d);root.objects.link(o)
paint('floorstone',(.44,.424,.39),.61)
def mineral(key,rgb,rough=.74,scale=85,amount=.0009):
 paint(key,rgb,rough)
 tree=M[key].node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.23
 c=tree.nodes.new('ShaderNodeTexCoord');noise=tree.nodes.new('ShaderNodeTexNoise')
 noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3.4
 tree.links.new(c.outputs['Object'],noise.inputs[0])
 bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=amount;bump.inputs['Strength'].default_value=.27
 tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
for i in range(6):
 mineral('clay'+str(i),(.277+i*.014,.095+i*.008,.067+i*.007),.81-.018*i)
 mineral('pressed'+str(i),(.288+i*.014,.116+i*.008,.092+i*.007),.64-.014*i,118,.00042)
 mineral('mortar'+str(i),(.25+i*.013,.223+i*.014,.184+i*.015),.79)
mineral('bed',(.123,.108,.101),.91)
mineral('limestone',(.54,.508,.439),.77)
mineral('kerb',(.44,.42,.39),.81)
mineral('cladding',(.36,.36,.33),.69)
mineral('clean',(.598,.565,.501),.64,65,.00045)
mineral('porcelain',(.463,.448,.413),.57,106,.00022)
mineral('joint',(.196,.191,.179),.85)
def paving(w,d,level,name,edging=True):
 # Longitudinal stretcher bond. Half units at alternate ends, no floating slabs
 rng=random.Random(609)
 for j in range(math.ceil(d)):
  z=min(1,d-j)
  box(0,j+z/2,level-.34,w,z,.315,'bed')
 rows=round(w/.106)
 for j in range(rows):
  x=(j+.5)*w/rows-w/2;start=0
  while start<d-.001:
   step=min((.106 if j%2 and start==0 else .212),d-start)
   y=start+step*.5;start+=step
   traffic=math.exp(-((abs(x+.092*sin(.24*y))-.47)/.43)**2)
   wear=traffic*rng.uniform(.001,.0037)
   # Edges of the walking lanes retain a coarser fired finish
   key='pressed' if rng.random()<traffic*.87 else 'clay'
   box(x,y,level-.029,w/rows-.004,step-.004,.029-wear+rng.uniform(-.0008,.0008),key+str(rng.randrange(6)),rng.uniform(-.002,.002))
 if edging:
  for t in (-1,1):
   for k in range(math.ceil(d)):
    sz=min(1,d-k)
    box(t*(w/2+.081),k+sz*.5,level-.171,.16,sz-.005,.174,'kerb')
 o=flush(name,.00125)
 if not edging:return
 drape(o)
terrain=b.data.objects['16 校园地面']
from mathutils.bvhtree import BVHTree
tground=BVHTree.FromObject(terrain,b.context.evaluated_depsgraph_get())
cache={}
def height(x,y):
 a=int(x);k=int(y);fy=y-k;fx=x-a
 def H(i,j):
  if (i,j) not in cache:
   inv=terrain.matrix_world.inverted()
   v,_,hit,_=tground.ray_cast(inv@V((i,j,30)),V((0,0,-1)))
   assert hit is not None
   cache[i,j]=(terrain.matrix_world@v).z
  return cache[i,j]
 return (1-fy)*((1-fx)*H(a,k)+fx*H(a+1,k))+fy*((1-fx)*H(a,k+1)+fx*H(a+1,k+1))
def drape(o):
 coords=[v.co.copy() for v in o.data.vertices]
 for p in coords:p.z+=height(p.x,p.y)+4.232
 o.data.vertices.foreach_set('co',[x for p in coords for x in p])
 o.data.update()
def rainscreen(x,y,z,w,h,n,k,m):
 box(x,y+.038,z,w,.053,h,'joint')
 for i in range(n):
  for j in range(k):
   box(x-w/2+(i+.5)*w/n,y,z+j*h/k,w/n-.009,.056,h/k-.008,m)
# Hollow shell under existing roof grid
retire('餐厅主体与屋顶风机')
frame(189,-207.7,3.96)
paint('象牙',(.72,.68,.584),.36)
paint('地砖',(.51,.49,.45),.29)
paint('浅砖',(.56,.54,.49),.32)
W='象牙';I='白漆'
for sg in (-1,1):
 box(0,sg*41.92,-.65,40,.44,17.54,W)
 box(0,sg*41.95,16.86,40,.21,.58,W)
 for j in range(3):
  for i in range(16):
   x=(i-7.5)*2.45
   box(x,sg*41.92,1.42+5.11*j,2.31,.96,2.74,'低反玻璃')
   box(x,sg*41.92,2.98+5.11*j,2.34,1,.08,S)
   box(x,sg*41.68,1.42+5.11*j,2.26,.13,2.69,'窗光')
 box(sg*19.78,0,-.64,.32,84,17.45,W)
 box(0,sg*28.55,16.46,40,27.1,.39,I)
 box(sg*15.4,0,16.46,9.2,30,.39,I)
box(0,0,-.53,40,84,.528,'地砖')
for i in range(24):
 for j in range(30):
  x=(i-11.5)*.9;y=(j-14.5)*.9
  box(x,y,-.022,.895,.895,.022,D if (i%7==0 and j%7<4 or j%7==0 and i%7<4) else random.choice(['地砖','浅砖']))
box(0,0,16.38,21.6,30,.08,'乳光')
for i in range(8):box((i-3.5)*3.06,0,16.03,.13,30,.35,S)
for i in range(10):box(0,(i-4.5)*3.29,16.04,21.6,.14,.34,S)
light(0,0,15.94,17,4900)
flush('康桥苑 · 中庭天光与回纹石地',0)
for j in range(3):
 z=j*5.1
 for sg in (-1,1):
  if j:
   box(0,sg*27.75,z-.46,39.5,28.5,.46,I)
   box(sg*15.25,0,z-.46,9,27,.46,I)
   for k in range(17):
    box((k-8)*1.25,sg*13.47,z-.99,1.242,.16,1.45,W)
    box((k-8)*1.25,sg*13.47,z+.46,.045,.045,.64,S)
   for h in (.5,.77,1.08):box(0,sg*13.47,z+h,21.4,.055,.052,S)
   box(sg*10.79,0,z-.99,.19,27,1.48,W)
   for i in range(23):box(sg*10.79,i*1.2-13.2,z+.46,.05,.05,.64,S)
   box(sg*10.79,0,z+1.06,.06,27,.06,S)
  for x in (-15,-9,0,9,15):
   for y in (14,24,34):
    rod((x,y*sg,z),(x,y*sg,z+5.1),.45,W,24)
    rod((x,y*sg,z+2.2),(x,y*sg,z+3.04),.46,A,24)
  for x in (-12,0,12):
   light(x,sg*29,z+4.39,10,1280)
   for y in range(17,41,3):
    for t in (-3,0,3):
     box(x+t,sg*y,z+4.55,1.19,.6,.085,S)
     box(x+t,sg*y,z+4.53,1.04,.48,.02,'乳光')
  if j==2:box(0,sg*27.65,z+4.64,39.5,28.2,.18,I)
  for i in range(10):
   x=(i-4.5)*3.35
   box(x,sg*39,z,3.3,1,.89,S)
   box(x,sg*39,z+2.38,3.3,.71,.56,random.choice(['橙',D,'靛']))
   for t in (-1.56,1.56):box(x+t,sg*39,z+.89,.06,.07,1.51,B)
  flush('康桥苑 · %dF%s · 柱网与档口'%(j+1,'南' if sg<0 else '北'),.005)
  for i in range(11):
   x=(i-5)*3.18
   for k in range(9):
    if k==4 or (i in (2,8) and k<2):continue
    y=sg*(16.6+k*2.42)
    box(x,y,z+.72,1.87,.77,.052,random.choice([I,'枫木','枫木']) if j else I)
    for a in (-.58,.58):
     box(x+a,y,z,.067,1.63,.06,D);box(x+a,y,z,.066,.065,.72,D)
     for t in (-.71,.71):
      box(x+a,y+t,z,.055,.055,.43,D)
      rod((x+a,y+t,z+.43),(x+a,y+t,z+.485),.185,'枫木' if j else I,12)
  flush('康桥苑 · %dF%s · 连体桌凳'%(j+1,'南' if sg<0 else '北'),0)
 for sg in (-1,1):
  for y in (-12,-4,4,12):box(sg*11.22,y,z,.78,.78,5.1,W)
  light(13*sg,0,z+4.33,7,680)
 if j<2:
  x=-8.48
  # Stairway rises toward south, two superposed flights
  run=7.3
  for sg in (-1,1):
   box(x,sg*8.575,z+(.0 if sg>0 else 5.1)-.44,4.55,9.85,.44,W)
  for k in range(30):
   y=3.65-(k+.5)*run/30
   box(x,y,z+k*.17-.21,2.55,.246,.38,D)
   box(x,y+.116,z+(k+1)*.17,2.4,.015,.006,'金')
  for t in (-1,1):
   for k in range(3):
    y1,y2,h1,h2=[(4.95,3.65,0,0),(3.65,-3.65,0,5.1),(-3.65,-4.95,5.1,5.1)][k]
    rod((x+t*1.27,y1,z+h1+.94),(x+t*1.27,y2,z+h2+.94),.061,D)
    for dx,m in ((1.31,S),(1.23,S)):
     mesh([pos(x+t*dx,y,z+h+v) for y,h,v in ((y1,h1,-.88),(y2,h2,-.88),(y2,h2,.34),(y1,h1,.34))],[(0,1,2,3)],m)
    rod((x+t*1.27,y1,z+h1+.35),(x+t*1.27,y2,z+h2+.35),.055,S)
   for k in range(13):
    box(x+t*1.27,3.65-k*run/12,z+k*.425+.32,.034,.034,.62,S)
  mesh([pos(x+t*1.31,y,z+h-.88) for t,y,h in ((1,3.65,0),(-1,3.65,0),(-1,-3.65,5.1),(1,-3.65,5.1))],[(0,1,2,3)],S)
 flush('康桥苑 · %dF回廊与梯段'%(j+1),.006)
for j in (1,2):
 if j==2:box(-8.48,8.575,j*5.1-.44,4.55,9.85,.44,W)
 for sg in (-1,1):
  for i in range(8):
   y=sg*(4.45+i*1.2)
   box(-6.24,y,j*5.1-1.02,.135,1.19,1.35,W)
   box(-6.24,y,j*5.1+.33,.05,.05,.69,S)
  box(-6.24,sg*8.6,j*5.1+1,.08,9.8,.065,S)
flush('康桥苑 · 扶梯平台护栏')
for x in (1,4.3,7.59):
 for y in (-8,-4,0,4,8):
  box(x,y,.7,2.4,.86,.08,'枫木')
  for t in (-1,1):
   box(x,y+t*.8,.412,2.4,.38,.073,'橙')
   for k in (-.91,.91):
    box(x+k,y,.0,.075,.075,.7,D);box(x+k,y+t*.8,0,.065,.07,.413,D)
flush('康桥苑 · 中庭长桌')

W='旧瓷面';I='暖白'
# North reading hall
frame()
for j in range(-2,3):
 x=j*3.145
 panel(x,101.764,4.12,2.69,3.58,'hall-top',glow=1.19)
 panel(x,101.764,.23,2.69,3.04,'hall-door' if j<0 else 'hall-right',glow=.97)
 for t in (-1,1):
  for z,h in ((.27,3),(4.14,3.58)):
   box(x+t*.69,101.581,z,.045,.064,h,T)
  box(x+t*.133,101.49,1.14,.032,.08,.47,S)
 for z in (.69,2.79,4.94,6.72):box(x,101.58,z,2.69,.068,.058,T)
 for t in (-1,1):box(x+t*1.54,101.25,.2,.4,.117,.29,P)
for x in (-2.725,-1.635,-.545,.545,1.635,2.725):
 box(x,97.8,.46,.18,.055,.46,'靛')
 box(x,97.758,.68,.134,.03,.089,'乳光')
 box(x,97.95,1.23,.16,.13,.18,D)
 box(x,97.88,1.29,.114,.021,.08,'窗光')
frame(-6.37,96.68,.2,pi)
panel(0,-.15,.02,2.19,2.79,'passage',glow=.48)
panel(1.82,-.16,.02,1.39,2.75,'gallery')
frame()
for i in range(15):
 for t in (-1,1):box(t*(3.78+.29*i),90.4,2.1+.13*i,.053,.05,.93,T)
for j in range(6):
 for k in range(4):
  x=(j-2.5)*3.016;y=88.35+k*3.01
  for t in (-1,1):rod((x+t*.535,y,8.184),(x+t*.535,y,8.2),.137,'乳光')
for x in (-5,5):light(x,95,7.71,5,490)
flush('北馆 · 门面分格、刷卡屏与半层木栏',.003)
# East-facing Wutong entrance
frame(-177.6,-218,3.95,pi/2)
box(0,0,-.38,44,1.1,21.22,A)
panes(0,-.6,.59,35,7.05,29,'绿玻')
for i in range(12):
 x=(i-5.5)*3.56
 panes(x,-.91,8.1,3.55,12,3,'绿玻')
 for z in (10.5,13.3,16.2,19.3):box(x,-1,z,3.55,.12,.13,S)
 box(x-.4,-1.75,8.04,2.56,2.29,12.56,'cladding')
 for k in range(17):box(x-1.6+.15*k,-2.91,8.1,.045,.085,12.5,S)
 box(x-.4,-2.1,8.01,2.64,1.8,.079,D)
 for k in range(66):box(x-.4,-2.96,8.12+.188*k,2.56,.014,.012,S)
 panel(x+1.38,-.962,8.13,.95,11.94,'transom',1,2,.32)
box(0,-1.31,7.75,43.8,2.62,.36,W)
steps(-1,-5.55,-.05,19,5)
box(-1,-2.31,-.04,19,3.49,.74,P)
panes(-1,-1.45,.71,16.7,3.32,14,'低反玻璃')
for k in range(12):
 box(k*1.19-7.48,-1.62,1.6,.034,.046,.79,S)
box(-1,-2.67,4.1,19.6,5.13,2.72,'cladding')
box(-1,-5.23,4.1,19.6,.034,2.72,'cladding')
for i in range(14):
 panel(-1+(i-6.5)*16.7/14,-1.5,.72,1.16,3.29,'door',glow=.59)
panel(-1,-1.64,3.34,10.6,.65,'banner')
for j in range(19):box(-1,-5.25,4.18+j*.14,19.56,.028,.017,S)
for j in range(88):box(-10.72+.223*j,-5.25,4.13,.022,.028,2.65,S)
for x in (-7,-3,1,5):
 box(x,-3,4.04,2.9,.26,.065,'乳光');light(x,-3,4,2.9,150)
# South flight climbs along the facade under a closed return
for i in range(31):
 x=-19.8+.315*i
 box(x,-3.17,0,.317,3.79,.157*(i+1),'floorstone')
box(-9.81,-3.31,0,.88,3.76,4.86,'floorstone')
for i in range(43):
 u=i/43
 x=-19.86+9.17*u
 tower=4.13*u
 box(x,-5.13,tower,.219,.24,2.7,'cladding')
 for k in range(18):box(x,-5.264,tower+.148*k,.219,.018,.011,S)
 box(x,-5.27,tower,.012,.023,2.716,S)
# North half: 2.16 m escalator beside a 2.86 m stair, with distinct landings
for i in range(31):
 z=.157*(i+1)
 y=-10.43+.304*i
 box(12.77,y,0,2.91,.307,z,'floorstone')
 box(12.77,y-.142,z,2.91,.023,.01,'joint')
 for x in (11.33,14.21):box(x,y,z,.045,.044,.97,B)
for x in (11.33,14.21):
 rod((x,-10.57,.96),(x,-1,5.84),.047,B)
 box(x,-5.74,.01,.126,9.54,.15,'kerb')
for i in range(29):
 z=4.87*(i+1)/29;y=-9.53+.287*i
 box(9.99,y,z-.227,2.12,.291,.227,D)
 box(9.99,y-.131,z,2.09,.016,.007,'金')
for t in (-1,1):
 x=9.99+t*1.11
 for y,yy,z,zz in [(-10.76,-9.67,.045,.045),(-9.67,-1.36,.045,4.87),(-1.36,-.78,4.87,4.87)]:
  for dx in (-.044,.044):
   mesh([pos(x+dx,b1,a+h) for b1,a,h in ((y,z,-.29),(yy,zz,-.29),(yy,zz,.87),(y,z,.87))],[(0,1,2,3)],'低反玻璃')
  for h,r,key in ((.09,.113,S),(.91,.064,D)):rod((x,y,z+h),(x,yy,zz+h),r,key)
 for j in range(12):
  def bend(k):return (x,-10.76-.43*sin(k*pi/12),.52+.43*cos(k*pi/12))
  rod(bend(j),bend(j+1),.062,D)
box(9.99,-10.23,0,2.19,1.26,.048,S)
box(11.58,-.83,4.48,5.44,1.01,.39,'floorstone')
rainscreen(18,-4.07,0,7.43,6.21,24,4,'cladding')
panes(18,-4.08,6.21,7.44,2.37,6,'绿玻')
for i in range(4):
 box(9.98,-8.7+i*1.74,.47+i*1.01,2.18,.36,.19,S)
flush('梧桐苑 · 分开的扶梯、步梯及南翼斜封板',.003)
# Convert lettering to mesh to keep project portable
font=b.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
def letters(word,x,y,z,size,mat='金'):
 for i,k in enumerate(word):
  c=b.data.curves.new(k,'FONT');c.font=font;c.body=k;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.032
  o=b.data.objects.new(k,c);root.objects.link(o);o.location=pos(x+(i-(len(word)-1)/2)*size*1.23,y,z)
  o.rotation_euler=(pi/2,0,math.atan2(U.y,U.x));c.materials.append(M[mat])
  b.context.view_layer.update();d=b.data.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get()))
  a=b.data.objects.new('Dec · '+k,d);root.objects.link(a);a.matrix_world=o.matrix_world.copy();b.data.objects.remove(o,do_unlink=True);b.data.curves.remove(c)
letters('梧桐苑',-1,-5.31,5.57,1.12)
# Gate looking east. Retain X5 outside stone panels.
frame(377,-156.54,3.925,pi/2)
for j in range(7):
 y=1+j*1.52
 for i in range(16):
  def arch(k):return (-4.1+k*.5125,y,3.01+.49*(1-((k-8)/8)**2))
  rod(arch(i),arch(i+1),.044,S)
  if j<6:
   a=arch(i);q=arch(i+1)
   mesh([pos(*a),pos(*q),pos(q[0],y+1.52,q[2]),pos(a[0],y+1.52,a[2])],[(0,1,2,3)],'旧蓝棚布')
 for sg in (-1,1):
  rod((sg*4,y,0),(sg*4,y,3.04),.055,S)
  rod((sg*4,y,2.35),(sg*3.14,y,3.17),.04,S)
for sg in (-1,1):
 for j in range(3):
  x=sg*(.64+j*.97)
  panel(x,2.102,.024,.23,1.03,'swipe',-1,glow=.5)
  panel(x-sg*.26,1.13,.29,.321,.65,'flap',-1,glow=.44)
  box(x,4.89,.002,.091,5.69,.009,'金')
  box(x,1.96,0,.246,.24,1.08,'靛')
  box(x,2.09,.73,.151,.019,.115,'乳光')
  box(x,1.74,1.05,.216,.33,.27,B)
  box(x,1.92,1.11,.161,.044,.147,'窗光')
  box(x+sg*.258,1.1,.29,.32,.047,.65,'靛')
  panel(x+sg*.258,1.13,.29,.321,.65,'flap',-1,glow=.44)
  box(x-sg*.26,1.1,.29,.32,.047,.65,'靛')
 for j in range(9):
  box(sg*3.9,2+j*1.09,.006,.1,1.03,.126,I)
box(-4.94,2.65,0,1.54,2.23,2.92,S)
panes(-4.94,1.49,1,1.47,1.49,2)
flush('东南门 · 延长拱棚、门禁与岗亭',.003)

# Open rider passage beside old screen, keep outer logo within shortened panel
gate=b.data.objects['X5 · 照壁与蓝篷闸机']
for v in gate.data.vertices:
 p=gate.matrix_world@v.co
 if 376.3<p.x<377.7 and -165.4<p.y< -160.53 and p.z>3.89:
  p.y=-165.25+(p.y+165.25)*.61
  v.co=gate.matrix_world.inverted()@p
for o in s.objects:
 if o.name.startswith('X5 · ') and '齿轮铁砧' in o.name:o.location.y-=.85
tree=b.data.objects.get('X5 · 东南门内行道树')
if tree:tree.location.x-=4.7
frame(369.5,-161.81,3.96,pi)
# west return closes the gap to the facade
for x in (-3.75,3.75):
 for h in (.21,.82,1.36):
  if x>0:box(x,1.18,h,.073,2.55,.065,S)
for i in range(18):box(3.75,.14*i,0,.032,.033,1.42,S)

light(0,.99,4.32,4,365)
for i in range(7):
 x=(i-3)*1.24
 box(x,-1.02,0,.037,.037,2.94,S)
 if i in (1,3,5):
  for v in (0,1):rod((x,-1.02,.27+2.38*v),(x-1.24,-1.02,2.65-2.38*v),.018,S)
flush('取餐侧 · 伸缩架',.002)
frame(369.5,-159.91,3.96,pi)
paving(8,4.32,.012,'门区 · 外卖架两侧铺地',False)
frame(369.5,-161.81,3.96,pi)

for j in range(6):
 x=(j-2.5)*1.24
 for t in (-.597,.597):box(x+t,0,0,.041,.59,1.87,I)
 for k in range(5):
  box(x,0,.12+.4*k,1.22,.6,.038,I)
  if k==4:
   box(x,0,1.81,.27,.043,.235,'靛');panel(x,-.024,1.81,.265,.235,'number');continue
  for t in (-.39,0,.39):
   if k>=2 and random.random()<.57:
    panel(x+t,-.145,.16+.4*k,.34,.23,random.choice(['meals','food']))
   if k==0 or random.random()<.24:continue
   h=random.uniform(.14,.29);m=random.choice(['橙','白漆','茶',I])
   box(x+t,0,.16+.4*k,.29,.24,h,m)
   rod((x+t,0,.16+.4*k+h),(x+t+.04,0,.24+.4*k+h),.065,m,7,.019)
flush('东南门 · 外卖架与打包袋')

# South podium and framed tower
retire('17 校园建筑 / 交大出版')
retire('17 校园建筑 / 启光')
frame(333.2,-186,3.9,-pi/2)
box(3,20,-.7,48,40,12.7,'米白花岗岩挂板')
for i in range(3):
 for j in range(13):
  x=(j-6)*3.35+2
  if abs(x)<7 and i<2:continue
  panes(x,-.16,1.5+i*3.61,2.12,2.19,3)
for z in (1.21,10.91,11.76):box(3,20,z,48.75,40.7,.29,P)
steps(0,-9.1,-.12,16,11)
box(0,-2.76,-.15,16,5.55,1.68,P)
panes(0,-.68,1.54,11,4,10,'低反玻璃')
box(0,-3,5.81,15.2,7.46,.42,D)
for x in (-6,6):
 box(x,-4,1.53,.94,1.06,4.29,W)
 for t in (-1,1):
  for k in range(12):box(x+t*1.68,-9.23+k*.33,.15*k,.046,.048,.91,S)
  rod((x+t*1.68,-9.23,.9),(x+t*1.68,-5.55,2.55),.045,S)
flush('东南门 · 南楼台阶、门廊及基座')
frame(348,-185,15.9)
box(0,0,0,19.5,24,53,W)
for i in range(4):
 frame(348,-185,15.9,i*pi/2)
 d=9.75 if i%2 else 12;w=24 if i%2 else 19.5
 for j in range(16):
  for k in range(5):
   x=(k-2)*2.84
   panes(x,-d-.09,.82+j*3.22,2.03,1.78,3,random.choice([G,'低反玻璃','绿玻']),S)
  box(0,-d-.07,j*3.22,w,.19,.09,P)
 for sg in (-1,1):
  box(sg*(w/2-1.15),-d-.16,0,2.28,.52,53,S)
  for j in range(16):box(sg*(w/2-1.15),-d-.43,j*3.22,2.28,.04,.071,D)
 if i%2:
  for k in range(5):box((k-2)*4,-d+1,53,.67,1,4.19,P)
  box(0,-d+1,57.14,16.7,1,.94,P)
flush('东南门 · 南塔竖翼与屋顶框架',.006)
frame(359,-131,3.9)
box(0,5,-.55,30,21,41,'米黄外墙')
for i in range(22):
 a=(i-10.5)*.082
 frame(359+18*sin(a),-128-21*cos(a),3.9,a)
 box(0,8.4,-.54,1.82,16.9,41,'米黄外墙')
 for j in range(12):
  box(0,-.16,1.1+j*3.32,1.83,.23,1.63,'绿玻')
  box(.78,-.29,1.1+j*3.32,.064,.08,1.63,B)
  box(0,-.25,.84+j*3.32,1.84,.28,.21,W)
frame(359,-131,3.9)
for sg in (-1,1):box(14*sg,-11,0,2.7,5,44.1,'米黄外墙')
box(0,-11,43.87,30.8,5,.81,W)
flush('东南门 · 北楼弧窗与顶部横梁')
# Brown masonry and clay eaves, following X5 footprints
for name,count in [('东一楼',3),('东二楼',4)]:
 o=next(o for o in s.objects if o.name.endswith('/ '+name))
 pts=[v.co.copy() for v in list(o.data.vertices)[:22 if count==3 else 16]]
 if count==4:
  o.hide_render=o.hide_viewport=True
  frame()
  box(267,263.2,-4.73,201.8,18.5,15.35,A)
  box(358.9,293.7,-4.83,18.1,43.4,14.91,A)
  box(174.24,288.42,-4.82,16.32,31.52,14.91,A)
  box(174.24,311.1,-4.86,16.32,14.3,6.54,A)
  box(186.48,325.58,-4.87,40.62,15.1,6.52,A)
  pts.insert(0,V((166.05,304.1,-4.36)))
  pts.insert(13,V((182.32,304.1,-4.36)))
  flush('东二楼 · 分层体量')
 for p,q in zip(pts,pts[1:]+pts[:1]):
  v=q-p;w=math.hypot(v.x,v.y)
  if w<3:continue
  frame(p.x,p.y,p.z,math.atan2(v.y,v.x))
  low=count==4 and p.x<210 and min(p.y,q.y)>304
  h=6.48 if low else (11.45 if count==3 else 14.52)
  box(w/2,-.24,-.16,w,.43,h+.22,A)
  if p.x<210 and (p.y>310 or q.y>310):
   panel(w/2,-.461,1.05,w,h-1.05,'masonry',max(1,round(w/2.63)),2)
  box(w/2,-.48,0,w,.25,1.06,P)
  box(w/2,-.56,1.03,w,.23,.15,W)
  box(w/2,-.53,h-.02,w+.88,1.48,.27,'檐底暗板')
  box(w/2,-1.26,h+.15,w+.94,.14,.18,'橘红瓦')
  n=3 if name=='东一楼' and abs(p.y-353.4)<.4 and abs(q.y-353.4)<.4 else max(1,round(w/3.78))
  for i in range(n):
   x=(i+.5)*w/n
   if low:
    if not (i==0 and p.x<167 and p.y>332):
     panes(x,-.53,1.66,1.54,3.67,2,'绿玻',T)
     panel(x,-.581,1.67,1.52,3.64,'lab',glow=.24)
     box(x,-.64,1.55,1.74,.34,.096,P)
    if i%6==0:rod((x-.97,-.69,.08),(x-.97,-.69,h),.071,D)
    if i%5==2:ac(x,-.91,.63)
    continue
   for j in range(count):
    z=1.29+j*(h-.66)/count
    panes(x,-.53,z,1.64,2.03,2,random.choice(['绿玻',G,'低反玻璃']),T)
    if p.x<210 and (p.y>310 or q.y>310):
     panel(x,-.581,z,1.61,2.01,random.choice(['casement','upper']),glow=.21)
    box(x,-.64,z-.085,1.93,.36,.095,P)
    if j and random.random()<.18:ac(x+.59,-.88,z-.79)
   if i%5==0:rod((x-1.44,-.58,.15),(x-1.44,-.58,h),.077,D)
  flush(name+' · 青砖开间与挑檐',.003)

# Pedestrian frontage
for i in (4375,3855,7119,2069,9999,704,3644,10298,1921,4878,4480,10330,2065,2063,4730):
 o=b.data.objects.get('乔木.'+str(i))
 if o:o.hide_render=o.hide_viewport=True
frame(-167,-218,3.93)
box(0,0,-.2,21,44,.23,P)
for i in range(22):box(0,i*2-21,.031,20,.018,.003,A)
for j in (-1,1):
 box(5,j*10,.03,1.8,1.8,.34,P)
 box(5,j*10,.36,1.55,1.55,.03,'茶')
 rod((5,j*10,.37),(5.3,j*10,7),.21,'棕榈叶鞘',13,.17)
 for r in range(4):
  rod((5.17,j*10,4),(5+cos(r*1.6)*3,j*10+sin(r*1.6)*3,9),.14,'棕榈叶鞘',9,.046)
light(2,0,22,14,4800)
flush('梧桐苑 · 东面前坪铺装与树池',0)
frame(369,-156.54,3.938)
light(3,0,2.81,4,174)
for sg in (-1,1):
 box(-5,sg*5.85,-.105,21,3.7,.115,'红砾岩')
 for i in range(21):
  box(-15+i,sg*4.02,.011,.99,.18,.12,P)
 for j in range(4 if sg>0 else 0):
  box(-4+j*2,sg*5,.02,.11,.11,.87,S)
  for t in (.52,.72):box(-4+j*2,sg*5,t,.116,.116,.086,'金')
frame(360,-165,3.95,pi)
for i in range(3):panes(0,-.26,1.1+i*3.67,24,2.51,18,'绿玻')
for i in range(7):box(-12+i*4,-.54,0,.53,.6,11.87,W)
flush('东南门 · 道缘、南侧连续窗与隔离桩',.004)
# Street brick walks
for x,y,z in ((163,353,-4.91),(166,333,-4.63)):
 frame(x,y,z)
 light(-5,-3 if x==163 else 4,11,8,3800)

# North platform, observed display models only
paint('enamel',(.68,.665,.605),.6)
paint('navy',(.012,.042,.093),.54)
paint('sandstone',(.49,.52,.53),.71)
paint('basalt',(.056,.066,.086),.75)
paint('nickel',(.48,.47,.43),.39)
paint('lilac',(.46,.33,.49),.58)
def grid_surface(name,n,m,point,tex=None,uv=lambda u,v:(u,v),thick=0):
 pts=[];faces=[];coords=[]
 for j in range(m+1):
  for i in range(n+1):
   u=i/n;v=j/m
   pts.append(pos(*point(u,v)));coords.append(uv(u,v))
   if i<n and j<m:
    a=i+j*(n+1);faces.append((a,a+1,a+n+2,a+n+1))
 d=b.data.meshes.new(name);d.from_pydata(pts,[],faces)
 if tex not in M:sample(tex)
 d.materials.append(M[tex])
 layer=d.uv_layers.new()
 for loop in d.loops:layer.data[loop.index].uv=coords[loop.vertex_index]
 for p in d.polygons:p.use_smooth=True
 o=b.data.objects.new('Dec · '+name,d);root.objects.link(o)
 if thick:o.modifiers.new('厚度','SOLIDIFY').thickness=thick
 return o
frame(110,90,-1.04,pi)
box(-8,0,-.37,25,5.35,.5,'floorstone')
box(0,0,.13,5.98,1.97,.57,'红砾岩')
E='enamel';N='navy'
for i,(x,h,r,tex) in enumerate(((-1.97,7.22,.407,'vehicle-three'),(0,9.09,.476,'vehicle-two'),(2,8.12,.466,'vehicle-one'))):
 base=1.19
 for t in (-1,1):
  box(x+t*.27,0,.66,.076,.12,.65,'绿玻')
  rod((x+t*.17,0,1.01),(x+t*.17,0,1.25),.128,D,18,.087)
 box(x,0,.94,.77,.62,.072,'绿玻')
 rod((x,0,base),(x,0,h),r,E,48)
 rod((x,0,h),(x,0,h+.53),r,E,48,.028)
 rod((x,0,h-.074),(x,0,h+.014),r+.008,N,48)
 for f in ([.69] if i==0 else [.45,.87] if i==1 else [.12,.48]):
  z=base+f*(h-base)
  rod((x,0,z),(x,0,z+.115),r+.006,N,48)
 if i==1:
  rod((x,0,h-.98),(x,0,h-.85),r,E,40,r+.072)
  rod((x,0,h-.85),(x,0,h-.17),r+.072,E,40)
  rod((x,0,h-.17),(x,0,h+.03),r+.072,E,40,r)
  for t in (-1,1):
   for k in range(4):rod((x+t*.44,-.35,h-.36+.046*k),(x+t*.28,-.48,h-.22+.046*k),.022,S)
 elif i==0:
  rod((x,0,h-1.14),(x,0,h-1.04),r,E,36,r+.052)
  rod((x,0,h-1.04),(x,0,h),r+.052,E,36)
 z1=h-(.96 if i==1 else .088)
 z0=base if i else h-3.5
 def body(u,v):
  a=(u-.5)*2.41+1.014
  rr=r+.012+(.052 if i==0 and v>.69 else 0)
  return x+rr*sin(a),-rr*cos(a),z0+v*(z1-z0)
 grid_surface('主箭标识',48,32,body,tex)
 if i==2:continue
 for j in range(4):
  a=j*pi/2-.13;xx=x+(.213+r)*sin(a);yy=-(.213+r)*cos(a);top=h*.41+.46
  rod((xx,yy,1.16),(xx,yy,top),.202,E,28)
  rod((xx,yy,top),(xx,yy,top+.43),.202,E,28,.022)
  rod((xx,yy,top-.051),(xx,yy,top+.017),.208,N,28)
  rod((xx,yy,1.03),(xx,yy,1.16),.093,D,16,.054)
  if not j:grid_surface('红色方格',18,1,lambda u,v:(xx+.204*sin((u-.5)*1.6),yy-.204*cos((u-.5)*1.6),1.18+(top-1.25)*v),'checkers')
for x in (-3.11,3.11):
 for k in range(20):box(x,-2.31+.236*k,.14,.026,.026,.89,S)
 for k in (.19,.99):box(x,0,k,.052,4.65,.049,S)
light(0,-3,10,7,1650)
flush('教一北台 · 三枚主箭和两组助推器',.003)
frame(126,90,-.91,pi)
box(0,0,0,4.56,3.42,1.01,'红砾岩')

panel(0,-1.738,.18,.94,.614,'c-band')
rod((0,0,1.07),(0,0,2.94),.231,E,36)
for h in (1.14,2.84):
 rod((0,0,h),(0,0,h+.043),.32,E,32)
 for j in range(12):rod((.28*sin(j*pi/6),.28*cos(j*pi/6),h),(.28*sin(j*pi/6),.28*cos(j*pi/6),h+.071),.019,S,6)
for t in (-1,1):
 for k in (-1,1):
  box(t*1.57,k*.77,1.015,.53,.3,.049,S)
  rod((t*1.57,k*.77,1.06),(t*.17,k*.08,2.8),.097,E,4)
 rod((0,0,2.83),(t*.55,0,3.42),.09,E,6)
box(0,0,3.42,1.41,.62,.16,E)
rod((-.76,0,3.48),(.76,0,3.48),.098,S)
rod((0,0,3.48),(0,0,4.12),.217,E,22)
# Aperture 4.5 m on the brass nameplate. Axis tilts toward the north.
axis=V((.12,-.706,.694)).normalized();edge=V((1,0,0));edge=(edge-axis*axis.x).normalized();side=axis.cross(edge)
def bowl(t,r):return V((0,0,4.12))+edge*(r*cos(t))+side*(r*sin(t))+axis*(.162*r*r)
for i in range(20):
 a=tau*i/20
 grid_surface('天线分瓣',6,14,lambda u,v:bowl(a+u*tau/20,.035+v*2.215),'antenna',lambda u,v:(.06+.66*u,.03+.83*v),.012)
 for j in range(12):rod(bowl(a,j*.1875),bowl(a,(j+1)*.1875),.0065,A,6)
 for j in range(5):rod(bowl(a+j*tau/100,2.25),bowl(a+(j+1)*tau/100,2.25),.021,E)
 if i%4==0:rod((.51*cos(a),.19*sin(a),3.53),bowl(a,1.48),.045,E,6)
center=bowl(0,0)
rod(center,center+axis*.061,.224,S,32)
rod(center,center+axis*1.28,.074,'旧黄铜',24,.049)
rod(center+axis*1.28,center+axis*1.46,.062,E,24,.208)
rod(center+axis*1.46,center+axis*1.49,.209,I,24)
for t in (-1,1):rod(center+axis*1.04,center+axis*1.44+edge*t*.18,.011,S)
light(0,-2,9,6,1150)
flush('教一北台 · 方座、斜撑、俯仰架、馈源和压边',.002)
frame(-284,-490,3.91,pi/2)
rainscreen(0,-.48,0,46,28.2,46,28,'clean')
for j in range(8):
 for i in range(13):
  x=(i-6)*3.38
  if not j and abs(x)<7.5:continue
  panes(x,-.58,1+j*3.41,2.42,2.02,3,'低反玻璃')
  panel(x,-.634,1+j*3.41,2.4,2,'dormer',glow=.14)
  if j and random.random()<.68:ac(x+1.18,-.91,.29+j*3.41)
rainscreen(0,-3.23,4.39,15,1.9,12,1,'lilac')
box(0,-1.8,4.39,15,2.81,1.88,'lilac')
for x in (-6.92,-2.58,2.37,6.71):
 box(x,-1.86,0,.56 if abs(x)<4 else 1.28,2.78,4.48,'lilac')
for x in (-1.9,-.72,.72,1.9):box(x,-1.24,.51,.078,.09,3.44,S)
panes(0,-.83,.48,13.53,3.73,10)
steps(0,-4.23,0,14,3)
box(0,-2.05,0,14,3,.45,P)
for x in (-1.13,1.13):
 panel(x,-.992,.47,2.21,3.01,'entry',glow=.21)
 for t in (-1,1):box(x+t*.12,-1.35,1.28,.038,.055,.84,S)
panel(-5.08,-1.62,.47,1.4,2.28,'posters')
panel(6.62,-3.277,2.45,1.65,1.86,'honours')
panel(3.38,-3.283,5.49,.46,.59,'seal')
for i in range(8):box(i*1.68-5.88,-2.16,4.34,.44,.47,.053,'乳光')
light(0,-1.91,4.29,3,109)
regular=font
font=b.data.fonts.load('C:/Windows/Fonts/STXINGKA.TTF')
for x,c,w in zip((-4.26,-2.07,.03,2.09),'文治书院',(.99,.84,.91,.99)):
 letters(c,x,-3.32,5.31,1.51)
 q=root.objects[-1];q.scale.x=w
b.data.fonts.remove(font);font=regular
light(0,-10,17,9,1680)
flush('文治书院 · 行楷门廊、铭牌与玻璃门',.003)

# Two faces of the carved stone gateway
frame(-372.8,245,-3.58)
stone='sandstone'
box(0,0,-.64,12.6,21,.726,'floorstone')
for x in (-4.84,-2.35,2.35,4.84):
 top=7.72 if abs(x)<3 else 5.42
 box(x,0,0,.46,.53,top,stone)
 for z,w,d,h in [(0,.83,1.64,.28),(.28,.72,1.57,.61),(.89,.76,1.6,.096)]:
  box(x,0,z,w,d,h,stone)
 for side in (-1,1):
  for z,r in ((1.24,.3),(1.72,.241),(2.12,.164)):
   rod((x-.18,side*.475,z),(x+.18,side*.475,z),r,stone,22)
  box(x,.38*side,.98,.37,.26,1.42,stone)
  if side<0:panel(x,-.78,1,.335,1.32,'carving')
for x,z,w in [(0,7.48,5.57),(-3.6,5.24,2.52),(3.6,5.24,2.52)]:
 center=not x
 for dz,d,h in [(0,.87,.25),(.25,1.01,.077),(.33,.88,.14)]:
  box(x,0,z+dz,w,d,h,stone)
 if center:
  box(0,0,5.34,4.36,.36,2.15,stone)
  panel(0,-.189,6.17,4.2,.73,'arch-front')
  frame(-372.8,245,-3.58,pi);panel(0,-.189,6.17,4.2,.73,'arch-rear');frame(-372.8,245,-3.58)
  for k in range(4):box((k-1.5)*.99,-.2,7.09,.861,.08,.086,stone)
  for h in (5.34,6.07,6.96):box(0,-.198,h,4.25,.058,.062,stone)
  for t in (-1,1):
   for j in range(6):box(t*(1.46+j*.114),0,5.31-j*.061,.119,.32,.13+j*.063,stone)
 else:
  for h in (3.86,4.71):
   box(x,0,h,2.18,.39,.49,stone)
   panel(x,-.2,h,2.11,.48,'cloud')
  rod((x,0,4.29),(x,0,4.71),.24,stone,16)
 for j in range(6 if center else 3):
  X=x+(j-(2.5 if center else 1))*(.914 if center else .84)
  for k in range(4):
   box(X,0,z+.46+.181*k,.16+.141*k,.57+.21*k,.16,stone)
   box(X,0,z+.52+.181*k,.16,.78+.225*k,.13,stone)
  for t in (-1,1):rod((X,0,z+.55),(X+.3*t,0,z+1.15),.061,stone,6)
 for j in range(round(w/.108)+3):
  t=(j/(round(w/.108)+2))-.5;X=x+t*(w+.52)
  h=z+1.18+.57*(abs(t)*2)**10
  box(X,0,h,.119,1.72,.122,A)
  for a in (-1,1):rod((X,0,h+.23),(X,a*.88,h+.115),.06,stone,10)
  if j%5==0:rod((X,-.44,z+.13),(X,-.495,z+.13),.087,stone,10)
 for t in (-1,1):
  rod((x+t*w*.39,0,z+1.42),(x+t*w*.39,0,z+1.66),.091,stone,10,.028)
flush('石坊 · 抱鼓石、雀替、斗拱与翘脚瓦',.006)
# Relief depth from local tonal changes, not an alpha billboard
import numpy as np
sample('scroll')
image=next(n.image for n in M['scroll'].node_tree.nodes if n.type=='TEX_IMAGE')
pixels=np.array(image.pixels[:]).reshape(image.size[1],image.size[0],4)
def carved(u,v):
 c=pixels[int(v*(image.size[1]-1)),int(u*(image.size[0]-1)),0]
 return ((u-.5)*4.19,-.227-.076*c,5.395+.666*v)
grid_surface('中枋卷草浮雕',330,54,carved,'scroll')
# Migration monument: tapered block, curved strip and mechanical footprints.
frame(-384.3,245,-3.58)
def strip(u,v):
 # lower segment rolls out horizontally at the foot
 t=v*1.12-.12
 q=max(0,1-t/.44)
 return ((u-.5)*2.14-.05,-.69-1.75*q**3-.38*max(0,t-.91)**2*100,
   .54+7.66*max(t,0)+(.14*sin(3.1*pi*u)+.065*cos(5*pi*t))*max(0,1-max(t,0)*7))
grid_surface('西迁之履 · 翻卷金属长带',54,100,strip,'nickel',thick=.118)
for k,(a,h,w,d,label) in enumerate(((.15,.331,.51,.209,'foot-left'),(.52,.739,.42,.141,'foot-right'))):
 def footprint(u,v):
  x,y,z=strip(a+w*u,h+d*v)
  return (x,y-.027,z)
 # Isolate the metal cut-outs as relief, avoiding rectangular decal edges.
 sample(label)
 photo=next(n.image for n in M[label].node_tree.nodes if n.type=='TEX_IMAGE')
 lum=np.array(photo.pixels[:]).reshape(photo.size[1],photo.size[0],4)[:,:,0]
 for j in range(112):
  row=lum[int((j+.5)*photo.size[1]/112),:]
  line=row[np.linspace(0,len(row)-1,60).astype(int)]<.27
  for start in np.nonzero(line & ~np.r_[False,line[:-1]])[0]:
   end=start+1
   while end<len(line) and line[end]:end+=1
   mesh([pos(*footprint(r/60,t/112)) for r,t in ((start,j),(end,j),(end,j+1),(start,j+1))],[(0,1,2,3)],'basalt')
for j in range(21):
 z=j*.369;w=6.84-z*.42
 for i in range(6):
  box((i-2.5)*w/6,0,z,w/6-.008,1,.365,'basalt')
panel(1.451,-.526,2.46,.724,4.86,'inscription')
box(4.65,-.22,.46,5.22,1.13,3.21,'basalt')
panel(4.65,-.796,.52,5.14,3.09,'history')
for x in (.89,3.36):
 rod((x,2,.01),(x,2,9.37),.241,D,32)
 rod((x,2,9.37),(x,2,9.83),.012,S)
flush('西迁之履 · 青灰石座、题字及迁校史',.004)
frame(312,-185,3.934)
box(5,0,-.23,17,24,.27,P)
light(10,0,11,12,4300)
flush('南楼 · 入口前坪')
frame(189,-207.7,3.96)
for i in range(4):
 y=3*i-3
 box(-4.99,y,0,1.85,2.99,.96,'茶')
 box(-4.99,y,2.36,1.85,2.99,.56,'橙')
 for k in range(5):
  box(-4.28,y-1.2+.6*k,1.04,.06,.542,1.22,'绿玻')
  for h in range(4):box(-4.19,y-1.2+.6*k,1.08+.28*h,.19,.53,.024,I)
flush('康桥苑 · 餐档实体',.004)
for i in range(4):
 x=1.4+i*2.33
 box(x,-13,0,2.27,1.04,1,S)
 box(x,-13,2.56,2.3,1.09,.54,'橙')
 for t in (-1,1):box(x+t,-13,1,.048,.048,1.58,D)
flush('中庭 · 侧边餐档')
frame(377,-156.54,3.925,pi/2)
for i in range(22):
 x=(i-10.5)*.374
 box(x,10.16,2.79+.45*(1-(x/4.1)**2),.38,.066,.25,'靛')
light(0,8,2.85,4,160)
flush('东南门 · 蓝檐')
# Atrium kiosk and open seating
frame(189,-207.7,3.96)
for j in range(2):
 panes(0,-15,5.14+j*5.1,15,3.51,13,'绿玻',S)
panel(1,-13.35,5.01,10,.66,'orange')
for x in (-9,-6,-3,0,3,6,9):
 for y in (-12,-8,-4,0,4,8,12):
  for k in (-1,1):rod((x,y,15.97),(x+k*1.42,y+1.56,16.28),.021,S)
  if x%2==0:
   rod((x,y,14.83),(x,y,16.1),.019,D)
   rod((x,y,14.69),(x,y,14.89),.105,D)
frame(184.81,-207.7,3.96,pi/2)
for j in range(7):
 panel(j*1.13-1,-.21,.04,1.119,2.31,'cooler',glow=.35)
 box(j*1.13-1,-.1,0,1.13,.083,2.4,B)
panel(-3.22,-.23,2.39,3.41,.5,'counter',glow=.35)
frame(189,-207.7,3.96)
for y in (-7,-3,1,5,9):
 x=-2.39
 rod((x,y,.71),(x,y,.79),.61,'橙',26)
 rod((x,y,0),(x,y,.71),.07,D)
 for i in range(4):
  a=i*pi/2+random.uniform(-.19,.19)
  xx=x+.93*cos(a);yy=y+.93*sin(a)
  box(xx,yy,.43,.46,.43,.055,'橙',a)
  for t in (-1,1):
   for k in (-1,1):box(xx+t*.17,yy+k*.16,0,.035,.035,.43,D)
  box(xx+.2*cos(a),yy+.2*sin(a),.68,.04,.45,.24,'橙',a)
  for t in (-1,1):box(xx+.2*cos(a)-t*.17*sin(a),yy+.2*sin(a)+t*.17*cos(a),.43,.032,.034,.36,D)
flush('康桥苑 · 中庭吊灯与圆桌',.003)
frame(216.42,-207.7,3.92,pi/2)
panel(-3.22,5.95,.96,6.23,3.22,'store',glow=.42)
panel(-3.22,5.92,4.18,6.23,1.35,'market',glow=.42)
panel(-3.22,6.4,5.56,6.23,5.45,'eastglass',glow=.24)
rainscreen(-12.55,-.906,3.17,10.97,12.2,8,11,'clean')
box(-12.55,-1.22,-.12,10.88,.16,3.30,'勒脚剁斧石')
rainscreen(-12.55,-1.323,.06,10.86,3.08,8,3,'clean')
frame(161.6,-207.7,3.923,-pi/2)
rainscreen(-12.59,-.954,.1,11.65,15.28,8,14,'clean')
frame(160.55,-207.7,3.93,-pi/2)
for j in range(3):box(-12.5,.09,4.85+j*3.51,11.3,.028,.078,S)
flush('康桥苑 · 外墙分缝')
# Place existing CC0 people and cycles by shoe/tyre contact
people=[o for o in s.objects if o.name.startswith('X5 · X4 · 师生') and o.type=='MESH'][:10]
bike=next(o for o in s.objects if o.name.startswith('X5 · X4 · 停车 · blue'))
def place(o,x,y,z,a):
 q=o.copy();q.name='Dec · '+o.name[10:];root.objects.link(q)
 q.rotation_euler.z=a;q.location=(0,0,0)
 from mathutils import Matrix
 r=q.rotation_euler.to_matrix()
 pts=[r@V((p[0]*q.scale.x,p[1]*q.scale.y,p[2]*q.scale.z)) for p in q.bound_box]
 c=sum(pts,V())/8
 q.location=(x-c.x,y-c.y,z-min(p.z for p in pts))
for i,(x,y,z) in enumerate([(-170,-215,3.98),(-171,-221,3.98),(-168,-221,3.98),(-168.9,-222,3.98),(-172,-214,3.98),(-170,-225,3.98),(-173,-218,4.05),(188.04,-204.76,3.96),(188.11,-212.2,3.96),(190.76,-209.64,3.96),(181,-201,9.06),(190,-223,9.06),(186,-223,14.16),(367.9,-161.08,3.98),(365,-155,3.96)]):
 place(people[i%len(people)],x,y,z,random.random()*tau)
for i in range(9):
 place(bike,352+i*1.08,-150.76,3.96,1.23+random.random()*.41)
 place(bike,155,353+i*1.13,-4.32,.4+random.random()*.27)
# West avenue and stone marker
palm=next(o for o in s.objects if '北侧棕榈与地被' in o.name)
for i in range(2):
 q=palm.copy();q.name='Dec · 棕榈列';root.objects.link(q)
 from mathutils import Matrix
 q.matrix_world=Matrix.Translation((161,357+i*24,-4.57)) @ Matrix.Rotation(-pi/2,4,'Z') @ Matrix.Diagonal((.83,.82,.79,1)) @ Matrix.Translation((94.11,5.54,-.867)) @ palm.matrix_world
q=palm.copy();q.name='Dec · 东二楼棕榈';root.objects.link(q)
q.matrix_world=Matrix.Translation((164,329,-4.18)) @ Matrix.Rotation(pi/2,4,'Z') @ Matrix.Diagonal((.81,.81,.77,1)) @ Matrix.Translation((94.11,5.54,-.867)) @ palm.matrix_world
frame(164.5,350,height(164.5,350)-.06,-.62)
rod((0,0,0),(.01,.04,2.94),.96,'粗凿白石',9,.63)
rod((.01,.04,2.94),(.03,.04,3.25),.635,'粗凿白石',9,.33)
panel(0,-.93,.18,.88,2.66,'slab')
flush('电气工程学院 · 门前立石')
frame(166,333,-4.55,pi)
panel(-2.97,-.88,4.99,.85,.46,'plate')
frame(166,333,-4.55,-pi/2)
panel(1.39,-.62,4.99,.85,.46,'plate')
frame(160.99,299.12,-4.1)
paving(3.18,47.48,0,'东二楼 · 错缝步道')
frame(348,-185,15.9,-pi/2)
for i in range(16):
 for j in range(5):panel((j-2)*2.84,-9.9,.89+i*3.22,2,1.61,'tower',glow=.19)
frame(333.2,-186,3.9,-pi/2)
for x in (-10,10):
 for j in range(12):box(x,-.15,j*.84,5.4,.19,.027,S)
for x in (-6,6):light(x,-3,5.75,3.1,210)
flush('南楼 · 石材挂板分格')

# Low red tile roofs with ridges and verges
def roof(x,y,w,d,z,rise):
 frame(x,y,z)
 for sg in (-1,1):
  mesh([pos(u,v,h) for u,v,h in ((-w/2,0,rise),(w/2,0,rise),(w/2,sg*d/2,0),(-w/2,sg*d/2,0))],[(0,1,2,3)],'橘红瓦')
  for k in range(1,int(d*1.6)):
   t=k/(d*1.6)
   rod((-w/2,sg*t*d/2,(1-t)*rise),(w/2,sg*t*d/2,(1-t)*rise),.038,'橘红瓦',6)
  mesh([pos(sg*w/2,v,h) for v,h in ((-d/2,0),(0,rise),(d/2,0))],[(0,1,2)],A)
 rod((-w/2,0,rise),(w/2,0,rise),.12,'橘红瓦')
 flush('东区 · 屋脊瓦垄',0)
roof(186.45,325.61,42,16.9,1.81,1.27)
roof(266.9,263.26,204,20.38,10.84,2.05)
frame()
for x,y,w,d,z in [(174.25,311,17.71,15.1,2.02),(174.22,287.9,17.73,32,10.4),(359,294.45,19.61,44.42,10.62)]:
 box(x,y,z-.44,w,d,.48,'旧卷材')
flush('东二楼 · 转角屋面')
frame(158.7,352,-4.23)
frame(158.7,348.53,-4.1)
paving(3.28,47.06,0,'东一楼 · 错缝步道')
# Use the photo of the sheet metal ceiling to set rib spacing
frame(377,-156.54,3.925,pi/2)
for j in range(7):
 y=1.04+j*1.52
 for i in range(8):
  x=(i-3.5)*1.02
  rod((x-.51,y,3.0+.49*(1-((x-.51)/4.1)**2)),(x+.51,y,2.91+.49*(1-((x+.51)/4.1)**2)),.022,S)
  rod((x-.51,y,2.91+.49*(1-((x-.51)/4.1)**2)),(x+.51,y,3.0+.49*(1-((x+.51)/4.1)**2)),.022,S)
for i in range(7):box(.0,5.6+i*.49,.01,.084,.057,.88,I)
box(0,7.07,.884,.12,3.11,.1,I)
flush('东南门 · 棚下交叉拉杆与分道栏',.003)

# Plane trees on the forecourt
for i,(x,y,z,scale) in enumerate([(-163,-209,3.96,.91),(-164,-231,3.96,.84),(321,-193,3.93,.65),(355,-151,3.95,.97),(223,-210,3.94,.92),(155,352,-4.51,.77)]):
 p=b.data.objects['X5 · 东南门内行道树.001']
 q=p.copy();q.name='Dec · 法桐';root.objects.link(q)
 q.matrix_world=Matrix.Translation((x,y,z)) @ Matrix.Rotation(i*.92,4,'Z') @ Matrix.Scale(scale,4) @ Matrix.Translation((-359.71,152.95,-3.71)) @ p.matrix_world
frame(-284,-490,3.92,pi/2)
box(0,-6,-.31,25,12,.352,P)
flush('文治书院 · 门前铺装')
# Resolve returns at the corners and connect the red walking surface
frame()
for x,y,z,h in ((162.83,353.22,-4.93,11.45),(166.04,333.38,-4.74,6.48)):
 box(x,y,z,.78,.78,h,A)
 box(x,y,z+h-.01,2.45,2.45,.21,'檐底暗板')
 box(x,y,z+h+.18,2.49,2.49,.138,'橘红瓦')
flush('东区 · 挑檐转角与步道接缝')
box(159.83,347.565,-4.44,5.8,1.93,.333,'kerb')
drape(flush('东区 · 路口铺装'))
shrub=b.data.objects.get('X4 · 沿岸地被')
if shrub:
 for i in range(33):
  x,y,z=(163.94,331.6-i*1.16,-4.29) if i<24 else (161.44,355+(i-24)*1.71,-4.49)
  q=shrub.copy();q.name='Dec · 林缘地被';root.objects.link(q)
  q.matrix_world=Matrix.Translation((x,y,z)) @ Matrix.Rotation(i*2.3,4,'Z') @ Matrix.Diagonal((.7,.68,.89,1)) @ Matrix.Translation((-103.36,-167.93,2.03)) @ shrub.matrix_world
# Across the east road, follow the existing distant street wall
frame(445,-156,3.8,-pi/2)
box(0,3,0,56,6,33,W)
for i in range(12):
 for j in range(7):
  panel((i-5.5)*4.55,-.02,4.12+j*4,4.54,3.99,'skyglass',glow=.015)
 box((i-5.5)*4.55,-.1,4,.19,.33,29,S)
 panes((i-5.5)*4.55,-.08,.18,4.5,3.24,3,'绿玻')
for j in range(8):box(0,-.15,4+j*4,55,.33,.17,W)
flush('东南门 · 对街裙房与窗带')
for i in range(6):
 q=b.data.objects['X5 · 东南门内行道树.001'].copy()
 root.objects.link(q);q.name='Dec · 对街法桐'
 q.location=(436+random.uniform(-1,1),-180+i*8.8+random.uniform(-1.6,1.6),3.81);q.scale*=random.uniform(.79,1.28);q.rotation_euler.z=i*1.41
frame(377,-156.54,3.93,pi/2)
for i in range(4):
 for t in (-1,1):
  rod((0,1.58+i*1.52,3.46),(t*2.4,1.58+i*1.52,2.89),.021,S)
  rod((t*2.4,1.58+i*1.52,3.24),(0,1.58+i*1.52,2.91),.021,S)
for sg in (-1,1):
 for j in range(3):
  x=sg*(.64+j*.97)
  box(x,2.135,1.094,.135,.053,.147,'靛')
  box(x,2.1,1.025,.19,.042,.018,'乳光')
flush('东南门 · 蓝篷斜撑与刷卡器')
# West quarter: bike parking by Pengkang and plane-tree avenues
for i in range(28):
 place(bike,-159.56+random.uniform(-.29,.32),-237+i*.75,3.97,random.uniform(-.44,.32))
for i in range(11):
 for t in (-1,1):
  q=b.data.objects['X5 · 东南门内行道树.001'].copy();root.objects.link(q)
  q.name='Dec · 彭康路树列';q.location=(-154+t*5.4,-259-i*9.6,3.91);q.rotation_euler.z=i*.9
frame(-154,-308,3.92)
M['asphalt']=b.data.materials['road']
box(0,0,-.19,9.32,111,.238,'asphalt')
for j in range(6):light(0,-45+18*j,8,12,870)
for t in (-1,1):
 for i in range(54):box(4.7*t,-53+i*2,0,.18,1.99,.13,P)
flush('彭康路 · 南段路缘')
# Lobby exhibits
frame()
for sg in (-1,1):
 box(sg*6.36,97.06,.22,2.42,.13,2.87,T)
 box(sg*6.36,97.15,.24,1.91,.07,2.49,'茶')
 for t in (-1,1):box(sg*6.36+t*.12,97.21,1.22,.037,.08,.38,S)
 box(sg*6.31,97.12,4.18,2.17,.05,2.72,T)
 panes(sg*6.31,97.24,5.97,2.12,.83,3,'低反玻璃',T)
for i in range(2):
 x=-7.7+i*.91
 box(x,98.19,.19,.84,.18,1.79,I)
 box(x,98.04,.19,.9,.73,.067,S)
 box(x,98.29,.49,.72,.035,1.3,'窗光')
for i in range(6):
 box((i-2.5)*1.09,98.41,.38,.29,.02,.69,'绿玻')
flush('北馆 · 侧廊木门、展板与通道挡片')
frame(377,-156.54,3.925,pi/2)
panel(0,10.22,2.99,5.84,.375,'valance',-1,glow=.31)
panel(0,6.06,2.01,.364,.655,'notice',-1,glow=.16)
rod((0,6,2.61),(0,6,3.47),.022,S)
for x in (-4.92,4.92):
 rod((x,13.2,.01),(x,13.2,5.1),.069,S)
 rod((x,13.2,5.1),(x*.8,13.2,5.46),.057,S)
 box(x*.8,13.2,5.39,.79,.25,.09,S)
for sg in (-1,1):
 for j in range(4):
  box(sg*4.16,12+j*1.67,.01,.075,.074,.91,S)
  if j:rod((sg*4.16,12+(j-1)*1.67,.88),(sg*4.16,12+j*1.67,.88),.026,'红棕木')
flush('东南门 · 檐口布边、灯杆与软栏')
frame(359,-156.54,3.92)
box(-4,0,-.09,21.1,7.86,.115,'asphalt')
for i in range(8):place(bike,349+1.3*i,-162.33,3.96,random.uniform(-1.56,-1.03))
flush('东南门 · 入口接驳')
# Back wall bays and stainless escalator aprons
frame(189,-207.7,3.96)
for j in range(3):
 for i in range(12):
  y=(i-5.5)*2.18
  box(-16,y,j*5.1, .24,2.17,4.61,'绿玻')
  box(-15.86,y,j*5.1+.37,.1,.067,3.93,S)
  for h in (1.12,3.21):box(-15.86,y,j*5.1+h,.1,2.17,.05,S)
for j in range(2):
 z=j*5.1
 for x in (-7.14,-9.82):
  mesh([pos(x,y,z+h+dz) for y,h,dz in [(3.65,0,-.84),(-3.65,5.1,-.84),(-3.65,5.1,.34),(3.65,0,.34)]],[(0,1,2,3)],'不锈钢包板')
  rod((x,3.65,z+.36),(x,-3.65,z+5.46),.056,S)
 for y in (-12.6,-8,-4.5,4.5,8,12.6):
  box(-6.138,y,z+4.14,.048,.042,1.31,S)
for x in (-7.72,7.72):
 for y in (-13.83,13.83):box(x,y,0,.63,.62,16.25,'象牙')
for j in range(2):
 for i in range(18):
  box((i-8.5)*1.19,-13.37,4.16+5.1*j,.022,.044,1.39,S)
flush('康桥苑 · 背廊、扶梯钢板与立柱',.003)
b.data.fonts.remove(font)

canteen_set={o.name for c in b.data.collections if '康桥苑' in c.name for o in c.objects}
# Limit edits to objects touched in this pass. Never change the global X5 shaders.
for o in list(s.objects):
 if o.type!='MESH':continue
 if not (o.name.startswith(('X5 · 西侧 · 原楼翼','X5 · 东侧凹廊','X5 · 西侧勒脚','Dec · ')) or o.name in canteen_set):continue
 for slot in o.material_slots:
  mat=slot.material
  if not mat:continue
  name=mat.name[5:]
  if name in ('旧瓷面','米黄外墙','西入口铝板','米白花岗岩挂板','浅驼小砖','旧白涂料','芝麻灰','暖白'):
   slot.link='OBJECT';slot.material=M['clean']
  elif name in ('花岗岩0','花岗岩1','花岗岩2','花岗岩3'):
   slot.link='OBJECT';slot.material=M['porcelain']
for name,m in M.items():
 if not m.name.startswith('Dec · '):continue
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.28 if name not in ('金','nickel') else .39

# Isolate local high contrast material variations. Keep contact under cornices.
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 if o.name.startswith('乔木'):
  x,y,z=(o.matrix_world@sum((V(p) for p in o.bound_box),V()))/8
  if (-394<x<-359 and 235<y<256) or (98<x<131 and 87<y<94):
   o.hide_viewport=o.hide_render=True
 if o.name.startswith('X5 · 教一楼开间'):
  for slot in o.material_slots:
   if slot.material and slot.material.name.endswith('芝麻灰'):
    slot.link='OBJECT';slot.material=M['mortar3']
 if o.name.startswith('X5 · ') and o.name in canteen_set:
  for slot in o.material_slots:
   if slot.material and slot.material.name.endswith('浅银字面'):slot.link='OBJECT';slot.material=M['nickel']
# Ivy rooted in the cladding joints. Aggregate leaf fans follow the hanging stems.
frame(118,86.98,-1,pi)
rng=random.Random(12)
for j in range(4):paint('ivy'+str(j),(.028+j*.013,.096+.044*j,.027+.006*j),.81)
for x in (-12.6,-10.5,-5.9,-3,1,6.08,10.5,11.6):
 for i in range(7):
  last=(x,-.54,17)
  length=rng.uniform(6,16)
  for k in range(int(length*9)):
   p=(x+.136*(i-3)+.39*sin(k*.051+i),-.63-.09*cos(k*.12+i),17-.111*k)
   rod(last,p,.011,'茶',5);last=p
   for sign in (-1,1):
    a,b1,c=p;w=rng.uniform(.065,.167)*sign
    mesh([pos(a+u*w,b1-v*abs(w),c+z*abs(w)) for u,v,z in ((0,0,0),(.31,.41,.44),(1,.41,-.33),(.6,.75,-.98),(.22,.18,-.67))],[(0,1,2),(0,2,3),(0,3,4)],'ivy'+str(rng.randrange(4)))
flush('教一北台 · 窗间藤蔓',0)
frame(111,90,-.98,pi)
for x in (-12,-9,-6,-3,0,3,6,9,12):
 for k in range(3):
  panes(x,2.49,1+3.77*k,2.38,2.64,3,'绿玻',S)
flush('教一北台 · 窗档与铝框',.004)
for x,y,z in [(-379,252,-3.65),(-367,253,-3.65),(-376,264,-3.75),(-368,266,-3.75),(-294,-478,3.91),(-275,-481,3.91),(130,91,-.91),(116,91,-.91)]:
 q=b.data.objects['X5 · 东南门内行道树.001'].copy();root.objects.link(q);q.name='Dec · 平台与石坊行道树';q.location=(x,y,z);q.rotation_euler.z=x*.58

b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(Path('archive/reviewed.blend').resolve()),compress=True)
