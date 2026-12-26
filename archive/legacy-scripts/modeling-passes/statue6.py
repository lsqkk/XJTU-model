import bpy as b,math,os,random
from math import *
from mathutils import Vector
from pathlib import Path
s=b.context.scene
coll=next(o.users_collection[0] for o in s.objects if o.name.startswith('盛宣怀 · 头面'))
for o in list(s.objects):
 if o.name.startswith('盛宣怀 · ') and '黑石' not in o.name and '甬道' not in o.name:b.data.objects.remove(o,do_unlink=True)
def bronze(name,color,metal,rough):
 m=b.data.materials.new(name);m.use_nodes=True;t=m.node_tree
 p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 def node(k,x,y):
  n=t.nodes.new('ShaderNode'+k);n.location=(x,y);return n
 pos=node('NewGeometry',-1250,0)
 def grain(z,y):
  n=node('TexNoise',-1000,y);n.inputs['Scale'].default_value=z;n.inputs['Detail'].default_value=4.4;n.inputs['Roughness'].default_value=.71;t.links.new(pos.outputs[0],n.inputs[0]);return n.outputs[0]
 a=grain(5,350);d=grain(74,0);g=grain(360,-330)
 mix=node('MixRGB',-760,410);mix.inputs[0].default_value=.45
 t.links.new(a,mix.inputs[1]);t.links.new(d,mix.inputs[2])
 ramp=node('ValToRGB',-526,470);t.links.new(mix.outputs[0],ramp.inputs[0])
 ramp.color_ramp.elements.new(.49)
 for e,f,cc in zip(ramp.color_ramp.elements,[.31,.50,.665],color):
  e.position=f;e.color=tuple((v/255)**2.2 for v in bytes.fromhex(cc))+(1,)
 t.links.new(ramp.outputs[0],p.inputs[0])
 for i,(src,dist) in enumerate([(d,.0019),(g,.00078)]):
  n=node('Bump',-615+225*i,-130);n.inputs['Strength'].default_value=.48;n.inputs['Distance'].default_value=dist
  t.links.new(src,n.inputs['Height'])
  if i:t.links.new(prev,n.inputs['Normal'])
  prev=n.outputs[0]
 t.links.new(prev,p.inputs['Normal'])
 m.diffuse_color=ramp.color_ramp.elements[1].color;return m
cast=bronze('盛宣怀 / 氧化铸铜',['494038','817768','699083'],.57,.51)
dark=bronze('盛宣怀 / 阴刻深铜',['211e1b','41392e','4b5b53'],.49,.57)
edge=bronze('盛宣怀 / 磨亮棱线',['574638','978365','989983'],.66,.405)
def part(label):
 global name,V,F,M,S
 name='盛宣怀 · '+label;V=[];F=[];M=[];S=[]
def mesh(v,f,m,sm=True):
 n=len(V);V.extend([(31-y,-239+x,z+3.945) for x,y,z in v])
 F.extend([tuple(i+n for i in face) for face in f]);M.extend([m]*len(f));S.extend([sm]*len(f))
def finish():
 me=b.data.meshes.new(name);me.from_pydata(V,[],F)
 for m in [cast,dark,edge]:me.materials.append(m)
 me.polygons.foreach_set('material_index',[[cast,dark,edge].index(m) for m in M]);me.polygons.foreach_set('use_smooth',S)
 me.update();me.validate();o=b.data.objects.new(name,me);coll.objects.link(o)
def surface(rows,m=cast,wrap=True,caps=True,sm=True):
 N=len(rows[0]);K=len(rows)
 f=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(K-1) for j in range(N if wrap else N-1)]
 if caps:f.extend([tuple(reversed(range(N))),tuple(range((K-1)*N,K*N))])
 mesh([p for row in rows for p in row],f,m,sm)
