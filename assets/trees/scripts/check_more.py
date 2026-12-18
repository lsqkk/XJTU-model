import bpy as b
from pathlib import Path
from mathutils import Vector
folder=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
with b.data.libraries.load(str(folder/'extra.blend')) as (x,y):y.meshes=x.meshes
s=b.context.scene
def link(o):s.collection.objects.link(o);return o
for i,m in enumerate(sorted(y.meshes,key=lambda m:m.name)):
 o=link(b.data.objects.new(m.name,m));o.location=((i-1.5)*1.0,0,0) if i<4 else ((i-4.5)*.6,-.6,0)
 if i>=4:o.scale=(.245,)*3
s.world=b.data.worlds.new('world');s.world.color=(.31,.36,.42)
sun=link(b.data.objects.new('sun',b.data.lights.new('sun','SUN')));sun.data.energy=5;sun.rotation_euler=(.6,-.72,0)
s.camera=link(b.data.objects.new('cam',b.data.cameras.new('cam')))
s.camera.location=(.01,-4,1.55);s.camera.rotation_euler=(Vector((0,0,.41))-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.type='ORTHO';s.camera.data.ortho_scale=4.05
s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=24;s.render.resolution_x=690;s.render.resolution_y=240;s.render.resolution_percentage=100;s.render.filepath=str(folder/'previews'/'preview_more.png')
b.ops.render.render(write_still=True)

