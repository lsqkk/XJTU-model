"""Audit and render the route-one main-building review from the linked assembly."""
import json
import sys
from pathlib import Path
import bpy as b
from math import radians
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
width,samples=map(int,args[1:3])
s=b.context.scene
libraries={lib.filepath:lib.is_missing for lib in b.data.libraries}
unpacked=[i.name for i in b.data.images if i.users and i.source=='FILE' and not i.packed_file]
assert not any(libraries.values()),libraries
assert not unpacked,unpacked
assert (s.frame_start,s.frame_end,s.camera.name)==(1,432,'X5 · YifuAir')
assert all(path.startswith('//') for path in libraries)

def hit(x,y,z):
    dg=b.context.evaluated_depsgraph_get()
    ok,p,_,_,ob,_=s.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)),distance=15)
    if not ok:
        raise RuntimeError(f'Expected surface below {x,y,z}')
    return dict(z=round(p.z,3),object=ob.name)

checks={}
if s.objects.get('R1 review 185'):
    checks={name:hit(*p) for name,p in {
        'east-road':(74.1,-194,4.35), 'road-junction':(75.4,-161.4,4.35),
        'bank-stair-foot':(58.09,-171.31,4.39), 'bank-stair-middle':(61.0,-170.15,4.39),
        'bank-stair-head':(63.87,-170.15,4.39), 'bank-bridge-deck':(59.9,-184.55,4.52),
        'court-below-bridge':(59.9,-184.55,3.25), 'north-bank-trench':(39.66,-162.31,3.65), 'hall-floor':(.83,-166.5,7.25),
        'hall-daylight-slot':(1.15,-163.65,13.2), 'traffic-clearance-road':(1.77,-154.12,7.65),
    }.items()}
    for key,lo,hi in [('east-road',3.93,4.005),('road-junction',3.93,4.005),
                       ('bank-stair-foot',1.53,1.59),('bank-stair-middle',2.72,3.01),
                       ('bank-stair-head',4.07,4.11),('bank-bridge-deck',4.07,4.11),
                       ('court-below-bridge',1.53,1.57),('north-bank-trench',1.53,1.57),('hall-floor',4.08,4.13),
                       ('hall-daylight-slot',4.08,4.13),('traffic-clearance-road',3.92,4.01)]:
        assert lo<=checks[key]['z']<=hi,(key,checks[key])
if s.objects.get('R1 review bridge-door'):
    checked=hit(54.98,-184.40,4.69)
    assert 4.07<=checked['z']<=4.12,checked
    checks['bridge-door-landing']=checked
    ok,point,_,_,obj,_=s.ray_cast(b.context.evaluated_depsgraph_get(),
                                Vector((62.8,-184.40,5.72)),Vector((-1,0,0)),distance=12)
    assert ok and 52.9<point.x<53.25 and obj.name.startswith('R1 · Main A east elevation'),(
        point, obj.name if obj else None)
    checks['bridge-door-from-deck']={'door_x':round(point.x,3),'object':obj.name}
if s.objects.get('R1 review south-court-passage'):
    for name,y in [('north-court-passage',-189.13),('south-court-passage',-231.23)]:
        checks[name]=hit(263.88,y,5)
        assert 3.94<=checks[name]['z']<=4.12,checks[name]
audit=dict(frame_range=[s.frame_start,s.frame_end],active_camera=s.camera.name,
           libraries=libraries,unpacked=unpacked,object_count=len(s.objects),elevations=checks)
(out/'verification.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
print('AUDIT',json.dumps(audit,ensure_ascii=False),flush=True)
if not args[3:]:
    sys.exit(0)

s.use_nodes=False
s.render.use_compositing=False
s.render.use_sequencer=False
s.render.resolution_percentage=100
s.render.resolution_x=width
s.render.resolution_y=width*9//16
s.render.engine='CYCLES'
s.render.film_transparent=False
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=94
s.cycles.samples=samples
s.cycles.use_denoising=True
s.cycles.max_bounces=6
s.cycles.diffuse_bounces=3
s.cycles.glossy_bounces=3
s.cycles.transmission_bounces=4
s.cycles.adaptive_threshold=.045
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium Low Contrast'
s.world=b.data.worlds.new('Route one early winter sky')
s.world.use_nodes=True
nodes=s.world.node_tree.nodes
sky=nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA'
sky.sun_disc=False
sky.sun_elevation=radians(30)
sky.sun_rotation=radians(220)
sky.air_density=1.15
sky.dust_density=2.2
bg=next(n for n in nodes if n.type=='BACKGROUND')
bg.inputs[1].default_value=.88
s.world.node_tree.links.new(sky.outputs[0],bg.inputs[0])
east_limit=372 if any(t in args[3:] for t in ('023','058','north-court-passage','south-court-passage')) else 274
for o in s.objects:
    if o.type=='LIGHT':
        o.hide_render=True
    if o.type not in ('MESH','CURVE','FONT') or o.hide_render:
        continue
    corners=[o.matrix_world@Vector(c) for c in o.bound_box]
    if (max(p.x for p in corners)<-230 or min(p.x for p in corners)>east_limit
            or max(p.y for p in corners)<-365 or min(p.y for p in corners)>64
            or o.name=='City · Bays'):
        o.hide_render=True

sun=b.data.lights.new('Early winter sun','SUN')
sun.energy=2.05
sun.angle=radians(4)
sun.color=(1,.91,.81)
o=b.data.objects.new(sun.name,sun)
s.collection.objects.link(o)
o.rotation_euler=Vector((.53,.72,-.48)).to_track_quat('-Z','Y').to_euler()
for name,position,target,power,size in [
        ('Diffuse sky through east bridge portal',(10.0,-155.2,6.3),(-4,-156,6.3),580,7),
        ('Diffuse sky from open light court',(1.2,-163.8,10.75),(1.0,-166.4,5.0),435,4.6),
        ('Diffuse sky at the side passage',(12,-169.1,7.45),(12,-177.5,6.5),125,4.1),
        ('Sunlit paver bounce at the east wall',(68.8,-175.0,7.75),(54.2,-181.5,7.0),710,9.0),
    ]:
    light=b.data.lights.new(name,'AREA')
    light.energy=power
    light.shape='DISK'
    light.size=size
    light.color=(1.0,.92,.81) if 'paver' in name else (.94,.96,1.0)
    if hasattr(light,'specular_factor'):
        light.specular_factor=.22
    o=b.data.objects.new(name,light)
    s.collection.objects.link(o)
    o.location=position
    o.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler()
s.render.use_persistent_data=True
for shot in args[3:]:
    s.camera=s.objects['R1 review '+shot]
    s.view_settings.exposure=1.22 if shot in ('231','238','245') else .57
    if shot in ('185','189','192','court-overview','bridge-door','a-shape'):
        s.view_settings.exposure=.84
    if shot in ('185','a-shape','bridge-door'):
        s.view_settings.exposure=.94
    if shot=='003':
        s.view_settings.exposure=1.18
    s.render.filepath=str(out/f'{shot}.jpg')
    b.ops.render.render(write_still=True)
