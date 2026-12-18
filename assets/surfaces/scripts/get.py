from PIL import Image, ImageStat
from pathlib import Path
import urllib.request as r,json,concurrent.futures as f,sys,io,zipfile
out=Path(__file__).resolve().parent.parent/'materials'
def q(a):
 try:
  name=a+'_1K-JPG'
  url='https://ambientcg.com/get?file='+name+'.zip'
  with r.urlopen(url,timeout=70) as stream:
   content=stream.read()
  with zipfile.ZipFile(io.BytesIO(content)) as pack:
   files=[]
   for fn in pack.namelist():
    if not fn.endswith(('_Color.jpg','_NormalGL.jpg','_Roughness.jpg','_Displacement.jpg','_AmbientOcclusion.jpg')):continue
    imdata=pack.read(fn);img=Image.open(io.BytesIO(imdata));img.load()
    assert img.size==(1024,1024)
    files.append((fn.split('_')[-1],tuple(round(x,1) for x in ImageStat.Stat(img).mean)))
    folder=out/a;folder.mkdir(exist_ok=True);(folder/Path(fn).name).write_bytes(imdata)
   print(a,files,flush=True)
 except Exception as e:print(a,e,flush=True)
list(f.ThreadPoolExecutor(4).map(q,sys.argv[1:]))
