from pathlib import Path
exec(Path('verify3.py').read_text(encoding='utf8'))
from math import *
for k in list(pickle.load(open('ring5.bin','rb')))+list(pickle.load(open('field4.bin','rb'))):
 o=s.objects[k];assert all(o.data.materials) and len(o.data.polygons)>0 and not o.data.validate(),k
deps=b.context.evaluated_depsgraph_get()
def hit(a,d=(0,0,-1),dist=8):
 ok,p,n,i,obj,m=s.ray_cast(deps,Vector(a),Vector(d),distance=dist)
 return (obj.name,round(p.z,3)) if ok else ('-',0)
errors=[]
for h in [9.55,10.96,11.58]:
 for x in [-1.5,0,1.5]:
  n,z=hit((x,-222,h),(0,-1,0),42)
  if z:errors.append(('E',x,z,n))
for h in [4.45,5.7,6.45]:
 for y in [-253.5,-254.45,-257.45]:
  n,z=hit((-22,y,h),(1,0,0),44)
  if z:errors.append(('pass',y,z,n))
def floor(x,y,h=9.36):
 n,z=hit((x,y,h+.095),dist=.18)
 if abs(z-h)>.055:errors.append(('deck',round(x,2),round(y,2),h,z,n))
for y in np.arange(-271,-216,.35):floor(0,y)
for t in [-1,1]:
 for a in np.linspace(.37,pi,155):floor(t*24*sin(a),-284.65+18.05*cos(a))
 for x in range(14):floor(t*x,-303.35)
 for j in range(36):
  y=-305.24-(j+.5)*.352-1.7*(j>=18);floor(t*13,y,9.36-5.41*(j+1)/36)
 for j in range(9):floor(t*13,-311.64-j*.18,6.655)
for y in [-280,-285,-290,-295,-310]:
 n,z=hit((0,y,12),dist=11);print(y,n,z)
 if not 3.9<z<4.1:errors.append(('opening',y,n,z))
print(len(errors),errors[:15])
assert not errors
print('LEVELS OK')

