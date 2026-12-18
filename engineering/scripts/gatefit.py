from math import *
import numpy as np
x=np.array([5.7,5.25,-1.7,5,8.3,5.5,10,4.3,19.5, 12,95,60,-.12,.55,2700, 24,82,63,-.28,.54,2700])
obs=[np.array([[616,347],[1250,396],[490,324],[1392,389],[616,407],[1246,457],[496,385],[1387,451],[690,466],[1223,505],[560,725],[1194,781],[909,278],[875,222]],float)+[844,518],np.array([[495,548],[1143,702],[388,507],[1307,715],[497,612],[1141,768],[392,569],[1302,785],[608,671],[1141,807],[382,934],[0,0],[782,502],[824,428]],float)+[950,920]]
def calc(x,pr=False):
 D,E,F,B,H,h,w,y,Y=x[:9];W=12.7;R=(W*W+D*D)/(2*D)
 a=np.array([(s*z,v,k) for k in [H,h] for z,v in [(W,D),(W+E,D+F)] for s in [1,-1]]+[(s*w,v,0) for v in [y,Y] for s in [1,-1]])
 def curve(d):
  z=np.linspace(-W,W,601)
  return np.array([z,R-np.sqrt((R+d)**2-z**2),np.full_like(z,H)]).T
 err=[]
 for j in range(2):
  X0,Y0,Z0,ang,e,f=x[9+6*j:15+6*j]
  def project(p):
   X,Y,Z=(p-[X0,Y0,Z0]).T
   l=-cos(ang)*Y+sin(ang)*X
   return np.stack([1920+f*(-cos(ang)*X-sin(ang)*Y)/(l*cos(e)-Z*sin(e)),1080-f*(Z*cos(e)+l*sin(e))/(l*cos(e)-Z*sin(e))],1)
  extra=[]
  for d in [0,B]:
   q=project(curve(d));extra.append(q[q[:,1].argmin()])
  r=np.vstack([project(a),extra])-obs[j]
  if j:r[11]=0
  r[-2:,0]*=.07
  r[10:12]*=.54
  err.extend(r.ravel());err.append((f-2680)/40)
  if pr:print(r.round(1))
 return np.r_[err,(x[:9]-[6,5,-2,5,8.25,5.75,10,5,20])*[1,1,1,1,2,2,1,1,1]]
for i in range(90):
 r=calc(x);J=np.stack([(calc(x+v)-r)/1e-5 for v in np.eye(len(x))*1e-5],axis=1)
 x-=np.linalg.lstsq(J,r,rcond=None)[0]*.35
print(x.round(4));calc(x,True)

