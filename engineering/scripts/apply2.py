import bpy as b,bmesh,os,pickle,math,random
from mathutils import Vector
s=b.context.scene
def remove(o):b.data.objects.remove(o,do_unlink=True)
def cut(o,test):
 me=o.data;bm=bmesh.new();bm.from_mesh(me)
 kill=[v for v in bm.verts if test(*v.co)]
 print('trim',o.name,len(kill))
 bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(me);bm.free()
for o in list(s.objects):
 k=o.name;x,y,z=o.location
 if k.startswith(('14 ','17 校园建筑 / 主楼')) or (k.startswith('41 ') and '落款' not in k):remove(o);continue
 if k.startswith('40 '):cut(o,lambda x,y,z:y>-400)
 if k.startswith(('17 校园建筑 / 附楼','27 ')):cut(o,lambda x,y,z:-325<y<-125 and abs(x)<(61 if y<-165 else 24))
 if k.startswith('28 '):cut(o,lambda x,y,z:abs(x)<5.3 and -80<y<-74.85)
 if k.startswith('28 '):
  for a in o.data.vertices:
   v=a.co
   if abs(v.x)<3.1 and -75.15<v.y<-75 and v.z>4.4:v.z=4.1
 if k.startswith('10 '):
  for p in o.data.vertices:
   v=p.co;v.z+=1.15-.016*(-75-v.y)
   if abs(v.x)<30 and v.z>4.093:v.z=4.091+.1*(v.z-4.093)
 if k.startswith('师生'):
  if y<-72 and y>-126:
   if math.hypot(x,y+84)<8 or (abs(x)<5 and -111<y<-84):remove(o);continue
   o.location.z=4.108
  elif 389<y<410 and abs(x)<8:remove(o);continue
 if o.type=='MESH' and ('乔木' in k or '梧桐' in k or '悬铃' in k):
  if (abs(x)<21 and -171<y<-123) or (-325<y<-160 and abs(x)<57) or (abs(x)<8 and 389<y<410):remove(o)
M=b.data.materials
def make(name,color,metal,rough):
 m=M.new(name);m.use_nodes=True;t=m.node_tree;p=next(i for i in t.nodes if i.type=='BSDF_PRINCIPLED')
 rgba=tuple((q/255)**2.2 for q in bytes.fromhex(color))+(1,)
 m.diffuse_color=rgba;p.inputs[0].default_value=rgba;p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if name in ['cast','basalt','porphyry','jasper','blackbronze','silver','skyglass','coolglass']:
  def n(tag,x,y):
   a=t.nodes.new('ShaderNode'+tag);a.location=(x,y);return a
  coord=n('NewGeometry',-1210,380);noise=n('TexNoise',-930,380);t.links.new(coord.outputs[0],noise.inputs[0])
  noise.inputs['Scale'].default_value={'cast':16,'basalt':88,'porphyry':54,'jasper':44,'blackbronze':32}.get(name,1.1)
  noise.inputs['Detail'].default_value=5
  ramp=n('ValToRGB',-580,420);t.links.new(noise.outputs[0],ramp.inputs[0])
  for e,f,a in zip(ramp.color_ramp.elements,[.78,1.21] if name=='cast' else [.48,1.57],[.29,.68]):
   e.color=tuple(min(1,v*f) for v in rgba[:3])+(1,);e.position=a
  t.links.new(ramp.outputs[0],p.inputs[0]);bump=n('Bump',-351,-215);t.links.new(noise.outputs[0],bump.inputs['Height'])
  bump.inputs['Distance'].default_value=.0015 if name=='cast' else .00031;bump.inputs['Strength'].default_value=.26;t.links.new(bump.outputs[0],p.inputs['Normal'])
