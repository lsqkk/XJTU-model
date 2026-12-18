cams=collection('复核机位')
views={'Tip':((6,192,28),(0,208,27.1),57,3,4),'TipN':((-6,224,29),(0,208,27.1),57,3,4),'Square':((-22,235,28),(0,203,-1.4),31,4,3),'Crown':((18,-110,9),(0,-239,76),105,1,1),'Pool':((0,132,6),(0,205,11),45,4,3),'Bridge':((105,175,11),(96,164,-1.6),39,4,3),'Head':((-.4,-46.6,6.52),(0,-43.31,6.83),77,4,5),'Q':((.06,-47.1,6.73),(0,-43.7,5.94),27,3,4),'Side':((-2.63,-45.05,6.46),(0,-43.31,6.75),65,4,5),'E':((13,-103,7),(0,-239,75),100,4,5),'Tower':((.1,253,1.4),(0,207,13),39,3,5),'Park':((0,53,141),(0,197,-2),26,16,9),'Stone':((-5.55,-79.9,5.96),(-5.54,-84,5.18),41,4,3),'Goddess':((-6,223,2),(0,211,2.67),56,3,4),'East':((67,133,73),(104,191,-2),34,4,3),'West':((-73,173,52),(-115,201,-2),38,4,3)}
def cam(k):
 a,b1,f,w,h=views[k];d=b.data.cameras.new(k);o=obj(k,d);o.location=a;o.rotation_euler=(Vector(b1)-Vector(a)).to_track_quat('-Z','Y').to_euler();d.lens=f;d.clip_end=4000;o['aspect']=str(w)+':'+str(h);return o
cs={k:cam(k) for k in views}
def setup(k,size):
 s.camera=cs[k];w,h=views[k][-2:];s.render.resolution_x=round(size*w/max(w,h));s.render.resolution_y=round(size*h/max(w,h))
tag,*ks=sys.argv[sys.argv.index('--')+1:]
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
if tag=='final':
 setup('Q',1200);s.render.filepath='//axis3/render_';s.cycles.samples=48;s.render.use_persistent_data=False
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D.parent/'x3-plus.blend'),compress=True)
s.render.use_persistent_data=True;s.cycles.samples=8 if tag=='final' else 4;s.cycles.use_denoising=True
for k in ks:
 setup(k,(1000 if k in ['Head','Side','Pool','Square','Crown','Park'] else 864) if tag=='final' else 520);s.render.filepath=str(D/(tag+k+'.png'));b.ops.render.render(write_still=True)



