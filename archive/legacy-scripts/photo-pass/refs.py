import cv2 as c,numpy as np
rows=[]
for i in [823,826,828,840,845,846,850,861]:
 v=c.VideoCapture('videos/raw/2024-09-22-campus/DJI_0%d.MP4'%i)
 row=[]
 for j,t in enumerate([.04,.5,.93]):
  v.set(1,int(v.get(7)*t));ok,a=v.read()
  if not ok:continue
  c.imwrite(f'photo_pass/{i}-{j}.jpg',a,[1,97])
  row.append(c.resize(a,(320,180),interpolation=3))
 if len(row)==3:rows.append(np.hstack(row));print(i)
 v.release()
c.imwrite('photo_pass/contact.jpg',np.vstack(rows))
