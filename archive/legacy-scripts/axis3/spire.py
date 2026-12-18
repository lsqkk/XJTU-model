# DJI 0865: two flat feet on one edge, arch with raised central arris,
# projecting return above the opposite edge, continuous loft into rectangular stalk.
inox=mat('旧不锈钢 · 锻纹','b2b0a6',1.67,.39,.78,.0014)
oxide=mat('翼板阴面','747069',2,.53,.67,.001)
H=Z+24.6
pavingTop=tower(1)
part([(x,Y+y,H) for x,y in pavingTop],[tuple(reversed(range(8)))],clad)
# transverse section across the front; flank widths expand towards the arch spring
for sg in [-1,1]:
 def section(t):
  w=.82+.063*sin(pi*t)
  inner=.538*sqrt(max(0,1-t**5.3))
  return [(sg*x,Y+y,H+t*3.24) for x,y in [(inner,-.48),(inner+.032,-.68),(w-.052,-.687),(w,-.624),(w,-.338),(w-.036,-.288),(inner,-.288)]]
 for i in range(65):
  a=section(i/65);b1=section((i+1)/65)
  for j in range(7):part([a[j],a[(j+1)%7],b1[(j+1)%7],b1[j]],[(0,1,2,3)],inox if j!=6 else oxide)
 for h in [1.4,2.61]:
  a=section(h/3.24)
  for j in range(1,5):rod(a[j],a[j+1],.004,oxide,6)
 # folded wing from arch to outer nose, with dark recess below
 def rib(t):
  z=3.24+t*1.14;w=.823+.075*sin(pi*t)
  return [(sg*x,Y+y,H+z+dz) for x,y,dz in [(0,-.76,.0),(.26,-.679,0),(w-.062,-.68,0),(w,-.575,0),(w,-.285,0),(.52,-.15,.52*(1-t)),(.205,.31,.82*(1-t)),(.173,.72,-.17*(1-t)),(0,.78,-.17*(1-t))]]
 for i in range(32):
  a=rib(i/32);b1=rib((i+1)/32)
  for j in range(8):part([a[j],a[j+1],b1[j+1],b1[j]],[(0,1,2,3)],inox if j not in (5,6) else oxide)
 a=rib(0)
 part(a,[(0,1,2,3,4,5,6,7,8)],oxide)
 for i in range(52):
  def fin(t):
   # shoulder sweeps inward at the foot and is nearly vertical at the tip
   w=1/(1+24*t**2.45);d=1/(1+19*t**2.8)
   v=[]
   for j,(x,y,z) in enumerate(rib(1)):
    xx=x*w+sg*.096*(1-w)*sin(j*pi/8)
    yy=(y-Y)*d+.54*(1-d)-.188*(1-d)*cos(j*pi/8)
    v.append((xx,Y+yy,H+4.38+3.38*t))
   return v
  a=fin(i/52);b1=fin((i+1)/52)
  for j in range(8):part([a[j],a[j+1],b1[j+1],b1[j]],[(0,1,2,3)],inox)
 part(fin(1),[tuple(range(9))],inox)
 # radiused underside at the tip of the folded return
 for i in range(24):
  def hook(t):
   return [(sg*x,Y+y,H+z) for x,y,z in [(0,.78-.25*t*t,3.09-.18*sin(t*pi)),(.173,.72-.26*t*t,3.09-.18*sin(t*pi)),(.205,.31,4.06)]]
  a=hook(i/24);b1=hook((i+1)/24)
  for j in range(2):part([a[j],a[j+1],b1[j+1],b1[j]],[(0,1,2,3)],inox)
flush('双支脚、拱腹、折翼与扁平长尖')

