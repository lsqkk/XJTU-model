import cv2 as c,numpy as np
from pathlib import Path
D=Path('axis3')
a=c.imread(str(sorted(Path('videos').glob('*.jpg'))[4]))
def rect(a,pts,w,h):
 return c.warpPerspective(a,c.getPerspectiveTransform(np.float32(pts)*a.shape[1]/840,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h))
tiles=[]
for i,p in enumerate([[(316,298),(365,300),(363,362),(311,360)],[(405,304),(451,306),(451,366),(403,364)],[(483,308),(532,310),(537,371),(486,369)]]):
 b=rect(a,p,200,228);tiles.append(b)
 hsv=c.cvtColor(b,c.COLOR_BGR2HSV)
 mask=c.inRange(hsv,(7,45,90),(43,255,255));mask=c.morphologyEx(mask,c.MORPH_CLOSE,np.ones((3,3),np.uint8))
 c.imwrite(str(D/f'gold{i}.png'),mask)
 c.imwrite(str(D/f'panel{i}.png'),b)
c.imwrite(str(D/'panels.jpg'),np.hstack(tiles))
b=c.imread('axis3/n660.png')
for j,(x,y) in enumerate([(534,262),(578,262),(621,262),(665,262),(708,262)]):
 crop=b[int(y*3.072):int(418*3.072),int(x*3.072):int((x+33)*3.072)]
 c.imwrite(str(D/f'bay{j}.png'),c.convertScaleAbs(crop,alpha=1.54))
c.imwrite(str(D/'bay0.png'),c.convertScaleAbs(b[804:1282,1642:1744],alpha=1.46))
c.imwrite(str(D/'door.png'),rect(a,[(193,465),(270,466),(263,571),(180,573)],230,326))
c.imwrite(str(D/'sglass.png'),rect(a,[(102,96),(180,110),(132,491),(59,491)],158,716))
c.imwrite(str(D/'plinth.png'),rect(a,[(641,355),(682,355),(696,444),(655,443)],100,210))
# E north elevation
a=c.imread(str(sorted(Path('videos').glob('*.jpg'))[21]))
k=840/787
for j,(pts,w,h) in enumerate([([(372,492),(493,503),(503,818),(374,805)],300,770), ([(307,484),(370,489),(374,803),(313,800)],166,764), ([(129,222),(194,224),(196,734),(117,732)],158,960), ([(327,243),(488,251),(491,293),(326,286)],420,114)]):
 c.imwrite(str(D/f'ef{j}.png'),rect(a,np.array(pts)*k,w,h))


