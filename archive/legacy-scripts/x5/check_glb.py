import struct,json
from pathlib import Path
f=Path('xingqing-campus.glb')
with f.open('rb') as h:
 magic,v,size,j,typ=struct.unpack('<4sIII4s',h.read(20))
 assert magic==b'glTF' and v==2 and size==f.stat().st_size and typ==b'JSON'
 g=json.loads(h.read(j));length,tag=struct.unpack('<I4s',h.read(8));start=h.tell()
 assert start+length==size and tag==b'BIN\0' and len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
 for a in g['bufferViews']:assert a.get('byteOffset',0)+a['byteLength']<=length
 for a in g['images']:
  assert 'uri' not in a
  r=g['bufferViews'][a['bufferView']];h.seek(start+r.get('byteOffset',0));assert h.read(4).startswith((b'\x89PNG',b'\xff\xd8',b'RIFF'))
 print(size,{k:len(g.get(k,[])) for k in ['nodes','meshes','materials','images','textures']},g.get('extensionsRequired'))
 print('grey',sum(m.get('pbrMetallicRoughness',{}).get('baseColorFactor')==None and 'baseColorTexture' not in m.get('pbrMetallicRoughness',{}) for m in g['materials']))
