import bpy as b,os,pickle,math,random,sys
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=32;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.use_denoising=True
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.fps=24
S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.38
S.render.use_persistent_data=True
D,pal,T=pickle.load(open('campus.bin','rb'))
def link(o):S.collection.objects.link(o);return o
def node(typ,x,y):
 n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
def socket(n,k,v):
 if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
 else:n.inputs[k].default_value=v
def mathop(a,op,d,x,y):
 n=node('Math',x,y);n.operation=op;socket(n,0,a);socket(n,1,d);return n.outputs[0]
M={}
for key,hex in pal.items():
 color=tuple((v/255)**2.2 for v in bytes.fromhex(hex))
 mat=M[key]=b.data.materials.new(key);mat.diffuse_color=(*color,1);mat.use_nodes=True
 nt=mat.node_tree;p=nt.nodes.get('Principled BSDF')
 socket(p,0,(*color,1));socket(p,'Roughness',.66)
 if key.startswith('leaf'):
  socket(p,'Subsurface Weight',0.0)
  continue
 if key in ['glass','win','lit','water','metal','blue']:
  socket(p,'Metallic',.32 if key!='water' else .2);socket(p,'Roughness',.15 if key!='metal' else .4)
 if key in ['ink','cap','white','red','bark','gold']:continue
 pos=node('NewGeometry',-1500,0).outputs['Position']
 noise=node('TexNoise',-1090,490);socket(noise,0,pos)
 green=key in ['grass','soil','lawn']
 socket(noise,'Scale',.34 if green else 1.72);socket(noise,'Detail',7.);socket(noise,'Roughness',.75)
 ramp=node('ValToRGB',-820,490);socket(ramp,0,noise.outputs['Fac'])
 for i,e in enumerate(ramp.color_ramp.elements):
  e.position=[.31,.7][i];e.color=(*[min(1,v*([.23,1.75] if green else [.72,1.14])[i]) for v in color],1)
 tex=ramp.outputs[0];bumpin=noise.outputs['Fac']
 if key in ['tile','roof','pave','beige']:
  sep=node('SeparateXYZ',-1260,-80);socket(sep,0,pos);X,Y,Z=sep.outputs
  combine=node('CombineXYZ',-870,-120)
  vertical=key in ['tile','beige']
  socket(combine,0,mathop(X,'ADD',Y,-1050,-70) if vertical else X);socket(combine,1,Z if vertical else Y)
  brick=node('TexBrick',-550,80);brick.offset=0;socket(brick,'Vector',combine.outputs[0]);socket(brick,'Color1',tex);socket(brick,'Color2',tex)
  socket(brick,'Mortar',(*[c*.25 for c in color],1));socket(brick,'Scale',1.)
  socket(brick,'Brick Width',.95 if vertical else 1.45);socket(brick,'Row Height',1.24 if vertical else .86)
  socket(brick,'Mortar Size',.017);socket(brick,'Mortar Smooth',.04)
  tex=brick.outputs[0];bumpin=brick.outputs[1]
 if key=='soil':
  im=node('TexImage',-520,960);im.image=b.data.images.load(os.path.abspath('sedum.jpg'));im.image.pack()
  dist=node('VectorMath',-1000,1050);dist.operation='SCALE';socket(dist,0,noise.outputs[1]);socket(dist,'Scale',3.9)
  add=node('VectorMath',-830,950);add.operation='ADD';socket(add,0,pos);socket(add,1,dist.outputs[0])
  scale=node('VectorMath',-690,900);scale.operation='SCALE';socket(scale,0,add.outputs[0]);socket(scale,'Scale',.042);socket(im,0,scale.outputs[0])
  mix=node('MixRGB',-300,610);socket(mix,0,.66);socket(mix,1,tex);socket(mix,2,im.outputs[0]);tex=mix.outputs[0]
 socket(p,0,tex)
 bump=node('Bump',-310,-440);socket(bump,'Strength',.38);socket(bump,'Distance',.012 if not green else .19);socket(bump,'Height',bumpin);bump.invert=key in ['tile','pave','roof','beige'];socket(p,'Normal',bump.outputs[0])
exec(open('surface.py',encoding='utf8').read())
print('MATERIALS',flush=True)
protos={}
for name,(v,f,m) in D.items():
 me=b.data.meshes.new(name);me.from_pydata(v,[],f)
 keys=list(dict.fromkeys(m))
 for k in keys:me.materials.append(M[k])
 me.polygons.foreach_set('material_index',[keys.index(k) for k in m])
 me.update()
 if name.startswith('tree'):protos[name]=me;continue
 o=link(b.data.objects.new(name,me))
 if name[:2] in ['01','02','04','05','06','07','08','09']:
  be=o.modifiers.new('边缘高光','BEVEL');be.width=.023;be.segments=2;be.limit_method='ANGLE';be.use_clamp_overlap=False
