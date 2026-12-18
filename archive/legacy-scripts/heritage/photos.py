from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
import re,json
refs={a:Path('videos')/b for a,b in re.findall(r'\| (\d+) \|.*?\]\((.*?)\)',next(Path('videos').glob('新增*md')).read_text('utf8'))}
for p in Path('engineering/references').glob('*'):
 if p.stem in ['gate','mus3','musrect','center3','front3','alt3','ins7','ins8']:refs[p.stem]=p
keys=[k for k in ['7','8','24','25','26','4','gate','mus3','musrect','center3','front3','alt3','19','20','22','15'] if k in refs]
sheet=Image.new('RGB',(1200,340*((len(keys)+3)//4)))
for j,k in enumerate(keys):
 a=Image.open(refs[k]).convert('RGB');print(k,a.size);a.thumbnail((1000,1000));a.save('heritage/'+k+'.png')
 x=j%4*300;y=j//4*340
 sheet.paste(ImageOps.contain(a,(298,315)),(x,y+22));ImageDraw.Draw(sheet).text((x,y),k)
sheet.save('heritage/photos.jpg',quality=94)
json.dump({k:str(v) for k,v in refs.items()},open('heritage/refs.json','w'))
