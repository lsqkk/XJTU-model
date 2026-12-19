"""Validate the December pass after reopening in Blender."""
import bpy as b, json
from mathutils import Vector
from pathlib import Path
s=b.context.scene
survey='Survey · 四处复测' in b.data.collections
s.view_layers[0].update()
ob=[o for o in s.objects if o.name.startswith('Dec · ') and not o.hide_render]
im=[i for i in b.data.images if i.source=='FILE' and i.users]
assert not b.data.libraries and all(i.packed_file for i in im)
assert len([o for o in s.objects if o.type=='CAMERA' and o.name.startswith('X5 · ') and not o.hide_render])==39
assert (s.frame_start,s.frame_end)==(1,432)
assert not [o.name for o in ob if o.type=='MESH' and not o.data.polygons]
for k in ('南','北'):
 for j in range(1,4):
  assert any(str(j)+'F'+k+' · 连体桌凳' in o.name for o in ob)
# Straight line segments along the delivery route, plus cross aisles in each dining room.
rays=[]
for h in (.32,1.09,1.68):
 for t in (-.26,0,.26):
  for a,d in [((381,-161.34+t),(375.99,-161.34+t)),((375.99+t,-161.34),(375.99+t,-163.16)),((375.99,-163.16+t),(366.34,-163.16+t)),((366.1,-159.87+t),(373,-159.87+t))]:
   rays.append((Vector((*a,h+3.96)),Vector((*d,h+3.96))))
for j in range(3):
 for t in (-1,1):
  rays.append((Vector((172,-207.7+t*26.28,5.1+j*5.1)),Vector((206,-207.7+t*26.28,5.1+j*5.1))))
hits=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or '师生' in o.name:continue
 p=[o.matrix_world@Vector(c) for c in o.bound_box]
 lo=[min(t[i] for t in p) for i in range(3)]
 hi=[max(t[i] for t in p) for i in range(3)]
 for j,(a,d) in enumerate(rays):
  if any(max(a[i],d[i])<lo[i] or min(a[i],d[i])>hi[i] for i in range(3)):continue
  inv=o.matrix_world.inverted_safe()
  v=inv@d-inv@a
  ok,point,_,_=o.ray_cast(inv@a,v.normalized(),distance=v.length)
  if ok:hits.append((j,o.name,[round(t,2) for t in o.matrix_world@point]))
report=dict(objects=len(ob),packed=len(im),cameras=sum(o.type=='CAMERA' for o in s.objects),active=s.camera.name,frames=[s.frame_start,s.frame_end],libraries=len(b.data.libraries),samples=len(rays),hits=hits)


from mathutils.bvhtree import BVHTree
dg=b.context.evaluated_depsgraph_get()
def surface(ob):
 points=[];polys=[]
 for obj in ob:
  e=obj.evaluated_get(dg)
  if e.type!='MESH':continue
  n=len(points);points.extend(e.matrix_world@v.co for v in e.data.vertices)
  polys.extend([n+i for i in f.vertices] for f in e.data.polygons)
 return BVHTree.FromPolygons(points,polys),points
a,pa=surface([o for o in ob if '梯段' in o.name or '扶梯钢板' in o.name or '扶梯平台' in o.name])
k,pk=surface([o for o in ob if '餐档实体' in o.name or o.name.startswith(('Dec · cooler','Dec · counter','Dec · 中庭吊灯'))])
report['atrium_kiosk_intersections']=len(a.overlap(k))
report['pavers']={}
for o in ob:
 if '错缝步道' not in o.name:continue
 top=[]
 for i in range(0,len(o.data.vertices),8):
  v=o.data.vertices
  if max((v[i+1].co-v[i].co).length,(v[i+3].co-v[i].co).length)<.25:top.append(i)
 report['pavers'][o.name]=len(top)
facade=b.data.collections['December · 东门实拍复校']
front=[o for o in facade.objects if not o.hide_render]
assert all(any(o.name.startswith('Dec · 门楣 '+k) for o in front) for k in '梧桐苑PARASOLGARDEN')
assert sum(o.name.startswith('Dec · 餐厅灯箱') for o in front)==2
report['wutong_visible_objects']=len(front)
report['wutong_landing_checks']={}
# Sample the top of each tread in the middle of its run in coordinates local to the entrance.
stair=next(o for o in front if '独立扶梯' in o.name)
for label,x,y,step,n in [('stairs',11.92,-10.41,.272,29),('escalator',9.02,-9.89,.272,27)]:
 z=[]
 for j in range(n):
  a=Vector((-177.6-y-j*step,-218+x,12))
  if survey:a.x=-176.2+(a.x+176.2)*.832
  ok,p,_,_=stair.ray_cast(stair.matrix_world.inverted()@a,Vector((0,0,-1)))
  assert ok
  z.append((stair.matrix_world@p).z)
 assert all(.14<b-a<.18 for a,b in zip(z,z[1:]))
 report['wutong_landing_checks'][label]=[len(z),round(z[-1]-3.95,3)]
assert abs(z[-1]-3.95-4.5)<.015
report['escalator_rise_run_m']=[5.1,7.3]
report['escalator_angle_deg']=round(__import__('math').degrees(__import__('math').atan2(5.1,7.3)),2)
path=Path('engineering/verification/december.json')
if survey:
 import hashlib
 path=path.with_name('survey.json')
 report['file']=Path(b.data.filepath).name
 report['sha256']=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest().upper()
 objs=[o for o in b.data.collections['Survey · 四处复测'].objects if not o.hide_render]
 report['survey_objects']=len(objs)
 assert all(len(o.data.polygons)>0 for o in objs if o.type=='MESH')
 assert all(any(k in o.name for o in objs) for k in ('弧楼','南窗','侧廊门墙','东入口折角'))
 assert not any(o for o in s.objects if o.name.startswith('Dec · 东南门 · 北楼弧窗') and not o.hide_render)
 assert not any(o for o in s.objects if o.name.startswith('X5 · ') and not o.hide_render and o.type=='MESH' and not o.data.polygons)
 assert report['cameras']==109 and report['active']=='X5 · YifuAir'
print(report)
path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert not hits and not report['atrium_kiosk_intersections']
