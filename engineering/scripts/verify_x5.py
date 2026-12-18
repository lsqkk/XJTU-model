import bpy as b, json,math
from pathlib import Path
s=b.context.scene
a=[o for o in s.objects if o.name.startswith('X5 · ') and not o.hide_render]
c=[o for o in a if o.type=='CAMERA']
images=[i for i in b.data.images if i.source=='FILE' and i.users>0]
r={'version':b.app.version_string,'name':Path(b.data.filepath).name,'size':Path(b.data.filepath).stat().st_size,'camera':s.camera.name,'frames':[s.frame_start,s.frame_end],'X5_objects':len(a),'X5_mesh_vertices':sum(len(o.data.vertices) for o in a if o.type=='MESH'),'packed':sum(bool(i.packed_file) for i in images),'unpacked':[i.name for i in images if not i.packed_file],'collections':[k.name for k in b.data.collections if k.name.startswith('X5')],'shots':{o.name[5:]:[list(o.location),o.data.lens,o['ratio']] for o in c},'empty':[o.name for o in a if o.type=='MESH' and not o.data.polygons]}
print(r['camera'],len(c),r['packed'],r['unpacked'],r['empty'])
Path('engineering/verification/x5.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
assert len(c)==39 and not r['unpacked'] and not r['empty'] and s.frame_end==432


