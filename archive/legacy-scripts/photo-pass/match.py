import cv2 as c,numpy as np
from pathlib import Path
d=Path('photo_pass')
k={}
for i in ['828-0','828-1','828-2','823-1','850-2','826-1']:
 a=c.resize(c.imread(str(d/(i+'.jpg')),0),(1536,864),interpolation=c.INTER_AREA)
 pt,ds=c.SIFT_create(6000).detectAndCompute(a,None)
 k[i]=np.float32([p.pt for p in pt]),ds
for i,j in [('828-0','828-1'),('828-1','828-2'),('828-0','823-1'),('828-0','850-2'),('828-0','826-1')]:
 x,a=k[i];y,b=k[j]
 pairs=[m for m,n in c.BFMatcher().knnMatch(a,b,k=2) if m.distance<.72*n.distance]
 X=x[[m.queryIdx for m in pairs]];Y=y[[m.trainIdx for m in pairs]]
 F,mask=c.findFundamentalMat(X,Y,c.USAC_MAGSAC,1.5,.999,10000)
 H,h=c.findHomography(X,Y,c.RANSAC,2.)
 print(i,j,len(pairs),int(mask.sum()),int(h.sum()),len(set(map(tuple,(X[mask.ravel()>0]//[384,216]).astype(int)))))
