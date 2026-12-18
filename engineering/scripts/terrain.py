# Scene in metres. Approximate longitudinal profile, anchored to the north entrance steps.
def ground(y):
 if y<-130:return 3.8
 if y<-64:return .8+(-64-y)*3/66
 if y<440:return -y/80
 return -5.5
def plaza(y):return 2.78+(-75-y)*.016
def floor(x,y):
 if -125<y<-74 and abs(x)<69.5:return plaza(y)+.2
 return ground(y)
# Preserve planar roofs and horizontal floor slabs. Only the foundation follows grade.
for name,(V,F,M) in data.items():
 code=name[:2]
 if name.startswith('tree') or code in ['16','21','26']:continue
 if code=='10':
  for i,(x,y,z) in enumerate(V):V[i]=(x,y,z+plaza(y))
 elif code=='22':
  for i,(x,y,z) in enumerate(V):V[i]=(x,y,z+3.32 if z>.1 else ground(y)-.3)
 elif code in ['11','12','15','19','23','25']:
  for i,(x,y,z) in enumerate(V):
   if code=='12' and y>-72:continue
   V[i]=(x,y,z+(floor(x,y)-.2 if code=='12' else ground(y)))
 elif code=='08':
  for i,(x,y,z) in enumerate(V):
   if z<.2:V[i]=(x,y,z+ground(y)-.22)
 elif code=='14':
  for i,(x,y,z) in enumerate(V):V[i]=(x,y,z+3.8)
 elif code in ['13','20']:
  for i,(x,y,z) in enumerate(V):V[i]=(x,y,z+ground(198 if code=='13' else 600))
 elif code in ['17','18','27']:
  for i,(x,y,z) in enumerate(V):
   if code=='17':offset=ground((min(y,440)//60)*60+30) if not name.endswith('附楼') else ground(y)
   else:offset=ground(y)
   V[i]=(x,y,z+offset if z>.01 else ground(y)-.6)
 elif code in ['01','02','04','05','07','09','24']:
  for i,(x,y,z) in enumerate(V):
   if z<=.1:V[i]=(x,y,ground(y)-.15)
group('16 校园地面')
v.clear();m.clear();f.clear()
for a,b1 in zip([-3300,-130,-64,440],[-130,-64,440,3300]):
 mesh([(x,y,ground(y)-.028) for x,y in [(-3250,a),(3250,a),(3250,b1),(-3250,b1)]],[(0,1,2,3)],'lawn')
group('28 南广场挡墙与南北馆高差')
for s in [-1,1]:
 box(s*39.5,-74.6,.94,59,.45,2.04,'stone')
 box(s*39.5,-74.6,2.98,59,.57,.09,'pave')
 for i in range(16):
  y=-74.1+i*.52;z=2.96-i*.135
  box(s*16,y,ground(y)-.1,11,.53,max(.06,z-ground(y)+.1),'pave')
 for x in [10.42,21.55]:
  bar((s*x,-74.4,3.85),(s*x,-65.6,1.58),.046,'metal')
  for i in range(9):cyl(s*x,-74.4+i*1.08,2.91-i*.275,.047,.95,'metal')
 for i in range(15):box(s*(23+i*2.97),-73,1.35,2.95,2.66,1.86,'shade')
 for x in [11,15,19]:
  box(s*x,104,-1.46,3.86,4.6,1.69,'stone');box(s*x,104,.24,3.72,4.5,.51,'shade')
box(0,-68.35,1.15,6,13.55,3.345,'pave')
for j in range(10):box(0,-75.32-j*.38,1.98,6+j*.36,.395,2.48-j*.15,'pave')
box(0,103.91,-1.5,23.9,4.7,1.65,'pave')
for i in range(10):box(0,106.47+i*.44,-1.5,24,.45,1.52-i*.148,'pave')
# Stepped connector between atria
for i in range(12):box(0,37+i*.35,-.42,5,.36,2.32-i*.15,'pave')
group('29 步道与场地')
for s in [-1,1]:
 box(s*77,-160,3.78,7,54,.11,'pave')
 for y in [-166,-186]:
  box(s*19,y,3.94,15,15,.04,'grass')
  for j in range(4):box(s*(13+4*j),y,4,.15,15,.04,'pave')
 for y in [-114,-90]:
  box(s*71,y,3.65,2,20,.11,'pave')
 for i in range(16):
  y=-129+i*4
  if i<2:continue
  box(s*70,y,ground(y),2,4,.18,'pave')
for y in range(-218,-142,8):box(0,y,3.95,38,.12,.03,'stone')
# Separate near and distant canopies and keep them out of the gate openings.
trees[:]=[t for t in trees if not (abs(t[1])<25 and (94<t[2]<149 or 418<t[2]<647)) and not (abs(t[1])<76 and -124<t[2]<-72)]
for s in [-1,1]:
 for i in range(8):tree(s*U(22,36),U(104,119),U(8,14),0,1)
 for i in range(22):tree(s*U(75,119),U(-48,1),U(4,12),0,1)
 for i in range(46):tree(s*U(30,122),U(141,249),U(10,18),C([0,1,4]),1)
 for i in range(15):tree(s*U(31,61),U(-397,-314),U(8,14),1,1)
trees[:]=[(n,x,y,h,a,k,ground(y)) for n,x,y,h,a,k in trees]

