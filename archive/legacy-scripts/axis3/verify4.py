import bpy as b, json
from pathlib import Path
from collections import Counter
s=b.context.scene;
result={'filename':Path(b.data.filepath).name,'bytes':Path(b.data.filepath).stat().st_size,'frames':[s.frame_start,s.frame_end],'camera':s.camera.name,'objects':len(s.objects),'version':b.app.version_string}
result['scene_cameras']={o.name:[tuple(round(x,4) for x in o.location),o.data.lens,o.get('aspect')] for o in s.objects if o.type=='CAMERA' and o.name.startswith(('X3','X4'))}
result['missing_assets']=[i.name for i in b.data.images if i.source=='FILE' and i.users and not i.packed_file and not Path(b.path.abspath(i.filepath)).is_file()]
result['packed']=len([i for i in b.data.images if i.packed_file])
result['vehicle_instances']=Counter(o.data.name for o in s.objects if o.type=='MESH' and o.name.startswith(('X4 · 驻车','X4 · 停车 ·')))
result['people']=Counter(o.data.name for o in s.objects if o.type=='MESH' and o.name.startswith(('师生','X4 · 师生')) and not o.hide_render)
result['signage']=[o.name for o in s.objects if o.type=='CURVE' and o.name.startswith('X4 · 北馆')]
result['metal']={}
for m in b.data.materials:
 if not m.use_nodes or not m.users:continue
 for n in m.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':
   k=n.inputs['Metallic'].default_value;r=n.inputs['Roughness'].default_value
   if '风化鎏金' in m.name or m.name in ['leafgold','newgold','metal','silver','gold','water'] or (k>.49 and r<.42):result['metal'][m.name]=[round(k,3),round(r,3),n.inputs['Roughness'].is_linked]
result['markings']={}
for o in s.objects:
 if '贴地标线' in o.name:
  ps=o.data.polygons
  result['markings'][o.name]=[len(ps),round(min(p.center.z for p in ps),5),round(max(p.center.z for p in ps),5),sum(1 for p in ps if abs(p.normal.z)<.7)]
result['decks']={o.name:[round(min(v.co.z for v in o.data.vertices),3),round(max(v.co.z for v in o.data.vertices),3)] for o in s.objects if o.type=='MESH' and o.name.startswith(('X3 · 钱学森','X4 · 女神','X4 · 北馆 · 火','X4 · 北馆 · 书','X3 · 双支脚'))}
result['weathered']=sum('X4' in m for m in b.data.materials)
result['old_text_hidden']=all(b.data.objects[n].hide_render for n in '图书馆')
result['old_tower_hidden']=b.data.objects['13 腾飞塔与喷水池'].hide_render
Path('engineering/verification/x4.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
assert not result['missing_assets'] and result['old_text_hidden'] and result['old_tower_hidden'] and len(result['vehicle_instances'])>=12
print('X4_VERIFIED')

