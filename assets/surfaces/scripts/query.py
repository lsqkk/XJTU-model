import urllib.request as r,json,concurrent.futures as f,sys
def q(q):
 try:
  j=json.load(r.urlopen('https://ambientcg.com/api/v2/full_json?type=Material&q='+q+'&limit=24',timeout=22))
  print(q,[(a['assetId'],a.get('dimensionX'),a.get('tags',[])[:6]) for a in j['foundAssets']])
 except Exception as e:print(q,e)
list(f.ThreadPoolExecutor(4).map(q,sys.argv[1:]))
