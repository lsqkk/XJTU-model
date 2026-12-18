import cv2 as c,numpy as np,sys
from pathlib import Path
files=list(map(Path,Path('index.txt').read_text(encoding='utf8').splitlines()))
def shot(i,f):
 v=c.VideoCapture(str(files[i]))
 if f:v.set(1,int(f*v.get(7)))
 ok,a=v.read()
 if ok:return a
 return np.zeros((180,320,3),np.uint8)
if __name__=='__main__':
 if len(sys.argv)>1:
  for k in sys.argv[1:]:
   i,f=k.split(':');a=shot(int(i),float(f));c.imwrite(k.replace(':','_')+'.jpg',c.resize(a,(1280,720),interpolation=3))
 else:
  Path('index.txt').write_text('\n'.join(map(str,files)),encoding='utf8')
  for j in range(3):
   b=np.zeros((7*124,5*220,3),np.uint8)
   for i in range(j*35,min(len(files),j*35+35)):
    a=c.resize(shot(i,0),(220,124),interpolation=3);c.putText(a,str(i),(4,21),0,.65,(0,255,255),2)
    y=i%35//5*124;x=i%5*220;b[y:y+124,x:x+220]=a
   c.imwrite('sheet%d.jpg'%j,b)
