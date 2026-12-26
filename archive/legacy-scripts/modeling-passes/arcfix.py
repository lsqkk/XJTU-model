p='gate.py'
s=open(p,encoding='utf8').read()
s=s[:s.index("Y0=")]+"""Y0=428.6;R0=14.737;Z0=-5.31
def arc(u,d=0):return (-sin(u/R0)*(R0-d),Y0+R0-cos(u/R0)*(R0-d))
def arch(u,d,h):return (*arc(u,d),Z0+h)
def edge(t,back,h):
 ang=asin(12.7/R0)*(1-back)+atan2(18.12,R0-6.12)*back
 r=R0+(5.145+.18*t*t)*back
 return (-sin(ang*t)*r,Y0+R0-cos(ang*t)*r,Z0+h)
for j in range(180):
 a,b=-1+j/90,-1+(j+1)/90
 mesh([edge(t,d,h) for h in [5.975,8.82] for t,d in [(a,0),(b,0),(b,1),(a,1)]],[faces[i] for i in [0,1,2,4]+([5] if j==0 else [])+([3] if j==179 else [])],'ivory')
 mesh([edge(t,d,8.823) for t,d in [(a,0),(b,0),(b,1),(a,1)]],[(0,1,2,3)],'roof')
 strip(edge(a,1,0)[:2],edge(b,1,0)[:2],Z0+8.79,.095,.22,'ridge')
 if j%7==0:cyl(*edge(a,.43,0)[:2],Z0+5.94,.099,.036,'metal')
for s in [-1,1]:
 box(12.2*s,428,Z0-.42,1.35,5.3,6.44,'ivory',s*.04,1.06)
 box(12.23*s,429.42,Z0,1.54,3.9,1.1,'ivory')
 for j in [-1,0,1]:
  box(s*11.47,429+j*1.22,Z0+1.12,.11,1.19,2.06,'glass')
  box(s*11.41,429.6+j*1.22,Z0+1.1,.14,.08,2.17,'metal')
 box(s*11.85,431.22,Z0+1.04,1.06,.16,2.22,'metal')
 box(s*11.85,431.33,Z0+1.13,.93,.13,2.04,'glass')
 for j in range(3):box(s*11.85,431.41,Z0+1.21+j*.65,1,.04,.047,'metal')
box(0,424.6,Z0-.2,1.18,1.25,6.26,'ivory',top=1.46)
cyl(0,428,Z0+8.82,.049,4.28,'metal')
""" +s[s.index('# Trace'):]
s=s.replace("[-9.62,-7.35,-5.1,-2.96]","[-10.99,-8.66,-6.77,-4.84]").replace("width,height,level,threshold):","width,height,level,threshold):").replace("center,w,h,6.99,83","center,w*1.08,h*1.11,7.37,83").replace("7.43),('UNIVERSITY',6.58","7.83),('UNIVERSITY',6.93").replace("u=7.37","u=7.96").replace("423+.15","428+.15").replace("12.53-v","13.05-v").replace("s*20,435.8","s*20,435.8").replace("Z0-.3,5.06","Z0-.3,5.61").replace("Z0+4.76","Z0+5.31").replace("Z0+4.84","Z0+5.39").replace("Z0+4.55","Z0+5.1").replace("Z0+4.54-k*3.69","Z0+5.09-k*4.23")
s=s.replace("if not (410<t[2]<485 and abs(t[1])<42 and t[3]>4)","if not (360<t[2]<484 and abs(t[1])<68 and t[3]>4)")
s=s[:s.index("for s in [-1,1]:\n for y in range(367")]+s[s.index("group('36"):]
s=s.replace("for j in range(0):","for j in range(0):")
open(p,'w',encoding='utf8').write(s)
p='assets.py';s=open(p,encoding='utf8').read().replace('for j in range(2):\n  obj(\'北门行道树','for j in range(0):\n  obj(\'北门行道树');open(p,'w',encoding='utf8').write(s)
p='build.py';s=open(p,encoding='utf8').read().replace("sun.energy=7.2;sun.angle=.034","sun.energy=4.1;sun.angle=.092").replace("socket(bg,1,.27)","socket(bg,1,.39)").replace("S.world.mist_settings.start=102","S.world.mist_settings.start=12").replace("depth=1150","depth=1680").replace("(.61,.74,.89,1)","(.62,.69,.76,1)").replace("exposure=-.52","exposure=-.38").replace("380,290,185","380,432,290,185")
s=s.replace("print('MESH'", "exec(open('plane.py',encoding='utf8').read())\nprint('MESH'")
open(p,'w',encoding='utf8').write(s)

