import bpy as b,collections
from mathutils import Vector
s=b.context.scene
names=collections.Counter()
for o in s.objects:
 x,y,z=o.location
 if o.type!='MESH':continue
 if x or y:
  if 46<x<240 and -595<y<-330:names[o.name.split('.')[0]]+=1
  continue
 p=list(zip(*[o.matrix_world@Vector(a) for a in o.bound_box]))
 if min(p[1])<-333 and max(p[1])>-594 and max(p[0])>52 and min(p[0])<240 and not o.name.startswith(('西迁','思源','南门')):print(o.name,*(tuple(round(j,2) for j in (min(a),max(a))) for a in p))
print(names.most_common(12));print([m.name for m in b.data.meshes if 'Plane' in m.name][:15])

