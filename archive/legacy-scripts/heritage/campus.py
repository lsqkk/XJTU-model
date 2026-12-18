south=layer('南轴 · 铺装与门厅');main=layer('主楼 · 金属遮阳带');scan=layer('COLMAP · 0845 稀疏点与解算相机')
scan.hide_viewport=True;scan.hide_render=True
poses=json.loads((root/'poses.json').read_text())
pts=np.load(root/'hall/world.npy')
me=b.data.meshes.new('DJI 0845 · 世界坐标');me.from_pydata(pts[:,:3].tolist(),[],[])
att=me.color_attributes.new(name='RGB',type='FLOAT_COLOR',domain='POINT')
att.data.foreach_set('color',np.column_stack(((pts[:,3:]/255)**2.2,np.ones(len(pts)))).astype('f').ravel())
cloud=b.data.objects.new('H2 · 活动中心稀疏点',me);scan.objects.link(cloud)
for frame,(loc,rot,lens,P) in poses.items():
 d=b.data.cameras.new('0845 '+frame);d.lens=lens;d.display_size=4
 o=b.data.objects.new('SfM · '+frame,d);scan.objects.link(o);o.location=loc;o.rotation_euler=(Matrix(rot)@Matrix.Diagonal(Vector((1,-1,-1)))).to_euler()
def area(prefix,sl,m):
 for o in list(s.objects):
  if o.type=='MESH' and o.name.startswith(prefix):
   for k in sl.split():swap(o,k,m)
def instance(prefix,sl,label):
 m=b.data.materials[sl].copy();m.name='H2 · '+label;area(prefix,sl,m);use(m)
 return m
# Restrict runoff to vertical cladding below actual ledges, at joints and near plinths.
def finish_wall(prefix,sl,label,base,foot,lip,amount,joint=1.2):
 m=instance(prefix,sl,label)
 a=original(p.inputs[0]);rng=node('NewGeometry').outputs['Random Per Island']
 coord=y if prefix.startswith('西迁') else x
 jointDist=mathop(linear(coord,1/joint,.5),'FRACT',0)
 seam=inv(height(mathop(add(jointDist,-.5),'ABSOLUTE',0),.006,.055))
 rain=ramp(noise(scale(pos,(9,9,.31)),1),.06,1.,.32,.68)
 edge=times(inv(height(z,foot,foot+.84)),height(z,foot-.4,foot))
 drip=times(inv(height(mathop(mathop(z,'SUBTRACT',lip),'ABSOLUTE',0),0,2.65)),add(times(rain,.73),times(seam,.26)))
 pat=clamp01(times(add(edge,add(drip,times(inv(ao(.42,.8)),rain))),amount))
 col=mul(a,(*base,1));col=mul(col,ramp(rng,.91,1.045,0,1))
 link(p.inputs[0],mul(col,(.32,.286,.21,1),pat))
 link(p.inputs['Roughness'],mix(ramp(noise(pos,1.27),.38,.63),(.78,.78,.78,1),pat));return m
