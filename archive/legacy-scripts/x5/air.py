import cv2 as c,numpy as np
from pathlib import Path
ids=Path('engineering/asset-index/index.txt').read_text(encoding='utf-8-sig').splitlines()
out=[]
for i in [49,48,47,18,45,44,59,53,43,32,90,91]:
 cap=c.VideoCapture(ids[i]);row=[]
 for j,t in enumerate([.04,.5,.95]):
  cap.set(1,int(cap.get(7)*t));ok,a=cap.read();c.imwrite(f'x5/f{i}_{j}.jpg',a,[1,97]);row.append(c.resize(a,(360,202),interpolation=3))
 cap.release();out.append(np.hstack(row));c.imwrite('x5/air%d.jpg'%(i in [59,53,43,32,90,91]),np.vstack(out))
 if i==44:out=[]
