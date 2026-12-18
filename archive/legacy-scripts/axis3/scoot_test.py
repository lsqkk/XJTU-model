from pathlib import Path
exec(Path('axis3/scooters.py').read_text(encoding='utf-8-sig'))
s=bpy.context.scene
for o in s.objects:o.hide_render=True
for i,(k,m) in enumerate(make_scooters().items()):
 o=bpy.data.objects.new(k,m);s.collection.objects.link(o);o.location=((i-1)*1.72,0,0);o.rotation_euler.z=.86
 print(k,len(m.vertices),len(m.polygons),m.validate(),o.bound_box[0][:],o.bound_box[6][:])
bpy.ops.mesh.primitive_plane_add(size=100)
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.65,.73,.84,1)
bpy.ops.object.light_add(type='SUN',location=(0,0,5));o=bpy.context.object;o.rotation_euler=(.68,-.47,0);o.data.energy=2.5;o.data.angle=.21
bpy.ops.object.camera_add(location=(0,6,2.55));o=bpy.context.object;o.rotation_euler=(Vector((0,0,.56))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=42;s.camera=o
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True;s.render.resolution_x=1090;s.render.resolution_y=435;s.render.resolution_percentage=100;s.render.filepath=str(Path('axis3/scoot_test.png').resolve())
bpy.ops.render.render(write_still=True)
