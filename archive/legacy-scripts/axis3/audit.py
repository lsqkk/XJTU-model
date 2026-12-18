import bpy as b
with open('axis3/shaders.txt','w',encoding='utf8') as f:
 for m in b.data.materials:
  if not m.use_nodes:continue
  for p in m.node_tree.nodes:
   if p.type!='BSDF_PRINCIPLED':continue
   def val(n):
    s=p.inputs[n];return (s.links[0].from_node.type if s.links else '')+str(round(s.default_value,3))
   if p.inputs['Metallic'].default_value>.2 or p.inputs['Roughness'].default_value<.37 or 'gold' in m.name or p.inputs['Metallic'].links:print(m.name,val('Metallic'),val('Roughness'),val('Specular IOR Level'),val('Coat Weight'),file=f)
 for o in b.context.scene.objects:
  if o.type!='MESH' or o.hide_render:continue
  if any(m and m.name=='paint' for m in o.data.materials) or o.name.startswith(('19 兴','35 咸','东南球场 · 林荫','11 车道','南门 · 西安')):
   print(o.name,[(p.type,p.name) for p in o.modifiers],file=f)
   for j,m in enumerate(o.data.materials):
    if m.name in ('white','paint','road','ivory','leafgold'):
     ps=[p for p in o.data.polygons if p.material_index==j and p.normal.z>.88]
     print(m.name,len(ps),[(tuple(round(v,4) for v in k.center),round(k.area,2)) for k in ps[:5]],file=f)
