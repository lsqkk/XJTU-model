from shots import *
for k,L in enumerate([[32,33,34,35],[41,42,44,45],[49,50,51,67]]):
 out=[]
 for i in L:
  row=[c.resize(shot(i,f),(275,155),interpolation=3) for f in [.02,.26,.51,.77,.96]]
  c.putText(row[0],str(i),(8,23),0,.7,(0,255,255),2);out.append(np.hstack(row))
 c.imwrite('bridge%d.jpg'%k,np.vstack(out))
