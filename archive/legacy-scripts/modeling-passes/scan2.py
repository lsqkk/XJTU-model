import bpy as b
from mathutils import Vector
for o in b.context.scene.objects:
 if not o.name.startswith(('14 ','40 ','17 校园建筑 / 主楼','27 ','29 ','41 ','10 ','28 ')):continue
 print(o.name,[tuple(round(j,2) for j in o.bound_box[k]) for k in [0,6]],len(o.data.vertices))
print('camera',b.context.scene.camera.name)

