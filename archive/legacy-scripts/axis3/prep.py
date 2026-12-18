import cv2 as c,numpy as np
from pathlib import Path
D=Path('axis3')
def cut(i,pts,w,h,name):
 a=c.imread(str(D/f'q{i}.jpg'))
 m=c.getPerspectiveTransform(np.float32(pts)*a.shape[1]/600,np.float32([(0,0),(w,0),(w,h),(0,h)]))
 c.imwrite(str(D/(name+'.png')),c.warpPerspective(a,m,(w,h)))
cut(4,[(114,191),(461,198),(491,626),(81,623)],780,900,'ins')
cut(3,[(227,339),(380,339),(379,398),(228,398)],310,120,'gold')
cut(8,[(197,138),(545,132),(562,295),(182,283)],1024,440,'seal')
cut(2,[(101,400),(209,398),(214,652),(121,646)],256,600,'red')
a=c.imread('axis3/q3.jpg')
# Map a continuous cylindrical surface to the frontal photograph, feather at temples
def profile(z):
 return np.array([np.interp(z,rows[:,0],r) for r in rows.T[1:]])
rows=np.array([[43,.5,-2,0],[46,17,-25,22],[52,32,-44,39],[64,48,-59,56],[81,60,-70,67],[101,67,-78,72],[111,68,-80,74],[130,65,-82,69],[145,64,-81,71],[164,60,-76,71],[180,56,-71,68],[198,54,-63,68],[213,49,-57,66],[226,44,-52,66],[237,39,-51,62],[244,36,-51,54],[250,34,-51,40],[257,32,-34,36],[268,28,-7,35],[279,23,14,34],[281,23,14,34]])
np.savetxt(D/'rows',rows)
y,x=np.mgrid[0:1300,0:2500];z=y/1300*238+43;u=(x/2500-.5)*np.pi*2
r,back,fore=profile(z)
X=r*np.sin(u);d=(fore+back)/2+(fore-back)/2*np.cos(u)
def sample(name,x,y):
 return c.remap(c.imread('axis3/'+name+'.jpg',0),x.astype('f'),y.astype('f'),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT).astype('f')
def blend(a,b,f):
 f=np.clip(f,0,1);return a*(1-f)+b*f
center=np.interp(z,[43,110,160,211,246,281],[299,297,295,298,293,302])
xx=center+X*.94+(308-center)*np.maximum(np.cos(u),0)**3
front=sample('h3',(xx-200)*2.375,(z-28)*2.375)
rear=sample('h0',277-X*2.05,np.minimum(115+(z-43)*1.78,423))
side=sample('h2',np.clip(247+2.08*d-.61*abs(X),108,334),np.clip(49+(z-43)*2.12,74,458))
side=blend(side,rear,(z-224)/30)
side=blend(side,rear,(abs(u)-1.44)/.38)
p=blend(front,side,(abs(u)-.73)/.51)
p=blend(p,rear,(abs(u)-1.82)/.7)
p=blend(p,rear,(62-z)/17)
p=blend(p,side,(z-244)/11)
neck=sample('h3',np.clip(230+X*1.95,166,284),np.clip(532+1.75*(z-245),504,590))
p=blend(p,neck,(z-243)/10)
p=blend(p,side,np.clip((abs(u)-1.1)/.55,0,1)*np.clip((z-231)/14,0,1))
c.imwrite('axis3/ear.png',c.imread('axis3/h2.jpg')[226:375,102:204]*.66)
p=np.clip((p-112)*1.1+109,0,248)[:,:,None]*np.array([.72,.79,.849])+2
c.imwrite('axis3/skin.png',np.uint8(p))
a=c.imread('axis3/t2.jpg')
c.imwrite('axis3/badge.png',a[758:807,294:343])
c.imwrite('axis3/year.png',a[820:846,292:345])
c.imwrite('axis3/marble.png',a[300:735,299:332])
a=c.imread('axis3/v55.jpg');k=a.shape[1]/1000
c.imwrite('axis3/leak.png',a[int(249*k):int(550*k),int(514*k):int(608*k)])


