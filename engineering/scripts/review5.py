from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
names=dict(Ring="主E南庭 · 航拍视角",Over="二层环廊 · 俯视",Inner="中庭 · 咖啡店圆凸",Pass="一层东西过道",Stairs="主C与主D · 两侧下行阶梯",Entry="主E二层 · 南北贯通")
out=Image.new('RGB',(2424,854),'#172633')
board=Image.new('RGB',(1360,2880),'#172633')
for i,(n,label) in enumerate(names.items()):
 for j,tag in enumerate(['prev5','after']):
  p=Path('gallery/review/'+tag+n+'.png')
  if not p.exists():break
  x=8+j*1208
  ImageDraw.Draw(out).text((x+13,10),['原工程','本次修订'][j]+'     /     '+label,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',27),fill=['#c4cbd3','#f0d59b'][j])
  out.paste(Image.open(p),(x,58))
 else:
  out.save('gallery/review/compare'+n+'.jpg',quality=95)
  board.paste(out.resize((1360,480)),(0,i*480))
  Image.open(p).convert("RGB").resize((660,433)).save(n+'3.jpg',quality=90)
board.save('gallery/review/main-building-ring-comparison.jpg',quality=93)


