import cv2 as c,numpy as np,json
from pathlib import Path
D=Path('axis3')
glyph=[]
for i in range(3):
 a=c.imread(str(D/f'gold{i}.png'),0);cont,_=c.findContours(a,c.RETR_TREE,c.CHAIN_APPROX_SIMPLE)
 glyph.append([c.approxPolyDP(p,.72,True).reshape(-1,2).tolist() for p in cont if c.contourArea(p)>16])
(D/'glyph.json').write_text(json.dumps(glyph))
for i in range(1,4):
 a=c.imread(str(D/f'bay{i}.png'));a[273:399]=a[96:222];c.imwrite(str(D/f'bay{i}.png'),a)
a=c.imread(str(D/'sglass.png'));a[472:]=a[123:367];c.imwrite(str(D/'sglass.png'),a)
