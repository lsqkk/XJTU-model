from pathlib import Path
import cv2 as cv,numpy as np,sys
files=sorted(Path('videos/photos/panoramas').glob('*'))+sorted(Path('videos/photos/teaching-building-3').glob('*'))
def read(i,d=1):return cv.imdecode(np.fromfile(files[i],np.uint8),d|128)
def view(i,angle,tilt,fov,w=1100,h=620):
 a=read(i)
 H,W=a.shape[:2]
 y,x=np.indices((h,w),np.float32)
 x-=w/2;y=h/2-y;f=w/2/np.tan(np.radians(fov/2));b=np.radians(tilt)
 z=f*np.cos(b)-y*np.sin(b);y=f*np.sin(b)+y*np.cos(b)
 u=(np.arctan2(x,z)/np.pi/2+angle/360+.5)*W
 v=(.5-np.arctan2(y,np.hypot(z,x))/np.pi)*H
 return cv.remap(a,u.astype('f'),v.astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
if __name__=='__main__':
 if len(sys.argv)>1:
  for p in sys.argv[1:]:cv.imwrite('p'+p+'.jpg',view(*map(float if False else int,p.split(','))))
 else:
  for s,e,n,w,h in [(0,25,4,283,141),(25,33,4,297,260)]:
   b=np.zeros((((e-s+n-1)//n)*h,n*w,3),np.uint8)
   for j in range(e-s):
    a=read(s+j,65)
    if a is None:continue
    H,W=a.shape[:2];r=min(w/W,h/H);a=cv.resize(a,(int(W*r),int(H*r)),interpolation=3);y,x=j//n*h,j%n*w
    b[y:y+len(a),x:x+a.shape[1]]=a;cv.putText(b,str(s+j),(x+6,y+22),0,.74,(0,240,255),2)
   cv.imwrite('pano%d.jpg'%s,b)
