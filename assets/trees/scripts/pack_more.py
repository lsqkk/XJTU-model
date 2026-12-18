import bpy as b
from pathlib import Path
from mathutils import Matrix
folder=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
def prep(o,name):
 b.context.view_layer.update()
 zmin=min(v[2] for v in o.bound_box)
 h=max(v[2] for v in o.bound_box)-zmin
 o.data.transform(Matrix.Scale(1/h,4) @ Matrix.Translation((0,0,-zmin)))
 o.name=o.data.name=name
 o.location=(1.9*len(b.context.scene.objects),0,0)
 o.data['license']='CC0 1.0'
 print('Packed',name,len(o.data.loop_triangles),o.dimensions[:],[(m.name,m.users) for m in o.data.materials])
for i,name in zip(["european-beech","grey-alder","horse-chestnut","lombardy-poplar"],["Beech","Alder","Chestnut","Poplar"]):
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.gltf(filepath=str(folder/'tevy'/(i+'-decoded.glb')))
 b.context.view_layer.objects.active=b.context.selected_objects[0]
 b.ops.object.join()
 o=b.context.object
 b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 prep(o,name)
 o.data['source']='https://tevy.dev/models/'+i
 for m in o.data.materials:
  if 'leaves'in m.name:
   nt=m.node_tree
   p=nt.nodes.get('Principled BSDF')
   c=p.inputs['Base Color'].links[0].from_socket
   r=nt.nodes.new('ShaderNodeObjectInfo');r.location=(-300,820)
   cr=nt.nodes.new('ShaderNodeValToRGB');cr.location=(-60,820)
   cr.color_ramp.elements[0].color=(.66,.81,.63,1)
   cr.color_ramp.elements[1].color=(1.46,1.24,.89,1)
   nt.links.new(r.outputs['Random'],cr.inputs[0])
   n=nt.nodes.new('ShaderNodeMixRGB');n.location=(40,560);n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
   nt.links.new(c,n.inputs[1]);nt.links.new(cr.outputs[0],n.inputs[2]);nt.links.new(n.outputs[0],p.inputs['Base Color'])
for item in []:
 with b.data.libraries.load(str(item)) as (x,y):y.objects=[n for n in x.objects if n.endswith('LOD1')]
 for o in y.objects:
  b.context.scene.collection.objects.link(o)
  prep(o,'Shrub'+o.name.split('_')[2])
  o.data['source']='https://polyhaven.com/a/shrub_02'
for i in b.data.images:
 if not i.packed_file:
  f=folder/'polyhaven'/'shrub_02'/'textures'/Path(i.filepath).name
  if f.exists():i.filepath=str(f);i.pack()
 print(i.name,i.size[:],i.packed_file is not None)
b.ops.wm.save_as_mainfile(filepath=str(folder/'extra.blend'),compress=True)