finish_wall('30 北门','ivory','北门 · 白瓷檐下',(.93,.95,.96),-5.3,3.45,.92,.94)
finish_wall('33 北门','stone','北门 · 石墙脚',(.88,.91,.88),-5.3,-1.1,.93)
finish_wall('思源学生活动中心','tile','活动中心 · 旧檐瓦',(.84,.88,.79),27.88,31.84,.86,2.4)
finish_wall('思源学生活动中心','cap','活动中心 · 白色腰线',(.87,.88,.83),21.4,24.44,.77,2.4)
finish_wall('思源学生活动中心','ivory','活动中心 · 门楣',(.94,.97,.91),14.2,21.35,.61)
finish_wall('思源广场','ivory','看台 · 池上雨痕',(.82,.82,.68),4.16,7.38,1.1,.7)
finish_wall('思源广场','tile','池沿 · 反复浸润',(.89,.87,.69),4.18,4.52,.84,.7)
finish_wall('西迁博物馆','travertine','西迁 · 浅砂色干挂板',(1.06,1.,.83),4.02,11.29,.39,1.08)
finish_wall('西迁博物馆','pave','西迁 · 踏面边缘',(1.18,1.02,.79),4.02,4.46,.27)
finish_wall('E0','tile','主楼 · 暖色幕墙板',(1.28,1.025,.79),3.9,91.85,.17)
finish_wall('主楼','tile','主楼翼部 · 浅色板',(1.15,1,.87),4,23,.17)
# Project only the four roof slopes through the solved DJI 0845 camera, with a small edge inset.
roof=material('四坡屋顶 · DJI0845 第97帧',(.19,.14,.13))
P=poses['97'][3]
def row(q):return add(add(times(x,.972*q[0]),times(add(y,450),.972*q[1])),add(times(z,q[2]),q[3]-450*q[1]))
u,v,d=[row(q) for q in P]
image=photo('000097.jpg',times(mathop(u,'DIVIDE',d),1/1280),times(mathop(v,'DIVIDE',d),1/720))
link(p.inputs[0],mul(image,(.396,.335,.308,1)));link(p.inputs['Roughness'],ramp(noise(pos,.28),.47,.77));detail(.012,12)
area('思源学生活动中心 · 四坡','slate roof',roof)
# Museum and hall use a low-weight reflected environment sample under live glossy response.
def glazing(prefix,k,label,base,source=None):
 m=material(label,base,.112,.47)
 geom=node('NewGeometry');rnd=geom.outputs['Random Per Island']
 col=mul((*base,1),ramp(rnd,.64,1.3,0,1))
 if source:
  if source=='mus3':
   uv=height(y,-516.54,-502.99);u=linear(uv,-.532,.685);v=linear(height(z,4.81,7.9),-.099,.697)
  else:
   u=linear(height(x,-11,11),.22,.387);v=linear(height(z,7.21,17.84),-.061,.606)
  col=mix(col,photo(source,u,v),.57)
 link(p.inputs[0],col)
 link(p.inputs['Roughness'],ramp(rnd,.054,.145,0,1));p.inputs['Specular IOR Level'].default_value=.34
 area(prefix,k,m)
glazing('西迁博物馆 · 新门头','nightglass deepglass','西迁 · 前庭反射',(.034,.038,.034),'mus3')
glazing('思源学生活动中心','nightglass','活动中心 · 林荫倒影',(.009,.019,.026),'center3')
glazing('思源广场','deepglass','看台 · 深色玻璃',(.058,.085,.072))
glazing(('E0','主楼','主E环廊'),'skyglass coolglass deepglass','主楼 · 中性低辐射玻璃',(.123,.166,.205))
# Morning before the fountain starts, as photographed.
fountain=layer('南池 · 原喷泉开关');o=find('思源广场 · 喷泉水柱')
for c in list(o.users_collection):c.objects.unlink(o)
fountain.objects.link(o);fountain.hide_render=True;fountain.hide_viewport=True
pond=material('南池 · 浅水沉积',(.074,.077,.023),.081,.32);p.inputs['IOR'].default_value=1.333;detail(.006,2.7);area('思源广场','lotus',pond)
oldmetal=bronze('管环 · 老化水渍',(.074,.06,.04),(.22,.235,.157))
area('思源广场 · 喷泉管环','silver champagne metal',oldmetal)
# Main E's fins and spandrels follow the horizontal rhythm in photo 22, keeping clean metal.
fin=material('主楼 · 拉丝铝遮阳',(.27,.245,.224),.38,.62)
start()
for sign in [-1,1]:
 for i in range(22):
  for j in range(4):box(16.26*sign,-226.74,5.14+3.75*i+.238*j,2.92,.142,.078,fin)
 for j in range(4):box(16.1*sign,-226.91,87.35+j*.35,3.17,.13,.127,fin)
for k in range(4):
 for j in range(5):box(0,-228.17,19.22+k*14.04+j*.198,7.7,.18,.085,fin)
for j in range(9):box(0,-225.57,86.52+j*.27,20.23,.34,.097,fin)
finish('主E · 铝合金横向百叶',main,.014)
# Surface runoff and drain outlets on the curved apron.
start()
for i in [-10,-5,0,5,10]:
 yy=-527+.023*i*i-.46
 box(i,yy,6.65,.31,.18,.169,oldmetal,-math.atan(.046*i))
finish('弧台泄水口',south,.009)