for q in [('cast','897765',.63,.4),('blackbronze','514638',.6,.43),('basalt','263030',.23,.21),('jasper','693331',.12,.34),('porphyry','ad6755',.16,.36),('skyglass','506782',.61,.16),('coolglass','53687a',.49,.21),('deepglass','324456',.55,.19),('frame','44494e',.59,.33),('silver','a2a1a0',.49,.36),('pool','238797',.39,.14),('spray','c7e3ee',.12,.27),('rose','af8874',.1,.64)]:make(*q)
if not M.get('patina'):make('patina','4b5651',.63,.39)
coll={}
for name,(v,f,m) in pickle.load(open('improvements.bin','rb')).items():
 k='文治路天桥' if name.startswith('文治路') else '主楼群' if name.startswith(('主楼','E0')) else name.split(' · ')[0].split(' / ')[0]
 if k not in coll:coll[k]=b.data.collections.new(k);s.collection.children.link(coll[k])
 me=b.data.meshes.new(name);me.from_pydata(v,[],f)
 mats=list(dict.fromkeys(m))
 for a in mats:me.materials.append(M[a])
 me.polygons.foreach_set('material_index',[mats.index(i) for i in m]);me.update()
 o=b.data.objects.new(name,me);coll[k].objects.link(o)
 if name.startswith('sheng-xuanhuai') and '黑石座' not in name and '甬道' not in name:
  for p in me.polygons:
   if mats[p.material_index] in ['cast','blackbronze'] and len(p.vertices)<5:p.use_smooth=True
 if name.startswith(('主楼','E0','百年','饮水思源 · 花')):
  mod=o.modifiers.new('倒角','BEVEL');mod.width=.021;mod.segments=2;mod.limit_method='ANGLE'
random.seed(72)
for o in list(s.objects):
 if o.name.startswith('乔木') and 20<abs(o.location.x)<73 and -162<o.location.y<-120:
  if -159<o.location.y<-147:remove(o)
  else:o.data=b.data.meshes['Plane0']

def tree(x,y,z,h,col):
 me=b.data.meshes.get(random.choice(['Alder','Beech','Plane0']));o=b.data.objects.new('列植乔木',me);coll[col].objects.link(o);o.location=(x,y,z);o.scale=(h*.87,h*.87,h);o.rotation_euler.z=random.uniform(0,6)
for t in [-1,1]:
 for i in range(6):tree(34+i*4.05,-239+t*4.8,3.95,random.uniform(5.8,8.1),'sheng-xuanhuai')
 for i in range(5):tree(t*15.4,-137-i*2.49,3.98,random.uniform(9,13),'主楼群')
 for i in range(5):tree(t*13.93,-282-6.6*i,4,random.uniform(4.1,6.6),'主楼群')
 for i in range(4):tree(t*8.2,391+5*i,-5,random.uniform(8.5,12.5),'饮水思源')
 for i in range(5):tree(t*15,-275-5*i,3.82,random.uniform(6,11),'主楼群')
for t in [-1,1]:
 for x in range(22,68,8):
  tree(t*x,-141,3.96,random.uniform(12,17),'主楼群')
  tree(t*x,-161,3.96,random.uniform(11,15),'主楼群')
walkers=[a for a in s.objects if a.name.startswith('师生')]
for j in range(21):
 ob=random.choice(walkers).copy();coll['文治路天桥'].objects.link(ob)
 ob.location=(random.uniform(-6.3,6.3),random.uniform(-161,-145),8.65) if j<6 else (random.uniform(-10.7,10.7),random.uniform(-213,-171),9.39)
for name in ['E01 · 双向门框与核心筒','E02 · 顶部挑空 / 悬吊圆厅']:
 s.objects[name]['参考']='索引11、15、19–22号与 DJI_0837、0838、0840、0860'
s['优化说明']='使用新增照片和原航拍估算轮廓与标高。题字取自影像。雕塑为照片近似建模。'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('xingqing-campus_review.blend'),compress=True)
exec(compile(open('pairs.py',encoding='utf8').read(),'pairs.py','exec'))

