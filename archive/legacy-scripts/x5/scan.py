import bpy as b,numpy as np
from mathutils import Vector
for o in b.context.scene.objects:
 if o.type!='MESH' or o.hide_render:continue
 a=np.array([(o.matrix_world@Vector(u))[:] for u in o.bound_box])
 x,y,z=a.min(0);X,Y,Z=a.max(0)
 if X<160 or x>218 or y>-164 or Y<-252 or Z<21:continue
 p=o.matrix_world.inverted();h=0
 for v in o.data.vertices:
  x,y,z=o.matrix_world@v.co
  if 159<x<219 and -252<y<-164 and z>21:h+=1
 if h:print(o.name,h,a.min(0).round(1),a.max(0).round(1))
