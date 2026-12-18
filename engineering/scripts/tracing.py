import cv2 as cv,numpy as np
im=cv.imread('letters.png',0)
y,x=np.indices((200,800),np.float32)
X=x*.45+285
Y=225+(X-707)**2*.00054+y*.46
a=cv.remap(im,X,Y,cv.INTER_CUBIC)
cv.imwrite('trace.jpg',a)
