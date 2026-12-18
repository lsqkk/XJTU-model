p='model.py'
s=open(p,encoding='utf8').read().replace("strip(pt(5.98),pt(5.98,a+pi/56),3.95,3.82,.55,'pave')","mesh([(*pt(r,b),z) for z in [3.94,4.49] for r,b in [(4,a),(7.94,a),(7.94,a+pi/56),(4,a+pi/56)]],[faces[i] for i in [0,1,3,5]],'pave')").replace("-38.35,j*3.87","-38.294,j*3.87").replace("box(0,-62,4,6,7,.5","box(0,-62,4,6,7,.52").replace("bar((x,y,z+.76),(x,y,z+1.42),.19,C(['ink','white','red','blue','beige']))","""shirt=C(['ink','white','red','blue','beige'])
 bar((x,y,z+.76),(x,y,z+1.42),.166,shirt,8,1.2)
 for side in [-1,1]:
  bar((x+.18*side,y,z+1.36),(x+.25*side,y-side*.1,z+1.02),.067,shirt)
  bar((x+.25*side,y-side*.1,z+1.02),(x+.21*side,y+.11-side*.1,z+.81),.056,'stone')""")
open(p,'w',encoding='utf8').write(s)
p='detail.py'
s=open(p,encoding='utf8').read().replace('7.9,2.46','7.9,2.46').replace('1.34,.09,3.76','1.34,.031,3.76').replace('-38.35,j*3.87','-38.279,j*3.87')
s=s[:s.index('for x,y,w,d,h in')] + s[s.index('for a,t in ways:'):]
open(p,'w',encoding='utf8').write(s)
p='build.py'
s=open(p,encoding='utf8').read().replace(' socket(p,0,tex)',""" if key=='soil':
  im=node('TexImage',-520,960);im.image=b.data.images.load(os.path.abspath('sedum.jpg'));im.image.pack()
  dist=node('VectorMath',-1000,1050);dist.operation='SCALE';socket(dist,0,noise.outputs[1]);socket(dist,'Scale',3.9)
  add=node('VectorMath',-830,950);add.operation='ADD';socket(add,0,pos);socket(add,1,dist.outputs[0])
  scale=node('VectorMath',-690,900);scale.operation='SCALE';socket(scale,0,add.outputs[0]);socket(scale,'Scale',.042);socket(im,0,scale.outputs[0])
  mix=node('MixRGB',-300,610);socket(mix,0,.66);socket(mix,1,tex);socket(mix,2,im.outputs[0]);tex=mix.outputs[0]
 socket(p,0,tex)""").replace("for i in [1,120,185,290]","for i in [185,290]").replace("S.cycles.samples=8","S.cycles.samples=32").replace("S.render.filepath='//frames/'","""S.render.filepath='//frames/'
S['地图数据']='© OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright'
S['说明']='航拍估算复原，教三楼为规划示意，非测绘成果。'
for fr,label in [(1,'广场与教三楼 · 规划'),(85,'东立面'),(169,'南入口'),(241,'钱学森图书馆')]:S.timeline_markers.new(label,frame=fr)
for fontdata in list(b.data.fonts):
 if not fontdata.users and fontdata.filepath!='<builtin>':b.data.fonts.remove(fontdata)
""")
open(p,'w',encoding='utf8').write(s)

