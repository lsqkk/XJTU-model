"""Second site pass. Run on the output of december.py in a fresh Blender process."""
import bpy as b, random, math, json
from math import sin,cos,pi,tau
from mathutils import Vector as V
from pathlib import Path
s=b.context.scene
random.seed(227)
old=b.data.collections['December · 地面复核']
root=b.data.collections.new('December · 东门实拍复校')
s.collection.children.link(root)
M={m.name[5:]:m for m in b.data.materials if m.name.startswith('X5 · ')}
M.update({m.name[6:]:m for m in b.data.materials if m.name.startswith('Dec · ')})
def paint(name,color,rough=.45,lit=0):
 m=b.data.materials.new('Dec · '+name);m.use_nodes=True
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(*color,1)
 bs.inputs['Roughness'].default_value=rough
 if lit:
  bs.inputs['Emission Color'].default_value=(*color,1)
  bs.inputs['Emission Strength'].default_value=lit
 M[name]=m
W='旧瓷面';I='暖白';D='炭灰';G='暗窗';S='钝铝';P='花岗岩2';B='烤漆框';T='旧红木门';A='灰绿水刷石'
verts=[];faces=[];ids=[];slots=[]
def frame(x=0,y=0,z=0,a=0):
 global O,U,L
 O=V((x,y,z));U=V((cos(a),sin(a),0));L=V((-sin(a),cos(a),0))
frame()
Z=V((0,0,1))
def pos(x,y,z):return O+float(x)*U+float(y)*L+float(z)*Z
def mesh(v,f,m):
 n=len(verts);verts.extend(v)
 if m not in slots:slots.append(m)
 ids.extend([slots.index(m)]*len(f));faces.extend(tuple(n+i for i in p) for p in f)
