import numpy as np,json,struct,io
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=np.full((2,300,5,160,3),212,np.uint8)
for i,f in enumerate(sorted((root/'glb').glob('*.glb'))):
 d=f.read_bytes()
 e=20+struct.unpack('<I',d[12:16])[0]
 j=json.loads(d[20:e]);data=d[e+8:]
 def raw(key):
  b=j['bufferViews'][key];off=b.get('byteOffset',0);return data[off:off+b['byteLength']]
 def arr(k):
  a=j['accessors'][k];return np.frombuffer(raw(a['bufferView']),{5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]).reshape(a['count'],-1)
 p=j['meshes'][0]['primitives'][0]
 im=np.asarray(Image.open(io.BytesIO(raw(j['images'][0]['bufferView']))))
 xyz=arr(p['attributes']['POSITION'])
 uv=arr(p['attributes']['TEXCOORD_0'])
 tri=arr(p['indices']).reshape(-1,3)
 rng=np.random.default_rng(3)
 t=tri[rng.integers(len(tri),size=200000)]
 abc=rng.dirichlet([.95,.95,.95],len(t)).astype('f')
 r=(abc[:,:,None]*xyz[t]).sum(1);tex=(abc[:,:,None]*uv[t]).sum(1)
 order=np.argsort(r[:,2]);x,y=(r[order,:2]*[147,-147]+[80,150]).astype(int).T
 u,v=(tex[order]*np.array(im.shape[:2])).astype(int).T
 out[i//5,y,i%5,x]=im[v,u]
(root/'previews').mkdir(exist_ok=True)
Image.fromarray(out.reshape(600,800,3)).save(root/'previews'/'figures.jpg',quality=95)
