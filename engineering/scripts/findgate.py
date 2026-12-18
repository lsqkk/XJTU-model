from shots import *
inds=[26,27,28,29,68,73,79,81,82,87,89,92,93,97]
for k in [0,1]:
 c.imwrite('find%d.jpg'%k,np.vstack([np.hstack([c.resize(shot(i,f),(230,129)) for f in [.07,.31,.53,.74,.946]]) for i in inds[7*k:7*k+7]]))