for lod in [0,1,2]:
 col=b.data.collections.new(['馆前园林','梧桐与林荫道','外围植被'][lod]);S.collection.children.link(col)
 for name,x,y,h,a,k,z in T:
  if int(name[-1])!=lod:continue
  o=b.data.objects.new('乔木',protos[name]);col.objects.link(o);o.location=(x,y,z+.035);o.rotation_euler.z=a;o.scale=(h*k,h*k,h)
exec(open('assets.py',encoding='utf8').read())
exec(open('plane.py',encoding='utf8').read())
print('MESH',flush=True)
font=b.data.fonts.load('C:/Windows/Fonts/STXINGKA.TTF')
for text,y,z,size,s in [('图书馆',102.63,8,2.7,-1)]:
 for i,ch in enumerate(text):
  d=b.data.curves.new(ch,'FONT');d.font=font;d.body=ch;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.063;d.bevel_depth=.009
  o=link(b.data.objects.new(ch,d));o.location=(s*(i-(len(text)-1)*.5)*size*1.05,y,z);o.rotation_euler=(math.pi/2,0,0 if s==1 else math.pi);d.materials.append(M['ink' if s==1 else 'gold'])
  b.context.view_layer.objects.active=o;o.select_set(True)
b.ops.object.convert(target='MESH')
S.world=b.data.worlds.new('九月 晴空');S.world.use_nodes=True
nt=S.world.node_tree;bg=nt.nodes.get('Background')
sky=node('TexSky',-540,0);sky.sky_type='NISHITA';sky.sun_elevation=.61;sky.sun_rotation=2.2;sky.air_density=1.15;sky.dust_density=1.65;sky.sun_disc=False
socket(bg,0,sky.outputs[0]);socket(bg,1,.39)
sun=b.data.lights.new('斜阳','SUN');sun.energy=4.1;sun.angle=.092;sun.color=(1,.86,.69)
o=link(b.data.objects.new('斜阳',sun));o.rotation_euler=Vector((.89,.47,-.76)).to_track_quat('-Z','Y').to_euler()
S.use_nodes=True
S.view_layers[0].use_pass_mist=True
S.world.mist_settings.start=12
S.world.mist_settings.depth=1680
S.world.mist_settings.falloff='LINEAR'
nt=S.node_tree
rl=nt.nodes.get('Render Layers')
mix=nt.nodes.new('CompositorNodeMixRGB')
mix.location=(240,150);nt.nodes.get('Composite').location=(540,120)
blur=nt.nodes.new('CompositorNodeBlur');blur.filter_type='GAUSS';blur.size_x=6;blur.size_y=6;blur.location=(10,-300)
socket(blur,0,rl.outputs['Mist'])
socket(mix,0,blur.outputs[0]);socket(mix,1,rl.outputs['Image']);socket(mix,2,(.62,.69,.76,1))
socket(nt.nodes.get('Composite'),0,mix.outputs[0])
cam=link(b.data.objects.new('飞行相机',b.data.cameras.new('航拍')));S.camera=cam;cam.data.clip_end=6000;cam.data.clip_start=.22
def pose(frame,P,Q,lens):
 cam.location=P;cam.rotation_euler=(Vector(Q)-Vector(P)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame);cam.data.keyframe_insert('lens',frame=frame)
exec(open('flight.py').read())
S.frame_end=len(frames)
for fr,d in [(1,(.89,.47,-.76)),(336,(.89,.47,-.76)),(337,(-.7,-.8,-.72)),(432,(-.7,-.8,-.72))]:
 o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();o.keyframe_insert('rotation_euler',frame=fr)
for i,t in enumerate(frames):pose(i+1,*t)
S.frame_set(1)
for screen in b.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.clip_end=6000;a.spaces.active.region_3d.view_perspective='CAMERA'
S.render.filepath='//frames/'
S['地图数据']='© OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright'
S['说明']='航拍估算复原，教三楼为规划示意，非测绘成果。'
for fr,label in [(1,'广场与教三楼 · 规划'),(85,'东立面'),(169,'南入口'),(241,'钱学森图书馆'),(337,'北门')]:S.timeline_markers.new(label,frame=fr)
for fontdata in list(b.data.fonts):
 if not fontdata.users and fontdata.filepath!='<builtin>':b.data.fonts.remove(fontdata)

b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('xingqing-campus.blend'),compress=True)
if '--test' in sys.argv:
 S.cycles.samples=3;S.render.resolution_percentage=50
 for i in [380,185,290,337,432]:
  S.frame_set(i);S.render.filepath=os.path.abspath('test%d.png'%i);b.ops.render.render(write_still=True)

