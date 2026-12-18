from pathlib import Path
src=Path('apply2.py').read_text(encoding='utf8')
exec(src.split('for o in list')[0])
for o in list(s.objects):
 k=o.name;x,y,z=o.location
 if k.startswith('15 '):
  cut(o,lambda x,y,z:x>0 and y<-300);o.name='15 东南田径场（北侧）与西区球场'
 if k.startswith('17 校园建筑 / ') and any(q in k for q in ['南洋书院 东7舍','南洋书院 东8舍','青年教师公寓3#','东区水房','彭康书院 东18','东10舍','东13舍','东15舍']):print('replace',k);remove(o);continue
 if k.startswith('乔木') and (49<x<238 and -592<y<-331 or 239<x<306 and -578<y<-508):remove(o)
helper=Path('south_apply.py').read_text(encoding='utf8')
exec(helper[helper.index("exec('M="):helper.index("for q in [('travertine")].replace("'garnet','sandred','slate','lotus'","'drygrass','turf','pile','rubber','court','clay'").replace("'garnet':59","'drygrass':.136,'turf':13,'pile':13,'garnet':59"))
for q in [('terracotta4','9a4e44',.12,.44),('skin4','ae7252',0,.5),('turf','163923',0,.85),('pile','193c26',0,.89),('chalk','ced2c4',0,.83),('court','547d6a',0,.79),('rubber','994f51',0,.74),('clay','c18c83',0,.75),('drygrass','897344',0,.96),('cage','1e4539',.47,.55)]:make(*q)
for key in ['court','clay','rubber','turf','pile','drygrass']:
 t=M[key].node_tree
 for n in t.nodes:
  if n.type=='VALTORGB':
   for e,mul in zip(n.color_ramp.elements,[.72,1.24] if key=='drygrass' else [.84,1.1]):
    e.color=tuple(c*mul for c in M[key].diffuse_color[:3])+(1,)
  if n.type=='BSDF_PRINCIPLED':n.inputs['Specular IOR Level'].default_value=.18
  if n.type=='TEX_NOISE' and key in ['rubber','court','clay']:n.inputs['Scale'].default_value=5
exec(helper[helper.index("coll={}"):helper.index("random.seed")].replace('south.bin','field4.bin'))
random.seed(913)
def plant(x,y,h,typ=None):
 m=b.data.meshes[typ or random.choice(['Plane0','Alder','Beech','Plane2'])]
 o=b.data.objects.new('场边乔木',m);coll['东南球场'].objects.link(o)
 o.location=(x,y,3.84);o.rotation_euler.z=random.random()*6.28;o.scale=(h*.86,h*.86,h)
for x,y1,y2,d in [(186,-537,-357,6),(226,-546,-352,6),(239,-537,-362,5.8),(65,-473,-356,5.5),(46,-474,-401,5.6),(80,-392,-361,5.3),(166,-579,-548,5),(88,-537,-512,5)]:
 for j in range(int((y2-y1)/d)):
  plant(x+random.uniform(-.88,.88),y1+j*d,random.uniform(10,16))
for a,c,y in [(65,218,-543),(53,220,-334),(91,161,-553),(248,293,-505),(245,303,-456),(248,307,-407),(248,300,-364)]:
 for x in range(a,c,6):plant(x,y+random.uniform(-1.3,1.3),random.uniform(9,17))
for y in [-378,-432,-489,-521,-559]:
 for j in range(6):plant(242+j*1.6,y+random.uniform(-6,5),random.uniform(12,19),'Plane0')
for j in range(18):
 plant(187,-537+10*j,random.uniform(13.5,18.5),'Plane0')
for j in range(14):plant(69,-471+j*8,random.uniform(10.5,15.5),'Plane0')
for j in range(18):plant(53+5.6*j,-590,random.uniform(10,15),'Alder')
for img in b.data.images:
 if img.packed_file:img.use_fake_user=True
s['东南足球场参考']='DJI_0844 及 DJI_0845 多角度，结合本地路网估算。'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('xingqing-campus_southeast-review.blend'),compress=True)
exec(compile(Path('pairs4.py').read_text(encoding='utf8'),'pairs4.py','exec'))
