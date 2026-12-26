from shots import *
a=shot(52,0)
N=512
# inside the planted roof only
p=np.float32([(586,394),(717,389),(724,442),(587,447)])*a.shape[1]/1280
g=c.warpPerspective(a,c.getPerspectiveTransform(p,np.float32([(0,0),(N,0),(N,N),(0,N)])),(N,N))
g=np.vstack([g,g[::-1]]);g=np.hstack([g,g[:,::-1]])
c.imwrite('sedum.jpg',g,[1,98]);c.imwrite('sample.jpg',c.resize(g,(300,300)))
