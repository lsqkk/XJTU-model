import bpy as b
from collections import Counter
s=b.context.scene
with open('axis3/inv','w',encoding='utf8') as f:
 people=set()
 for o in s.objects:
  if o.type!='MESH' or o.hide_render:continue
  if o.name.startswith('师生'):
   if o.data.name not in people:print(o.name,o.data.name,tuple(o.location),tuple(o.scale),o.bound_box[0][:],o.bound_box[6][:],file=f)
   people.add(o.data.name);continue
  if o.name.startswith(('乔木','馆前绿','树','林下','X3','PR · 林下','灌木')) or ('.' in o.name and o.name[-3:].isdigit()):continue
  print(o.name,tuple(round(float(k),1) for k in o.bound_box[0]),tuple(round(float(k),1) for k in o.bound_box[6]),' '.join(m.name for m in o.data.materials if m),file=f)
 print('cameras',[(o.name,list(o.location)) for o in s.objects if o.type=='CAMERA' and not o.name.startswith('X3')],file=f)
