import sys,os,json,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path('heritage/deps').resolve()))
import pycolmap as p,cv2 as cv,numpy as np
from PIL import Image
refs=json.load(open('heritage/refs.json'))
for name in sys.argv[1:]:
 base=Path('heritage')/name;base.mkdir(exist_ok=True)
 imgs=base/'images';imgs.mkdir(exist_ok=True)
 db=base/'db.db';out=base/'sparse';out.mkdir(exist_ok=True)
 stone=name=='stone'
 if stone:
  for k in ['4','7','8','24','25','26']:
   im=Image.open(refs[k]).convert('RGB')
   if k in ['25','26']:im=im.crop((0,440,1280,2010))
   im.thumbnail((1500,1600));im.save(imgs/(k+'.jpg'),quality=96)
 else:
  v=cv.VideoCapture('videos/raw/2024-09-22-campus/DJI_0845.MP4')
  for i,t in enumerate(np.linspace(.015,.975,18)):
   f=int(v.get(7)*t);v.set(1,f);ok,a=v.read()
   if ok:cv.imwrite(str(imgs/f'{f:06}.jpg'),cv.resize(a,(1280,720),interpolation=3),[1,96])
  v.release()
 ex=p.FeatureExtractionOptions();ex.num_threads=4;ex.sift.max_num_features=4400
 p.extract_features(str(db),str(imgs),camera_mode=p.CameraMode.PER_IMAGE if stone else p.CameraMode.SINGLE,extraction_options=ex,device=p.Device.cpu)
 mt=p.FeatureMatchingOptions();mt.num_threads=4
 p.match_exhaustive(str(db),matching_options=mt,device=p.Device.cpu)
 con=sqlite3.connect(db);names=dict(con.execute('select image_id,name from images'))
 pairs=[(names[pid//2147483647],names[pid%2147483647],n) for pid,n in con.execute('select pair_id,rows from two_view_geometries order by rows desc') if n]
 opt=p.IncrementalPipelineOptions();opt.num_threads=4;opt.min_model_size=3 if stone else 6
 models=p.incremental_mapping(str(db),str(imgs),str(out),options=opt)
 info=[]
 for i,m in models.items():
  m.export_PLY(str(base/f'{i}.ply'))
  info.append([i,m.num_reg_images(),m.num_points3D(),m.compute_mean_reprojection_error(),m.compute_mean_track_length()])
 (base/'stats.json').write_text(json.dumps(dict(models=info,pairs=pairs),indent=1))
