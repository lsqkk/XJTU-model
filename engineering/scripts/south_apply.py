from pathlib import Path
src=Path('apply2.py').read_text(encoding='utf8')
exec(src.split('for o in list')[0])
for o in list(s.objects):
 k=o.name;x,y,z=o.location
 if k.startswith(('17 校园建筑 / 西迁博物馆','17 校园建筑 / 思源活动中心','40 主楼 / 石材框架','饮水思源 · 齿轮','百年树人')):remove(o);continue
 if k.startswith('28 '):
  for a in o.data.vertices:
   v=a.co
   if abs(v.x)<3.1 and -75.15<v.y<-75 and v.z>4.09:v.z=4.5
 if k.startswith('师生') and abs(x)<9.6 and -90<y<-75:remove(o);continue
 if k.startswith(('乔木','师生','梧桐','悬铃')) and (abs(x)<42 and -589<y<-405 or 41<x<91 and -542<y<-475):remove(o)
exec('M=b.data.materials'+src.split('M=b.data.materials')[1].split('for q in [(')[0].replace("['cast','basalt'","['garnet','sandred','slate','lotus','cast','basalt'").replace("{'cast':16","{'garnet':59,'sandred':25,'lotus':1.6,'slate':5,'cast':16"))
for q in [('travertine','d1c6ac',.03,.49),('newgold','e9a46e',.64,.26),('garnet','562529',.14,.245),('sandred','723e30',.14,.39),('leafgold','efb957',.7,.28),('slate','675f5d',.1,.76),('nightglass','193141',.61,.129),('lotus','545739',.44,.099),('mistjet','c6d4d9',.05,.29)]:make(*q)
p=next(a for a in M['mistjet'].node_tree.nodes if a.type=='BSDF_PRINCIPLED');p.inputs['Alpha'].default_value=.33
coll={}
for name,(v,f,m) in pickle.load(open('south.bin','rb')).items():
 k=name.split(' · ')[0]
 if k not in coll:
  coll[k]=b.data.collections.get(k) or b.data.collections.new(k)
  if k not in s.collection.children:s.collection.children.link(coll[k])
 me=b.data.meshes.new(name);me.from_pydata(v,[],f)
 mats=list(dict.fromkeys(m))
 for a in mats:me.materials.append(M[a])
 me.polygons.foreach_set('material_index',[mats.index(i) for i in m]);me.update()
 if me.validate():print('repaired',name)
 o=b.data.objects.new(name,me);coll[k].objects.link(o)
 if any(j in name for j in ['石体','平台','校名墙','阶形','腰线','题碑','同心']):
  mod=o.modifiers.new('石材收边','BEVEL');mod.width=.012;mod.segments=2
random.seed(708)
def tree(x,y,z,h,typ):
 me=b.data.meshes.get(typ) or b.data.meshes['Alder']
 o=b.data.objects.new('庭树 · '+typ,me);coll['思源广场'].objects.link(o);o.location=(x,y,z);o.scale=(h*.91,h*.91,h);o.rotation_euler.z=random.uniform(0,6)
for sign in [-1,1]:
 for j in range(15):tree(sign*43,-419-6.6*j,3.78,random.uniform(9,15),random.choice(['Beech','Alder','Plane0']))
 for j in range(8):tree(sign*(21+j*2.45),-491,7.24,random.uniform(5.5,8),'Alder')
 for j in range(5):tree(sign*(28+j*3),-572+j*4,3.92,random.uniform(10,14),'Willow')
 for j in range(3):tree(sign*(39+j),-533-j*7,3.95,8,'Plane0')
for j in range(10):tree(79,-511-j*3.1,4,random.uniform(6,10),'Alder')
for j in range(7):tree(59,-522-j*2.54,4.05,random.uniform(3,5),'Beech')
for j in range(6):tree(59.5,-484-j*3,4.05,random.uniform(6,8),'Alder')
for j in range(9):tree(39,-418-j*6.1,3.96,random.uniform(9,14),'Plane0')
walkers=[a for a in s.objects if a.name.startswith('师生')]
for j in range(29):
 o=random.choice(walkers).copy();coll['思源广场'].objects.link(o)
 o.location=(random.uniform(-18,18),random.uniform(-512,-493),7.24) if j<18 else (random.choice([-1,1])*random.uniform(19,28),random.uniform(-562,-549),4.08)
# diffuse skylight penetrating broken canopy
for n in s.world.node_tree.nodes:
 if n.type=='BACKGROUND' and not n.inputs[1].is_linked:n.inputs[1].default_value*=1.32
for i,pos in enumerate([(5,405,7),(-6,396,6)]):
 l=b.data.lights.new('树冠散射光','AREA');l.energy=2280;l.shape='DISK';l.size=14;l.use_shadow=False;l.color=(.92,.96,1)
 o=b.data.objects.new('树冠散射光',l);coll['饮水思源'].objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,399,-2))-o.location).to_track_quat('-Z','Y').to_euler()
nt=s.node_tree;inp=nt.nodes['Mix'].inputs[1];source=inp.links[0].from_socket
g=nt.nodes.new('CompositorNodeGamma');g.inputs[1].default_value=.84;g.location=(-140,-340);nt.links.new(source,g.inputs[0]);nt.links.new(g.outputs[0],inp)
s['南轴参考']='DJI_0845，南门正侧照片及活动中心正面。校名与活动中心落款按照片提取。尺寸及遮挡部分为估算。'
for img in b.data.images:
 if img.packed_file:img.use_fake_user=True
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('xingqing-campus_before-football-field.blend'),compress=True)
exec(compile(Path('pairs3.py').read_text(encoding='utf8'),'pairs3.py','exec'))


