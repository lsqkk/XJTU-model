import bpy as b,sys,numpy as np
from pathlib import Path
b.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()))
s=b.context.scene
with open('x5/inv','w',encoding='utf8') as f:
 for o in s.objects:
  if o.type!='MESH' or o.hide_render:continue
  a=np.array([tuple(o.matrix_world@__import__('mathutils').Vector(p)) for p in o.bound_box]);x,y,z=a.mean(0)
  if (o.name.startswith(('X3','X4','文治','10 ','南门','北门','H2','PR')) or x>295 or (abs(x)<85 and -160<y<-69) or '康桥' in o.name or '理学院' in o.name) and not o.name.startswith(('乔木','师生','树','灌木')):
   print(o.name,*np.round(a.min(0),2),'/',*np.round(a.max(0),2),len(o.data.vertices),file=f)
print(b.app.version,s.cycles.device)
