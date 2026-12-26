import cv2 as cv,numpy as np
a=cv.imread('mus3.jpg')
a=cv.warpPerspective(a,cv.getPerspectiveTransform(np.float32([[183,421],[1052,379],[1067,598],[160,612]]),np.float32([[0,0],[2700,0],[2700,660],[0,660]])),(2700,660),flags=cv.INTER_CUBIC)
b,g,r=cv.split(a.astype(float))
mask=np.uint8(((r>238)|(r-b>38))&(r>210))*255
mask=cv.morphologyEx(mask[203:404,1030:2520],cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
cv.imwrite('musmask.png',cv.resize(mask,(800,119)))
cv.imwrite('musrect.png',cv.resize(a,(900,220)))
print(np.unique(cv.imread('mao3.png',-1)[:,:,3])[::20])



