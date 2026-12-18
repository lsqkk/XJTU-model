from pathlib import Path
exec(Path('verify_scene.py').read_text(encoding='utf8').split("if '--base'")[0])
old=json.load(open('gallery/review/baseline.json'))
print(set(old['images'])-set(report['images']),[k for k in old['protected'] if old['protected'][k]!=report['protected'].get(k)])
import pickle
objs=list(pickle.load(open('south.bin','rb')))
for k in objs:
 o=s.objects[k]
 assert len(o.data.polygons)>0 and all(o.data.materials) and not o.data.validate(verbose=False),k
 print(k,len(o.data.polygons))
assert s.frame_end==432
print('OK',len(objs),len(report['images']),len(s.objects),s.frame_end)

