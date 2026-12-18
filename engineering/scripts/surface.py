sys.path.insert(0,os.getcwd())
from assets.surfaces.scripts.slab import maps
def blend(a,c,f,mode='MIX',x=-180,y=710):
 n=node('MixRGB',x,y);n.blend_type=mode;socket(n,0,f);socket(n,1,a);socket(n,2,c);return n.outputs[0]
for key,mat in M.items():
 nt=mat.node_tree;p=nt.nodes.get('Principled BSDF')
 def old(n):return p.inputs[n].links[0].from_socket
 if key in ['cut','bronze','patina','metal','gold']:
  socket(p,'Metallic',.68);socket(p,'Roughness',.38)
 if key in ['win','glass','lit','blue','water']:
  socket(p,'Metallic',.58);socket(p,'Roughness',.086);socket(p,'Coat Weight',.65)
  socket(p,'Coat Roughness',.08)
  if key!='water':nt.nodes.get('Bump').inputs['Distance'].default_value=.00052
 if key=='ivory':
  pos=node('NewGeometry',-1560,0).outputs['Position'];sep=node('SeparateXYZ',-1360,0);socket(sep,0,pos)
  X,Y,Z=sep.outputs;co=node('CombineXYZ',-825,0);socket(co,0,mathop(X,'ADD',mathop(Y,'MULTIPLY',.22,-1150,-110),-970,90));socket(co,1,Z)
  brick=node('TexBrick',-580,110);brick.offset=.5;socket(brick,0,co.outputs[0]);socket(brick,'Color1',(.79,.83,.86,1));socket(brick,'Color2',(.64,.71,.74,1));socket(brick,'Mortar',(.41,.45,.46,1));socket(brick,'Mortar Size',.00145);socket(brick,'Scale',1);socket(brick,'Brick Width',.052);socket(brick,'Row Height',.238)
  socket(p,0,brick.outputs[0]);socket(p,'Roughness',.36)
  bump=node('Bump',-270,-190);bump.invert=True;socket(bump,'Height',brick.outputs[1]);socket(bump,'Distance',.001);socket(p,'Normal',bump.outputs[0])
 if key not in ['tile','lawn','road','pave','roof','grass']:continue
 pos=node('NewGeometry',-1860,1050).outputs['Position']
 if key=='tile':
  d=maps(nt,pos)
  tint=blend(d['diff'],(4.2,4.45,4.8,1),1,'MULTIPLY',-690,1050)
  col=blend(old(0),tint,.21)
 else:
  typ,L,fac={'pave':('concrete_pavement_02',3.6,.56),'road':('asphalt_01',3.4,.61),'lawn':('grass_ground',4.2,.48),'grass':('leafy_grass',2.8,.49),'roof':('asphalt_02',3.8,.47)}[key]
  sc=node('VectorMath',-1460,1450);sc.operation='SCALE';socket(sc,0,pos);socket(sc,'Scale',1/L)
  d={}
  for j,k in enumerate(['diff','rough','disp']):
   n=node('TexImage',-1020,1570-j*295);n.projection='BOX';socket(n,0,sc.outputs[0])
   n.image=b.data.images.load(os.path.abspath('assets/surfaces/materials/'+typ+'/'+typ+'_'+k+'_1k.jpg'))
   if k!='diff':n.image.colorspace_settings.name='Non-Color'
   n.image.pack();d[k]=n.outputs[0]
  col=blend(old(0),d['diff'],fac)
 socket(p,0,col);socket(p,'Roughness',d['rough'])
 bump=node('Bump',-120,-770);socket(bump,'Strength',.4);socket(bump,'Distance',.002 if key=='tile' else .056);socket(bump,'Height',d['disp']);socket(bump,'Normal',old('Normal'));socket(p,'Normal',bump.outputs[0])

for key in ['hallglass','champagne','striplight','inscription','entrytile']:
 nt=M[key].node_tree;p=nt.nodes.get('Principled BSDF')
 if key=='hallglass':
  socket(p,0,(.52,.76,.81,1));socket(p,'Transmission Weight',.94);socket(p,'Metallic',.105);socket(p,'Roughness',.061);socket(p,'IOR',1.52)
  noise=node('TexNoise',-660,-200);socket(noise,0,node('NewGeometry',-904,20).outputs['Position']);socket(noise,'Scale',.84);socket(noise,'Detail',1.)
  w=node('Bump',-357,-260);socket(w,'Height',noise.outputs[0]);socket(w,'Strength',.35);socket(w,'Distance',.016);socket(p,'Normal',w.outputs[0])
 if key in ['champagne','inscription']:socket(p,'Metallic',.61);socket(p,'Roughness',.34)
 if key=='striplight':socket(p,'Emission Color',(.98,.95,.81,1));socket(p,'Emission Strength',3.4)
 if key=='entrytile':
  pos=node('NewGeometry',-1130,0).outputs['Position'];sep=node('SeparateXYZ',-923,0);socket(sep,0,pos);co=node('CombineXYZ',-715,0);socket(co,0,sep.outputs[0]);socket(co,1,sep.outputs[2])
  br=node('TexBrick',-512,0);br.offset=0;socket(br,0,co.outputs[0]);socket(br,'Color1',(.74,.72,.66,1));socket(br,'Color2',(.67,.66,.6,1));socket(br,'Scale',1.);socket(br,'Mortar Size',.0028);socket(br,'Mortar',(.34,.34,.32,1));socket(br,'Brick Width',.191);socket(br,'Row Height',.107);socket(p,0,br.outputs[0])

