import bpy as b, numpy as np, hashlib, os, json,sys
from mathutils import Vector
s=b.context.scene
report={}
def digest(o):
 v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v)
 return hashlib.sha256(v.tobytes()+str(o.matrix_world).encode()).hexdigest()
report['protected']={o.name:digest(o) for o in s.objects if o.type=='MESH' and o.name.startswith(('01 ','02 ','03 ','04 ','05 ','06 ','07 ','08 ','09 ','13 ','30 ','31 ','32 ','33 ','34 ','35 ','37 ','38 ','42 ','43 '))}
report['images']=sorted(i.name for i in b.data.images if i.packed_file)
report['missing']=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(b.path.abspath(i.filepath))]
report['lighting']=[(o.name,o.data.energy,o.data.angle,list(o.rotation_euler)) for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN']+[s.world.mist_settings.start,s.world.mist_settings.depth,s.view_settings.exposure]
print('protected objects, packed textures, missing',len(report['protected']),len(report['images']),report['missing'])
assert not report['missing']
if '--base' in sys.argv:
 json.dump(report,open('gallery/review/baseline.json','w'));print('baseline written')
else:
 assert json.loads(json.dumps(report))==json.load(open('gallery/review/baseline.json'))
 objs=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('主楼','E0','饮水思源','sheng-xuanhuai','百年树人','文治路','41 '))]
 print('checked',len(objs))
 for o in objs:
  assert len(o.data.polygons) and all(o.data.materials)
  assert not o.data.validate(verbose=False),o.name
  print(o.name,len(o.data.polygons))
 for name in ['主楼A座','主楼B座','主楼C座','主楼D座','主楼E','文治路','饮水思源','sheng-xuanhuai','百年树人']:
  assert any(o.name.startswith(name) for o in objs)
 deps=b.context.evaluated_depsgraph_get()
 def ray(a,d,l):
  hit,v,n,i,obj,M=s.ray_cast(deps,Vector(a),Vector(d),distance=l)
  print(a,'hit',obj.name if hit else '-',round(v.z,3) if hit else '')
  return hit,round(v.z,3)
 for h in [4.8,6.4,7.6]:
  assert not ray((-22,-153.4,h),(1,0,0),44)[0]
 for y in [-123,-126,-132,-139,-153,-166,-190,-217]:
  ray((2.37,y,11),(0,0,-1),9)
 print('verified',len(s.objects),s.frame_end)

