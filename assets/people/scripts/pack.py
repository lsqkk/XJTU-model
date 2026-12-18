import bpy as b
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
for i,fp in enumerate(sorted((root/'glb'/'lite').glob('*.glb'))):
 b.ops.import_scene.gltf(filepath=str(fp),import_pack_images=True)
 o=b.context.active_object
 assert o.type=='MESH' and len(b.context.selected_objects)==1
 n=fp.stem
 o.name=n;o.data.name=n
 h=1.65 if 'woman' in n else 1.77
 k=h/o.dimensions.z
 minz=min(v.co.z for v in o.data.vertices)
 for v in o.data.vertices:v.co=(v.co-Vector((0,0,minz)))*k
 o.location=(i*1.35,0,0)
 o.data.materials[0].name=n
 o.data['source']='https://mint.gg/free-3d-models/'+n
 o.data['license']='CC0 1.0'
 o.data.update()
 print('OK',o.name,len(o.data.polygons),list(o.dimensions))
for im in b.data.images:
 print('TEXTURE',im.name,im.size[0],im.size[1],im.packed_file is not None)
 if im.source=='FILE':assert im.packed_file
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'people.blend'),compress=True)
