mon=edit('饮水思源 · 花',north);gear=edit('饮水思源 · 齿',north);basin=edit('饮水思源 · 海',north,['spray','porphyry'])
# Side and face panels traced independently from still 26. Fade to splash zone below the crop.
stone=material('红花岗岩 · 26号侧缝与泛碱',(.36,.13,.08))
u=height(x,-1.15,1.15);v=height(y,397.85,400.15);h=height(z,-3.94,-2.135)
top=linear(u,-4/1000,.571);front=photo('26',linear(u,-143/462,361/462),add(top,times(inv(h),.214)))
side=photo('26',linear(v,80/462,132/462),linear(inv(h),.212,.568))
axis=node('SeparateXYZ',Vector=node('NewGeometry').outputs['Normal']).outputs[0]
sample=mix(front,side,mathop(axis,'ABSOLUTE',0))
grain=ramp(noise(pos,133,3),(.13,.038,.021),(.57,.24,.16),.27,.72)
wet=inv(height(z,-3.96,-3.61))
col=mix(grain,sample,times(height(z,-3.65,-3.46),.79))
link(p.inputs[0],mul(mul(col,(.46,.39,.31,1),wet),ao(.18,.49)))
link(p.inputs['Roughness'],mix(ramp(noise(pos,4),.32,.58),(.18,.18,.18,1),wet));detail(.0016)
rose=material('碑身 · 火烧面与压檐积尘',(.34,.126,.07))
grain=ramp(noise(pos,100),(.13,.032,.02),(.58,.242,.132))
stain=ramp(noise(scale(pos,(13,13,.68)),1),.48,1.12)
lip=inv(height(z,.04,.34))
link(p.inputs[0],mul(mul(mul(grain,stain,.65),ao(.24,.7)),(.63,.49,.39,1),times(lip,inv(height(z,-1.68,-1.29)))))
detail(.0022,120);swap(mon,'porphyry',rose)
# Cream stone sampled from an unlettered strip of 7. Keep the editable relief lettering.
jade=material('题字板 · 米色石脉及铜盐',(.75,.62,.42))
u=height(x,-.413,.413);h=height(z,-1.48,.08)
strip=photo('7',linear(u,24/750,330/750),linear(inv(h),.214,.507))
drain=times(inv(height(z,-1.48,-1.1)),ramp(noise(scale(pos,(23,23,1.1)),1),.03,.38))
link(p.inputs[0],mul(mul(mul(strip,(.32,.5,.32,1),drain),ao(.066,.68)),(.99,.9,.82,1)))
detail(.00054,65);swap(mon,'ivory',jade)
def bronze(name,low,high):
 m=material(name,low,.46,.63)
 flow=noise(scale(pos,(6,6,1.73)),1)
 col=ramp(flow,low,high,.34,.68);col=mul(col,ramp(noise(pos,73),.7,1.15))
 link(p.inputs[0],mul(col,ao(.12,.58)));link(p.inputs['Roughness'],ramp(flow,.33,.68));detail(.0011,69);return m
cast=bronze('铸铜 · 青绿氧化',(.036,.035,.03),(.103,.156,.125))
dark=bronze('字口与深铜',(.018,.016,.011),(.068,.105,.074))
brass=material('压檐包角 · 旧黄铜',(.74,.56,.29),.38,.57)
swap(mon,'patina',cast);swap(mon,'gold',brass);swap(mon,'cut',dark)
for k in ['cast','blackbronze','patina']:swap(gear,k,cast if k=='cast' else dark)
grout=material('灰缝',(.061,.037,.029),.82)
start()
for j in range(4):
 a=j*pi/2
 def face(u,r,z,w,d,h,m):box(u*cos(a)-r*sin(a),399+u*sin(a)+r*cos(a),z,w,d,h,m,a)
 face(0,1.128,-3.93,2.258,.009,1.79,grout)
 for k in range(3):
  for t in (-1,1):face(.568*t,1.138,-3.927+k*.597,1.127,.021,.588,stone)
 # Mitred surround and a shadow recess behind the marble.
 for t in (-1,1):face(t*.478,.575,-1.46,.133,.055,1.512,rose)
 face(0,.575,.075,1.092,.055,.198,rose)
 face(0,.576,-1.621,1.075,.054,.147,rose)
 face(0,.567,-2.128,.009,.015,.278,grout)
finish('分块石板与碑框',north,.0035)
# Raised rib detail on the metal books and face of the pedestal.
start()
for j in range(4):box(.19,399.193,1.814+j*.064,.255,.024,.012,dark)
for dx in [-.24,-.12,-.02]:
 for z0 in [1.871,2.19,2.224]:box(dx,399.193,z0,.078,.027,.017,cast)
for z0 in [.725,.988]:box(0,399.201,z0,.75,.038,.025,cast)
finish('书脊与铁砧压边',north,.003)
rim=material('池岸 · 湿润红石',(.24,.074,.042))
wash=ramp(noise(scale(pos,(8,8,.5)),1),.59,1.19)
link(p.inputs[0],mul(mul(ramp(noise(pos,116),(.119,.041,.027),(.415,.18,.119)),wash),ao(.23,.65)))
link(p.inputs['Roughness'],ramp(noise(pos,2.34),.105,.42));detail(.00081,89);swap(basin,'porphyry',rim)
pool=material('池水 · 树影与涟漪',(.016,.055,.051),.105,.28)
link(p.inputs['IOR'],1.333);link(p.inputs['Coat Weight'],.72);detail(.016,5.4);swap(basin,'pool',pool)
cyan=material('池内釉面',(.014,.242,.351),.26)
start()
def edge(a,r,z):
 d=5.82+.72*cos(4*a)+r
 return (d*cos(a),399+d*sin(a),z)
for i in range(192):
 a=i*tau/192;b1=(i+1)*tau/192
 poly([edge(t,-.354,h) for t,h in [(a,-4.403),(b1,-4.403),(b1,-4.241),(a,-4.241)]],[(0,1,2,3)],cyan)
 if i%4==0:bar(edge(a,-.33,-4.12),edge(a,.33,-4.12),.009,grout)
box(0,399,-4.38,3.49,3.49,.217,cast,0,1.028)
finish('池壁和水线',north)
# Fine intermittent droplets in place of opaque polygon tubes. Hide the pump for the dry portrait.
drop=material('雾滴',(.58,.71,.74),.1,.23);p.inputs['Transmission Weight'].default_value=.39
p.inputs['Alpha'].default_value=.61
start()
for i in range(4):
 a=tau*i/4;xc=4.61*cos(a);yc=399+4.61*sin(a)
 for j in range(18):
  r=R.uniform(.12,.6);ang=R.random()*tau;H=R.uniform(1.5,3.65)
  for k in range(75):
   t=(k+R.random())/75;dr=.012+.08*t
   q=Vector((xc+r*t*cos(ang)+R.gauss(0,dr),yc+r*t*sin(ang)+R.gauss(0,dr),-4.34+4*H*t*(1-t)))
   bar(q,q+Vector((0,0,R.uniform(.017,.079))),R.uniform(.004,.021),drop,4,.75)
finish('间歇喷流',water)
water.hide_render=True;water.hide_viewport=True


