p='model.py'
s=open(p,encoding='utf8').read()
s=s.replace("if 'building'in t:","if 'building'in t:\n  if -143<x<-70 and -126<y<-57:continue")
s=s.replace("if abs(x)<70 and -122<y<100","if -144<x<70 and -122<y<100")
s=s.replace("if occ[int","if -149<x<-69 and -128<y<-55:continue\n if occ[int")
s=s.replace("wall(x,y+7.4,0,w,14.8,h)","wall(x,y+7.4,0,w,14.8,h)\n  if i<3:box(x-s*w*.36,y+15,0,4,7,h-.12,'tile')")
s=s.replace("wall(X-s*1.9,y+14,0,4,6,h)","wall(X-s*1.9,y+14,0,4,6,h-.12)")
s=s.replace("box(x,y,z+h,w-.26,d-.26,.05,roof)","box(x,y,z+h-.01,w-.26,d-.26,.09,roof)").replace("wall(54*s,78,0,13,43,16.5)","wall(54*s,78,0,13,43,16.57)")
s=s.replace("box(0,-7.25","box(0,-7.25").replace("12*H)","12*H+.08)")
s=s.replace("(53,5),(34,26)","(58,5),(38,26)").replace("range(16):window(s*(27+k*1.35)","range(18):window(s*(27+k*1.42)").replace("range(17):box(s*(26.35+k*1.35)","range(19):box(s*(26.35+k*1.42)")
s=s.replace("s*U(2,18)","s*U(2,18)").replace("U(4,9)","U(6,12)").replace("U(4,12)","U(6,14)")
s=s.replace("crown(X,Y,Z,.156+lod*.023,.19+lod*.02,[8,6,4][lod],base+R.randrange(2))","if lod==2:crown(X,Y,Z,.197,.23,5,base+R.randrange(2))").replace("[19,5,0]","[27,15,5]").replace("crown(x,y,z,.063,.075,4,base+R.randrange(3))","crown(x,y,z,.052+lod*.014,.061+lod*.014,4,base+R.randrange(2))").replace("if lod==0:","if lod<2:").replace("range(27):","range([51,17][lod]):").replace("U(.008,.024)","U(.009,.026)+lod*.009")
s=s.replace("if hypot(x,y)<340","if hypot(x,y)<255").replace("trees.append", "trees.append")
s=s.replace("soil='8b9341'","soil='778934'").replace("grass='6c803f'","grass='58733a'").replace("lawn='637543'","lawn='485f34'").replace("glass='366071'","glass='4b7076'").replace("tile='ddd5ca'","tile='c6bdb6'").replace("win='283b42'","win='344448'").replace("lit='566468'","lit='707572'")
s=s.replace("print('trees',len(trees))","exec(open('detail.py',encoding='utf8').read())\nprint('trees',len(trees))")
open(p,'w',encoding='utf8').write(s)
p='build.py'
s=open(p,encoding='utf8').read().replace("exposure=.18","exposure=-.52").replace("sun.energy=6.3","sun.energy=7.2").replace("(.68,.64,-.84)","(.89,.47,-.76)").replace("socket(bg,1,.29)","socket(bg,1,.21)").replace(".54 if key!=",".32 if key!=").replace("c*.43","c*.25").replace("Mortar Size',.013","Mortar Size',.017").replace("from mathutils import Vector","from mathutils import Vector").replace("Subsurface Weight',.035","Subsurface Weight',0.0").replace("size*1.09","size*1.05").replace("13.66,1.23","13.66,1.39")
s=s.replace("cam=link", """S.use_nodes=True
S.view_layers[0].use_pass_mist=True
S.world.mist_settings.start=65
S.world.mist_settings.depth=1150
S.world.mist_settings.falloff='LINEAR'
nt=S.node_tree
rl=nt.nodes.get('Render Layers')
mix=nt.nodes.new('CompositorNodeMixRGB')
mix.location=(240,150);nt.nodes.get('Composite').location=(540,120)
socket(mix,0,rl.outputs['Mist']);socket(mix,1,rl.outputs['Image']);socket(mix,2,(.61,.74,.89,1))
socket(nt.nodes.get('Composite'),0,mix.outputs[0])
cam=link""")
open(p,'w',encoding='utf8').write(s)

