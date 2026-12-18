import bpy as b,collections
s=b.context.scene
with open('photo_pass/audit.txt','w',encoding='utf8') as f:
 def p(*a):print(*a,file=f)
 p(s.render.engine,s.cycles.device,s.cycles.samples,s.view_settings.view_transform,s.view_settings.exposure,s.world.name,s.use_nodes,len(b.data.objects))
 for o in s.objects:
  if o.type=='LIGHT':p(o.name,o.data.energy,list(o.rotation_euler))
 for t in [s.world.node_tree,s.node_tree]:
  if t:
   for n in t.nodes:p(n.name,[i.default_value for i in n.inputs if i.type=='VALUE'])
 for c in b.data.collections:p(c.name,len(c.objects),[o.name for o in list(c.objects)[:2]])
 for m in b.data.materials:p(m.name,m.users,' '.join(n.type for n in m.node_tree.nodes) if m.use_nodes else '-')
 for i in b.data.images:p(i.name,i.filepath)
