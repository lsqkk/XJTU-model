import bpy as b,math,sys,os,json,random
from pathlib import Path
from mathutils import Vector
s=b.context.scene
root=Path('heritage').resolve()
tag,*requested=sys.argv[sys.argv.index('--')+1:]
def layer(name):
 c=b.data.collections.new('H2 · '+name);s.collection.children.link(c);return c
cc=layer('复核相机')
views={'Stone':((.06,412,-3.15),(0,399,-.05),68,3,4,'7'),
'Pool':((-6.9,411.8,-3.14),(0,399,-1.34),30,4,3,'8'),
'Museum':((47,-511.4,5.82),(63,-509.55,8.47),27,4,3,'mus3'),
'Hall':((-.9,-555,5.77),(0,-485,19),28,3,4,'center3'),
'Gate':((3,501,24),(0,429,-1.9),29,2,1,'gate'),
'E':((8,-117,7),(0,-240,66),64,9,16,'22')}
if (root/'air.json').exists():views.update(json.loads((root/'air.json').read_text()))
cams={}
for k,(loc,target,f,w,h,ref) in views.items():
 d=b.data.cameras.new('H2 '+k);d.lens=f;d.clip_end=4000
 o=b.data.objects.new('H2 · '+k,d);cc.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 if k=='Air':
  from mathutils import Matrix
  o.rotation_euler=(Matrix(json.loads((root/'poses.json').read_text())['1174'][1]) @ Matrix.Diagonal(Vector((1,-1,-1)))).to_euler()
 o['ref']=ref;o['aspect']=f'{w}:{h}';cams[k]=o
def setup(k):
 s.camera=cams[k];w,h=views[k][3:5];size=576 if tag in ['test','try','proof'] else 960
 s.render.resolution_x=round(size*w/max(w,h));s.render.resolution_y=round(size*h/max(w,h))
s.render.use_persistent_data=True;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.cycles.samples=6 if tag in ['test','try','proof'] else 16;s.cycles.use_denoising=True
if tag not in ['before','test']:exec((root/'look.py').read_text(encoding='utf-8-sig'))
if tag=='after':
 setup('Stone');s.cycles.samples=48;s.render.use_persistent_data=False
 s.render.filepath='//heritage/render_'
 b.ops.wm.save_as_mainfile(filepath=str(root/'candidate.blend'),compress=True,relative_remap=True)
 s.cycles.samples=16;s.render.use_persistent_data=True
for k in requested or views:
 if tag not in ['test','before']:water.hide_render=(k!='Pool')
 setup(k);s.render.filepath=str(root/(tag+k+'.png'));b.ops.render.render(write_still=True)




