# Original lettering from user's frontal photograph, separated into counters and outlines.
pal.update(inscription='303243',hallglass='7c98a2',champagne='baab92',interior='454b48',striplight='faf6df',entrytile='ddd7ce',reflect='416070')
def arch(u,d,h):return (u,-38.688-d,h)
ins=cv.imread('signature.png',0)
rects=[(181,262,57,282),(575,793,36,268),(857,1041,41,244),(1119,1292,63,231),(1359,1596,39,255)]
for ch,(a,b1,c,d) in zip('钱学森圖書館',[(45,246,61,284),(332,518,62,268)]+rects[1:]):
 group('41 门楣题字 / '+ch)
 glyph(ins,a,b1,c,d,((a+b1)/2-853)*.00493,(b1-a)*.00493,(d-c)*.00682,13.49,155)
 m[:]=['inscription']*len(m)
group('41 门楣题字 / 落款')
glyph(ins,1650,1730,86,227,4.12,.39,.87,13.46,164)
m[:]=['inscription']*len(m)
group('42 门厅 / 通透幕墙与门禁')
box(0,-38.26,12.52,26.34,.84,1.96,'entrytile')
for i in range(35):box((i-17)*.765,-38.691,12.53,.018,.014,1.92,'metal')
for z in [12.55,13.47,14.43]:box(0,-38.697,z,26.33,.024,.021,'metal')
box(0,-32,12.29,25.94,12,.25,'grey')
box(0,-32,4.23,25.96,12,.27,'pave')
box(0,-25,0,25.96,.25,12.38,'interior')
box(0,-34,0,26,8,4.22,'win')
for s in [-1,1]:
 box(s*12.89,-32,4.5,.17,12,7.88,'interior')
 for x in [4,10]:
  cyl(s*x,-29.6,4.5,.31,7.9,'grey',24)
 for y in [-27,-30,-33,-36]:box(s*6,y,11.84,11,.076,.087,'striplight')
 for j in range(6):box(s*(4.1+j*1.18),-31,4.5,.44,.63,1.06,'metal')
 for x in [1.15,6.64]:
  box(s*x,-38.91,4.47,.078,1.61,2.32,'champagne')
  box(s*x,-39.65,4.5,.089,.091,2.28,'metal')
 for x in [1.75,2.25]:
  box(s*x,-39.2,4.49,.45,.24,.075,'grey')
  box(s*x,-39.2,4.56,.44,.07,1.77,'blue' if s==1 else 'white')
 box(s*1.32,-37.99,4.53,.064,.14,2.64,'metal')
 for j in range(2):
  x=s*(.34+.68*j)
  box(x,-38.45,4.58,.63,.034,2.54,'hallglass')
  bar((x,-38.52,5.21),(x,-38.52,5.86),.022,'champagne')
 box(s*3.38,-41.12,4.55,.065,2.08,.96,'metal')
box(0,-39.21,4.52,2.1,2.09,.035,'red')
box(0,-39,7.15,2.84,1.92,.084,'champagne')
zs=[4.5,7.01,7.92,9.96,10.98,12.55]
for j,(z,Z) in enumerate(zip(zs,zs[1:])):
 for i in range(16):
  x=(i-7.5)*1.54
  if j==0 and abs(x)<1.55:continue
  mesh([(X,-38.19,z1) for X,z1 in [(x-.77,z),(x+.77,z),(x+.77,Z),(x-.77,Z)]],[(0,1,2,3)],'hallglass')
 box(0,-38.24,Z,24.75,.19,.064,'champagne')
for i in range(17):box((i-8)*1.54,-38.23,4.47,.066,.17,8.06,'champagne')
for j in range(2):
 for s in [-1,1]:
  x=s*(3.8+3*j)
  strip((x,-40),(x,-41.94),5.43,.07,.074,'metal')
  strip((x,-41.94),(s*7.98,-41.94),5.43,.084,.074,'metal')
group('43 环桥 / 桥头铺装与扶手')
for s in [-1,1]:
 for j in range(15):
  cyl(s*2.96,-57.13-j*.71,4.47,.032,1.04,'metal',8)
 for z in [4.7,5.04,5.51]:strip((s*2.96,-57.2),(s*2.96,-67.21),z,.054,.048,'metal')
 for i in range(24):
  a=i*pi/12
  mesh([(s*r*cos(t),-50.39+.885*r*sin(t),4.57) for r,t in [(7.88,a),(7.9,a),(7.9,a+pi/12),(7.88,a+pi/12)]],[(0,1,2,3)],'metal')
for s in [-1,1]:
 box(s*3.76,-38.82,4.52,.48,.13,.06,'stone')