def seq(n):return [i/n for i in range(n+1)]
def angles(n):return [tau*i/n for i in range(n)]
def oval(x,y,z,w,d,h,m=cast):
 surface([[(x+w*cos(a)*cos(t),y+d*sin(a)*cos(t),z+h*sin(t)) for a in angles(28)] for t in [(i-.5)*pi*.995 for i in seq(16)]],m)
def rod(p,q,r,m=cast,end=1):
 p,q=Vector(p),Vector(q);a=(q-p).normalized();v=a.orthogonal().normalized();u=a.cross(v)
 surface([[tuple(c+R*(v*cos(t)+u*sin(t))) for t in angles(12)] for c,R in [(p,r),(q,r*end)]],m)
def tube(pts,r,m):
 rows=[];pts=list(map(Vector,pts));last=None
 for i,p in enumerate(pts):
  a=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  v=a.orthogonal().normalized() if last is None else (last-a*last.dot(a)).normalized()
  last=v;u=a.cross(v)
  rows.append([tuple(p+r*(v*cos(t)+u*sin(t))) for t in angles(12)])
 surface(rows,m)
def stroke(pts,r,m=cast):
 if len(pts)>=7:
  tube(pts,r,m);return
 for i,p in enumerate(pts):
  if i:rod(pts[i-1],p,r,m)
  if len(pts)<8:oval(*p,r*.92,r*.92,r*.92,m)
def interp(P,t):
 j=min(len(P)-2,int(t*(len(P)-1)));u=t*(len(P)-1)-j
 return [a+(b-a)*u for a,b in zip(P[j],P[j+1])]
def loft(P,fn=None,m=cast,N=80):
 rows=[]
 for j,(x,y,z,w,d) in enumerate(P):
  row=[]
  for t in angles(N):
   p=(x+w*sin(t),y-d*cos(t),z)
   row.append(fn(*p,t,j) if fn else p)
  rows.append(row)
 surface(rows,m)
