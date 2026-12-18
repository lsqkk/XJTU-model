# Parking deck pattern in DJI_0845. Leave the central axis and the walkway at the entrance free.
traffic=layer('南广场 · 停放车辆')
rub=material('轮胎橡胶',(.014,.013,.012),.77)
window=material('客车玻璃',(.018,.04,.051),.128,.46)
paints=[material('车漆 '+str(i),v,.24,.39) for i,v in enumerate([(.75,.77,.75),(.14,.51,.074),(.06,.33,.035),(.33,.34,.34),(.035,.051,.084),(.046,.042,.046)])]
lamp=material('尾灯',(.37,.012,.006),.19,.22)
white=paints[0];steel=b.data.materials['silver']
def vehicle(X,Y,bus):
 start();W,L,H=(2.45,9.7,3.04) if bus else (1.79,4.45,R.uniform(1.42,1.75));Z=7.244
 paint=R.choice(paints[:3] if bus else [white,white,white,*paints[3:]])
 box(X,Y,Z+.266,W,L,H*.38,paint,0,1.014)
 box(X,Y,Z+.266+H*.38,W,L if bus else L*.714,H*.47 if bus else H*.39,window,0,.97 if bus else .71)
 box(X,Y,Z+.266+H*(.85 if bus else .77),W*(.99 if bus else .74),L*(.99 if bus else .53),.11 if bus else .071,paint)
 if bus:
  box(X,Y+.6,Z+.355+H*.85,1.55,4,.137,white)
  for i in [-1,1]:
   for k in range(7):box(X+i*W*.5,Y+(k-3)*1.33,Z+1.38,.037,.094,1.48,rub)
   for k in range(6):box(X+i*.41,Y+k*.198-.2,Z+3.081,.51,.066,.032,steel)
 for i in [-1,1]:
  for j in [-1,1]:
   r=.46 if bus else .3;pt=Vector((X+i*W*.5,Y+j*L*.308,Z+r))
   bar(pt-Vector((i*.231,0,0)),pt+Vector((i*.024,0,0)),r,rub,16)
   bar(pt,pt+Vector((i*.034,0,0)),r*.56,steel,12)
   box(X+i*W*.32,Y+j*L*.5,Z+H*.34,.37,.065,.17,lamp if j>0 else white)
  box(X+i*W*.536,Y-L*.323,Z+H*.673,.21,.22,.15,paint)
 finish('通勤车' if bus else '停放车辆',traffic,.024)
for xx in [-33.9,-27.1,-23.7,-13.5,-6.7,6.7,10.1,20.3]:
 vehicle(xx+R.uniform(-.12,.12),-498+R.uniform(-.48,.48),True)
for sign in [-1,1]:
 for j in range(9):
  if R.random()<.18:continue
  vehicle(sign*(16.71+2.54*j)+R.uniform(-.13,.13),-518.6+R.uniform(-.27,.3),False)

