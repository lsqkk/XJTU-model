from pathlib import Path
exec(Path('axis3/detail.py').read_text(encoding='utf-8-sig'))
collection('复核相机')
views={'Paint':((1.8,450,-4.16),(-.6,442,-5.23),47,16,9),'Parked':((-16,133,1.1),(-2,143,-.4),32,16,9),'Sign':((4,-598,5.69),(0,-580,5.76),27,16,9),'Bikes':((-6.23,116.4,.117),(-11.78,111.88,-.56),32,16,10),'Bikes2':((10.56,117,.26),(15,112,-.51),34,16,10),'Front':((-2,140,5.12),(0,103,8.15),32,16,10),'View':((-4.6,164,.032),(2,208,7.5),25,16,10),'Bench':((-125,211,.4),(-126,220,-1.65),47,16,10),'Entry':((-2,119,.2),(0,103,6),24,4,3),'Riverside':((91,156,1.1),(96,164,-.8),26,4,3),'Letters':((-.6,127,3.27),(0,102.9,7.6),29,4,3),'Torch':((5.3,114,1.93),(10.6,104.85,3),59,4,5),'Books':((-5,114,1.93),(-10.55,104.85,2.81),63,4,5),'Muse':((-3.4,218.7,3.37),(0,211.6,3.13),65,3,4),'Bank':((101.4,171,3.45),(96,163,-.82),31,16,10),'North':((-10,467,1.8),(0,431,-1.15),36,16,9),'South':((8,-605,6.1),(0,-580,6),38,16,9),'Lib':((-18,-88,18),(0,-20,26.8),29,4,3),'LibN':((13,148,6),(0,100,9),30,16,9),'Walk':((3,-56,6.32),(0,-39,8.32),30,4,3),'Garden':((-112,221,7),(-119,204,-2),31,4,3),'Plaza':((-11,256,5.3),(0,207,11),40,4,5),'Lake':((-11.5,151,.06),(0,205,5.1),30,4,3),'Atrium':((0,-291,26),(0,-261,23),30,4,3)}
cs={o.name.split(' · ')[1]:o for o in s.objects if o.type=='CAMERA' and o.name.startswith('X3 · ')}
for k,(a,t,f,w,h) in views.items():
 d=b.data.cameras.new(k);o=obj(k,d);o.location=a;o.rotation_euler=(Vector(t)-Vector(a)).to_track_quat('-Z','Y').to_euler();d.lens=f;d.clip_end=4000;o['aspect']=str(w)+':'+str(h);cs[k]=o
for k in ['Hall','Museum','Gate','Air']:
 cs[k]=b.data.objects['H2 · '+k]
def setup(k,size):
 s.camera=cs[k];w,h=map(int,cs[k]['aspect'].split(':'));s.render.resolution_x=round(size*w/max(w,h));s.render.resolution_y=round(size*h/max(w,h))
tag,*ks=sys.argv[sys.argv.index('--')+1:]
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
if tag=='done':
 setup('Pool',1400);s.render.filepath='//axis3/render_';s.cycles.samples=48;s.render.use_persistent_data=False
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D.parent/'x4.blend'),compress=True)
s.render.use_persistent_data=True;s.cycles.samples=7 if tag=='done' else 4;s.cycles.use_denoising=True
for k in ks:
 setup(k,(1000 if k in ['Muse','Crown','Bridge','Lake','Pool','Plaza','Head','Bank'] else 860) if tag=='done' else 580)
 s.render.filepath=str(D/(tag+k+'.png'));b.ops.render.render(write_still=True)





