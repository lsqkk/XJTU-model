import random
from mathutils import Vector
R=random.Random(922)
def link(i,a):
 if isinstance(a,b.types.NodeSocket):nt.links.new(a,i)
 else:i.default_value=a
def node(kind,**args):
 global idx
 n=nt.nodes.new('ShaderNode'+kind);idx+=1
 n.location=(-2700+215*(idx%10),-1350-570*(idx//10))
 n.label='PR · '+key
 for k,v in args.items():link(n.inputs[k],v)
 return n
def mathop(a,op,c):
 n=node('Math');n.operation=op;link(n.inputs[0],a);link(n.inputs[1],c);return n.outputs[0]
def mix(a,c,t,op='MIX'):
 n=node('MixRGB');n.blend_type=op
 for i,v in enumerate([t,a,c]):link(n.inputs[i],v)
 return n.outputs[0]
def mul(a,c,t=1):return mix(a,c,t,'MULTIPLY')
def ramp(a,lo,hi,u=.28,v=.72):
 n=node('ValToRGB',Fac=a)
 for e,x,col in zip(n.color_ramp.elements,[u,v],[lo,hi]):
  e.position=x;e.color=(*((col,)*3 if isinstance(col,(float,int)) else col),1)
 return n.outputs[0]
def noise(vec,scale,detail=4):return node('TexNoise',Vector=vec,Scale=scale,Detail=detail).outputs[0]
def tex(path,vec,raw=False):
 n=node('TexImage',Vector=vec);n.projection='BOX'
 n.image=b.data.images.load(str(Path(path).resolve()),check_existing=True)
 if raw:n.image.colorspace_settings.name='Non-Color'
 if not n.image.packed_file:n.image.pack()
 return n.outputs[0]
def original(i):return i.links[0].from_socket if i.links else tuple(i.default_value)
def ao(d,strength):
 n=node('AmbientOcclusion',Distance=d);n.samples=3
 return ramp(n.outputs['AO'],1-strength,1,.0,1.)
def scale(vec,xyz):
 n=node('VectorMath');n.operation='MULTIPLY';link(n.inputs[0],vec);link(n.inputs[1],xyz);return n.outputs[0]
# Preserve the source materials, including their normal and microtexture networks.
walls='tile stone beige ivory grey brick chalk cap entrytile travertine'.split()
grounds='roof road lawn grass pave drygrass turf'.split()
windows='win lit shadeglass glass skyglass deepglass nightglass coolglass'.split()
for m in list(b.data.materials):
 key=m.name
 leaf=key.startswith(('leaf','WillowLeaf')) or 'leaves' in key
 if not (leaf or key in walls+grounds+windows+['metal','silver','frame','white','blue']):continue
 nt=m.node_tree;p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not p:continue
 orig=m.copy();orig.name='SRC · '+key;orig.use_fake_user=True
 idx=-1;pos=node('NewGeometry').outputs['Position'];col=original(p.inputs[0])
 if leaf:
  rand=node('ObjectInfo').outputs['Random']
  col=mul(col,ramp(rand,(.53,.68,.58),(1.08,.99,.8),0,1))
  col=mul(col,ramp(noise(pos,.52),.63,1.25))
  p.inputs['Specular IOR Level'].default_value=.23
  # Thin leaf transmission, with the same cutout as the original.
  if p.inputs['Alpha'].is_linked:
   out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
   tr=node('BsdfTranslucent',Color=mul(col,(1.5,1.6,1.15,1)))
   sh=node('MixShader');link(sh.inputs[0],mathop(original(p.inputs['Alpha']),'MULTIPLY',.19))
   link(sh.inputs[1],original(out.inputs[0]));link(sh.inputs[2],tr.outputs[0]);link(out.inputs[0],sh.outputs[0])
 elif key in windows:
  # Stable, per-pane blind height and reflectance.
  geo=node('NewGeometry');r=geo.outputs['Random Per Island']
  z=node('SeparateXYZ',Vector=pos).outputs[2]
  h=mathop(mathop(z,'MODULO',3.72),'GREATER_THAN',mathop(r,'MULTIPLY',6.8))
  col=mul(col,ramp(r,.39,1.12,0,1))
  if key in ['win','lit','shadeglass']:
   col=mix(col,(.21,.19,.155,1),mathop(h,'MULTIPLY',.39))
  link(p.inputs['Roughness'],ramp(r,.105,.245,0,1))
 elif key in walls+grounds:
  macro=noise(pos,.044,5)
  col=mul(col,ramp(macro,.52 if key in grounds else .72,1.18,.32,.68))
  if key in walls:
   # Rain streaks under projecting lips, limited to sheltered vertical faces.
   norm=node('NewGeometry').outputs['Normal']
   nz=node('SeparateXYZ',Vector=norm).outputs[2]
   vertical=mathop(mathop(nz,'ABSOLUTE',0),'LESS_THAN',.32)
   streak=ramp(noise(scale(pos,(4,4,.22)),1),.06,.95,.42,.67)
   sheltered=mathop(1,'SUBTRACT',ao(1.6,.84))
   col=mul(col,(.45,.414,.37,1),mathop(mathop(streak,'MULTIPLY',sheltered),'MULTIPLY',vertical))
   col=mul(col,ao(.58,.48))
   if key not in ['tile','entrytile']:
    co=scale(pos,(.24,)*3)
    path='assets_surfaces/materials/concrete_tiles_02/concrete_tiles_02_'
    col=mix(col,tex(path+'diff_1k.jpg',co),.20)
    link(p.inputs['Roughness'],tex(path+'rough_1k.jpg',co,True))
  elif key=='roof':
   col=mul(col,ramp(node('NewGeometry').outputs['Random Per Island'],.48,1.18,0,1))
   col=mul(col,ao(1.3,.67))
  else:
   col=mul(col,ao(1.1,.59))
   if key in ['road','pave']:
    col=mul(col,ramp(noise(pos,.19),.81,1.27))
   if key in ['grass','lawn']:col=mul(col,(.77,1.05,.68,1))
 else:
  col=mul(col,ramp(node('NewGeometry').outputs['Random Per Island'],.62,1,0,1))
  link(p.inputs['Roughness'],ramp(noise(pos,1.3),.25,.51))
 link(p.inputs[0],col)
# South sedum bed. Project a single bounded portion of the source in world space.
key='南馆景天 DJI0850';idx=-1
obj=next(o for o in s.objects if o.name.startswith('07 门厅'))
slot=next(i for i in obj.material_slots if i.name=='soil')
mat=slot.material.copy();slot.material=mat;mat.name='PR · '+key
nt=mat.node_tree;p=nt.nodes.get('Principled BSDF')
pos=node('NewGeometry').outputs['Position'];x,y,z=node('SeparateXYZ',Vector=pos).outputs
def affine(a,c,d):return mathop(mathop(mathop(x,'MULTIPLY',a),'ADD',mathop(y,'MULTIPLY',c)),'ADD',d)
den=affine(-.00041739,.00721373,1)
co=node('CombineXYZ',X=mathop(affine(.0061059,.00208882,.523452),'DIVIDE',den),Y=mathop(affine(.0024861,.01415075,.597133),'DIVIDE',den)).outputs[0]
im=node('TexImage',Vector=co);im.image=b.data.images.load(str(root/'850-2.jpg'));im.image.pack()
link(p.inputs[0],mul(mix(original(p.inputs[0]),mul(im.outputs[0],(.89,.92,.60,1)),mathop(mathop(z,'GREATER_THAN',13.9),'MULTIPLY',ramp(mathop(mathop(y,'ADD',18),'MULTIPLY',.25),1.,0.,0.,1.))),ao(.65,.52)))
# Canopy substitutions retain linked meshes.
trees=layer('树冠替换');src=layer('原树备查');src.hide_render=True;src.hide_viewport=True
for o in list(s.objects):
 if o.type!='MESH' or not o.name.startswith('乔木'):continue
 x,y,z=o.location
 if abs(x)>245 or abs(y)>430:continue
 if not o.data.name.startswith(('tree','Plane2')):continue
 if abs(x)>110 and R.random()>.34:continue
 new=o.copy();trees.objects.link(new)
 for c in list(o.users_collection):c.objects.unlink(o)
 src.objects.link(o)
 new.data=b.data.meshes[R.choice(['Plane0','Beech','Alder','Chestnut','Alder'])]
 new.scale.x*=R.uniform(.9,1.22);new.scale.y*=R.uniform(.86,1.16);new.scale.z*=R.uniform(.9,1.12)
 new.location.z-=.12
# September daylight
sun=b.data.objects['斜阳'];sun.rotation_euler=Vector((-.44,.62,-1.15)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=6.55;sun.data.angle=.024;sun.data.color=(1,.931,.826)
s.world=s.world.copy();s.world.name='PR · 九月上午'
sky=s.world.node_tree.nodes.get('Sky Texture');sky.sun_elevation=.835;sky.sun_rotation=-2.235;sky.dust_density=.45
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.355
s.world.mist_settings.depth=2100
nt=s.node_tree;nt.nodes.get('伽玛').inputs[1].default_value=.948
n=nt.nodes.new('CompositorNodeMath');n.operation='MULTIPLY';n.inputs[1].default_value=.52
n.location=(0,-440);link(n.inputs[0],nt.nodes.get('Render Layers').outputs['Mist']);link(nt.nodes.get('Mix').inputs[0],n.outputs[0])
nt.nodes.get('Mix').inputs[2].default_value=(.42,.68,1.05,1)
s.view_settings.exposure=.045


exec((root/'details.py').read_text(encoding='utf-8-sig'))

exec((root/'finish.py').read_text(encoding='utf-8-sig'))
