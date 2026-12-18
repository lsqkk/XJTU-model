def library(path):
 with b.data.libraries.load(os.path.abspath(path),link=False) as (src,dst):dst.meshes=list(src.meshes)
 return {m.name:m for m in dst.meshes}
tm=library('assets/trees/trees.blend')|library('assets/trees/extra.blend')
tm.update(library('assets/trees/willow.blend'))
print('TREES',list(tm),flush=True)
S.cycles.transparent_max_bounces=48
for m in set(m for me in tm.values() for m in me.materials):
 if not m or not m.use_nodes:continue
 nt=m.node_tree
 for p in list(nt.nodes):
  if p.type!='BSDF_PRINCIPLED' or not p.inputs['Alpha'].is_linked:continue
  socket(p,'Alpha',mathop(p.inputs['Alpha'].links[0].from_socket,'GREATER_THAN',.37,15,-690))
  if p.inputs[0].is_linked:
   oldcol=p.inputs[0].links[0].from_socket
   tint=blend(oldcol,(1.41,1.32,1.42,1),1.,'MULTIPLY',-120,960)
   socket(p,0,tint)
   socket(p,'Emission Color',tint);socket(p,'Emission Strength',.18)

random.seed(1906);U=random.uniform;C=random.choice
shrubs=[m for n,m in tm.items() if n.startswith('Shrub')]
for col in list(b.data.collections):
 if col.name not in ['馆前园林','梧桐与林荫道','外围植被']:continue
 for o in list(col.objects):
  x,y,z=o.location;h=o.scale.z
  near=math.hypot(x,y)<99 or math.hypot(x,y-426)<70
  if 155<y<237 and 18<abs(x)<30:
   o.data=tm['Willow'];o.scale=(h*.76,h*.76,h)
  elif h<4.5 and shrubs and near:
   o.data=C(shrubs);o.scale*=1.24
  elif near:
   if y<150:o.scale*=1.22
   if y>395 and abs(x)<14:o.location.x*=1.42
   o.data=tm[C(['Plane0','Plane1','Chestnut'] if y>370 else ['Beech','Chestnut','Alder','Plane0','Chestnut'])]
  elif h>9 and abs(x)<218 and -160<y<475 and random.random()<.55:o.data=tm['Plane2']
def obj(name,me,x,y,z,a,k=1):
 ob=link(b.data.objects.new(name,me));ob.location=(x,y,z);ob.rotation_euler.z=a;ob.scale=(k,)*3;return ob
for s in [-1,1]:
 for i in range(6):
  x=(12+i*1.8)*s;y=U(-44,-40.1)
  obj('门前杨树',tm['Poplar'],x,y,-y/80,U(0,6),U(7.1,12.3))
 for i in range(9):
  x=s*(13+i*2);y=U(436.5,437.5)
  obj('北门黄杨',C(shrubs),x,y,-5.45,U(0,6),U(.75,1.55))
 for j in range(3):
  x=s*U(25,32);y=U(437,439);obj('门侧梧桐',tm['Plane0'],x,y,-5.43,U(0,6),U(10,14))
people=list(library('assets/people/people.blend').values())
def person(x,y,z):
 ob=obj('师生',C(people),x,y,z,C([0,math.pi])+U(-.71,.71),U(.93,1.06))
for j in range(26):
 x=U(-9.8,9.8);y=U(432,446);person(x,y,-5.31)
for j in range(23):
 y=U(392,419);person(U(-8,8),y,-y/80+.1)
for j in range(60):
 x=U(-30,30);y=U(-119,-81);person(x,y,2.96+(-75-y)*.016)
for j in range(8):person(U(-6,6),U(-41,-39),4.51)
for j in range(9):
 a=U(0,6.28);person(6*math.cos(a),-50.39+5.32*math.sin(a),4.49)
for j in range(12):person(U(-8,8),U(102.9,105.7),.15)
for j in range(16):person(U(-9,9),U(111,119),-1.38)

# evergreen planting and secondary crowns under the shade trees
for s in [-1,1]:
 for j in range(51):
  x=s*U(13,30.2);y=min(438.6,432+(.57*(abs(x)-12)))+U(.29,1.68)
  h=U(1.16,2.61);ob=obj('北门绿篱',protos['tree40'],x,y,-5.54,U(0,6),h);ob.scale=(h*1.36,h*1.36,h)
 for j in range(0):
  obj('北门行道树',tm['Plane0'],s*(23+j*5.4),439.3,-5.41,U(0,6),U(11.1,15))
 for j in range(6):person(s*U(11,14),U(439,445),-5.31)
 for j in range(56):
  x=s*U(8,34);y=U(-52,-43);h=U(2.1,4.25)
  obj('馆前绿篱',protos[C(['tree00','tree40','tree10'])],x,y,-y/80,U(0,6),h)
 for j in range(18):
  x=s*U(38,55);y=U(-13,3);h=U(3.2,9.3)
  obj('馆前园林',tm[C(['Beech','Alder'])],x,y,-y/80,U(0,6),h)
for o in b.data.collections['馆前园林'].objects:
 x,y,z=o.location
 if abs(x)<13 and -57<y<-39:o.scale*=.68
 if abs(x)<14 and 398<y<425:o.scale*=.85

