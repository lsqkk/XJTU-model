import bpy as b,os,hashlib,numpy as np
from pathlib import Path
s=b.context.scene
previous=Path(b.data.filepath).parent/'xingqing-campus_before-statue.blend'
if not previous.exists():previous=previous.parent/'archive'/'historical-projects'/previous.name
def digest(o):
 a=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',a)
 return hashlib.sha256(a.tobytes()+str(o.matrix_world).encode()).hexdigest()
names=[o.name for o in s.objects if o.type=='MESH' and (o.name.startswith(('盛宣怀 · 黑石','盛宣怀 · 林下','主E环廊','东南足球场','主楼','E0','西迁博物馆','文治路','饮水思源','百年树人','南门 · ','思源学生活动中心','01 ','02 ','03 ','04 ','05 ','06 ','07 ','08 ','09 ','31 ')))]
packed=[i.name for i in b.data.images if i.packed_file]
unresolved=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(b.path.abspath(i.filepath))]
print('packed',len(packed),'missing',unresolved,'frames',s.frame_end)
assert len(packed)==84 and not unresolved and s.frame_end==432
parts=[o for o in s.objects if o.name.startswith('盛宣怀 · ') and not o.name in names]
for o in parts:
 assert o.data.polygons and all(o.data.materials) and not o.data.validate(),o.name
 print(o.name,len(o.data.polygons))
assert len(parts)==5
with b.data.libraries.load(str(previous)) as (a,d):
 d.objects=list(names)
for k,o in zip(names,d.objects):assert digest(o)==digest(s.objects[k]),k
print('preserved meshes',len(names),'OK')
