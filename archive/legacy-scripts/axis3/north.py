from pathlib import Path
import cv2 as c,numpy as np
idx=Path('engineering/asset-index/index.txt').read_text(encoding='utf-8-sig').splitlines()
out=[]
for i in [66,69,70,78,79,83,85,86,87,88,92,96]:
 cap=c.VideoCapture(idx[i]);r=[]
 for k in [.04,.53,.95]:
  cap.set(1,int(cap.get(7)*k));ok,a=cap.read()
  if not ok:break
  th=c.resize(a,(348,196));c.putText(th,str(i),(2,24),0,.8,(0,225,255),2);r.append(th);c.imwrite('axis3/n%d%d.jpg'%(i,k*100),a)
 if len(r)==3:out.append(np.hstack(r));c.imwrite('axis3/north.jpg',np.vstack(out))
