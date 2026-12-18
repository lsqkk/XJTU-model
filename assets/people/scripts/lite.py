import json,struct,io,hashlib
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
glb=root/'glb'
(glb/'lite').mkdir(exist_ok=True)
license=['# Campus figures','', 'Source: [Mint CC0 library](https://mint.gg/free-3d-models/collection/casual-people/realistic). All figure files dedicated to the public domain under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).', '', 'The original GLBs contain one textured mesh each. In the lite GLBs, images are downsampled to 512 px. In people.blend, the meshes are also scaled to metres and placed with feet at the local origin, with all PBR textures packed.', '', '| Model | Triangles | SHA256 of original GLB |','|---|---:|---|']
def pad(s,c=b'\0'):return s+c*((-len(s))%4)
for f in sorted(glb.glob('*.glb')):
 d=f.read_bytes()
 if d[:4]!=b'glTF':continue
 e=20+struct.unpack('<I',d[12:16])[0]
 j=json.loads(d[20:e]);data=bytearray()
 ims={im['bufferView']:im for im in j['images']}
 for i,b in enumerate(j['bufferViews']):
  start=e+8+b.get('byteOffset',0);raw=d[start:start+b['byteLength']]
  if i in ims:
   pic=Image.open(io.BytesIO(raw));pic.thumbnail((512,512),Image.Resampling.LANCZOS)
   dest=io.BytesIO();pic.convert('RGB').save(dest,'JPEG',quality=92,subsampling=0);raw=dest.getvalue()
   ims[i]['mimeType']='image/jpeg';ims[i]['name']=f.stem+'_'+str(i)
  b['byteOffset']=len(data);b['byteLength']=len(raw);data.extend(pad(raw))
 j['buffers'][0]['byteLength']=len(data)
 j['asset']['copyright']='Mint / CC0 1.0 / https://mint.gg/free-3d-models/'+f.stem
 js=pad(json.dumps(j).encode(),b' ')
 out=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data
 (glb/'lite'/f.name).write_bytes(out)
 tri=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
 print(f.stem,len(out),tri)
 license.append(f'| [{f.stem}](https://mint.gg/free-3d-models/{f.stem}) | {tri} | {hashlib.sha256(d).hexdigest()} |')
(root/'SOURCES.md').write_text('\n'.join(license)+'\n',encoding='utf8')
