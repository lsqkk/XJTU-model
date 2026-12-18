# Map leaf silhouettes to the original four-corner planes, preserving the source meshes.
for me in list(b.data.meshes):
 if not me.name.startswith('梧桐 · 北门'):continue
 new=me.copy()
 for o in list(s.objects):
  if o.type=='MESH' and o.data==me:
   n=o.copy();n.data=new;land.objects.link(n);preserve(o)
 uv=new.uv_layers.new(name='Blade');arr=np.zeros((len(new.loops),2),dtype='f')
 matidx=np.empty(len(new.polygons),'i');new.polygons.foreach_get('material_index',matidx)
 off=np.empty(len(matidx),'i');new.polygons.foreach_get('loop_start',off)
 arr[off[matidx>0,None]+np.arange(4)]=[[1,.5],[.5,1],[0,.5],[.5,0]]
 uv.data.foreach_set('uv',arr.ravel())
 for j,old in enumerate(list(new.materials)[1:],1):
  m=old.copy();new.materials[j]=m;use(m)
  a,c,_=node('SeparateXYZ',Vector=node('UVMap').outputs[0]).outputs
  A=linear(a,2,-1);C=linear(c,2,-1)
  l=mathop(add(times(A,A),times(C,C)),'SQRT',0)
  phi=mathop(A,'ARCTAN2',C)
  rad=linear(mathop(times(phi,5),'COSINE',0),.147,.574)
  link(p.inputs['Alpha'],mathop(l,'LESS_THAN',rad))
  p.inputs['Emission Strength'].default_value=0
  color=original(p.inputs[0]);shift=node('ObjectInfo').outputs['Random']
  link(p.inputs[0],mul(mix(color,(.092,.113,.039,1),linear(shift,.52,.14)),ramp(noise(pos,.69),.38,1.09)))
# Layered hanging sprays on the conifer behind the stele, based on 7,8 and 24.
bark=material('雪松树皮',(.063,.042,.028),.87);detail(.014,15)
leaf=material('雪松针簇',(.023,.062,.029),.74)
link(p.inputs[0],ramp(noise(pos,1.85),(.012,.035,.023),(.087,.144,.068)))
p.inputs['Specular IOR Level'].default_value=.16
start()
for X,Y,H in [(-2.45,389.3,17.6),(4.85,386.6,14.1)]:
 base=Vector((X,Y,-4.91));bar(base,base+Vector((0,0,H)),.31,bark,12,.043)
 for i in range(96):
  h=1.86+(H-2.07)*i/96;a=i*2.399+R.uniform(-.32,.32)
  length=R.uniform(3.6,6.5)*(1-h/H)**.67
  D=Vector((cos(a),sin(a),0));T=Vector((-D.y,D.x,0));O=base+Vector((0,0,h))
  def branch(t):return O+D*(length*t)+Vector((0,0,length*(.3*t-.34*sin(t*2.55))))
  for j in range(6):bar(branch(j/6),branch((j+1)/6),.062*(1-j/6),bark,5,.65)
  for j in range(36):
   t=R.uniform(.16,1);q=branch(t);side=(-1)**j
   tip=q+(side*T*.71+D*.44+Vector((0,0,-.39)))*R.uniform(.29,1.65)*(1.28-t*.79)
   bar(q,tip,.012,bark,4,.3)
   for k in range(11):
    L=q.lerp(tip,k/11);v=(T*side*R.uniform(.04,.24)+D*R.uniform(-.09,.33)+Vector((0,0,R.uniform(-.4,-.085))))
    w=(D*.064+T*R.uniform(-.075,.075))
    poly([L,L+v*.48+w,L+v,L+v*.48-w,L+v*.48+Vector((0,0,.07))],[(0,1,2,3),(0,4,2)],leaf)
finish('雪松 · 垂枝与针簇',land)
for i in range(43):
 a=R.uniform(pi*.98,2.02*pi);r=R.uniform(8.4,10.6)
 o=b.data.objects.new('H2 · 池后灌丛',b.data.meshes[R.choice(['Shruba','Shrubb','Shrubc','Shrubd'])]);land.objects.link(o)
 o.location=(r*cos(a),399+r*sin(a),-5.02);o.rotation_euler.z=R.random()*tau
 h=R.uniform(1.08,1.93);o.scale=(h*1.22,h*1.22,h)

