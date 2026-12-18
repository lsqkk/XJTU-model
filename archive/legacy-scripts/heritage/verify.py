import bpy as b,hashlib,json,numpy as np,sys
from pathlib import Path
def read(path):
 b.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False)
 scene=b.context.scene
 geo={}
 for m in b.data.meshes:
  a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a)
  f=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',f)
  geo[m.name]=hashlib.sha256(a.tobytes()+f.tobytes()).hexdigest()
 return geo,{o.name:[list(o.location),list(o.rotation_euler),o.data.lens] for o in scene.objects if o.type=='CAMERA'}
path=Path(sys.argv[-1])
a,c=read(Path('archive/historical-projects/xingqing-campus_pr-after.blend'));z,v=read(path)
info=dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),original_meshes_changed=[n for n in a if z.get(n)!=a[n]],original_cameras_changed=[k for k in c if v.get(k)!=c[k]],unpacked=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file],review={k:t for k,t in v.items() if k.startswith('H2')},sfm=sum(k.startswith('SfM') for k in v),active=b.context.scene.camera.name)
print(info)
Path('engineering/verification/heritage.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
assert not any([info['original_meshes_changed'],info['original_cameras_changed'],info['unpacked']]) and len(info['review'])==7 and info['sfm']==18
