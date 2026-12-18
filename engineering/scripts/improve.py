def change(p,ls):
 s=open(p,encoding='utf8').read()
 for a,b in ls:
  if a not in s:print(a)
  s=s.replace(a,b)
 open(p,'w',encoding='utf8').write(s)
change('model.py',[("if abs(x)<105 and 482<y<540:continue","if abs(x)<105 and 482<y<540:continue\n  if abs(x)<66 and 426<y<449:continue"),("for j in range(72):","for j in range(0):")])
change('assets.py',[(next(l for l in open('assets.py',encoding='utf8') if l.startswith('tm.update')),'''tm.update(library('assets/trees/willow.blend'))
'''),("S.cycles.transparent_max_bounces=14","""S.cycles.transparent_max_bounces=48
for m in set(m for me in tm.values() for m in me.materials):
 if not m or not m.use_nodes:continue
 nt=m.node_tree
 for p in list(nt.nodes):
  if p.type!='BSDF_PRINCIPLED' or not p.inputs['Alpha'].is_linked:continue
  socket(p,'Alpha',mathop(p.inputs['Alpha'].links[0].from_socket,'GREATER_THAN',.37,15,-690))
  if p.inputs[0].is_linked:
   oldcol=p.inputs[0].links[0].from_socket
   tint=blend(oldcol,(1.55,1.45,1.3,1),1.,'MULTIPLY',-120,960)
   socket(p,0,tint)
   socket(p,'Emission Color',tint);socket(p,'Emission Strength',.18)
"""),("if h<4.5 and shrubs and near:o.data=C(shrubs)","""if 155<y<237 and 18<abs(x)<30:
   o.data=tm['Willow'];o.scale=(h*.76,h*.76,h)
  elif h<4.5 and shrubs and near:
   o.data=C(shrubs);o.scale*=1.24"""),("elif near:","""elif near:
   if y<150:o.scale*=1.22
   if y>395 and abs(x)<14:o.location.x*=1.42"""),("for j in range(42):","for j in range(26):"),("for j in range(23):person(U(-8,8),U(392,419),-5.0)","for j in range(23):\n y=U(392,419);person(U(-8,8),y,-y/80+.1)")])
change('build.py',[("socket(mix,0,rl.outputs['Mist']);","""blur=nt.nodes.new('CompositorNodeBlur');blur.filter_type='GAUSS';blur.size_x=6;blur.size_y=6;blur.location=(10,-300)
socket(blur,0,rl.outputs['Mist'])
socket(mix,0,blur.outputs[0]);"""),("380,185,290,1","380,185,290,1,432,337"),("S.world.mist_settings.start=65","S.world.mist_settings.start=102"),("socket(bg,1,.21)","socket(bg,1,.27)")])
change('gate.py',[("box(0,436.5,ground(436)-.28,78,25,.377,'road')","box(0,436.5,-5.72,78,25,.399,'road')\nbox(0,414,-5.54,19,25,.56,'road')"),("for j in range(21):","for j in range(0):"),("-.18*t","-.18*t"),("U(0,6),.94","U(0,6),.94")])
change('flight.py',[("((7,466,13),(0,428,.1),31),((-3,459,5.7),(0,428,.2),30)","((6,479,20),(0,428,-.2),32),((-4,467,6.8),(0,428,-.3),29)")])

