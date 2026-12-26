import cv2 as cv,numpy as np
from pathlib import Path
out=Path('.cache/route-one-survey/surface-input')
v=cv.VideoCapture(str(next(Path('videos/actual-shooting').glob('*0126*.MP4'))))
parts=[
 ('main-a-stone',187,[(829,318),(940,296),(940,375),(829,383)],(153,103,188,187)),
 ('auditorium-stone',238,[(824,464),(930,482),(930,546),(827,517)],(125,37,230,212)),
 ('walk-pavers',195,[(504,650),(600,638),(636,711),(529,711)],(22,43,183,242)),
 ('mosaic-tile',23,[(167,139),(253,139),(255,221),(171,226)],(37,31,223,227))]
for name,t,points,(x,y,X,Y) in parts:
 v.set(0,t*1000)
 ok,frame=v.read()
 assert ok,t
 m=cv.getPerspectiveTransform(3*np.float32(points),np.float32([[0,0],[255,0],[255,255],[0,255]]))
 patch=cv.warpPerspective(frame,m,(256,256),flags=cv.INTER_CUBIC)[y:Y,x:X]
 gray=cv.resize(cv.cvtColor(patch,cv.COLOR_BGR2GRAY),(256,256),interpolation=cv.INTER_CUBIC)
 if name in ('mosaic-tile','walk-pavers'):
  # The model already carries joint geometry or procedural joints.
  size=7 if name=='mosaic-tile' else 11
  gray=cv.morphologyEx(gray,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(size,size)))
 gray=gray.astype('float32')
 low=cv.GaussianBlur(gray,(0,0),18)
 sample=np.clip(.55+.82*(gray-low)/max(48,np.median(gray))+.38*(low-np.median(low))/max(48,np.median(gray)),.20,.89)
 tile=np.hstack([sample,np.fliplr(sample)])
 assert cv.imwrite(str(out/f'{name}.png'),np.uint8(np.vstack([tile,np.flipud(tile)])*255))
# An observed bulletin surface, physically fitted to the sign geometry.
v.set(0,23000)
ok,frame=v.read()
assert ok
q=3*np.float32([(20,310),(403,390),(404,506),(20,580)])
w,h=960,510
transform=cv.getPerspectiveTransform(q,np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]))
board=cv.warpPerspective(frame,transform,(w,h),flags=cv.INTER_CUBIC)
assert cv.imwrite(str(out/'east-three-bulletin.jpg'),board,[cv.IMWRITE_JPEG_QUALITY,94])
