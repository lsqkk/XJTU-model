exec(open('x5/air.py',encoding='utf8').read().split('out=[]')[0])
for g,group in enumerate([[32,35,41,42,43,44],[45,46,47,48,49,50],[53,58,59,60,61,92],[18,20,21,23,27,89],[36,37,40,51,67,91]]):
 out=[]
 for i in group:
  cap=c.VideoCapture(ids[i]);row=[]
  for j,t in enumerate([.005,.21,.4,.65,.82,.99]):
   cap.set(1,int(cap.get(7)*t));ok,a=cap.read()
   if not ok:a=np.zeros((216,384,3),np.uint8)
   c.imwrite(f'x5/u{i}_{j}.jpg',a,[1,94]);b=c.resize(a,(224,126),interpolation=3);c.putText(b,str(i),(0,19),0,.6,(0,250,255),2);row.append(b)
  cap.release();out.append(np.hstack(row));c.imwrite('x5/g%d.jpg'%g,np.vstack(out))
