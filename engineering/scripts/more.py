from shots import *
b=[]
for i in [18,19,20,21,22,23,52,91]:
 b.append(np.hstack([c.resize(shot(i,f),(300,169),interpolation=3) for f in [.28,.6,.92]]))
c.imwrite('more.jpg',np.vstack(b))
