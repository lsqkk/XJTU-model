# Limit image coordinates at the junction and restore a continuous planted neck.
key='玻璃与屋面复核'
nt=b.data.materials['hallglass'].node_tree
m=b.data.materials['hallglass'].copy();m.name='SRC · hallglass';m.use_fake_user=True
p=nt.nodes.get('Principled BSDF');idx=-1
for n in list(nt.nodes):
 if n.type=='BUMP':n.inputs['Distance'].default_value=.003
link(p.inputs['Roughness'],ramp(node('NewGeometry').outputs['Random Per Island'],.027,.089,0,1))
# More irregular understory along the two planted islands visible in DJI 0828.
for sign in (-1,1):
 for x,y,h in [(27,-44,7),(29,-39,6.3),(32,-33,8),(37,-24,7.2),(44,-14,8),(40,-10,6),(37,-7,6.8),(34,-12,5.9)]:
  o=b.data.objects.new('PR · 庭院混植',b.data.meshes[R.choice(['Alder','Beech','Plane0'])]);plants.objects.link(o)
  o.location=(x*sign,y,-y/80-.1);o.rotation_euler.z=R.random()*6.28
  o.scale=(h*1.14,h*.97,h*R.uniform(.88,1.14))
# Roof drainage staining, avoiding windows and the planted beds.
for obj in s.objects:
 if not obj.name.startswith('02 退台'):continue
 for slot in obj.material_slots:
  if slot.name!='roof':continue
  if 'PR · 退台防水层' not in b.data.materials:
   mat=slot.material.copy();mat.name='PR · 退台防水层'
   nt=mat.node_tree;p=nt.nodes.get('Principled BSDF');idx=-1;key='防水层'
   pos=node('NewGeometry').outputs['Position']
   stain=ramp(noise(pos,.23),(.54,.46,.38),(1.17,1.06,.87),.37,.62)
   link(p.inputs[0],mul(original(p.inputs[0]),stain))
  slot.material=b.data.materials['PR · 退台防水层']
# Keep settings with the camera collection for reproducibility.
cc['render']='Cycles CPU / 1152 × 648 / 16 spp review / 48 spp saved'
cc['source']='2024-09-22 · DJI_0823 50%, DJI_0828 4%, DJI_0850 93%'
cc['walk']='38 mm · 1.6 m above bridge deck · no matched photo'

for k,ev in {'823-1':-.52,'828-0':.045,'850-2':.15,'walk':-.055}.items():cams[k]['EV']=ev
