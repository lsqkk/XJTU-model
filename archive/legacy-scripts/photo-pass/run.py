import bpy as b,sys,json,math,os
from pathlib import Path
root=Path('photo_pass').resolve()
s=b.context.scene
tag,*views=sys.argv[sys.argv.index('--')+1:]
def layer(name):
 c=b.data.collections.new('PR · '+name);s.collection.children.link(c);return c
cc=layer('固定机位')
cams={}
for name,(x,y,z,a,t,f) in json.loads((root/'cams.json').read_text()).items():
 d=b.data.cameras.new(name);d.lens=f*36/768;d.clip_end=6000
 o=b.data.objects.new('PR · DJI 0'+name,d);cc.objects.link(o)
 o.location=(x,y,z);o.rotation_euler=(math.pi/2+t,0,-a);cams[name]=o
s.render.resolution_x=1152;s.render.resolution_y=648;s.render.resolution_percentage=100
b.context.preferences.filepaths.save_version=0;s.render.image_settings.file_format='PNG';s.render.use_persistent_data=True
s.cycles.samples=16;s.cycles.max_bounces=4;s.cycles.use_denoising=True
s.render.use_motion_blur=False
s.camera=cams['828-0']
d=b.data.cameras.new('walk');d.lens=38;o=b.data.objects.new('PR · 南馆步行视角',d);cc.objects.link(o);cams['walk']=o;o.location=(-1,-63,6.15);o.rotation_euler=(1.76,0,-.04)
if tag!='before':exec((root/'pass.py').read_text(encoding='utf-8-sig'))
if tag in ['before','after']:
 s.cycles.samples=48
 b.ops.wm.save_as_mainfile(filepath=str(root/(tag+'.blend')),compress=True)
 s.cycles.samples=16
for k in views or ['828-0','850-2','823-1','walk']:
 s.camera=cams[k];s.render.filepath=str(root/(tag+k+'.png'))
 if tag!='before':s.view_settings.exposure=cams[k]['EV']
 b.ops.render.render(write_still=True)


