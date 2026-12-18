from shots import *
for n,(i,f,x,y,w,h) in enumerate([(35,.5,.38,.51,.4,.48),(41,.02,.35,0,.30,.57),(41,.24,.29,.55,.4,.45),(35,.04,.4,.47,.44,.51),(42,.51,.39,.64,.26,.36)]):
 a=shot(i,f);H,W=a.shape[:2];print(H,W)
 c.imwrite('ringref%d.jpg'%n,c.resize(a[int(H*y):int(H*(y+h)),int(W*x):int(W*(x+w))],(764,round(430*h/w)),interpolation=3))
