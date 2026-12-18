import bpy as b,numpy as np,collections
s=b.context.scene
with open('photo_pass/survey.txt','w',encoding='utf8') as f:
 def p(*a):print(*a,file=f)
 for n in s.node_tree.nodes:p(n.name,[(i.name,i.links[0].from_node.name if i.links else str(i.default_value)) for i in n.inputs if i.type!='CUSTOM'])
 p(s.world.mist_settings.start,s.world.mist_settings.depth,s.view_settings.look,s.cycles.transparent_max_bounces)
 p(collections.Counter(o.data.name for o in s.objects if o.type=='MESH').most_common(35))
 cnt=collections.Counter()
 for o in s.objects:
  if o.type!='MESH':continue
  m=o.data
  if m.users>6:continue
  if len(m.polygons)>450 or o.name.startswith(('01','02','04','05','06','07')):p(o.name,len(m.polygons),','.join(t.name for t in m.materials if t)[:120])
  if not m.materials:continue
  a=np.empty(len(m.polygons),'f');i=np.empty(len(a),'i');m.polygons.foreach_get('area',a);m.polygons.foreach_get('material_index',i)
  for t,w in zip(m.materials,np.bincount(i,a)):
   if t:cnt[t.name]+=round(w)
 p(cnt.most_common())
 for o in list(b.data.collections['梧桐与林荫道'].objects)[:6]:p(o.name,o.data.name,list(o.scale),list(o.location))
 for m in ['win','glass','roof','tile','soil','plane_leaves','leaf1','alder_leaves_0']:
  t=b.data.materials[m].node_tree;p(m)
  for n in t.nodes:
   if n.type in ['VALTORGB','MIX_RGB','BSDF_PRINCIPLED']:p(n.name,[(i.name,i.links[0].from_node.name if i.links else list(i.default_value) if i.type=='RGBA' else i.default_value) for i in list(n.inputs)[:4]], [list(e.color) for e in n.color_ramp.elements] if n.type=='VALTORGB' else '')
