from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
names=dict(SW="西迁博物馆 · 西南视角",Field="东南足球场与两侧配套",Side="东侧球场及宿舍",Fence="北端球门与南洋书院",Home="南侧青年教师公寓")
out=Image.new('RGB',(2424,854),'#172633')
board=Image.new('RGB',(1360,2400),'#172633')
for i,(n,label) in enumerate(names.items()):
 for j,tag in enumerate(['prev4','after']):
  p=Path('gallery/review/'+tag+n+'.png')
  if not p.exists():break
  x=8+j*1208
  ImageDraw.Draw(out).text((x+13,10),['原工程','本次修订'][j]+'     /     '+label,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',27),fill=['#c4cbd3','#f0d59b'][j])
  out.paste(Image.open(p),(x,58))
 else:
  out.save('gallery/review/compare'+n+'.jpg',quality=95)
  board.paste(out.resize((1360,480)),(0,i*480))
  Image.open(p).convert("RGB").resize((660,433)).save(n+'3.jpg',quality=90)
board.save('gallery/review/southeast-district-comparison.jpg',quality=93)


