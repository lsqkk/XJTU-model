# Articulated courses and coping: joints at stone lengths, not at every tessellation edge.
start()
for j in range(48):
 a0=j*tau/48+.0006;a1=(j+1)*tau/48-.0006
 for z0,z1,ri,ro in [(-4.875,-4.795,-.32,.348),(-4.79,-4.48,-.32,.319),(-4.472,-4.34,-.319,.275),(-4.339,-4.288,-.33,.318),(-4.28,-4.137,-.351,.362),(-4.136,-4.12,-.335,.347)]:
  for i in range(5):
   l=a0+(a1-a0)*i/5;r=a0+(a1-a0)*(i+1)/5
   poly([edge(t,d,z) for z in [z0,z1] for t,d in [(l,ri),(l,ro),(r,ro),(r,ri)]],[faces[k] for k in [0,1,3,5]+([2] if i==0 else [])+([4] if i==4 else [])],rim)
for j in range(4):
 a=pi/4+j*pi/2
 box(5.23*cos(a),399+5.23*sin(a),-4.87,1.31,1.43,.62,rim,a)
 box(5.23*cos(a),399+5.23*sin(a),-4.25,1.43,1.52,.14,rim,a)
finish('海棠池 · 抛光压顶及多层腰线',north)
# Fix the original inscription repeated on side faces. Keep the orthogonal blank panels.
bm=bmesh.new();bm.from_mesh(mon.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if mon.data.materials[f.material_index].name=='cut' and abs(f.calc_center_median().x)>.55],context='FACES')
bm.to_mesh(mon.data);bm.free()
# Improve the waterline and the joint between the sloping cap and the shaft.
start()
for i in range(4):
 a=i*pi/2
 bar((1.134*sin(a),399+1.134*cos(a),-2.143),(.56*sin(a),399+.56*cos(a),-1.824),.005,grout)
box(0,399,-3.966,2.313,2.313,.038,grout)
finish('顺坡灰缝与水线',north)
# The actual letterboard is pale with a fine vein, no square wall tile pattern.
use(jade)
vein=mathop(add(add(z,.98),add(times(x,.135),times(noise(pos,6),.047))),'ABSOLUTE',0)
link(p.inputs[0],mul(original(p.inputs[0]),(.61,.52,.39,1),times(inv(height(vein,.001,.012)),.55)))
# Decorative wear on the book corners, not across the flat cast surfaces.
use(cast)
link(p.inputs[0],mul(original(p.inputs[0]),(.66,.69,.73,1)))
# Upright plane-tree foliage is less orange in the shade. Restrict near-ground planting to islands.
for sign in [-1,1]:
 for j in range(12):
  o=b.data.objects.new('H2 · 博物馆门侧灌木',b.data.meshes[R.choice(['Shruba','Shrubb','Shrubd'])]);south.objects.link(o)
  h=R.uniform(.58,1.34);o.location=(60+R.uniform(-1.85,1.81),-510+sign*(8.48+j*.22),3.93);o.rotation_euler.z=R.random()*tau;o.scale=(h,h,h*.9)
# Replace only the direct sky, leaving the prior Nishita lighting for object illumination.
s.world=s.world.copy();s.world.name='H2 · 晴空和地平线薄霾'
nt=s.world.node_tree;key='晴空';idx=-1
bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
dir=node('SeparateXYZ',Vector=node('TexCoord').outputs['Generated']).outputs[2]
grad=ramp(mathop(dir,'ABSOLUTE',0),(.84,1.23,1.78),(.065,.43,1.23),.01,.58)
link(bg.inputs[0],mix(original(bg.inputs[0]),mul(grad,(2.3,2.3,2.3,1)),node('LightPath').outputs['Is Camera Ray']))

