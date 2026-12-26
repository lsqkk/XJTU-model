"""Extract local photogrammetry inputs from 0126 and the project's calligraphy."""
import cv2 as cv
import numpy as np
import json
from pathlib import Path
out=Path('.cache/r1-input')
out.mkdir(exist_ok=True)
alpha=cv.imread('engineering/references/mao3.png',-1)[:,:,3]
mask=cv.resize(alpha,None,fx=5,fy=5,interpolation=cv.INTER_CUBIC)
cts,_=cv.findContours((mask>110).astype('uint8'),cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)
paths=[(cv.approxPolyDP(c,1,True).reshape(-1,2)/np.array([2450,620])).tolist() for c in cts if cv.contourArea(c)>24]
(out/'school.json').write_text(json.dumps(paths))
video=cv.VideoCapture(str(next(Path('videos/actual-shooting').glob('*0126*.MP4'))))
video.set(0,302000)
ok,image=video.read()
assert ok and image.shape[:2]==(2160,3840)
wall=image[920:1900,870:2520]
plates=[
[(133,45),(470,136),(447,355),(98,288)],
[(506,147),(775,216),(765,416),(488,365)],
[(97,305),(446,366),(422,609),(53,568)],
[(486,377),(764,425),(752,644),(464,612)],
[(1297,355),(1446,390),(1455,552),(1302,521)],
[(1451,398),(1577,430),(1594,575),(1460,553)],
[(1302,529),(1457,560),(1466,726),(1309,708)],
[(1461,563),(1593,583),(1603,742),(1469,726)],
[(1310,718),(1469,735),(1480,908),(1316,905)],
[(1471,737),(1604,751),(1616,914),(1483,911)]]
for i,quad in enumerate(plates):
    H=cv.getPerspectiveTransform(np.float32(quad),np.float32([[0,0],[419,0],[419,296],[0,296]]))
    cv.imwrite(str(out/f'plate-{i}.png'),cv.warpPerspective(wall,H,(420,297),flags=cv.INTER_CUBIC))
for t,q in [(345,[(339,245),(1041,189),(1041,451),(380,677)]),(343,[(610,348),(1063,259),(1059,373),(614,705)])]:
    video.set(0,t*1000)
    ok,im=video.read()
    H=cv.getPerspectiveTransform(3*np.float32(q),np.float32([[0,0],[1399,0],[1399,539],[0,539]]))
    assert cv.imwrite(str(out/f'stone-{t}.jpg'),cv.warpPerspective(im,H,(1400,540),flags=cv.INTER_CUBIC))
# The campus seal is the circular mark at the left of the usage diagram.
seal=cv.imread('engineering/references/seal3.png')
cv.imwrite(str(out/'seal.png'),seal[15:449,15:449])

