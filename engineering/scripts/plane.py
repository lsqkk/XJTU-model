# Pollarded London planes in the north entrance avenue
import numpy as np
from math import sin,cos,pi
def leaves(name,col):
 mat=b.data.materials.new(name);mat.use_nodes=True
 rgb=tuple((u/255)**2.2 for u in bytes.fromhex(col))+(1,)
 p=mat.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=rgb
 mat.diffuse_color=rgb;p.inputs['Roughness'].default_value=.7
 p.inputs['Emission Color'].default_value=rgb;p.inputs['Emission Strength'].default_value=.18
 return mat
bark=leaves('斑驳梧桐皮','c3b298')
nt=bark.node_tree;p=nt.nodes.get('Principled BSDF')
n=node('TexNoise',-670,40);socket(n,0,node('NewGeometry',-940,0).outputs['Position']);socket(n,'Scale',4)
rr=node('ValToRGB',-410,110);socket(rr,0,n.outputs[0]);rr.color_ramp.elements[0].position=.425;rr.color_ramp.elements[1].position=.59;rr.color_ramp.elements[0].color=(.088,.068,.048,1);rr.color_ramp.elements[1].color=(.63,.58,.48,1);socket(p,0,rr.outputs[0])
def plane(seed):
 rng=np.random.default_rng(seed)
 P=[];F=[];K=[];twig=[]
 def branch(a,c,d,r):
  axis=c-a;axis/=axis.length
  side=axis.cross(Vector((1,0,0))).normalized();up=axis.cross(side)
  idx=len(P);N=7
  for u,h in [(a,d),(c,r)]:
   for j in range(N):
    t=j*2*pi/N;P.append(tuple(u+h*(cos(t)*side+sin(t)*up)))
  for j in range(N):
   k=(j+1)%N;F.append((idx+j,idx+k,idx+N+k,idx+N+j));K.append(0)
 def grow(x,y,z):return Vector((x,y,z))
 a=grow(0,0,-.28);c=grow(.09,.08,1.28);peak=grow(-.14,.05,3.2)
 branch(a,c,.48,.34);branch(c,peak,.36,.32)
 for j in range(6):
  t=2*pi*j/6+U(-.33,.33);s=U(.71,1.4)
  B=peak+grow(s*cos(t),s*sin(t),U(.66,1.34))
  branch(peak,B,.24,.172)
  D=B+grow(cos(t)*1.34,sin(t)*1.34,U(1.7,2.8));branch(B,D,.182,.14)
  for k in range(4):
   u=t+(k-1.5)*.63+U(-.24,.24);v=U(.44,2.72)
   E=D+grow(cos(u)*v,sin(u)*v,U(1.2,3.9));branch(D,E,.094,.063)
   for l in range(4):
    r=u+U(-2.72,2.72);w=U(.81,1.94)
    G=E+grow(cos(r)*w,sin(r)*w,U(.54,2.93));branch(E,G,.045,.026)
    for i in range(5):
     q=U(0,6.28);w=U(.3,1.7);H=G+grow(w*cos(q),w*sin(q),U(-.56,1.63))
     branch(G,H,.022,.005)
     twig.append(tuple(H))
 count=86
 pts=np.repeat(twig,count,axis=0)+rng.normal(0,.49,(len(twig)*count,3))
 L=len(pts);u=rng.uniform(0,6.28,L);size=rng.uniform(.065,.145,L)
 d=np.stack((np.cos(u)*size,np.sin(u)*size,rng.uniform(-.1,.1,L)),1)
 e=np.stack((-.8*np.sin(u)*size,.8*np.cos(u)*size,rng.uniform(-.1,.1,L)),1)
 off=len(P);P.extend(np.stack([pts+d,pts+e,pts-d,pts-e],1).reshape(-1,3).tolist())
 F.extend((np.arange(L*4).reshape(-1,4)+off).tolist())
 K.extend(rng.integers(1,7,L).tolist())
 me=b.data.meshes.new('梧桐 · 北门 '+str(seed));me.from_pydata(P,[],F);me.materials.append(bark)
 for h in [['af6635','b5713b','7d4b2f','db974e','c88a52','ddae63'],['a7943a','c6973d','cc7833','885034','b85729','d3ae57'],['bc6d3d','91552f','9c6638','b27a50','dd9a79','a28843']][seed]:
  me.materials.append(leaves('晚秋 · '+h,h))
 me.polygons.foreach_set('material_index',K);me.update();return me
planes=[plane(i) for i in range(3)]
for s in [-1,1]:
 for y in [373,384,395,406,418]:
  for x in [9.7,23,36,51]:
   obj('北门 · 悬铃木',C(planes),s*(x+U(-1.15,1.15)),y+U(-1,1),-y/80,U(0,6),U(.94,1.29))
 for x in [20,31,43,55]:
  obj('北门 · 悬铃木',C(planes),s*x,439,-5.36,U(0,6),U(.87,1.19))

