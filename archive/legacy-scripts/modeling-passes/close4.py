from shots import *
for n,(i,f,x,y,w,h) in enumerate([(39,.82,.33,.19,.67,.79),(40,0,0,0,.64,.58),(40,.986,.45,0,.55,.84),(40,.39,.5,0,.5,.5)]):
 a=shot(i,f);H,W=a.shape[:2]
 c.imwrite('detail4%d.jpg'%n,c.resize(a[int(H*y):int(H*(y+h)),int(W*x):int(W*(x+w))],(910,round(512*h/w)),interpolation=3))
