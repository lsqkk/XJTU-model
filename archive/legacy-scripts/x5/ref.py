from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
def sheet(fs,n,w,h,name):
 a=Image.new('RGB',(w*n,h*((len(fs)+n-1)//n)))
 for i,f in enumerate(fs):
  b=ImageOps.exif_transpose(Image.open(f));b.thumbnail((w,h));x=i%n*w;y=i//n*h;a.paste(b,(x,y));ImageDraw.Draw(a).text((x,y),str(i),fill='yellow',stroke_width=2,stroke_fill='black')
 a.save('x5/'+name+'.jpg',quality=91)
fs=[p for p in sorted(Path('videos/photos').rglob('*.jpg')) if 'panoramas' not in p.parts]
Path('x5/list').write_text('\n'.join(map(str,fs)),encoding='utf8')
sheet(fs,5,300,300,'refs')
