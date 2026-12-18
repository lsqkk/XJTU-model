exec(open('x5/maps.py',encoding='utf8').read().split('crop(22')[0])
def m(key,x,y,X,Y):
 k=3 if x<500 and key[0]=='m' else 2
 if key.startswith('m'):crop(17,key,[(x,y),(X,y),(X,Y),(x,Y)],int((X-x)*k),int((Y-y)*k))
 else:crop(12,key,[(u*640/1180,v*640/1180) for u,v in [(x,y),(X,y),(X,Y),(x,Y)]],int((X-x)*1.25),int((Y-y)*1.25))
for key,x,y,X,Y in [('m lintel',61,206,442,227),('m inner',158,376,357,425),('m left',93,382,136,484),('m right',380,382,422,484),('m side',426,428,470,490),('m crown',150,38,210,112),('m crown2',231,38,284,112),('m frame',158,455,210,533),('m glass',310,456,357,531),('m wall',162,241,320,264),('m stone',95,316,135,380),('m lower',231,169,283,202),('m corridor',245,474,272,498),('w ash',131,201,324,301),('w brick',247,509,514,553),('w slit',710,257,844,441),('w upper',554,264,682,346),('w door',595,490,642,553),('w glass',578,448,675,481),('w sign',92,499,218,542),('w stand',867,487,899,568),('w booth',1003,262,1103,320),('w pole',934,220,973,337)]:m(key,x,y,X,Y)
crop(12,'w title',[(74,22),(216,54),(215,104),(74,74)],352,126)
a=c.imread('x5/mroof.jpg')
c.imwrite('x5/tileR.png',a[97:124,539:673])

a=c.imread('x5/m inner.png')
g=c.cvtColor(a,c.COLOR_BGR2GRAY)
d=np.float32(g)-c.GaussianBlur(np.float32(g),(0,0),7)
k=np.uint8((d>14)*255)
for x,X in [(0,42),(125,246),(352,430),(532,585)]:k[:,x:X]=0
k[:44]=0;k[134:]=0
k=c.morphologyEx(k,c.MORPH_CLOSE,np.ones((5,5),np.uint8))
k=c.GaussianBlur(k,(7,7),1.46)
np.savetxt('x5/relief.dat',c.resize(k,(292,75),interpolation=3)/255,fmt='%.3f')
im=np.array(Image.open(fs[12]))[:,:,::-1]
pts=np.float32([(154,46),(481,114),(481,236),(154,166)])
c.imwrite('x5/w title.png',c.warpPerspective(im,c.getPerspectiveTransform(pts,np.float32([(0,0),(392,0),(392,157),(0,157)])),(392,157)))

