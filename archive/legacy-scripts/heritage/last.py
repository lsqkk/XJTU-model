# North entrance: clear the sign, keep the avenues behind, weather the road markings and roof independently.
for o in list(land.objects):
 if o.data and o.data.name.startswith('梧桐') and o.location.y>436 and abs(o.location.x)<24:
  o.location.x*=1.33;o.scale.x*=.78;o.scale.y*=.78;o.scale.z*=.76
for sl in ['white','paint']:
 mark=instance('35 咸宁',sl,'北门 · 旧标线 '+sl)
 wear=ramp(noise(pos,1.61),.23,.82,.26,.76)
 link(p.inputs[0],mix((.077,.079,.083,1),original(p.inputs[0]),wear))
paving=instance('35 咸宁','road','北门 · 刹车带')
line=height(mathop(mathop(add(y,-459),'ABSOLUTE',0),'SUBTRACT',2.1),0,1.6)
link(p.inputs[0],mul(original(p.inputs[0]),(.72,.69,.66,1),times(inv(line),ramp(noise(pos,.53),.33,1.))))
top=instance('30 北门','roof','北门 · 瓷檐内侧积尘')
link(p.inputs[0],mul(original(p.inputs[0]),ramp(noise(pos,.81),.38,.74)))
dry=[material('檐上叶 '+str(i),v,.79) for i,v in enumerate([(.31,.151,.035),(.21,.081,.02),(.45,.272,.051)])]
start()
for j in range(1550):
 t=R.uniform(-.96,.96);r=R.betavariate(.58,.85)
 theta=(math.asin(12.7/14.737)*(1-r)+math.atan2(18.12,8.617)*r)*t
 radius=14.737+(5.145+.18*t*t)*r
 q=Vector((-sin(theta)*radius,443.337-cos(theta)*radius,3.518+R.random()*.018))
 a=R.random()*tau;d=R.uniform(.037,.107);u=Vector((cos(a)*d,sin(a)*d,.009));v=Vector((-u.y*.62,u.x*.62,0))
 poly([q-u,q+v,q+u,q-v,q+Vector((0,0,.021))],[(0,1,4,3),(1,2,3,4)],R.choice(dry))
finish('梧桐落叶 · 北门弧梁',land)
# Fine frame joints and drainage down the inscription stone.
start()
for t in [-1,1]:
 for z1,z2 in [(.076,.174),(-1.48,-1.61)]:
  bar((t*.408,399.605,z1),(t*.544,399.605,z2),.0042,grout)
 bar((t*.408,399.605,-.57),(t*.545,399.605,-.57),.0036,grout)
finish('碑框拼角',north)
use(jade)
margin=height(mathop(x,'ABSOLUTE',0),.325,.418)
lip=height(z,-.09,.08)
link(p.inputs[0],mul(original(p.inputs[0]),(.65,.466,.294,1),mul(ramp(noise(scale(pos,(25,25,1.9)),1),.17,.93),clamp01(add(margin,lip)))))
# Authoring notes stored inside the editable file as well.
s['H2 交接']='当前工作入口为根目录 xingqing-campus.blend。见 engineering/history-texture-photogrammetry.md。请勿用历史脚本覆盖。'
b.data.texts.new('H2 · 必读').write(s['H2 交接']+'\n默认停泵。海棠池开泵见 H2 · 海棠池 · 开泵水花。照相机相应比例见自定义属性 aspect。COLMAP 集合只作定位复核。')

