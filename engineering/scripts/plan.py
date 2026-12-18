from geo import *
import cv2 as c
im=np.full((1700,1250,3),255,np.uint8)
for a,t in ways:
 p=((a-[ -625,1100])*[1,-1]).astype('int32')
 if 'building'in t:c.fillPoly(im,[p],(156,150,140))
 if 'highway'in t:c.polylines(im,[p],False,(70,120,200),2)
 if 'water'in t or t.get('natural')=='water':c.fillPoly(im,[p],(220,160,90))
 if -340<a.mean(0)[0]<340 and -400<a.mean(0)[1]<1000 and 'building'in t and 'name'in t:print(t['name'],a.min(0).round(),a.max(0).round(),t.get('building:levels',''))
for x in range(-600,620,100):
 for y in range(-500,1100,100):c.putText(im,str(x)+','+str(y),(625+x,1100-y),0,.34,(0,0,0))
c.imwrite('geo.jpg',c.resize(im,(875,1190)))
