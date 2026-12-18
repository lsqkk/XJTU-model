import bpy as b
from mathutils import Vector
s=b.context.scene
for o in s.objects:
 if o.type!='MESH' or o.name.startswith(('乔木','师生')):continue
 p=list(zip(*[o.matrix_world@Vector(a) for a in o.bound_box]))
 if min(p[1])<-405 and max(p[1])>-600 and max(p[0])>60 and min(p[0])<100:print(o.name,*(tuple(round(j,2) for j in (min(a),max(a))) for a in p))
print([m.name for m in b.data.materials if len(m.name)<13])
print([a.name for a in s.node_tree.nodes])

