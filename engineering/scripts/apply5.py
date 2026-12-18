import bpy as b,os,random,pickle
from pathlib import Path
s=b.context.scene;M=b.data.materials
data=pickle.load(open('ring5.bin','rb'))
print(list(data))
for o in list(s.objects):
 x,y,z=o.location
 if o.name in data or o.name.startswith('主楼E南侧') or ('乔木' in o.name and abs(x)<23 and -327<y<-259):
  b.data.objects.remove(o,do_unlink=True)
coll={};coll['主E环廊']=b.data.collections.new('主E环廊');s.collection.children.link(coll['主E环廊'])
for name,(v,f,m) in data.items():
 me=b.data.meshes.new(name);me.from_pydata(v,[],f)
 mats=list(dict.fromkeys(m))
 for a in mats:me.materials.append(M[a])
 me.polygons.foreach_set('material_index',[mats.index(i) for i in m]);me.update()
 if me.validate():print('repaired',name)
 o=b.data.objects.new(name,me)
 c=coll['主E环廊'] if name.startswith('主E环廊') else b.data.collections['文治路天桥' if name.startswith('文治路') else '主楼群']
 c.objects.link(o)
 if name.startswith(('主楼','E0','主E环廊 · 玉佩','主E环廊 · 主C')):
  mod=o.modifiers.new('石材收边','BEVEL');mod.width=.016;mod.segments=2;mod.limit_method='ANGLE'
random.seed(851)
c=coll['主E环廊']
def plant(x,y,z,h,m):
 o=b.data.objects.new('环庭乔木',b.data.meshes[m]);c.objects.link(o);o.location=(x,y,z);o.scale=(h*.88,h*.88,h);o.rotation_euler.z=random.uniform(0,6)
plant(9,-280,4.46,22.8,'Plane0');plant(12,-289,4.46,19.6,'Plane2')
plant(-9,-280,4.46,8.2,'Alder');plant(-12,-289,4.46,7.3,'Beech')
for t in [-1,1]:
 for j in range(3):plant(t*7,-317+j*4,4.47,random.uniform(4,6.2),'Alder')
 for j in range(5):plant(t*(24+j*6),-314,4.28,random.uniform(4.6,8.7),'Beech')
walkers=[a for a in s.objects if a.name.startswith('师生')]
for x,y,z in [(-5,-260,9.37),(2,-267,9.41),(1,-303,9.37),(-4,-302,9.37),(23.4,-284,9.37),(-23.4,-286,9.37),(-8,-255,3.96),(3,-256,3.96),(-2,-312,4),(3,-326,4),(2,-286,3.97)]:
 o=random.choice(walkers).copy();c.objects.link(o);o.location=(x,y,z)
for y,z,w,energy in [(-232,12.23,5,420),(-239,12.23,5,490),(-246,12.23,5,420),(-255,8.53,6,325)]:
 l=b.data.lights.new('环廊 · 顶棚反射','AREA');l.energy=energy;l.shape='RECTANGLE';l.size=w;l.size_y=4;l.color=(1,.922,.834)
 o=b.data.objects.new('廊灯',l);c.objects.link(o);o.location=(0,y,z)
for img in b.data.images:
 if img.packed_file:img.use_fake_user=True
s['主E南庭参考']='DJI_0840 与 DJI_0846，二楼与北侧平台统一至9.36。咖啡店外观及台阶数为推定。'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('xingqing-campus_before-statue.blend'),compress=True)
exec(compile(Path('pairs5.py').read_text(encoding='utf8'),'pairs5.py','exec'))
