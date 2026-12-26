import cv2 as cv, numpy as np,subprocess,imageio_ffmpeg as ff
v=cv.VideoCapture('Xingqing.mp4');print(v.get(3),v.get(4),v.get(5),v.get(7))
i=0;tiles=[]
while True:
 ok,a=v.read()
 if not ok:break
 if i in [26,100,177,257,316,351]:tiles.append(cv.resize(a,(480,270),interpolation=3))
 i+=1
print('frames',i)
cv.imwrite('preview.jpg',np.vstack([np.hstack(tiles[j:j+2]) for j in range(0,6,2)]))
subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-i','Xingqing.mp4','-map','0:a','-f','null','-'],check=True)

