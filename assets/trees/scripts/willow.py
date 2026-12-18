import bpy as b
from mathutils import Vector,Matrix
from math import *
import random, pathlib
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
random.seed(343)
u=random.uniform
V=[];F=[];M=[]
def face(v,m):
 F.append(v);M.append(m)
def branch(pts,radii,n=5):
 N=len(V)
 orig=Vector((0,1,0))
 for k,(p,r) in enumerate(zip(pts,radii)):
  d=(pts[min(len(pts)-1,k+1)]-pts[max(k-1,0)]).normalized()
  left=d.cross(orig).normalized()
  orig=left.cross(d).normalized()
  for j in range(n):
   a=j*tau/n
   V.append(p+r*(left*cos(a)-orig*sin(a)))
  if k:
   q=N+(k-1)*n
   for j in range(n):
    t=(j+1)%n
    face((q+j,q+t,q+t+n,q+j+n),0)
def v(a,r,h):return Vector((r*cos(a),r*sin(a),h))
def shoot(p,a,l):
 # long flexible downhanging stems, tapered, with alternate lanceolate leaf blades
 ph=u(-pi,pi)
 def point(t):return p+v(a,.34*(1-exp(-6*t)),.23*sin(pi*t)-l*t)+v(ph+2.4*t,.12*t,.07*sin(6*t))
 branch([point(k/7) for k in range(8)],[.014-.00175*k for k in range(8)],3)
 band=random.randint(1,3)
 for k in range(int(l*14)):
  t=k/(l*14)
  pt=point(t);b=2.39996*k+ph
  length=u(.16,.31)
  d=v(b,length*(1.21-t*.64),-length*(.44+t*.52));w=v(b+pi/2,u(.027,.054),u(-.018,.018))
  mid=pt+d*.41+Vector((0,0,.035));N=len(V)
  V.extend([pt,mid+w,pt+d,mid-w])
  face((N,N+1,N+2,N+3),random.choice([band,band,band,random.randint(1,4)]))
branch([v(0,0,-.18),v(.4,.15,.5),v(.6,.21,1.9),v(1.3,.31,3.4),v(1.7,.43,4.3),v(2,.5,6.4)],[.51,.367,.31,.255,.22,.134],12)
for i in range(12):
 a=i*2.39996
 p=v(1.3,.32,3.24+u(-.15,.58));q=v(a,u(.74,1.5),u(4.3,6.1))
 end=v(a,u(2.1,3.65),u(6.7,8.2));mid=q.lerp(end,.56)+v(a+.9,.34,.48)
 branch([p,q,mid,end],[.161,.112,.062,.035],7)
 for j in range(5):
  axis=a+u(-.8,.8)
  f=u(.25,1.)
  root=mid.lerp(end,f)
  top=v(axis,u(3.5,5.46),u(7.1,9.25))
  if j==0:top=v(axis,u(.7,2.7),u(9.4,10.45))
  ctr=root.lerp(top,.56)+v(axis+.64,.19,.31)
  branch([root,ctr,top],[.046,.028,.014],5)
  for k in range(7):
   p2=ctr.lerp(top,k/6)
   tip=p2+v(axis+u(-1.99,1.99),u(.2,.76),u(-.36,.19))
   branch([p2,tip],[.021,.011],3)
   h=u(1.4,4.1) if j==0 else u(2.5,6.3)
   shoot(tip,axis,h)
   if k%2==0:shoot(p2,axis+u(-1,1),u(.56,1.2)*h)
me=b.data.meshes.new('Willow')
me.from_pydata(V,[],F)
for i,color in enumerate([(.125,.077,.044),(.11,.165,.026),(.21,.31,.036),(.26,.345,.061),(.14,.241,.064)]):
 m=b.data.materials.new('WillowBark' if i==0 else 'WillowLeaf'+str(i))
 m.use_nodes=True;m.diffuse_color=(*color,1)
 nt=m.node_tree
 p=nt.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Roughness'].default_value=.74
 if i:
  t=nt.nodes.new('ShaderNodeBsdfTranslucent');t.location=(0,-400)
  t.inputs[0].default_value=(*[c*1.5 for c in color],1)
  mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(300,0)
  mix.inputs[0].default_value=.28
  nt.links.new(p.outputs[0],mix.inputs[1]);nt.links.new(t.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
 else:
  t=nt.nodes.new('ShaderNodeTexNoise');t.location=(-640,100);t.inputs['Scale'].default_value=86
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-340,100);bump.inputs['Strength'].default_value=.57;bump.inputs['Distance'].default_value=.0007
  nt.links.new(t.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],p.inputs['Normal'])
 me.materials.append(m)
me.polygons.foreach_set('material_index',M)
lo=min(p.z for p in V);hi=max(p.z for p in V)
me.transform(Matrix.Scale(1/(hi-lo),4) @ Matrix.Translation((0,0,-lo)))
me.update()
o=b.data.objects.new('Willow',me)
b.context.scene.collection.objects.link(o)
print('triangles',len(me.loop_triangles))
b.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(__file__).resolve().parents[1]/'willow.blend'),compress=True)

