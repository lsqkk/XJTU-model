from PIL import Image, ImageStat
from pathlib import Path
import urllib.request as r,json,concurrent.futures as f,sys,io,zipfile
out=Path(__file__).resolve().parent.parent/'materials'
def q(job):
 a,b=job
 try:
  fn=f'{a}_{b}_1k.jpg'
  folder=out/a
  if (folder/fn).exists():return
  url=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{a}/'+fn
  with r.urlopen(r.Request(url,headers={'User-Agent':'XJTU-campus-model/1.0 Blender local architecture study'}),timeout=42) as stream:
   content=stream.read()
  img=Image.open(io.BytesIO(content));img.load()
  assert img.size==(1024,1024)
  folder.mkdir(exist_ok=True);(folder/fn).write_bytes(content)
  print(fn,tuple(round(x,1) for x in ImageStat.Stat(img).mean),flush=True)
 except Exception as e:print(a,b,e,flush=True)
list(f.ThreadPoolExecutor(4).map(q,[(a,b) for b in sys.argv[1].split(',') for a in sys.argv[2:]]))
