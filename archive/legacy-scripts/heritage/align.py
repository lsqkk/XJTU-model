import sys,json
sys.path.insert(0,'heritage/deps')
import pycolmap as p,numpy as np
m=p.Reconstruction('heritage/hall/sparse/0')
marks={97:[[724,700],[474,420],[743,276],[1010,471]],558:[[53,413],[207,158],[554,164],[521,416]],1174:[[319,196],[600,164],[666,345],[317,398]]}
cams={}
for im in m.images.values():
 cam=im.camera;T=im.cam_from_world();cams[int(im.name[:-4])]=(T.rotation.matrix(),im.projection_center(),cam)
A=[];B=[]
for i in range(4):
 a=[];b=[]
 for k,uv in marks.items():
  R,C,cam=cams[k]
  d=R.T@np.r_[cam.cam_from_img(np.array(uv[i],float)),1.]
  M=np.eye(3)-np.outer(d,d)/(d@d);a.extend(M);b.extend(M@C)
 A.append(np.linalg.lstsq(a,b,rcond=None)[0])
a=np.array(A);b=np.array([[-37.7,-412.3,31.85],[37.7,-412.3,31.85],[37.7,-487.7,31.85],[-37.7,-487.7,31.85]])
u,sv,v=np.linalg.svd((b-b.mean(0)).T@(a-a.mean(0)))
Q=u@np.diag([1,1,np.linalg.det(u@v)])@v
scale=sv.sum()/np.sum((a-a.mean(0))**2)
def world(x):return scale*Q@(x-a.mean(0))+b.mean(0)
print('fit',np.round([world(x) for x in a],2),scale,cam.params)
data={}
for k,(R,C,cam) in cams.items():
 rot=Q@R.T
 K=cam.calibration_matrix()
 P=K@rot.T@np.column_stack((np.eye(3),-world(C)))
 data[k]=[world(C).tolist(),rot.tolist(),K[0,0]*36/1280,P.tolist()]
 if k in marks:
  q=np.column_stack((b,np.ones(4)))@P.T;print(k,np.round(q[:,:2]/q[:,2:]),world(C))
json.dump(data,open('heritage/poses.json','w'))
c,r,f,_=data[1174]
json.dump({'Air':[c,(np.array(c)+np.array(r)[:,2]*150).tolist(),f,16,9,'1174']},open('heritage/air.json','w'))
np.save('heritage/hall/world.npy',np.array([list(world(pt.xyz))+list(pt.color) for pt in m.points3D.values()]))

