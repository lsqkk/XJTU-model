# Parking surface and narrow, localized wheel paths along actual strip axes.
from math import sin,cos,pi
parking=next(o for o in s.objects if o.name.startswith('11 车道'))
slot=next(i for i in parking.material_slots if i.name=='road')
mat=slot.material.copy();slot.material=mat;mat.name='PR · 院前停车坪'
key=mat.name;idx=-1;nt=mat.node_tree;p=nt.nodes.get('Principled BSDF')
pos=node('NewGeometry').outputs['Position']
co=scale(pos,(.18,)*3)
diff=tex('assets_surfaces/materials/concrete_tiles_02/concrete_tiles_02_diff_1k.jpg',co)
X,Y,Z=node('SeparateXYZ',Vector=pos).outputs
dist=mathop(mathop(mathop(X,'ABSOLUTE',0),'SUBTRACT',Y),'SUBTRACT',92)
tracks=mathop(mathop(dist,'ABSOLUTE',0),'SUBTRACT',1.1)
wear=ramp(mathop(tracks,'ABSOLUTE',0),.74,1.,.1,.72)
base=mul(mix(original(p.inputs[0]),diff,.72),(1.32,1.19,1.09,1))
link(p.inputs[0],mul(mul(base,wear),ao(1.4,.65)))
# Standalone detail meshes. Retain all original geometry.
fac=layer('屋面排水和机组');cars=layer('车位与修补');plants=layer('绿化过渡')
def start():
 global V,F,M
 V=[];F=[];M=[]
def box(x,y,z,w,d,h,m,a=0,grade=False):
 i=len(V)
 for H in (0,h):
  for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   X=x+(u*w*cos(a)-v*d*sin(a))*.5;Y=y+(u*w*sin(a)+v*d*cos(a))*.5
   V.append((X,Y,z+H-(Y/80 if grade else 0)))
 for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  F.append([i+j for j in face]);M.append(m)
def finish(name,group):
 mesh=b.data.meshes.new(name);mesh.from_pydata(V,[],F)
 mats=sorted(set(M))
 for m in mats:mesh.materials.append(b.data.materials[m])
 for face,m in zip(mesh.polygons,M):face.material_index=mats.index(m)
 o=b.data.objects.new(name,mesh);group.objects.link(o)
start()
for sign in (-1,1):
 for i in (2,3):
  x=sign*(11.75+6.4*i+2.9);y=-7-5.6*i;h=(12-3*i)*3.72
  box(x-sign*.95,y+4,h+.08,.16,5.85,.19,'metal')
  for j in range(4):
   Y=y+2+j*1.3
   box(x-sign*.78,Y,h+.18,.47,.069,.09,'metal')
   for k in range(8):box(x,Y-.59,h+.22+k*.094,1.26,.039,.042,'grey')
   for t in (-1,1):box(x+t*.59,Y,h+.075,.13,1.2,.09,'ink')
  # scupper and wall clips by the end of the open terrace
  x=sign*(11.75+6.4*i+5.15)
  box(x,y-.11,.36,.13,.15,h-.2,'grey')
  for k in range(1,int(h/3)+1):box(x,y-.11,k*3,.17,.18,.044,'metal')
  box(x,y-.09,h+.11,.24,.39,.2,'metal')
finish('PR · 设备格栅、支座、管槽及落水管',fac)
start()
for poly in parking.data.polygons:
 if poly.normal.z<.92 or not 2.95<poly.area<3.3:continue
 x,y,z=poly.center
 if z<1.4:continue
 a=pi/4 if x<0 else pi/2
 # thin trim, rear lamps, centre pillars, painted hood and rear deck
 color=R.choice(['white','white','silver','silver','ink','grey','blue'])
 def part(u,v,z,w,d,h,m):box(x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),z,w,d,h,m,a,True)
 part(0,0,1.81,1.32,2.4,.018,color)
 for sign in (-1,1):
  part(0,sign*1.97,1.083,1.81,.51,.023,color)
  part(sign*.89,.22,1.08,.046,.105,.39,'ink')
  part(sign*.97,.86,1.19,.19,.15,.105,color)
  for q in (-1,1):part(.63*q,sign*2.216,.78,.37,.054,.146,'red' if sign<0 else 'white')
for x,y,w,d,a in [(-50,-42,1.7,3,.785),(60,-15,2.6,1,0),(-39,-52,1.1,1.6,.785)]:
 box(x,y,.131,w,d,.007,'grey',a,True)
finish('PR · 驻车细部与局部补路',cars)
# Vary original bicycle frame paint only, never the tyres.
bike=next(o for o in s.objects if o.name.startswith('38 校门'))
for slot in bike.material_slots:
 if slot.name not in ['cyan','paint','blue']:continue
 m=slot.material.copy();m.name='PR · 车架 '+slot.name;slot.material=m
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF');idx=-1;key=m.name
 link(p.inputs[0],mul(original(p.inputs[0]),ramp(node('NewGeometry').outputs['Random Per Island'],.48,1.16,0,1)))
# Mixed understory on the library side of the parking lanes.
for sign in (-1,1):
 for j in range(32):
  x=sign*(32+j*.65);y=-49+j*.65
  if j>14:x=sign*(41+.28*(j-14));y=-40+(j-14)*1.22
  x+=R.uniform(-.68,.68);y+=R.uniform(-.68,.68)
  o=b.data.objects.new('PR · 林下',b.data.meshes[R.choice(['Shruba','Shrubb','Shrubc','Shrubd'])])
  plants.objects.link(o);o.location=(x,y,-y/80-.085);o.rotation_euler.z=R.random()*6.28
  h=R.uniform(.67,1.54);o.scale=(h*1.19,h,h*.81)

