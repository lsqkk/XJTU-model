import bpy
from pathlib import Path
from mathutils import Vector
exec(Path('axis3/cars.py').read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
for i,(name,m) in enumerate(make_cars().items()):
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o);o.location=(3*(i%3-1),6*(i//3)-3,0)
 print(name,len(m.vertices),len(m.polygons),[round(k,3) for k in o.dimensions],min(v.co.z for v in m.vertices),m.validate())
bpy.ops.object.camera_add(location=(14,17,14));s.camera=bpy.context.object;s.camera.rotation_euler=(-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=45
s.render.engine='CYCLES';s.cycles.samples=3;s.world=bpy.data.worlds.new('studio');s.world.color=(.8,.8,.8)
bpy.ops.object.light_add(type='SUN');bpy.context.object.data.energy=2
s.render.resolution_percentage=100;s.render.resolution_x=880;s.render.resolution_y=652;s.render.filepath=str(Path('axis3/cars/proof.png').resolve())
bpy.ops.render.render(write_still=True)
