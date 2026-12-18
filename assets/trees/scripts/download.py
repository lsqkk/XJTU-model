from urllib.request import Request,urlopen
from pathlib import Path
import hashlib,shutil,json,concurrent.futures,sys
root=Path(__file__).resolve().parents[1]
data=root/'data'
poly=root/'polyhaven'
data.mkdir(exist_ok=True)
poly.mkdir(exist_ok=True)
def get(info,path):
 p=Path(path)
 if not p.is_absolute():p=root/p
 p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists() and ('md5' not in info or hashlib.md5(p.read_bytes()).hexdigest()==info['md5']):return
 url=info['url']; assert url.startswith(('https://api.polyhaven.com/','https://dl.polyhaven.org/'))
 for j in range(3):
  try:
   with urlopen(Request(url,headers={'User-Agent':'XJTU-Campus-3D/1.0'}),timeout=100) as r,p.open('wb') as w:shutil.copyfileobj(r,w)
   if 'md5'in info: assert hashlib.md5(p.read_bytes()).hexdigest()==info['md5']
   print(p.relative_to(root),p.stat().st_size,flush=True);return
  except Exception as e:print(e,flush=True)
 raise ValueError(url)
def meta(n):
 f=data/(n+'.json')
 get(dict(url='https://api.polyhaven.com/files/'+n),f)
 a=json.load(open(f))
 print(n,[(fmt,round((sum(i['size'] for i in a[fmt]['1k'][fmt].get('include',{}).values())+a[fmt]['1k'][fmt]['size'])/1e6,2)) for fmt in ['blend','gltf','fbx'] if fmt in a])
 return a
if __name__=='__main__':
 for n in sys.argv[1:]:
  name,_,fmt=n.partition(':')
  assert name in ['tree_small_02','jacaranda_tree','shrub_02','island_tree_01','island_tree_02','island_tree_03']
  a=meta(name)
  if fmt:
   entry=a[fmt]['1k'][fmt]
   work=[(entry,'polyhaven/'+name+'/'+entry['url'].split('/')[-1])]+[(v,'polyhaven/'+name+'/'+k) for k,v in entry['include'].items()]
   with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(lambda p:get(*p),work))
