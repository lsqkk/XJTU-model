from shots import *
import os
for name,key in zip(['seal','front','center','alt'],['a0ec71e2','bf19d99e','75d80d49','440169c1']):
 p=next(Path(os.environ['TEMP']).glob('codex-clipboard-'+key+'*'));a=c.imread(str(p));print(a.shape);c.imwrite(name+'3.png',a)
a=c.imread('center3.png');c.imwrite('text3.png',c.resize(a[987:1028,606:918],None,fx=4,fy=4))
a=c.imread('videos/photos/centenary-tree/06-centenary-tree-plaza.jpg');print(a.shape);c.imwrite('pl3.jpg',a[-370:])
c.imwrite('s3.jpg',np.vstack([c.resize(shot(i,f),(660,370)) for i,f in [(40,0),(40,.6),(41,0)]]))
