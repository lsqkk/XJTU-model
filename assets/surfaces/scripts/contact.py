import cv2 as c,numpy as n
from pathlib import Path
root=Path(__file__).resolve().parent.parent
D=root/'materials'
a=sorted(D.glob('*/*_diff_1k.jpg'))
out=n.zeros((((len(a)+3)//4)*195,800,3),n.uint8)
for j,f in enumerate(a):
 i,k=divmod(j,4);out[i*195:i*195+170,k*200:k*200+170]=c.resize(c.imread(str(f)),(170,170),interpolation=3);c.putText(out,f.parent.name,(k*200,i*195+189),0,.5,(255,255,255))
c.imwrite(str(root/'previews'/'contact.jpg'),out)