def box(x,y,z,w,d,h,m,a=0):
 # bottom reference
 c=pos(x,y,z);u=(cos(a)*U+sin(a)*L)*(w/2);l=(cos(a)*L-sin(a)*U)*(d/2)
 mesh([c+i*u+j*l+k*Z for k in (0,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def rod(a,b1,r,m,n=10,r2=None):
 p=pos(*a);q=pos(*b1);v=(q-p).normalized();u=v.orthogonal().normalized();l=v.cross(u)
 mesh([c+(u*cos(i*tau/n)+l*sin(i*tau/n))*t for c,t in ((p,r),(q,r if r2 is None else r2)) for i in range(n)],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def flush(name,bev=.008):
 o=b.data.objects.new('Dec · '+name,b.data.meshes.new(name));root.objects.link(o)
 o.data.from_pydata(verts,[],faces)
 for k in slots:o.data.materials.append(M[k])
 o.data.polygons.foreach_set('material_index',ids);o.data.update()
 if bev:
  mod=o.modifiers.new('倒角','BEVEL');mod.width=bev;mod.segments=2;mod.use_clamp_overlap=False;mod.limit_method='ANGLE'
 for arr in (verts,faces,ids,slots):arr.clear()
 return o
def light(x,y,z,size,power):
 d=b.data.lights.new('漫射','AREA');d.energy=power;d.size=size
 o=b.data.objects.new('Dec · 漫射',d);root.objects.link(o);o.location=pos(x,y,z)
def retire(key):
 o=next(o for o in s.objects if key in o.name and not o.hide_render)
 o.hide_render=o.hide_viewport=True
def panes(x,y,z,w,h,n,mat=G,bar=B):
 for i in range(n):
  a=x+(i+.5-n/2)*w/n
  box(a,y,z,w/n,.08,h,mat)
  box(a-w/n/2,y-.065,z,.065,.105,h,bar)
 for dz in (0,h*.77,h):box(x,y-.07,z+dz,w,.09,.066,bar)
 box(x+w/2,y-.065,z,.065,.105,h,bar)
def steps(x,y,z,w,n):
 for i in range(n):box(x,y+i*.33,z,w,.335,.15*(i+1),P)
def mineral(key,rgb,rough=.74,scale=85,amount=.0009):
 paint(key,rgb,rough)
 tree=M[key].node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.23
 c=tree.nodes.new('ShaderNodeTexCoord');noise=tree.nodes.new('ShaderNodeTexNoise')
 noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3.4
 tree.links.new(c.outputs['Object'],noise.inputs[0])
 bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=amount;bump.inputs['Strength'].default_value=.27
 tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
figures={o.active_material.name:o for o in s.objects if '师生' in o.name and o.type=='MESH' and o.active_material and not o.hide_render}
people=[figures[k] for k in sorted(figures) if k in ('walking-pedestrian-woman','young-man-in-white-t-shirt','walking-pedestrian-man','student-with-backpack','chinese-woman-in-casual-clothes','chinese-man-in-casual-clothes','woman-in-jeans','man-in-varsity-jacket','realistic-young-woman-in-hoodie','young-woman-in-white-t-shirt')]
bike=next(o for o in s.objects if o.name.startswith('X5 · X4 · 停车 · blue'))
def place(o,x,y,z,a):
 q=o.copy();q.name='Dec · '+o.name[10:];root.objects.link(q)
 q.rotation_euler.z=a;q.location=(0,0,0);q.scale*=random.uniform(.947,1.042)
 from mathutils import Matrix
 r=q.rotation_euler.to_matrix()
 pts=[r@V((p[0]*q.scale.x,p[1]*q.scale.y,p[2]*q.scale.z)) for p in q.bound_box]
 c=sum(pts,V())/8
 q.location=(x-c.x,y-c.y,z-min(p.z for p in pts))

def hide(o):
 o.hide_render=o.hide_viewport=True
def center(o):
 return o.matrix_world@(sum((V(p) for p in o.bound_box),V())/8)
for o in list(old.objects):
 x,y,z=center(o)
 if -190<x<-155 and -241<y<-194 and not '车' in o.name:hide(o)
 if o.name.startswith('Dec · ') and any(name in o.name for name in ('石坊 ·','中枋','arch-','cloud','carving','西迁之履','inscription','history','scroll')):
  if -402<x<-354 and 231<y<259:o.location.z+=.59
 if '梯段' in o.name or '扶梯钢板' in o.name:
  for slot in o.material_slots:
   if slot.material and slot.material.name.endswith(('不锈钢包板','钝铝')):slot.link='OBJECT';slot.material=M['nickel']
for i in (4146,2231,2230,2232,6534,1917,1922,7297):
 o=b.data.objects.get('乔木.'+str(i))
 if o:hide(o)
for name,c,r in [('铝黑',(.027,.033,.038),.58),('铜字',(.61,.527,.317),.47),('窗内',(.24,.263,.211),.59),('包边',(.125,.128,.122),.68),('灰接缝',(.134,.126,.112),.85),('乳胶漆',(.63,.611,.556),.82),('蓝贴',(.023,.104,.39),.66),('拉丝钢',(.351,.34,.32),.48),('楼梯灰',(.362,.328,.297),.64)]:
 paint(name,c,r)
 bs=next(n for n in M[name].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.23
 if name in ('铜字','拉丝钢'):bs.inputs['Metallic'].default_value=.51
def tiled(name,c1,c2,grout,w,h,orient='wall',offset=0,thick=.003):
 paint(name,c1,.77)
 tr=M[name].node_tree
 def node(k):return tr.nodes.new('ShaderNode'+k)
 def link(a,b1):tr.links.new(a,b1)
 bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.17
 tc=node('TexCoord');split=node('SeparateXYZ');mix=node('CombineXYZ')
 link(tc.outputs['Object'],split.inputs[0])
 if orient=='wall':
  add=node('Math');add.operation='ADD'
  link(split.outputs[0],add.inputs[0]);link(split.outputs[1],add.inputs[1])
  link(add.outputs[0],mix.inputs[0]);link(split.outputs[2],mix.inputs[1])
 else:
  link(split.outputs[0],mix.inputs[0]);link(split.outputs[1],mix.inputs[1])
 brick=node('TexBrick');brick.offset=offset;brick.offset_frequency=2
 link(mix.outputs[0],brick.inputs[0])
 for k,v in [('Color1',(*c1,1)),('Color2',(*c2,1)),('Mortar',(*grout,1)),('Scale',1.),('Mortar Size',thick),('Mortar Smooth',.25),('Brick Width',w),('Row Height',h)]:
  brick.inputs[k].default_value=v
 noise=node('TexNoise');link(tc.outputs['Object'],noise.inputs[0]);noise.inputs['Scale'].default_value=75
 mul=node('MixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.16
 link(brick.outputs[0],mul.inputs[1]);link(noise.outputs[0],mul.inputs[2]);link(mul.outputs[0],bs.inputs[0])
 bump=node('Bump');bump.invert=True;bump.inputs['Strength'].default_value=.33;bump.inputs['Distance'].default_value=.0032
 link(brick.outputs[1],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
tiled('陶面砖',(.142,.147,.135),(.172,.169,.153),(.438,.433,.394),.232,.084,thick=.0044)
tiled('砌体',(.191,.169,.127),(.297,.271,.208),(.36,.342,.293),.244,.067,offset=.5,thick=.0045)
tiled('门下铺装',(.18,.164,.142),(.259,.236,.21),(.126,.115,.106),.209,.105,'floor',.5,.0032)
tiled('纪念坊路面',(.357,.318,.27),(.42,.39,.33),(.19,.176,.16),1.24,.81,'floor',.5)
for o in old.objects:
 if o.type!='MESH':continue
 if 'masonry' in o.name:o.data.materials[0]=M['砌体']
 if '挑檐转角' in o.name:
  for sl in o.material_slots:
   if sl.material==M[A]:sl.material=M['砌体']
 if '错缝步道' in o.name:
  for sl in o.material_slots:
   if sl.material and sl.material.name.startswith(('Dec · pressed','Dec · clay')):
    bs=next(n for n in sl.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    col=bs.inputs['Base Color'].default_value
    col[0]*=.79;col[1]*=.73;col[2]*=.71
 if '石坊 ·' in o.name:
  for sl in o.material_slots:
   if sl.material and 'floorstone' in sl.material.name:sl.material=M['纪念坊路面']
# Ground and movement joints
frame(-177.6,-218,3.95,pi/2)
C='陶面砖';J='铝黑';F='乳胶漆';R='拉丝钢';K='楼梯灰'
box(0,-9,-.366,44,18,.407,'门下铺装')
for i in range(43):
 box(i-21,-17.97,.035,.994,.236,.121,'kerb')
 box(i-21,-18.09,.071,.988,.018,.078,'金')
for x in (-15.8,-9.4,-2.8,4.2,10.7,16.9):
 box(x,-10.44,.041,.008,14.8,.001,'灰接缝')
for x in (-6.45,6.68):
 for i in range(14):box(x+.032*i,-6.09,.041,.023,.165,.003,J)
for i in range(26):
 x=-8.4+i*.58
 for k in range(4):
  y=-5.6+.362*k
  h=.154*(k+1)
  box(x,y,.042,.576,.361,h-.006,K)
  box(x,y-.18,h+.03,.577,.037,.021,'kerb')
  for d in (.09,.115,.14):box(x,y-d,h+.037,.569,.007,.005,'灰接缝')
box(-1.13,-3.33,0,15.19,2.05,.648,K)
box(-1.12,-4.302,.639,15.14,.033,.011,'拉丝钢')
# Physical glass, door leaves, interior vestibule
paint('通透玻璃',(.143,.189,.161),.39)
g=M['通透玻璃'].node_tree
bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Specular IOR Level'].default_value=.23
mix=g.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.78
clear=g.nodes.new('ShaderNodeBsdfTransparent');clear.inputs[0].default_value=(.84,.91,.91,1)
g.links.new(bs.outputs[0],mix.inputs[1]);g.links.new(clear.outputs[0],mix.inputs[2])
g.links.new(mix.outputs[0],next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
box(0,-.76,0,39,.46,9.33,'窗内')
# Deep reveals and shop windows on the landing
for i in range(8):
 x=7.6+i*.768
 box(x,-1.02,4.49,.73,.08,2.31,'绿玻')
 box(x-.372,-1.11,4.49,.061,.123,2.38,J)
 box(x,-1.1,6.27,.74,.066,.067,J)
box(10.31,-1.11,7.18,6.42,.56,.29,F)
for i in range(7):
 x=-3.69+i*1.37
 box(x,-1.92,3.025,.68,.085,.049,'乳光')
for x in (-3.2,-.7,2.8,4.2):
 box(x,-1.034,.79,1.94,.07,2.64,'clean')
 for j in range(4):box(x-.84+j*.52,-1.093,.71,.031,.07,2.75,S)
 for j in range(3):box(x,-1.15,1.06+.673*j,1.94,.05,.05,K)
for i in range(14):
 box(-4.95+i*.775,-1.35,2.61,.53,.25,.18,['橙','白漆','靛','乳光'][i%4])
box(.5,-1.62,3.34,8,.23,.06,'乳光')
box(-.36,-1.67,.482,14.9,1.5,.16,'porcelain')
for i in range(12):
 x=-5.41+i*1.017
 box(x,-2.28,.67,.99,.012,3.42,'通透玻璃' if i>1 else '低反玻璃')
 box(x-.509,-2.31,.65,.072,.094,3.45,J)
 box(x,-2.33,1.69,1.012,.017,.061,'蓝贴')
 if 2<=i<10:
  xx=x+(.407 if i%2==0 else -.407)
  rod((xx,-2.46,1.42),(xx,-2.46,2.04),.019,R)
  for z in (1.42,2.04):rod((xx,-2.32,z),(xx,-2.46,z),.016,R)
for z in (.65,1.23,3.19,4.01):box(.14,-2.32,z,12.27,.105,.092,J)
for x in (-3.6,-1.1,1.4,3.91,5.35):
 box(x,-1.06,.69,.082,.154,3.22,S)
 box(x,-1.38,3.56,1.21,.216,.089,'乳光')
 box(x,-1.26,.68,1.66,.47,.91,'枫木')
for x in (-6.98,6.57):
 box(x,-2.39,.05,.417,.71,8.86,F)
 box(x,-2.76,.054,.484,.08,.88,'包边')
for x in (-4,0,4):light(x,-1.77,3.87,1.92,118)
panes(-10,-2.19,.07,8,7.5,5,'低反玻璃',J)
mineral('浅灰绿幕窗',(.094,.169,.148),.35,9,.00012)
panes(0,-3.31,7.14,13.4,1.66,10,'浅灰绿幕窗',J)
flush('梧桐苑 · 四级石阶、截水沟与透光门厅',.002)
# Soffit bays, facade screens and ventilation slots
box(1.1,-3.43,4.7,13.4,3.12,2.42,F)
box(1.1,-4.89,4.85,13.4,.24,2.3,C)
box(7.72,-3.46,4.85,.17,3.13,2.3,C)
box(1.1,-5.017,4.824,13.42,.07,.044,'包边')
for j in range(5):
 x=-5.51+j*3.297
 box(x,-3.46,4.49,.17,3.05,.29,F)
 if j<4:
  rod((x+1.63,-3.65,4.661),(x+1.63,-3.65,4.711),.182,'乳光',20)
  light(x+1.63,-3.61,4.54,2.41,63)
box(.19,-1.99,8.94,43.14,3.46,.54,F)
for x in range(-20,22,3):
 box(x,-2.07,8.51,.215,3.15,.46,F)
 rod((x+1.28,-2.77,8.901),(x+1.28,-2.77,8.956),.18,R,18)
for i in range(13):
 x=(i-6)*3.31
 w=2.36 if i not in (3,6,9) else 2.66
 panes(x,-3.21,9.28,3.32,12.5,1,'浅灰绿幕窗',J)
 for j in range(6):box(x,-3.292,9.26+j*1.86,3.32,.103,.094,J)
 box(x,-2.92,9.22,w-.18,1.96,12.48,C)
 box(x,-3.86,9.18,w-.16,.126,.075,J)
 if i in (4,8,11):
  box(x+.14,-3.922,16.21,.63,.04,.54,J)
  for j in range(7):box(x+.14,-3.96,16.24+j*.073,.61,.097,.036,'包边')
# South return, descending stone fascia
for i in range(33):
 x=-16.4+.33*i;h=.145*(i+1)
 box(x,-3.54,h+.053,.334,2.81,.103,K)
mineral('磨砂玻璃',(.223,.236,.21),.53,98,.00027)
for j in range(9):
 x=-16.51+j*1.221
 z=.14+j*.52
 box(x+.61,-2.38,.038,1.216,.083,z+.36,'磨砂玻璃')
 box(x,-2.46,.038,.059,.08,z,J)
 for h in (1.12,2.58,3.72):
  if h<z:box(x+.61,-2.466,h,1.24,.072,.067,J)
box(-5.62,-2.45,0,.082,.091,4.85,J)
for y in (-5.012,-2.17):
 grid=[(-16.55,.16),(-5.58,4.85),(-5.58,7.15),(-16.55,2.46)]
 mesh([pos(x,y,z) for x,z in grid],[(0,1,2,3)],C)
mesh([pos(x,y,z) for x,y,z in ((-16.55,-5,.156),(-5.58,-5,4.845),(-5.58,-2.17,4.845),(-16.55,-2.17,.156))],[(0,1,2,3)],F)
flush('梧桐苑 · 细陶砖、檐底分仓、通风百叶',.006)
# Stacked entrance sign and east stair
def title(word,face,x,z,width,height,offset):
 font=b.data.fonts.load('C:/Windows/Fonts/'+face)
 for i,k in enumerate(word):
  if k==' ':continue
  c=b.data.curves.new(k,'FONT');c.body=k;c.font=font;c.extrude=.028;c.bevel_depth=.005;c.bevel_resolution=2;c.offset=offset
  o=b.data.objects.new(k,c);root.objects.link(o);b.context.view_layer.update()
  d=b.data.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get()))
  b.data.objects.remove(o,do_unlink=True);b.data.curves.remove(c)
  xx=[v.co.x for v in d.vertices];yy=[v.co.y for v in d.vertices]
  if not xx:continue
  cx=x+(i-(len(word)-1)/2)*width
  for v in d.vertices:
   u,t,h=v.co
   v.co=pos(cx+(u-(max(xx)+min(xx))/2)*height/(max(yy)-min(yy)),-5.082-h,z+(t-(max(yy)+min(yy))/2)*height/(max(yy)-min(yy)))
  q=b.data.objects.new('Dec · 门楣 '+k,d);d.materials.append(M['铜字']);root.objects.link(q)
  for t in (-.21,.21):rod((cx,-5.011,z+t*height),(cx,-5.09,z+t*height),.021,'包边',8)
 b.data.fonts.remove(font)
title('梧桐苑','msyhbd.ttc',0,6.04,1.67,.832,-.003)
title('PARASOL GARDEN','arialbd.ttf',4.79,5.49,.242,.245,.0002)
# Two distinct approaches, landing and handrails
for i in range(29):
 y=-10.41+i*.272
 z=.054+.153*(i+1)
 box(11.92,y,.042,2.82,.274,z-.042,K)
 box(11.92,y-.126,z,2.84,.034,.009,'kerb')
 for t in (-1,1):
  box(11.92+1.39*t,y,z,.033,.032,.928,J)
for x in (10.53,13.31):
 rod((x,-10.54,1.06),(x,-2.64,5.51),.045,J)
for i in range(27):
 y=-9.89+i*.272;z=.047+(i+1)*.16446
 box(9.02,y,z-.256,2.27,.274,.256,'包边')
 box(9.02,y-.129,z,2.26,.014,.008,'铜字')
for x in (7.86,10.18):
 for y,yy,z,zz in [(-11.03,-10.02,.063,.063),(-10.02,-2.67,.063,4.504),(-2.67,-1.4,4.504,4.504)]:
  mesh([pos(x,k,h+t) for k,h,t in ((y,z,.04),(yy,zz,.04),(yy,zz,.893),(y,z,.893))],[(0,1,2,3)],'通透玻璃')
  for h,r,key in ((.12,.112,R),(.91,.061,J)):
   rod((x,y,z+h),(x,yy,zz+h),r,key)
 for j in range(16):
  def bend(k):return (x,-11.03-.394*sin(k*pi/16),.58+.394*cos(k*pi/16))
  rod(bend(j),bend(j+1),.058,J)
box(9.02,-10.69,.045,2.32,1.49,.027,S)
box(10.65,-2.05,4.18,5.91,1.33,.323,'floorstone')
box(7.18,-4.57,.09,.92,3.65,1.09,C)
box(7.18,-4.57,1.15,.94,3.68,.09,K)
for x in (6.93,7.34):
 for k in range(8):
  y=-3.12-k*.43
  for j in range(9):
   a=random.random()*tau;w=random.uniform(.08,.22)
   mesh([pos(x,y,1.22),pos(x+w*cos(a),y+w*sin(a),1.5),pos(x+.22*cos(a),y+.22*sin(a),random.uniform(1.43,1.72)),pos(x-.02,y+.012,1.29)],[(0,1,2,3)],'ivy2')
box(17.42,-3.45,.03,7.47,3.35,6.16,C)
panes(17.42,-5.18,6.16,7.44,2.36,7,'绿玻',J)
box(17.42,-4,8.52,7.54,2.74,.22,F)
for x in (13.68,21.12):box(x,-4.93,.08,.312,.39,8.71,F)
for x in (5.68,-4.87):
 box(x,-4.73,.65,.13,.24,.87,'铜字')
 box(x,-4.73,1.48,.8,.54,.04,'靛')
# Canopy shadow, planter and sidewalk furniture
for x in (-14,-6,1.7,10,15.7):
 box(x,-15.72,.044,.88,.51,.48,K,random.uniform(-.1,.12))
mineral('消防红',(.351,.019,.012),.56)
for z,zz,r,r2 in ((.04,.12,.172,.158),(.12,.57,.104,.104),(.57,.62,.122,.122),(.62,.82,.109,.109),(.82,.856,.147,.147),(.856,.941,.132,.063),(.941,.992,.04,.04)):
 rod((2.89,-13.34,z),(2.89,-13.34,zz),r,'消防红',24,r2)
for t in (-1,1):
 rod((2.89,-13.34,.68),(2.89+t*.19,-13.34,.68),.069,'消防红',16)
 rod((2.89+t*.178,-13.34,.68),(2.89+t*.222,-13.34,.68),.088,'消防红',12)
for k in range(8):rod((2.89+.13*cos(k*tau/8),-13.34+.13*sin(k*tau/8),.12),(2.89+.13*cos(k*tau/8),-13.34+.13*sin(k*tau/8),.148),.014,S,6)
# Return rail along the edge of the raised entry
for y in (-3.02,-5.74):
 rod((6.44,y,.648),(6.44,y,1.61),.038,R)
rod((6.44,-3.02,1.61),(6.44,-5.74,1.61),.04,R)
rod((6.44,-5.74,1.61),(6.44,-7.12,.99),.04,R)
for j in range(32):
 y=-3.02-.132*j
 z=.648 if y>=-5.74 else .648+(y+5.74)*.449
 rod((6.44,y,min(z,.044 if y< -5.74 else .648)),(6.44,y,z+.96),.013,R)
rod((6.44,-7.12,.04),(6.44,-7.12,.99),.037,R)
flush('梧桐苑 · 独立扶梯、步梯、铭牌及花池',.002)
people=[p for p in people if (max((p.matrix_world@V(t)).z for t in p.bound_box)-min((p.matrix_world@V(t)).z for t in p.bound_box))>1.49]
for i,(x,y,z,a) in enumerate([(-1.75,-6.52,.041,1.45),(3.75,-4.02,.648,2.41),(7,-8.55,.041,.45),(1.57,-4,.648,2.26),(12.55,-7.69,1.737,3.19),(11.66,-6.33,2.503,2.92),(4.23,-8.26,.041,.31),(8.97,-8.53,1.034,2.84),(14.8,-9.2,.041,-.31),(13.97,-11.5,.041,1.54),(11.1,-12.8,.041,2.81),(8.72,-6.38,2.35,3.17),(-2.72,-3.11,.648,2.91),(-.52,-3.7,.648,2.96),(2.76,-2.98,.648,2.73),(-4.77,-7.51,.041,-.9),(3.11,-6.62,.041,2.91),(6.02,-9.72,.041,1.92),(9.33,-12.51,.041,1.22),(12.15,-9.87,.513,2.68),(11.18,-8.78,1.125,2.58),(9.16,-4.45,3.501,2.8),(11.57,-4.97,3.267,2.65),(13.14,-10.92,.041,.42),(15.22,-11.36,.041,1.89)]):
 place(people[i%len(people)],*pos(x,y,z),a)
for i,(x,y,f) in enumerate([(-10,-13.4,1.14),(13,-14.61,1.08),(2.1,-15.4,1.03),(-17,-14.4,1),(19,-15.5,.91)]):
 if i in (0,1,2):continue
 q=b.data.objects['X5 · 东南门内行道树.001'].copy();root.objects.link(q);q.name='Dec · 梧桐树列'
 q.location=pos(x,y,.02);q.scale*=f;q.rotation_euler.z=i*1.7
# Light from open east sky under crown
light(3,-8,11.8,14,870)
# Eaves, tiled returns, casing and equipment
for z in (9.31,20.19):
 box(.0,-3.28,z,42.6,.074,.072,J)
for x in (-3.22,.05,3.36,6.68):
 box(x,-3.99,9.165,.064,.038,.098,'包边')
for i in range(2):
 x=15.41+i*1.069
 box(x,-5.34,6.21,1.068,.047,.989,J)
 d=b.data.meshes.new('灯片');d.from_pydata([pos(x+u,-5.367,6.225+v) for u,v in ((-.51,0),(.51,0),(.51,.953),(-.51,.953))],[],[(0,1,2,3)])
 uv=d.uv_layers.new()
 for v,p in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):v.uv=p
 key='food-sign-'+str(i);paint(key,(.22,.21,.16),.54,.33)
 tr=M[key].node_tree;tex=tr.nodes.new('ShaderNodeTexImage')
 tex.image=b.data.images.load(str(Path('archive/december-maps',key+'.jpg').resolve()));tex.image.pack()
 bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
 for inp in ('Base Color','Emission Color'):tr.links.new(tex.outputs[0],bs.inputs[inp])
 d.materials.append(M[key]);o=b.data.objects.new('Dec · 餐厅灯箱',d);root.objects.link(o)
for i in range(4):
 box(10.1+i*.55,-1.28,5.01,.31,.035,1.35,'低反玻璃')
box(10.8,-1.36,6.91,4.79,.34,.138,'乳光')
box(7.62,-2.31,4.54,.41,.55,4.61,F)
for i in range(7):
 x=-5+i*1.65
 box(x,-5.777,.487,.444,.016,.063,'clean')
 for t in (-.151,.151):box(x+t,-5.791,.49,.039,.016,.055,'红棕木')
# Diagonal wear follows the approach to the main doors
for k in range(36):
 x=random.choice([-.8,1.1,3.3])+random.uniform(-.32,.32)
 box(x,-5.787,.176,random.uniform(.035,.14),.002,.006,'floorstone')
for k in range(8):
 x=1.21+.16*k
 box(x,-6.45,.044,.132,.25,.012,'包边')
 for j in range(4):box(x,-6.537+.06*j,.056,.108,.023,.009,'灰接缝')
flush('梧桐苑 · 灯箱、层间压条与踏面排水',.001)
def uplight(x,y,z,tx,ty,tz,power,size):
 light(x,y,z,size,power);q=root.objects[-1]
 q.rotation_euler=(pos(tx,ty,tz)-q.location).to_track_quat('-Z','Y').to_euler()
uplight(3,-13,13,3,-1,11,3910,21)
uplight(-10,-10,6,3,-3,4.7,890,12)
# Sun filtering through the plane tree crown
for j,rgb in enumerate([(.071,.138,.019),(.17,.259,.026),(.132,.242,.032),(.245,.339,.034),(.083,.174,.027)]):
 name='梧桐叶'+str(j);paint(name,rgb,.72)
 tree=M[name].node_tree
 out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 tr=tree.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*rgb,1)
 mix=tree.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.36
 tree.links.new(bs.outputs[0],mix.inputs[1]);tree.links.new(tr.outputs[0],mix.inputs[2]);tree.links.new(mix.outputs[0],out.inputs[0])
mineral('梧桐皮',(.215,.191,.15),.88,16,.012)
bark=M['梧桐皮'].node_tree
n=bark.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.6
bark.links.new(next(t for t in bark.nodes if t.type=='TEX_COORD').outputs['Object'],n.inputs[0])
ramp=bark.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
for t,v in zip(ramp.color_ramp.elements,[(.27,(.113,.093,.06,1)),(.71,(.402,.363,.29,1))]):t.position,t.color=v
for f,c in [(.447,(.166,.131,.083,1)),(.466,(.315,.257,.185,1)),(.545,(.351,.338,.244,1)),(.566,(.495,.436,.348,1))]:ramp.color_ramp.elements.new(f).color=c
bark.links.new(n.outputs[0],ramp.inputs[0]);bark.links.new(ramp.outputs[0],next(t for t in bark.nodes if t.type=='BSDF_PRINCIPLED').inputs[0])
rng=random.Random(428)
def twig(p,q,r,r2):
 mid=(p+q)*.5+V((rng.uniform(-.17,.17),rng.uniform(-.16,.16),.067))*(1 if r>.03 else .24)
 d=q-p;direction=d.normalized();a=direction.orthogonal().normalized();b1=direction.cross(a)
 rings=7 if r>.03 else 3;count=14 if r>.03 else 6
 points=[];polys=[]
 for i in range(rings):
  t=i/(rings-1);c=p.lerp(q,t)+4*t*(1-t)*(mid-(p+q)*.5)
  for k in range(count):
   ang=k*tau/count;radius=(r*(1-t)+r2*t)*(1+.067*sin(5*ang+3*t))
   points.append(pos(*(c+(a*cos(ang)+b1*sin(ang))*radius)))
   if i:
    j=i*count+k;l=i*count+(k+1)%count
    polys.append((j-count,l-count,l,j))
 mesh(points,polys,'梧桐皮')
for x,y,h in [(6.85,-14.04,10.56),(-2.25,-14.6,12.7),(16.81,-13.6,11.7)]:
 box(x,y,.042,1.45,1.4,.064,'茶')
 for t in (-1,1):
  box(x+t*.77,y,.052,.09,1.62,.108,K)
  box(x,y+t*.761,.052,1.47,.1,.112,K)
 base=V((x,y,.084));fork=V((x-.23,y+.36,3.86));twig(base,fork,.327,.235)
 for j in range(8):
  t=tau*j/8+x
  a=V((x+2.54*cos(t),y+2.71*sin(t),h-2.1+rng.random()))
  origin=fork+V((.16*sin(j),.17*cos(j),1.34+.44*(j%3)))
  if j%2==0:twig(fork,origin,.172,.136)
  twig(fork if j%2 else origin,a,.112,.061)
  for k in range(4):
   u=t+(k-1.5)*.562
   p=a+V((2.89*cos(u),2.83*sin(u),rng.uniform(.86,3.6)))
   twig(a,p,.074,.015)
   for l in range(7):
    start=a.lerp(p,.28+rng.random()*.71)
    tip=start+V((rng.uniform(-1.2,1.2),rng.uniform(-1.4,1.4),rng.uniform(-.47,1.4)))
    twig(start,tip,.013,.004)
    for m in range(48):
     c=tip+V((rng.gauss(0,.53),rng.gauss(0,.51),rng.gauss(0,.395)))
     t2=rng.random()*tau;r=rng.uniform(.085,.181)
     u1=V((cos(t2),sin(t2),rng.uniform(-.76,.76)))*r
     u2=V((-sin(t2),cos(t2),rng.uniform(-.67,.67)))*r
     mesh([pos(*(c+i*u1+j*u2)) for i,j in ((0,-.74),(-.84,-.14),(-.55,.04),(-.82,.64),(-.23,.38),(0,1),(.25,.38),(.82,.64),(.56,.04),(.84,-.14),(0,.01))],[(10,k1,(k1+1)%10) for k1 in range(10)],'梧桐叶'+str(rng.randrange(5)))
 flush('梧桐苑 · 分枝与透光掌状叶',0)
# Close the escalator soffit across both side cheeks
for x in (7.87,10.17):
 mesh([pos(x,y,z) for y,z in ((-10,.05),(-2.67,4.505),(-2.67,4.13),(-9.39,.045))],[(0,1,2,3)],R)
mesh([pos(x,y,z) for x,y,z in ((7.87,-9.39,.045),(10.17,-9.39,.045),(10.17,-2.67,4.13),(7.87,-2.67,4.13))],[(0,1,2,3)],K)
for y in (-11.15,-10.54):box(9.02,y,.075,2.04,.032,.004,'灰接缝')
# window returns on the existing west dormitory
frame(-168.09,-175.57,3.92,pi/2)
for i in range(5):
 for j in range(6):
  x=(i-2)*3.08;h=.97+j*3.13
  panes(x,-.42,h,1.77,1.81,3,'低反玻璃',S)
  box(x,-.59,h-.096,2.06,.42,.097,'kerb')
  if (i+j)%3==0:
   box(x+1.11,-.56,h-.22,.62,.34,.431,F)
   rod((x+1.02,-.734,h),(x+1.02,-.76,h),.153,K,17)
flush('东侧扶梯封底及邻楼窗台',.002)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(Path('archive/delivery.blend').resolve()),compress=True)
