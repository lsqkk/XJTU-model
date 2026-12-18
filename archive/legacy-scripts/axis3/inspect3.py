import bpy as b
from mathutils import Vector
s=b.context.scene
for o in s.objects:
 if o.name.startswith(('08 ','13 ','43 ','16 校','H2 · 主E','E02','E01','E03','百年树人','28 南','10 四')):
  print(o.name,[m.name for m in o.data.materials])
  if o.name.startswith(('08 ','13 ','43 ','16 校','H2 · 主E','28 南')):
   for i in range(0,len(o.data.vertices),8):
    a=[o.matrix_world@v.co for v in o.data.vertices[i:i+8]]
    if o.name.startswith('08') and i<7496:continue
    if o.name.startswith('H2') and a[0].z<68:continue
    if o.name.startswith('28') and (abs(a[0].x)>10 or a[0].y>-60):continue
    print(i,*[(round(min(v),2),round(max(v),2)) for v in zip(*a)])
print(s.get('H2'),[t.name for t in b.data.texts])
for t in b.data.texts:
 if 'H2' in t.name:print(t.as_string()[:600])