def box(x,y,z,w,d,h,m):
 surface([[(x+i*w/2,y+j*d/2,z+q) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for q in [0,h]],m,sm=False)
part('木椅铜铸与布鞋')
for sgn in [-1,1]:
 for t in [-1,1]:
  box(sgn*.447,t*.36,1.494,.053,.059,.83,dark)
  box(sgn*.447,t*.36,1.505,.06,.066,.033,cast)
 box(sgn*.447,0,1.74,.05,.76,.055,dark)
 box(sgn*.492,-.067,2.63,.123,1.01,.075,cast)
 box(sgn*.492,-.543,2.635,.121,.064,.065,dark)
 for y in [-.33,.37]:rod((sgn*.461,y,2.26),(sgn*.49,y,2.68),.039,dark)
 rod((sgn*.445,.36,2.28),(sgn*.445,.485,3.02),.044,dark)
 x=sgn*.253
 loft([(x,-.496,z,w,d) for z,w,d in [(1.495,.12,.19),(1.524,.141,.21),(1.579,.137,.208),(1.61,.132,.196),(1.65,.123,.139),(1.73,.109,.116)]],lambda x,y,z,t,j:(x+sgn*.046*cos(t),y+.028*j,z),dark)
 stroke([(x+.037*sgn+a,-.648+4.9*a*a,1.575-.22*a*a) for a in [-.096,-.053,0,.055,.096]],.006,edge)
box(0,0,2.23,.88,.66,.09,dark);box(0,.426,2.38,.921,.066,.59,dark)
finish()
part('双层长袍与膝部衣褶')
def cloth(x,y,z,t,j):
 f=(.019*sin(7*t+.31*z)+.012*sin(13*t-.71*z)+.008*sin(18*t))*max(.16,1-j*.083)
 return (x+f*sin(t),y-f*cos(t)+.043*exp(-(sin(t)/.2)**2)*max(0,cos(t)),z+.012*cos(8*t)/(1+.7*j))
loft([(0,y,z,w,d) for z,y,w,d in [(1.694,-.347,.488,.332),(1.71,-.347,.49,.33),(1.78,-.321,.483,.339),(2,-.26,.451,.386),(2.29,-.201,.407,.446),(2.451,-.21,.378,.441),(2.507,-.22,.339,.388),(2.534,-.136,.315,.31)]],cloth)
# open-front outer gown, hem undulates above the longer under-robe
P=[(1.976,-.215,.585,.473),(1.999,-.215,.582,.471),(2.12,-.208,.555,.48),(2.28,-.194,.506,.47),(2.405,-.182,.456,.476),(2.481,-.176,.421,.448),(2.52,-.131,.392,.403),(2.54,-.085,.373,.35),(2.559,-.042,.351,.305),(2.609,.006,.33,.28)]
rows=[]
for j,(z,y,w,d) in enumerate(P):
 row=[]
 for u in seq(132):
  angle=.219-.151*j/9;t=angle+(tau-2*angle)*u
  A=1-.077*j;v=sin(t);f=(.028*cos(9*t-.25*j)+.018*sin(14*t+.09*j)+.011*sin(19*t))*A
  wave=.044*sin(8*t-1.7)+.013*sin(15*t)
  row.append(((w+f)*v,y-(d+f)*cos(t),z+wave*A*A+.034*exp(-((abs(v)-.5)/.34)**2)*max(0,cos(t))))
 rows.append(row)
surface(rows,cast,False,False)
inner=[[(x*.935,y*.91,z+.006) for x,y,z in row] for row in rows]
surface(inner[::-1],dark,False,False)
surface([inner[0],rows[0]],dark,False,False)
for j in [0,-1]:surface([[row[j] for row in a] for a in (rows,inner)],cast,False,False)
for j in [0,-1]:stroke([r[j] for r in rows],.006,edge)
finish()
part('立领对襟与宽袖')
chest=[(0,y,z,w,d) for z,y,w,d in [(2.461,0,.335,.315),(2.53,.012,.356,.307),(2.566,.011,.367,.328),(2.604,.008,.354,.306),(2.632,.012,.366,.323),(2.67,.021,.337,.289),(2.762,.034,.332,.293),(2.947,.05,.334,.301),(3.126,.061,.347,.267),(3.232,.072,.303,.234),(3.278,.066,.212,.199),(3.299,.045,.125,.144)]]
loft(chest,lambda x,y,z,t,j:(x+.009*sin(7*t+j*.13),y-.01*sin(10*t+.39*j),z+.014*sin(5*t+j*.32)))
stroke([(0,y-d-.004,z) for _,y,z,w,d in chest[1:]],.005,cast)
for i in (4,6,8):
 _,y,z,w,d=chest[i]
 stroke([(-.069,y-d+.002,z),(-.027,y-d-.013,z),(.02,y-d-.01,z),(.067,y-d,z)],.008,edge)
 oval(0,y-d-.014,z,.014,.014,.012,dark)
for sgn in [-1,1]:
 def sleeve(x,y,z,t,j):
  f=.014*sin(6*t+.3*j)+.009*sin(11*t)
  return (x+f*sin(t),y-f*cos(t),z+.023*sin(3*t+.35*j)+.038*sgn*sin(t)*min(1,(10-j)/4))
 loft([(sgn*x,y,z,w,d) for x,y,z,w,d in [(.495,-.188,2.523,.153,.17),(.516,-.133,2.697,.165,.202),(.5,-.126,2.751,.159,.215),(.485,-.099,2.799,.195,.243),(.473,-.086,2.835,.155,.21),(.455,-.072,2.881,.176,.221),(.43,-.042,2.931,.147,.185),(.389,.005,3.04,.137,.169),(.322,.029,3.153,.128,.151),(.28,.041,3.196,.119,.132),(.243,.047,3.224,.102,.109),(.21,.049,3.246,.076,.088),(.171,.052,3.253,.064,.072)]],sleeve)
 cuff=[]
 for j in seq(15):
  row=[]
  for t in angles(56):
   u=(1-cos(t))*.5
   row.append((sgn*(.514+.142*u+.092*sin(t)+.009*sin(4*t)), -.12-.339*j+.148*u+.014*sin(3*t),2.854-(.405+.11*j)*u-.071*j+.019*sin(3*t)))
  cuff.append(row)
 surface(cuff,cast,True,False)
 surface([cuff[-1],[(x,y+.04,z) for x,y,z in cuff[-1]]],dark)
 for row in [cuff[-1],cuff[-4]]:
  tube(row+[row[0]],.005,cast)
loft([(0,.033,z,w,d) for z,w,d in [(3.222,.159,.148),(3.31,.141,.148),(3.392,.12,.135)]])
for j in range(3):
 pts=[(.141*sin(a),.041-.157*cos(a),3.284+.031*j-.047*exp(-((a-.21*j)/.49)**2)) for a in [pi*t/36 for t in range(-36,37)]] 
 tube(pts,.014,cast)
finish()
part('翻页典籍与双手')
# folded pages spread across the knees
for j in range(6):
 rows=[]
 for t in seq(16):
  path=[(-.546,-.47,2.753),(-.48,-.52,2.74),(-.415,-.56,2.688),(-.368,-.569,2.598),(-.268,-.597,2.621),(-.145,-.61,2.622),(-.109,-.619,2.576),(-.073,-.657,2.557),(.018,-.68,2.563),(.089,-.667,2.58),(.187,-.648,2.598)]
  rows.append([(x+.032*t,y+.268*t,z+.005*j+.024*sin(t*pi)-.014*t+.007*sin(t*6+x*12)+(-.022+.079*t)*min(1,(x+.55)*7)) for x,y,z in path])
 surface(rows,edge if j in [2,5] else dark,False,False)
 surface([rows[0],[(x,y,z-.00498) for x,y,z in rows[0]]],cast if j%2 else dark,False,False)
 surface([[r[0] for r in rows],[ (r[0][0],r[0][1],r[0][2]-.009) for r in rows]],edge,False,False)
for sign in [-1,1]:
 x=sign*.493
 oval(x,-.419,2.744,.079,.108,.06)
 rod((x,-.33,2.69),(x,-.46,2.738),.071)
 for i in range(4):
  a=x+(i-1.5)*.033;L=[.112,.132,.118,.099][i]
  if sign==1:pts=[(a,-.47,2.747),(a-.006,-.526,2.734),(a-.009,-.492-L*.78,2.696),(a-.013,-.491-L*.84,2.657+.009*i)]
  else:pts=[(a,-.46,2.723),(a,-.526,2.713),(a+.014,-.537,2.675),(a+.037,-.513,2.672)]
  stroke(pts,.0158)
  oval(a,-.486,2.755,.017,.024,.016,edge)
 if sign==1:stroke([(.452,-.45,2.752),(.414,-.49,2.746),(.393,-.536,2.711)],.021)
 else:stroke([(-.541,-.442,2.77),(-.515,-.488,2.778),(-.469,-.501,2.747),(-.438,-.505,2.724)],.019,edge)
finish()
part('面部与耳廓')
def ga(x,w):return exp(-(x/w)**2)
head=[(3.284,.053,.102,-.022),(3.313,.085,.133,-.005),(3.359,.11,.137,.001),(3.406,.126,.142,.007),(3.474,.138,.149,.01),(3.511,.14,.153,.013),(3.559,.138,.155,.015),(3.596,.13,.147,.019),(3.635,.095,.119,.024),(3.656,.049,.065,.025),(3.663,.002,.004,.026)]
def profile(z):
 for p,q in zip(head,head[1:]):
  if z<=q[0]+.000001:return [a+(b-a)*(z-p[0])/(q[0]-p[0]) for a,b in zip(p[1:],q[1:])]
def face(x,z):
 w,d,y=profile(z);X=abs(x)
 df=.022*ga(X-.056,.044)*ga(z-3.527+.08*X,.022)-.014*ga(X-.06,.041)*ga(z-3.491,.018)
 df+=.019*ga(X-.078,.043)*ga(z-3.452,.031)+.027*ga(X,.054)*ga(z-3.397,.04)
 df+=.016*ga(X,.048)*ga(z-3.327,.025)+.039*ga(x,.018)*ga(z-3.46,.061)
 df-=.009*ga(X-.04-(3.43-z)*.43,.007)*ga(z-3.402,.037)
 df+=.003*ga(X,.084)*(ga(z-3.55,.005)+ga(z-3.568,.005))
 return y-d*sqrt(max(0,1-(x/w)**2))-df
rows=[]
for t in seq(112):
 z=3.284+.379*t;w,d,y=profile(z)
 rows.append([(w*sin(a),face(w*sin(a),z) if cos(a)>0 else y-d*cos(a),z) for a in angles(128)])
surface(rows)
for sign in [-1,1]:
 def ft(x,z,o):return (sign*x,face(x,z)-o,z)
 for lid in [1,-1]:
  pts=[]
  for t in seq(10):
   x=.028+t*.06;z=3.489+.005*t+lid*(.01 if lid==1 else .006)*sin(pi*t)
   pts.append(ft(x,z,.006))
  stroke(pts,.0036,cast)
 stroke([ft(.032+t*.05,3.49+.003*t,.006) for t in seq(6)],.0048,dark)
 stroke([ft(.026+.079*t,3.514+.012*sin(t*pi)-.012*t,.0023) for t in seq(9)],.0051,cast)
 stroke([ft(.038+.046*t,3.469+.009*t-.002*sin(t*pi),.0015) for t in seq(6)],.0027,cast)
 oval(.131*sign,.009,3.437,.024,.032,.051)
 oval(.144*sign,-.015,3.441,.011,.012,.029,dark)
 stroke([(.145*sign,-.013+.019*cos(t*5),3.443+.04*sin(t*5)) for t in seq(11)],.0054)
 oval(sign*.025,-.165,3.431,.019,.021,.016)
 oval(sign*.021,-.181,3.425,.009,.008,.004,dark)
 for j in range(12):
  x=.002+j*.004
  rod(ft(x,3.414-.006*j/11,.001),ft(x+.012,3.394-.009*j/11,.009),.003,dark)
oval(0,-.181,3.444,.022,.019,.018)
for dz,r,m in [(.005,.0052,cast),(-.005,.0057,cast),(0,.0025,dark)]:
 stroke([(x,face(x,3.383)-.006,3.385+dz-.007*(x/.048)**2+.0015*cos(152*x)) for x in [t*.096-.048 for t in seq(22)]],r,m)
for i in range(21):
 x=(i-10)*.0036
 rod((x,face(x,3.341),3.341),(x*.6,-.146,3.304+abs(x)*.31),.0032,dark,.4)
V[:]=[(31+(x-31)*1.08,-239+(y+239)*1.092,7.23+(z-7.23)*1.082) for x,y,z in V]
finish()
for o in s.objects:
 if o.name.startswith('盛宣怀 · ') and '黑石' in o.name:
  print(o.name,[m.name for m in o.data.materials])
s['盛宣怀复核']='照片索引9、13、14。铜像按正侧面局部重塑。原基座金字保留。'
b.context.preferences.filepaths.save_version=0
root=Path(b.data.filepath).parent
b.ops.wm.save_as_mainfile(filepath=str(root/'xingqing-campus_before-h2.blend'),compress=True)
if '--' in __import__('sys').argv:exec(compile(Path(__file__).with_name('pairs6.py').read_text(encoding='utf8'),'pairs6.py','exec'))
