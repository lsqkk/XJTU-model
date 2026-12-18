from pathlib import Path
p=Path('apply4.py')
s=p.read_text(encoding='utf8').replace("22533e","163923").replace("285940","193c26").replace("a59a5d","897344").replace("a56659","c18c83").replace("('turf','163923'","('terracotta4','9a4e44',.12,.44),('skin4','ae7252',0,.5),('turf','163923'").replace("'drygrass':.38","'drygrass':.136").replace("exec(helper[helper.index(\"coll={}\")", """for key in ['court','clay','rubber','turf','pile','drygrass']:
 t=M[key].node_tree
 for n in t.nodes:
  if n.type=='VALTORGB':
   for e,mul in zip(n.color_ramp.elements,[.72,1.24] if key=='drygrass' else [.84,1.1]):
    e.color=tuple(c*mul for c in M[key].diffuse_color[:3])+(1,)
  if n.type=='BSDF_PRINCIPLED':n.inputs['Specular IOR Level'].default_value=.18
  if n.type=='TEX_NOISE' and key in ['rubber','court','clay']:n.inputs['Scale'].default_value=5
exec(helper[helper.index("coll={}")""")
s=s[:s.index('walkers=')]+"""for y in [-378,-432,-489,-521,-559]:
 for j in range(6):plant(242+j*1.6,y+random.uniform(-6,5),random.uniform(12,19),'Plane0')
for j in range(18):
 plant(187,-537+10*j,random.uniform(13.5,18.5),'Plane0')
for j in range(14):plant(69,-471+j*8,random.uniform(10.5,15.5),'Plane0')
for j in range(18):plant(53+5.6*j,-590,random.uniform(10,15),'Alder')
"""+s[s.index('for img in'):]
p.write_text(s,encoding='utf8')
p=Path('field4.py')
s=p.read_text(encoding='utf8').split('pickle.dump')[0].replace("faces,'ridge'","faces,'terracotta4'").replace('for k in range(n):\n  Z=','''if kind==3:
  for i in range(5):
   box(x-w*.41+i*w*.2,y,z+.12,2.34,1.33,.68,'grey')
   box(x-w*.41+i*w*.2,y,z+.8,2.52,1.52,.09,'cap')
  for j in [-1,1]:box(x,y+d*.31*j,z+.08,w-2,.19,.21,'beige')
 if kind==1:
  for u in [-1,1]:
   box(x+u*(w/2-.76),y,z+.09,1.36,d-.1,1.72,'tile')
   box(x+u*(w/2-.76),y,z+1.81,1.41,d,.09,'cap')
 for k in range(n):
  Z=''')
p.write_text(s,encoding='utf8')
