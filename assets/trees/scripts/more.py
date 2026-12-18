import json,hashlib,urllib.request,concurrent.futures,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
def get(m):
 d=m['files'][0]
 assert m['license']=='CC0-1.0' and d['path'].startswith('/models/')
 p=root/'tevy'/(m['slug']+'.glb')
 urllib.request.urlretrieve('https://tevy.dev'+d['path'],p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256']
 print(m['name'],d['triangles'])
with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(get,[m for m in json.load(open(root/'data'/'models.json',encoding='utf8'))['models'] if m['slug'] in ['european-beech','horse-chestnut','lombardy-poplar','grey-alder']]))
