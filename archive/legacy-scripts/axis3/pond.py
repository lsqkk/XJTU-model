import bpy as b
from pathlib import Path
assert Path(b.data.filepath).name=='x4.blend'
m=b.data.materials['water']
for o in b.context.scene.objects:
 if any(x.material==m for x in o.material_slots):print('OLD_POND',o.name,o.hide_render)
for p in m.node_tree.nodes:
 if p.type=='BSDF_PRINCIPLED':
  for k,v in [('Metallic',0),('Roughness',.132),('IOR',1.333),('Specular IOR Level',.5)]:
   p.inputs[k].default_value=v
b.context.preferences.filepaths.save_version=0
assert not Path('X4pond.blend').exists()
b.ops.wm.save_as_mainfile(filepath=str(Path('X4pond.blend').resolve()),compress=True)
