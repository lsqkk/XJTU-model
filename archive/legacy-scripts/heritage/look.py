import bmesh,numpy as np
from math import pi,sin,cos,tau
from mathutils import Matrix
exec(Path('photo_pass/pass.py').read_text(encoding='utf-8-sig').split('# Preserve the source')[0])
refs=json.loads((root/'refs.json').read_text())
backup=layer('原件备查');backup.hide_viewport=True;backup.hide_render=True
north=layer('饮水思源 · 石作和铜件');land=layer('北门 · 林下和梧桐');water=layer('海棠池 · 开泵水花')
def preserve(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 backup.objects.link(o)
def find(prefix):return next(o for o in s.objects if o.name.startswith(prefix))
def edit(prefix,group,omit=()):
 o=find(prefix);n=o.copy();n.data=o.data.copy();group.objects.link(n);preserve(o);n.name='H2 · '+o.name
 if omit:
  bm=bmesh.new();bm.from_mesh(n.data)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if n.data.materials[f.material_index].name in omit],context='FACES')
  bm.to_mesh(n.data);bm.free()
 return n
def use(m):
 global nt,p,pos,key,idx,x,y,z
 key=m.name;nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');idx=-1
 pos=node('NewGeometry').outputs['Position'];x,y,z=node('SeparateXYZ',Vector=pos).outputs
def material(name,color,r=.5,metal=0):
 m=b.data.materials.new('H2 · '+name);m.use_nodes=True;use(m)
 link(p.inputs[0],(*color,1));link(p.inputs['Roughness'],r);link(p.inputs['Metallic'],metal)
 return m
def add(a,c):return mathop(a,'ADD',c)
def times(a,c):return mathop(a,'MULTIPLY',c)
def linear(a,f,d=0):return add(times(a,f),d)
def clamp01(a):return mathop(mathop(a,'MAXIMUM',0),'MINIMUM',1)
def inv(a):return mathop(1,'SUBTRACT',a)
def height(a,lo,hi):return clamp01(linear(a,1/(hi-lo),-lo/(hi-lo)))
def vec(a,c,d=0):return node('CombineXYZ',X=a,Y=c,Z=d).outputs[0]
def photo(k,u,v):
 n=node('TexImage',Vector=vec(u,inv(v)));n.extension='EXTEND'
 path=Path(refs[k]).resolve() if k in refs else root/'hall/images'/k
 n.image=b.data.images.load(str(path),check_existing=True)
 if not n.image.packed_file:n.image.pack()
 return n.outputs[0]
def detail(dist,scale1=105):
 n=node('Bump',Height=noise(pos,scale1,2),Strength=.42,Distance=dist)
 link(p.inputs['Normal'],n.outputs[0])
def bevel(o,d):
 n=o.modifiers.new('H2 · 收边','BEVEL');n.width=d;n.segments=3;n.use_clamp_overlap=False;n.angle_limit=.65
def swap(o,a,m):
 for sl in o.material_slots:
  if sl.name==a:sl.link='OBJECT';sl.material=m
def start():
 global V,F,M
 V=[];F=[];M=[]
def poly(v,f,m):
 i=len(V);V.extend(v);F.extend(tuple(i+t for t in q) for q in f);M.extend([m]*len(f))
faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,m,a=0,t=1):
 poly([(x+(u*w*cos(a)-v*d*sin(a))*k/2,y+(u*w*sin(a)+v*d*cos(a))*k/2,Z) for Z,k in [(z,1),(z+h,t)] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],faces,m)
def bar(A,B,r,m,n=6,t=1):
 A=Vector(A);B=Vector(B);R=(B-A).to_track_quat('Z','Y')
 poly([P+R@Vector((cos(i*tau/n)*r*k,sin(i*tau/n)*r*k,0)) for P,k in [(A,1),(B,t)] for i in range(n)], [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def finish(name,group,d=0):
 me=b.data.meshes.new(name);me.from_pydata(V,[],F);mats=list(dict.fromkeys(M))
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',[mats.index(m) for m in M]);me.update()
 ob=b.data.objects.new('H2 · '+name,me);group.objects.link(ob)
 if d:bevel(ob,d)
 return ob
def execpart(fn):exec((root/fn).read_text(encoding='utf-8-sig'),globals())
execpart('stone.py')
for fn in ['garden.py','campus.py','refine.py','traffic.py']:
 if (root/fn).exists():execpart(fn)


execpart('last.py')
