collection('实景复核')
views={
'Engineering':((-60,-9.381,2.67),(-82.4,-18.37,11.36),21,.87),
'ENorth':((-91,5.93,2.6),(-83,-10,9.26),21,.91),
'EEntrance':((-65,-1.74,2.63),(-78,-10,5.05),30),
'ETop':((-33,24,75),(-106,-27,9),33),
'Jiao':((12,85,74),(110,38,9),32),
'Net':((41,17,34),(102,35,11),32),
'JiaoTop':((110,45,139),(110,45,0),42,1),
'Campus':((-41,97,132),(96,-55,8),31),
'Yifu':((36,-95,6.08),(95,-101,19.08),27),
'YifuAir':((37,-20,62),(105,-100,15),37),
'YifuTop':((106,-73,178),(106,-71,9),36,.8),
'YifuTip':((56,-130,49),(101,-103,30),46),
'Roof':((132,-270,96),(189,-207,16),31),
'EastPark':((88,128,85),(103,197,-2),34),
'WestPark':((-78,180,60),(-119,204,-2),38),
'Wenzhi':((38,-99,36),(0,-139,6),34),
'Spine':((4,-137,11),(0,-239,41),24,.92),
'Print':((25,-114.32,5.11),(36,-111.73,7.02),36,.82),
'Paper':((-30,-123,5.67),(-36,-112,6.31),45),
'Fire':((-33,-77.5,5.69),(-36,-88,6.14),42),
'Compass':((24,-94,6.36),(36,-88.7,5.91),45),
'Plan':((1,-139,107),(0,-100,4),36),
'Stairs':((-6,-106,5.82),(0,-136,7.3),35),
'Bridge':((89.3,158.5,-.22),(96,163.5,-.49),27),
'Pool':((-2,146,.47),(.83,189,5.96),23),
'Goddess':((-2.56,217.7,2.97),(0,211.45,2.62),39,.85),
'Rocket':((7,113,2.52),(10.94,104.9,3.64),42,.81),
'Gear':((-8.6,112.4,2.02),(-10.54,104.9,3.08),49,.8),
'Peng':((-130,204,-.82),(-138,205,-.91),45,1),
'East':((395,-157.2,5.61),(376,-156.51,5.96),27),
'WestFood':((141.6,-187.95,5.659),(161.6,-202.54,5.659),34.5,1.5),
'EastFood':((235,-196,5.67),(214,-211,9.13),25),
'Inside':((-3.36,94.03,2.61),(3.98,98.34,3.14),17),
'Math':((0,258.82,-1.85),(0,289,-1.85),76.5,.79),
'MathWing':((-17,226,32),(2,298,6.55),25),
'MathPass':((.09,282.8,-1.59),(0,290,-1.584),26),
'WestAngle':((134,-199,5.514),(161,-205,9),29),
'South':((-5,-606,6.23),(0,-580,6.2),34),
'Library':((-1.2,-52.6,6.17),(0,-40,9.17),23)}
args=sys.argv[sys.argv.index('--')+1:];tag=args[0];size=int(args[1]);cams={}
for k,(a,t,f,*aspect) in views.items():
 d=b.data.cameras.new(k);o=obj(k,d);o.location=a;o.rotation_euler=(Vector(t)-Vector(a)).to_track_quat('-Z','Y').to_euler();d.lens=f;d.clip_end=3000;o['ratio']=aspect[0] if aspect else 1.6;cams[k]=o
cams['Math'].data.shift_y=.245
cams['WestFood'].data.shift_y=.164
def setup(k,w):
 s.camera=cams[k];ratio=s.camera['ratio'];s.render.resolution_x=round(w*min(1,ratio));s.render.resolution_y=round(w/max(1,ratio))
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
if tag in ['done','new']:
 setup('YifuAir',1920);s.cycles.samples=64;s.render.filepath='//x5/render_';s.render.use_persistent_data=False;b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(D.parent/'xingqing-campus.blend'),compress=True)
s.render.use_persistent_data=True;s.cycles.samples=8 if size>780 else 3;s.cycles.use_denoising=True
for k in args[2:]:
 setup(k,size if k in ['Print','Fire','Paper','Compass','YifuAir','Jiao','Plan','Yifu','YifuTip','Roof','WestFood','Math','MathPass','WestAngle'] else min(size,820));s.cycles.samples=(9 if k in ["Print","Fire","Paper","Compass","YifuAir","Jiao","Plan","Yifu","YifuTip","Roof","WestFood","Math","MathPass","WestAngle"] else 6) if tag in ['done','new'] else 3;s.render.filepath=str(D/(tag+k+'.png'));b.ops.render.render(write_still=True)
