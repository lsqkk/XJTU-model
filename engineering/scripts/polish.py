p='wen.py'
s=open(p,encoding='utf8').read().replace('for x in [-27,29]:','for x in ([-27,29] if s==1 else []):').replace('strip((0,-301)','strip((3.16*cos(a*pi/4),-301+3.16*sin(a*pi/4))').replace('4.094,.65,.027','4.085,.65,.024')
s+="""
group('文治路06 · 门廊收边与花台')
for s in [-1,1]:
 for i in range(6):
  x=s*(9.36+i*1.44)
  box(x,-167.4,9.36,1.47,.43,.84,'tile')
  box(x,-167.4,10.2,1.47,.55,.14,'cap')
 for i in range(4):
  box(s*8.973,-165.95+i*.43,9.36,.4,.46,.85,'tile')
 for j in range(9):
  y=-136.1-j*1.15
  box(s*15,y,3.87,4.4,1.17,.51,'shade')
 for yy in [-181,-196,-208]:
  for i in [-2,-1,1,2]:
   box(16.95*s,yy+i,10.42,.09,.055,.59,'metal')
  box(15.82*s,yy,9.398,2.12,4,.037,'rose')
 for j in [-1,1]:
  x=s*5+j*1.1
  box(x,-227.56,9.36,.24,.42,2.95,'metal')
  box(s*6,-226.75,9.36,1.1,.9,.61,'stone')
  cyl(s*6,-226.75,9.98,.42,.56,'shade')
 for x in range(22,69,8):
  box(s*x,-143,3.9,7.5,2.6,.55,'shade')
for j in range(2):box(0,-226.86+j,12.31,15.9,1.04,.073,'cap')
"""
s=s.replace("  box(s*6,-226.75"," if s:\n  box(s*6,-226.75")
open(p,'w',encoding='utf8').write(s)
p='apply2.py';s=open(p,encoding='utf8').read().replace('random.seed(72)','''random.seed(72)
for o in list(s.objects):
 if o.name.startswith('乔木') and 20<abs(o.location.x)<73 and -162<o.location.y<-120:
  if -159<o.location.y<-147:remove(o)
  else:o.data=b.data.meshes['Plane1']
''')
s=s.replace('walkers=[','''for t in [-1,1]:
 for x in range(22,68,8):
  tree(t*x,-141,3.96,random.uniform(12,17),'主楼群')
  tree(t*x,-161,3.96,random.uniform(11,15),'主楼群')
walkers=[''')
open(p,'w',encoding='utf8').write(s)

