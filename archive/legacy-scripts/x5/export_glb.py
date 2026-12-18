import bpy as b
from pathlib import Path
def color(s):
 if not s.is_linked:
  a=s.default_value
  return (list(a)[:3] if hasattr(a,'__len__') else [a]*3),None
 n=s.links[0].from_node
 if n.type=='VALTORGB':return list(n.color_ramp.evaluate(.5))[:3],None
 if n.type=='TEX_IMAGE' and n.image and n.projection=='FLAT':return [1]*3,n
 if n.type in ('MIX_RGB','MIX'):
  f=n.inputs[0].default_value
  a,t=color(n.inputs[1 if n.type=='MIX_RGB' else 6]);d,u=color(n.inputs[2 if n.type=='MIX_RGB' else 7])
  return [x*(1-f)+f*(x*y if n.blend_type=='MULTIPLY' else y) for x,y in zip(a,d)],t or u
 return [1]*3,None
for m in b.data.materials:
 if not m.use_nodes:continue
 nt=m.node_tree
 for p in list(nt.nodes):
  if p.type!='BSDF_PRINCIPLED':continue
  s=p.inputs[0]
  if not s.is_linked or s.links[0].from_node.type not in ('MIX_RGB','MIX','VALTORGB'):continue
  a,t=color(s)
  nt.links.remove(s.links[0]);s.default_value=(*(min(1,max(0,v)) for v in a),1)
  if t:
   q=nt.nodes.new('ShaderNodeMixRGB');q.blend_type='MULTIPLY';q.inputs[0].default_value=1;q.inputs[2].default_value=s.default_value
   nt.links.new(t.outputs[0],q.inputs[1]);nt.links.new(q.outputs[0],s)
file=Path(b.data.filepath).with_suffix('.glb')
assert b.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_renderable=True,use_active_scene=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_materials='EXPORT',export_image_format='AUTO')=={'FINISHED'}
print(file.stat().st_size)
