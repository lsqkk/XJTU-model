import bpy as b,hashlib,json,numpy as np
from pathlib import Path
d=Path('archive/historical-projects')
def digest(me):
 a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a)
 f=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',f)
 return hashlib.sha256(a.tobytes()+f.tobytes()).hexdigest()
def read(fn):
 b.ops.wm.open_mainfile(filepath=str((d/fn).resolve()),load_ui=False)
 s=b.context.scene
 geo={m.name:digest(m) for m in b.data.meshes}
 cameras={o.name:[list(o.location),list(o.rotation_euler),o.data.lens] for o in s.objects if o.type=='CAMERA' and o.name.startswith('PR')}
 images=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file]
 print(fn,len(geo),len(cameras),images)
 return geo,cameras,images
a,c,_=read('xingqing-campus_pr-before.blend')
z,v,i=read('xingqing-campus_pr-after.blend')
dif=[n for n in a if z.get(n)!=a[n]]
info={'changed_original_meshes':dif,'identical_cameras':v==c,'cameras':v,'unpacked':i,'PR collections':{g.name:len(g.objects) for g in b.data.collections if g.name.startswith('PR')}}
Path('engineering/verification/photo-pass.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
assert not dif and v==c and not i
