from pathlib import Path
exec(Path('verify3.py').read_text(encoding='utf8'))
new=list(pickle.load(open('field4.bin','rb')))
for k in new:
 o=s.objects[k]
 assert len(o.data.polygons)>0 and all(o.data.materials) and not o.data.validate(verbose=False),k
print('new objects',len(new))
def track(me):return sorted(tuple(v.co) for v in me.vertices if v.co.x>0 and v.co.y>-300)
me=next(o.data for o in s.objects if o.name.startswith('15 '))
assert not any(v.co.x>0 and v.co.y<-300 for v in me.vertices)
with b.data.libraries.load(str(Path('archive/historical-projects/xingqing-campus_before-football-field.blend').resolve())) as (a,d):
 d.objects=[k for k in a.objects if k.startswith('15 ')]
oldmesh=d.objects[0].data
print('track',len(track(me)),len(track(oldmesh)))
assert track(me)==track(oldmesh) and len(track(me))>100
assert not any(o.name.startswith(('乔木','场边乔木','庭树')) and 88<o.location.x<183 and -472<o.location.y<-358 for o in s.objects)
dg=b.context.evaluated_depsgraph_get()
for x in range(95,181,5):
 for y in range(-468,-360,5):
  hit,v,n,i,obj,M=s.ray_cast(dg,Vector((x,y,4.2)),Vector((0,0,-1)),distance=.18)
  assert hit and obj.name.startswith(('东南足球场','师生')),(x,y,obj)
print("checked pitch, old track, trees, 396 ground samples OK")
with b.data.libraries.load(str(Path('archive/historical-projects/xingqing-campus_before-football-field.blend').resolve())) as (a,d):
 names=[k for k in a.objects if k.startswith(('思源学生活动中心','西迁博物馆','南门 ·','百年树人','饮水思源','主楼E','E0'))]
 d.objects=list(names)
for k,q in zip(names,d.objects):
 assert digest(s.objects[k])==digest(q),k
print("unchanged landmark meshes:",len(names))
