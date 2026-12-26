"""Cycles review from the actual linked assembly. No image plates or compositing."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from views import *
args=sys.argv[sys.argv.index('--')+1:]
width,spp=map(int,args[:2])
out=root/args[2]
out.mkdir(parents=True,exist_ok=True)
s=b.context.scene
print('AUDIT',s.frame_start,s.frame_end,s.camera.name,len(s.objects),[c.name for c in s.collection.children if c.name.startswith('R1')],flush=True)
print('LIB',[(x.filepath,x.is_missing) for x in D.libraries],flush=True)
print('UNPACKED',[x.name for x in D.images if x.source=='FILE' and x.users and not x.packed_file],flush=True)
assert not any(l.is_missing for l in D.libraries)
s.use_nodes=False;s.render.use_compositing=False;s.render.use_sequencer=False
s.render.resolution_percentage=100;s.render.resolution_x=width;s.render.resolution_y=width*9//16
s.render.engine='CYCLES';s.render.film_transparent=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=8
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium Low Contrast';s.view_settings.exposure=-.35
s.world=D.worlds.new('December clear');s.world.use_nodes=True
n=s.world.node_tree.nodes
bg=next(x for x in n if x.type=='BACKGROUND')
sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=radians(32);sky.sun_rotation=radians(194)
sky.sun_intensity=.22;sky.sun_size=.045;sky.air_density=1.1;sky.dust_density=2.8
bg.inputs[1].default_value=.22;s.world.node_tree.links.new(sky.outputs[0],bg.inputs[0])
for o in s.objects:
    if o.type=='LIGHT' and not o.name.startswith('R1'): o.hide_render=True
    if o.type not in ['MESH','CURVE','FONT','EMPTY'] or o.hide_render:continue
    vs=[o.matrix_world@V(v) for v in o.bound_box]
    x,X,y,Y=[fn(t) for t in list(zip(*vs))[:2] for fn in (min,max)]
    if X<-235 or x>335 or Y<-280 or y>-59 or 'City · Bays' in o.name:o.hide_render=True
s.render.use_persistent_data=True
for t in map(int,args[3:]):
    if width>=1024:
        hero=t in (23,24,25,34,58,62,75,150,207,302,323)
        s.render.resolution_x=width if hero else 960
        s.render.resolution_y=s.render.resolution_x*9//16
        s.cycles.samples=spp if hero else min(spp,8)
    s.view_settings.exposure=1.05 if t in (18,19,23,24,25,34,43,49,58,62,70,180,150,144,11) else 4.15 if t==207 else 2.84 if t==235 else 3.38 if t in (207,323,264,86,345) else 2.72
    if t in (3,6):s.view_settings.exposure=2.12
    if t in (300,302,306,323,345):s.view_settings.exposure=4.32
    if t in (150,144):s.view_settings.exposure=1.64
    cam=D.objects.get('DJI 0126 · %03d'%t)
    if not cam:
        raise RuntimeError(f'Camera missing in assembly: {t}')
    s.camera=cam
    p,q,lens=shots[t]
    s.camera.location=p;s.camera.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
    s.camera.data.lens=lens
    s.render.filepath=str(out/f'{t:03d}.jpg')
    b.ops.render.render(write_still=True)

